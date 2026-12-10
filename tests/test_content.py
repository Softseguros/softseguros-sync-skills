"""Invariantes del contenido: solo lectura, sin datos reales, reglas coherentes y metadatos al día."""

import json
import re
import unittest

from tests.helpers import ALL_SKILLS, PROCESS_SKILLS, ROOT, SKILLS, text_files

WRITE_TOOL = re.compile(r"`(create|update|confirm|link|mark|add|set)_[a-z_]+")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[a-z]{2,})")
SECRETS = [
    ("llave Bearer", re.compile(r"Bearer\s+(?!<|\$|\{|tu|TU|su-|pega|tu_)[A-Za-z0-9._~+/=-]{24,}")),
    ("llave ak_/bot_/run_", re.compile(r"\b(ak|bot|run)_[A-Za-z0-9]{16,}")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.")),
    ("llave sk-", re.compile(r"\bsk-[A-Za-z0-9]{20,}")),
    ("llave privada", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("ruta del equipo", re.compile(r"/Users/[A-Za-z0-9._-]+/|/Volumes/[A-Za-z0-9._-]+/")),
]


def read(path) -> str:
    return path.read_text(encoding="utf-8")


def process_markdown() -> list:
    found = []
    for name in PROCESS_SKILLS:
        found.append(SKILLS / name / "SKILL.md")
        found.extend(sorted((SKILLS / name / "references").glob("*.md")))
    return found


class ReadOnlyProcessSkills(unittest.TestCase):
    def test_no_write_tool_is_named(self) -> None:
        for path in process_markdown():
            with self.subTest(file=str(path.relative_to(ROOT))):
                self.assertIsNone(WRITE_TOOL.search(read(path)), "una skill de proceso nombra una tool que escribe")

    def test_each_skill_says_it_is_read_only(self) -> None:
        for name in PROCESS_SKILLS:
            text = read(SKILLS / name / "SKILL.md").lower()
            with self.subTest(skill=name):
                self.assertRegex(text, r"solo (de )?lectura|no (cambia|modifica|escribe)")

    def test_messages_are_drafts_with_placeholders(self) -> None:
        for path in (SKILLS / "softseguros-sync-cartera").rglob("*.md"):
            if "evals" in path.parts:
                continue
            text = read(path)
            if "mensajes-de-cobro" in path.name:
                self.assertIn("[", text)
                self.assertRegex(text.lower(), r"borrador")


class NoSecretsOrPersonalData(unittest.TestCase):
    def test_no_secrets_or_local_paths(self) -> None:
        for path in text_files():
            if path.suffix in {".zip", ".skill", ".png"} or path.name == "test_content.py":
                continue
            try:
                text = read(path)
            except UnicodeDecodeError:
                continue
            for label, pattern in SECRETS:
                with self.subTest(file=str(path.relative_to(ROOT)), kind=label):
                    self.assertIsNone(pattern.search(text))

    def test_example_emails_use_reserved_domains(self) -> None:
        allowed = ("example", "example.com", "example.org", "example.net", "localhost", "test", "invalid")
        for path in text_files():
            if path.suffix in {".zip", ".skill"}:
                continue
            try:
                text = read(path)
            except UnicodeDecodeError:
                continue
            for match in EMAIL.finditer(text):
                domain = match.group(1).lower()
                with self.subTest(file=str(path.relative_to(ROOT)), email=match.group(0)):
                    self.assertTrue(domain.endswith(allowed), f"correo con dominio real: {match.group(0)}")

    def test_no_phone_numbers_in_skill_examples(self) -> None:
        # Solo formatos de teléfono evidentes (con +país o con separadores): los números de póliza no cuentan.
        phone = re.compile(r"\+\d{1,3}[\s-]?\d{2,4}[\s-]?\d{3}[\s-]?\d{4}|\b\d{3}[\s-]\d{3}[\s-]\d{4}\b")
        for path in (SKILLS).rglob("*.md"):
            with self.subTest(file=str(path.relative_to(ROOT))):
                self.assertIsNone(phone.search(read(path)))


def ranges_in_table(text: str) -> list[tuple[int, int | None]]:
    rows = re.findall(r"\|\s*(?:1 a 30|31 a 60|61 a 90|Más de 90) días\s*\|\s*([^|]+)\|", text)
    out: list[tuple[int, int | None]] = []
    for condition in rows:
        found = re.search(r"de (\d+) a (\d+)|(\d+) o más", condition)
        assert found, condition
        if found.group(1):
            out.append((int(found.group(1)), int(found.group(2))))
        else:
            out.append((int(found.group(3)), None))
    return out


class CalculationRules(unittest.TestCase):
    def test_aging_buckets_are_contiguous_and_do_not_overlap(self) -> None:
        text = read(SKILLS / "softseguros-sync-cartera" / "references" / "reglas-de-calculo.md")
        buckets = ranges_in_table(text)
        self.assertEqual(buckets, [(1, 30), (31, 60), (61, 90), (91, None)])
        for (_, end), (start, _) in zip(buckets, buckets[1:]):
            self.assertEqual(start, end + 1, "hay un hueco o un traslape entre tramos")

    def test_collection_priority_goes_from_oldest_to_newest(self) -> None:
        text = read(SKILLS / "softseguros-sync-cartera" / "references" / "reglas-de-calculo.md")
        order = re.search(r"\(1\) más de 90.*?\(2\) 61 a 90.*?\(3\) 31 a 60.*?\(4\) 1 a 30", text, re.S)
        self.assertTrue(order, "la prioridad de cobro no va de más a menos vencida")

    def test_cancelled_installments_are_kept_out_of_the_due_balance(self) -> None:
        text = read(SKILLS / "softseguros-sync-cartera" / "references" / "reglas-de-calculo.md")
        self.assertIn("cancelled", text)
        self.assertRegex(text.lower(), r"exigible")

    def test_renewal_grace_period_is_the_same_everywhere(self) -> None:
        numbers = set()
        for path in (SKILLS / "softseguros-sync-renovaciones").rglob("*.md"):
            if "evals" in path.parts:
                continue
            numbers |= set(re.findall(r"(\d+) días después de `?end_date", read(path)))
        self.assertEqual(numbers, {"10"}, f"plazos de gracia distintos: {numbers}")

    def test_renewal_rate_formula_excludes_cancelled(self) -> None:
        text = read(SKILLS / "softseguros-sync-renovaciones" / "references" / "reglas-de-calculo.md")
        self.assertIn("Tasa de renovación", text)
        self.assertRegex(text.lower(), r"excluye\s+las\s+cancel")
        self.assertIn("renewed ÷ (renewed + active sin sucesora + expired + not_renewed)", text)


class DescriptionsTrigger(unittest.TestCase):
    EXPECTED = {
        "softseguros-sync-renovaciones": ("renovaci", "vencen"),
        "softseguros-sync-cartera": ("cartera", "cobro"),
    }

    def test_descriptions_say_what_and_when(self) -> None:
        for name, words in self.EXPECTED.items():
            text = read(SKILLS / name / "SKILL.md").split("---")[1].lower()
            with self.subTest(skill=name):
                for word in words:
                    self.assertIn(word, text)
                self.assertRegex(text, r"úsala|usa esta|cuando")


class Manifests(unittest.TestCase):
    def test_plugin_and_license(self) -> None:
        plugin = json.loads(read(ROOT / ".claude-plugin" / "plugin.json"))
        self.assertEqual(plugin["license"], "MIT")
        self.assertRegex(plugin["version"], r"^\d+\.\d+\.\d+$")
        license_text = read(ROOT / "LICENSE")
        self.assertTrue(license_text.startswith("MIT License"))
        self.assertIn("Softseguros", license_text)
        marketplace = json.loads(read(ROOT / ".claude-plugin" / "marketplace.json"))
        self.assertEqual(marketplace["plugins"][0]["name"], plugin["name"])

    def test_skill_versions_are_semver(self) -> None:
        for name in ALL_SKILLS:
            text = read(SKILLS / name / "SKILL.md")
            with self.subTest(skill=name):
                self.assertRegex(text, r'(?m)^  version: "\d+\.\d+\.\d+"$')

    def test_readme_documents_every_skill_and_download(self) -> None:
        readme = read(ROOT / "README.md")
        for name in ALL_SKILLS:
            with self.subTest(skill=name):
                self.assertIn(name, readme)
                self.assertIn(f"raw/main/dist/{name}.zip", readme)
        self.assertIn("MIT", readme)

    def test_tool_docs_match_the_catalog(self) -> None:
        import subprocess
        import sys
        rendered = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "render_tool_catalog.py")],
            capture_output=True, text=True, check=True,
        ).stdout
        self.assertEqual(rendered, read(ROOT / "docs" / "tools-del-mcp.md"),
                         "docs/tools-del-mcp.md está desactualizado: python3 scripts/render_tool_catalog.py > docs/tools-del-mcp.md")

    def test_ci_runs_the_tests(self) -> None:
        workflow = read(ROOT / ".github" / "workflows" / "validar.yml")
        self.assertIn("unittest", workflow)


if __name__ == "__main__":
    unittest.main()
