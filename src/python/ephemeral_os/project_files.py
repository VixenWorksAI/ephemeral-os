"""Utilities for verifying the presence and content of required project files."""

from pathlib import Path


REQUIRED_FILES = ("README.md", "LICENSE", ".gitignore")


def project_root() -> Path:
    return Path(__file__).resolve().parents[4]


def resolve_project_file(filename: str) -> Path:
    return project_root() / filename


def file_exists(filename: str) -> bool:
    return resolve_project_file(filename).is_file()


def all_required_files_exist() -> bool:
    return all(file_exists(f) for f in REQUIRED_FILES)


def missing_required_files() -> list[str]:
    return [f for f in REQUIRED_FILES if not file_exists(f)]
