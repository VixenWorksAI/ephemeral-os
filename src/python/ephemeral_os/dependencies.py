"""Utilities for inspecting and validating project dependencies."""

from pathlib import Path


def requirements_path() -> Path:
    return Path(__file__).resolve().parents[4] / "requirements.txt"


def parse_requirements(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [
        line.strip()
        for line in lines
        if line.strip() and not line.strip().startswith("#")
    ]


def load_project_requirements() -> list[str]:
    return parse_requirements(requirements_path())
