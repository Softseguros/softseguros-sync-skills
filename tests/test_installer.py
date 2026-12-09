"""install.sh en un HOME falso: instala, quita y respeta lo que no es suyo. Nunca toca el HOME real."""

import os
import re
import shutil
import subprocess
import unittest
from pathlib import Path

from tests.helpers import ALL_SKILLS, ROOT, temp_dir

BASH = shutil.which("bash")


@unittest.skipUnless(BASH, "bash no está disponible")
class InstallScript(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = temp_dir()
        self.home = Path(self._tmp.name) / "home"
        self.home.mkdir()
        # Entorno limpio: ninguna variable del equipo real puede redirigir la instalación.
        self.env = {"PATH": os.environ["PATH"], "HOME": str(self.home), "LC_ALL": "C"}
        self.skills_root = self.home / ".claude" / "skills"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_install(self, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
        return subprocess.run(
            [BASH, str(ROOT / "install.sh"), *args],
            env=self.env, cwd=cwd or self.home, capture_output=True, text=True, timeout=60,
        )

    def test_dry_run_changes_nothing(self) -> None:
        result = self.run_install("--agent", "claude", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.skills_root.exists())

    def test_installs_all_three_skills_without_evals(self) -> None:
        result = self.run_install("--agent", "claude")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for name in ALL_SKILLS:
            installed = self.skills_root / name
            self.assertTrue((installed / "SKILL.md").is_file(), name)
            self.assertTrue((installed / "references").is_dir(), name)
            self.assertFalse((installed / "evals").exists(), f"{name} instaló evals/")

    def test_reinstall_is_idempotent(self) -> None:
        self.assertEqual(self.run_install("--agent", "claude").returncode, 0)
        self.assertEqual(self.run_install("--agent", "claude").returncode, 0)
        self.assertEqual(sorted(p.name for p in self.skills_root.iterdir()), sorted(ALL_SKILLS))

    def test_uninstall_removes_only_ours(self) -> None:
        self.run_install("--agent", "claude")
        foreign = self.skills_root / "otra-skill"
        foreign.mkdir()
        (foreign / "SKILL.md").write_text("---\nname: otra-skill\n---\n", encoding="utf-8")
        result = self.run_install("--agent", "claude", "--uninstall")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for name in ALL_SKILLS:
            self.assertFalse((self.skills_root / name).exists(), name)
        self.assertTrue((foreign / "SKILL.md").is_file())

    def test_does_not_overwrite_a_foreign_skill_with_the_same_folder_name(self) -> None:
        clash = self.skills_root / ALL_SKILLS[0]
        clash.mkdir(parents=True)
        marker = clash / "SKILL.md"
        marker.write_text("---\nname: algo-ajeno\n---\nmío\n", encoding="utf-8")
        self.run_install("--agent", "claude")
        self.assertIn("mío", marker.read_text(encoding="utf-8"))

    def test_custom_dir(self) -> None:
        target = Path(self._tmp.name) / "carpeta-skills"
        result = self.run_install("--dir", str(target), "--agent", "claude", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.run_install("--dir", str(target))
        self.assertTrue((target / ALL_SKILLS[1] / "SKILL.md").is_file(), result.stdout + result.stderr)

    def test_project_scope_writes_in_the_current_directory(self) -> None:
        project = Path(self._tmp.name) / "proyecto"
        project.mkdir()
        result = self.run_install("--agent", "claude", "--project", cwd=project)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((project / ".claude" / "skills" / ALL_SKILLS[2] / "SKILL.md").is_file())
        self.assertFalse(self.skills_root.exists())

    def test_unknown_agent_fails(self) -> None:
        result = self.run_install("--agent", "agente-que-no-existe")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.skills_root.exists())

    def test_unknown_option_fails(self) -> None:
        self.assertNotEqual(self.run_install("--opcion-falsa").returncode, 0)

    def test_help_lists_options(self) -> None:
        result = self.run_install("--help")
        self.assertEqual(result.returncode, 0)
        for option in ("--agent", "--project", "--dir", "--uninstall", "--dry-run"):
            self.assertIn(option, result.stdout)


class InstallerParity(unittest.TestCase):
    """install.sh e install.ps1 deben instalar exactamente las mismas skills."""

    def test_same_skill_list(self) -> None:
        sh = (ROOT / "install.sh").read_text(encoding="utf-8")
        ps1 = (ROOT / "install.ps1").read_text(encoding="utf-8")
        from_sh = re.search(r'^SKILL_NAMES="([^"]+)"', sh, re.M).group(1).split()
        from_ps1 = re.findall(r"'([a-z0-9-]+)'", re.search(r"\$SkillNames = @\(([^)]*)\)", ps1).group(1))
        self.assertEqual(from_sh, list(ALL_SKILLS))
        self.assertEqual(from_ps1, from_sh)

    def test_powershell_script_has_balanced_braces(self) -> None:
        """No sustituye una prueba en Windows, pero detecta un bloque sin cerrar tras editar el archivo."""
        text = (ROOT / "install.ps1").read_text(encoding="utf-8")
        text = re.sub(r"<#.*?#>", "", text, flags=re.S)
        text = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))
        text = re.sub(r'"[^"\n]*"|\'[^\'\n]*\'', "", text)
        for opening, closing in ("{}", "()", "[]"):
            self.assertEqual(text.count(opening), text.count(closing), f"{opening}{closing} sin balancear")


if __name__ == "__main__":
    unittest.main()
