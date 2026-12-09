"""El empaquetado deja los archivos correctos, es reproducible y dist/ está al día."""

import hashlib
import unittest
import zipfile
from pathlib import Path

from tests.helpers import ALL_SKILLS, ROOT, SKILLS, load_script, temp_dir

build = load_script("build")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class PackagedFiles(unittest.TestCase):
    def test_evals_and_junk_are_not_packaged(self) -> None:
        for name in ALL_SKILLS:
            relative = [p.relative_to(SKILLS / name).parts for p in build.packaged_files(SKILLS / name)]
            self.assertIn(("SKILL.md",), relative, name)
            for parts in relative:
                self.assertNotIn("evals", parts, f"{name}: {parts}")
                self.assertNotEqual(parts[-1], ".DS_Store")

    def test_references_are_packaged(self) -> None:
        for name in ALL_SKILLS:
            references = [p for p in build.packaged_files(SKILLS / name) if "references" in p.parts]
            self.assertTrue(references, f"{name} no empaqueta references/")


class Archives(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = temp_dir()
        self.out = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_archive_layout(self) -> None:
        for name in ALL_SKILLS:
            target = self.out / f"{name}.zip"
            build.write_archive(SKILLS / name, target)
            with zipfile.ZipFile(target) as archive:
                self.assertIsNone(archive.testzip())
                entries = archive.namelist()
                self.assertIn(f"{name}/SKILL.md", entries)
                for entry in entries:
                    self.assertTrue(entry.startswith(f"{name}/"), f"{entry} fuera de la carpeta raíz")
                    self.assertNotIn("/evals/", entry)
                    self.assertFalse(entry.startswith("/") or ".." in entry.split("/"), entry)
                for info in archive.infolist():
                    self.assertEqual(info.date_time, build.FIXED_DATE)
                    self.assertEqual(info.external_attr >> 16, 0o644)

    def test_build_is_reproducible(self) -> None:
        first, second = self.out / "a.zip", self.out / "b.zip"
        build.write_archive(SKILLS / ALL_SKILLS[0], first)
        build.write_archive(SKILLS / ALL_SKILLS[0], second)
        self.assertEqual(digest(first), digest(second))


class CommittedDist(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = temp_dir()
        self.out = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_dist_matches_current_skills(self) -> None:
        """Si falla: ejecuta `python3 scripts/build.py` y sube el resultado."""
        for name in ALL_SKILLS:
            fresh = self.out / f"{name}.zip"
            build.write_archive(SKILLS / name, fresh)
            for extension in ("zip", "skill"):
                committed = ROOT / "dist" / f"{name}.{extension}"
                self.assertTrue(committed.is_file(), f"falta {committed.relative_to(ROOT)}")
                self.assertEqual(digest(committed), digest(fresh), f"dist/{name}.{extension} desactualizado")

    def test_dist_has_no_unknown_files(self) -> None:
        expected = {f"{name}.{ext}" for name in ALL_SKILLS for ext in ("zip", "skill")}
        present = {p.name for p in (ROOT / "dist").iterdir() if p.is_file() and p.name != ".DS_Store"}
        self.assertEqual(present, expected)


if __name__ == "__main__":
    unittest.main()
