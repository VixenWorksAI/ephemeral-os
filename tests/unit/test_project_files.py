"""Unit tests verifying that required project files are present and well-formed."""

import pytest
from pathlib import Path
from ephemeral_os.project_files import (
    REQUIRED_FILES,
    all_required_files_exist,
    file_exists,
    missing_required_files,
    project_root,
    resolve_project_file,
)


def test_project_root_is_directory() -> None:
    assert project_root().is_dir()


@pytest.mark.parametrize("filename", REQUIRED_FILES)
def test_required_file_exists(filename: str) -> None:
    assert file_exists(filename), f"Missing required file: {filename}"


def test_all_required_files_exist() -> None:
    assert all_required_files_exist()


def test_missing_required_files_returns_empty_when_all_present() -> None:
    assert missing_required_files() == []


def test_readme_contains_project_name() -> None:
    readme = resolve_project_file("README.md").read_text(encoding="utf-8")
    assert "Ephemeral-OS" in readme


def test_readme_contains_setup_instructions() -> None:
    readme = resolve_project_file("README.md").read_text(encoding="utf-8")
    assert "pip install" in readme or "cmake" in readme


def test_license_contains_mit() -> None:
    license_text = resolve_project_file("LICENSE").read_text(encoding="utf-8")
    assert "MIT License" in license_text


def test_gitignore_excludes_build_artifacts() -> None:
    gitignore = resolve_project_file(".gitignore").read_text(encoding="utf-8")
    assert "build/" in gitignore


def test_gitignore_excludes_python_cache() -> None:
    gitignore = resolve_project_file(".gitignore").read_text(encoding="utf-8")
    assert "__pycache__/" in gitignore


def test_gitignore_excludes_venv() -> None:
    gitignore = resolve_project_file(".gitignore").read_text(encoding="utf-8")
    assert ".venv/" in gitignore
