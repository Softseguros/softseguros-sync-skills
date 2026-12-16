"""Utilidades comunes de las pruebas. Solo biblioteca estándar."""

from __future__ import annotations

import importlib.util
import tempfile
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
PROCESS_SKILLS = ("softseguros-sync-renovaciones", "softseguros-sync-cartera")
ALL_SKILLS = ("softseguros-sync", *PROCESS_SKILLS, "softseguros-sync-comisiones")


def load_script(name: str) -> ModuleType:
    """Importa scripts/<name>.py como módulo nuevo, para poder reemplazar sus rutas en una prueba."""
    spec = importlib.util.spec_from_file_location(f"script_{name}", ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def temp_dir() -> tempfile.TemporaryDirectory:
    return tempfile.TemporaryDirectory(prefix="softseguros-skills-test-")


def text_files() -> list[Path]:
    """Archivos de texto versionables del repo, sin dist/, .git ni resultados de evals."""
    skipped = {".git", "dist", "results", "__pycache__"}
    found = []
    for path in sorted(ROOT.rglob("*")):
        if path.is_file() and not skipped & set(path.relative_to(ROOT).parts) and path.name != ".DS_Store":
            found.append(path)
    return found
