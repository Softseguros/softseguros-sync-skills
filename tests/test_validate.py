"""El validador detecta cada tipo de error y el repo real no tiene ninguno."""

import contextlib
import io
import json
import unittest
from pathlib import Path

from tests.helpers import load_script, temp_dir

validate = load_script("validate")

GOOD_DESCRIPTION = "Hace algo útil con el MCP. Úsala cuando pidan un informe."


def make_skill(root: Path, name: str = "demo-skill", description: str = GOOD_DESCRIPTION,
               extra_front: str = "", body: str = "Contenido.\n") -> Path:
    skill = root / "skills" / name
    (skill / "references").mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: {description}\n{extra_front}---\n{body}", encoding="utf-8"
    )
    return skill


class ValidatorOnSyntheticSkills(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = temp_dir()
        self.root = Path(self._tmp.name)
        self._original_root = validate.ROOT
        validate.ROOT = self.root  # los mensajes de error usan rutas relativas a ROOT

    def tearDown(self) -> None:
        validate.ROOT = self._original_root
        self._tmp.cleanup()

    def run_check(self, check, skill: Path) -> list[str]:
        errors: list[str] = []
        check(skill, errors)
        return errors

    def test_valid_skill_has_no_frontmatter_errors(self) -> None:
        skill = make_skill(self.root)
        self.assertEqual(self.run_check(validate.check_frontmatter, skill), [])

    def test_folded_description_is_joined(self) -> None:
        skill = make_skill(self.root, description=">-\n  Primera línea\n  segunda línea")
        fields, _ = validate.frontmatter((skill / "SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual(fields["description"], "Primera línea segunda línea")

    def test_missing_frontmatter_is_reported(self) -> None:
        skill = make_skill(self.root)
        (skill / "SKILL.md").write_text("sin frontmatter\n", encoding="utf-8")
        errors = self.run_check(validate.check_frontmatter, skill)
        self.assertTrue(any("frontmatter" in error for error in errors), errors)

    def test_unknown_key_is_rejected(self) -> None:
        skill = make_skill(self.root, extra_front="inventada: x\n")
        errors = self.run_check(validate.check_frontmatter, skill)
        self.assertTrue(any("inventada" in error for error in errors), errors)

    def test_name_must_match_folder(self) -> None:
        skill = make_skill(self.root)
        text = (skill / "SKILL.md").read_text(encoding="utf-8").replace("name: demo-skill", "name: otro-nombre")
        (skill / "SKILL.md").write_text(text, encoding="utf-8")
        errors = self.run_check(validate.check_frontmatter, skill)
        self.assertTrue(any("carpeta" in error for error in errors), errors)

    def test_name_must_be_kebab_case(self) -> None:
        skill = make_skill(self.root, name="Nombre_Malo")
        errors = self.run_check(validate.check_frontmatter, skill)
        self.assertTrue(any("minúsculas" in error for error in errors), errors)

    def test_description_limits(self) -> None:
        too_long = make_skill(self.root, name="larga", description="x" * 1025)
        self.assertTrue(any("1024" in e for e in self.run_check(validate.check_frontmatter, too_long)))
        angle = make_skill(self.root, name="angulos", description="usa <etiqueta> aquí")
        self.assertTrue(any("< ni >" in e for e in self.run_check(validate.check_frontmatter, angle)))

    def test_body_over_500_lines_is_rejected(self) -> None:
        skill = make_skill(self.root, body="línea\n" * 520)
        errors = self.run_check(validate.check_frontmatter, skill)
        self.assertTrue(any("500" in error for error in errors), errors)

    def test_broken_relative_link(self) -> None:
        skill = make_skill(self.root, body="Mira [esto](references/no-existe.md).\n")
        errors = self.run_check(validate.check_links, skill)
        self.assertTrue(any("no-existe.md" in error for error in errors), errors)

    def test_existing_link_and_external_link_are_fine(self) -> None:
        skill = make_skill(self.root, body="[a](references/a.md) y [web](https://example.com)\n")
        (skill / "references" / "a.md").write_text("hola\n", encoding="utf-8")
        self.assertEqual(self.run_check(validate.check_links, skill), [])

    def test_long_reference_needs_table_of_contents(self) -> None:
        skill = make_skill(self.root)
        (skill / "references" / "larga.md").write_text("línea\n" * 320, encoding="utf-8")
        errors = self.run_check(validate.check_links, skill)
        self.assertTrue(any("Contenido" in error for error in errors), errors)

    def test_unknown_tool_is_reported(self) -> None:
        skill = make_skill(self.root, body="Llama `search_cosas_inventadas`.\n")
        errors = self.run_check(validate.check_tools, skill)
        self.assertTrue(any("search_cosas_inventadas" in error for error in errors), errors)

    def test_unknown_parameter_is_reported(self) -> None:
        skill = make_skill(self.root, body="Llama `search_policies(parametro_falso=1)`.\n")
        errors = self.run_check(validate.check_tools, skill)
        self.assertTrue(any("parametro_falso" in error for error in errors), errors)

    def test_process_skill_may_use_a_subset_of_tools(self) -> None:
        skill = make_skill(self.root, body="Llama `search_policies`.\n")
        self.assertEqual(self.run_check(validate.check_tools, skill), [])

    def test_base_skill_must_cover_the_catalog(self) -> None:
        skill = make_skill(self.root, name=validate.BASE_SKILL, body="Solo `search_policies`.\n")
        errors = self.run_check(validate.check_tools, skill)
        self.assertTrue(any("del catálogo no aparece" in error for error in errors), errors)

    def test_eval_case_needs_files_and_matching_name(self) -> None:
        skill = make_skill(self.root)
        case = skill / "evals" / "caso"
        (case / "graders").mkdir(parents=True)
        (case / "case.yaml").write_text("name: otro\n", encoding="utf-8")
        errors = self.run_check(validate.check_evals, skill)
        joined = " ".join(errors)
        self.assertIn("falta prompt.md", joined)
        self.assertIn("graders", joined)
        self.assertIn("distinto del nombre de la carpeta", joined)


class ValidatorOnRepository(unittest.TestCase):
    def test_repository_is_valid(self) -> None:
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = validate.main()
        self.assertEqual(code, 0, output.getvalue())

    def test_catalog_has_unique_tool_names_and_parameters(self) -> None:
        catalog = json.loads(validate.CATALOG.read_text(encoding="utf-8"))["tools"]
        names = [tool["name"] for tool in catalog]
        self.assertEqual(len(names), len(set(names)), "hay tools repetidas en el catálogo")
        for tool in catalog:
            parameters = [parameter["name"] for parameter in tool["parameters"]]
            self.assertEqual(len(parameters), len(set(parameters)), f"{tool['name']}: parámetros repetidos")


if __name__ == "__main__":
    unittest.main()
