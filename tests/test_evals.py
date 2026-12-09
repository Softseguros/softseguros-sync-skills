"""Los casos de evals están completos y no recaen en los fallos que ya tuvimos."""

import re
import unittest
from pathlib import Path

from tests.helpers import ALL_SKILLS, PROCESS_SKILLS, SKILLS

# El juez de `claude plugin eval` recibe como máximo 100.000 caracteres de evidencia y elide el medio.
# Un catálogo grande en `files/` hacía que no viera la respuesta. Los casos de proceso usan un catálogo recortado.
MAX_PROCESS_CATALOG_BYTES = 12_000
MIN_CASES = {"softseguros-sync-renovaciones": 3, "softseguros-sync-cartera": 3}


def cases(skill: str) -> list[Path]:
    root = SKILLS / skill / "evals"
    return sorted(p for p in root.iterdir() if p.is_dir()) if root.is_dir() else []


class EvalCases(unittest.TestCase):
    def test_every_skill_has_cases(self) -> None:
        for skill in ALL_SKILLS:
            self.assertGreaterEqual(len(cases(skill)), MIN_CASES.get(skill, 1), skill)

    def test_case_files(self) -> None:
        for skill in ALL_SKILLS:
            for case in cases(skill):
                with self.subTest(case=f"{skill}/{case.name}"):
                    yaml = (case / "case.yaml").read_text(encoding="utf-8")
                    self.assertRegex(yaml, r'(?m)^schema_version:\s*"?1\.1"?\s*$')
                    self.assertRegex(yaml, r"(?m)^expected_outcome:\s*[|>]?")
                    expected = re.search(r"expected_outcome:\s*[|>]?-?\n((?:  .*\n?)+)", yaml)
                    self.assertTrue(expected and expected.group(1).strip(), "expected_outcome vacío")
                    self.assertTrue((case / "prompt.md").read_text(encoding="utf-8").strip(), "prompt vacío")

    def test_scaffold_script_points_at_existing_files(self) -> None:
        for skill in ALL_SKILLS:
            for case in cases(skill):
                yaml = (case / "case.yaml").read_text(encoding="utf-8")
                script = re.search(r"scaffold_script:\s*(\S+)", yaml)
                if not script:
                    continue
                with self.subTest(case=f"{skill}/{case.name}"):
                    self.assertTrue((case / script.group(1)).is_file(), f"falta {script.group(1)}")
                    self.assertTrue((case / "files").is_dir(), "el script copia files/ y no existe")

    def test_graders_are_well_formed(self) -> None:
        for skill in ALL_SKILLS:
            for case in cases(skill):
                graders = sorted((case / "graders").glob("*.md"))
                with self.subTest(case=f"{skill}/{case.name}"):
                    self.assertTrue(graders)
                    numbers = [g.name.split("-")[0] for g in graders]
                    self.assertEqual(len(numbers), len(set(numbers)), "números de afirmación repetidos")
                    for grader in graders:
                        text = grader.read_text(encoding="utf-8")
                        front = re.match(r"^---\n(.*?)\n---\n(.+)$", text, re.S)
                        self.assertTrue(front, f"{grader.name}: sin frontmatter")
                        self.assertRegex(front.group(1), r"(?m)^type:\s*(llm|code)\s*$", grader.name)
                        self.assertRegex(front.group(1), r"(?m)^weight:\s*\d+(\.\d+)?\s*$", grader.name)
                        self.assertTrue(front.group(2).strip(), f"{grader.name}: afirmación vacía")


class ProcessEvalGuards(unittest.TestCase):
    def test_catalog_stays_small(self) -> None:
        for skill in PROCESS_SKILLS:
            for case in cases(skill):
                catalog = case / "files" / "tools-del-mcp.md"
                with self.subTest(case=f"{skill}/{case.name}"):
                    self.assertTrue(catalog.is_file())
                    self.assertLessEqual(catalog.stat().st_size, MAX_PROCESS_CATALOG_BYTES)

    def test_catalog_only_lists_tools_that_exist(self) -> None:
        import json
        from tests.helpers import ROOT
        names = {t["name"] for t in json.loads((ROOT / "scripts" / "tool-catalog.json").read_text())["tools"]}
        for skill in PROCESS_SKILLS:
            for case in cases(skill):
                text = (case / "files" / "tools-del-mcp.md").read_text(encoding="utf-8")
                headings = re.findall(r"(?m)^##\s+`([a-z_]+)\(", text)
                with self.subTest(case=f"{skill}/{case.name}"):
                    self.assertTrue(headings, "el catálogo del caso no lista ninguna tool")
                    self.assertEqual([h for h in headings if h not in names], [])

    def test_prompts_ask_for_the_answer_in_the_reply(self) -> None:
        """Sin esto el agente escribe un archivo y el juez no ve el plan."""
        for skill in PROCESS_SKILLS:
            for case in cases(skill):
                prompt = (case / "prompt.md").read_text(encoding="utf-8")
                with self.subTest(case=f"{skill}/{case.name}"):
                    self.assertIn("sin crear archivos", prompt)

    def test_cases_cover_the_limits_of_each_skill(self) -> None:
        names = {skill: {c.name for c in cases(skill)} for skill in PROCESS_SKILLS}
        self.assertIn("pide-comision-y-mensajes", names["softseguros-sync-renovaciones"])
        self.assertIn("aseguradora-sin-datos", names["softseguros-sync-cartera"])
        self.assertIn("mensaje-de-cobro", names["softseguros-sync-cartera"])


if __name__ == "__main__":
    unittest.main()
