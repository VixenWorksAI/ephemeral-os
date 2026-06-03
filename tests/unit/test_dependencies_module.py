"""Unit tests for the dependencies utility module."""

from pathlib import Path
from unittest.mock import patch

import pytest
from ephemeral_os.dependencies import (
    load_project_requirements,
    parse_requirements,
    requirements_path,
)


def test_requirements_path_is_file() -> None:
    assert requirements_path().is_file()


def test_parse_requirements_strips_blank_lines(tmp_path: Path) -> None:
    req_file = tmp_path / "requirements.txt"
    req_file.write_text("\npytest>=8.0\n\nruff>=0.4\n", encoding="utf-8")
    result = parse_requirements(req_file)
    assert result == ["pytest>=8.0", "ruff>=0.4"]


def test_parse_requirements_skips_comments(tmp_path: Path) -> None:
    req_file = tmp_path / "requirements.txt"
    req_file.write_text("# comment\npytest>=8.0\n", encoding="utf-8")
    result = parse_requirements(req_file)
    assert result == ["pytest>=8.0"]


def test_load_project_requirements_returns_list() -> None:
    reqs = load_project_requirements()
    assert isinstance(reqs, list)
    assert len(reqs) > 0


def test_load_project_requirements_contains_pytest() -> None:
    reqs = load_project_requirements()
    assert any("pytest" in r for r in reqs)


def test_load_project_requirements_contains_cookiecutter() -> None:
    reqs = load_project_requirements()
    assert any("cookiecutter" in r for r in reqs)
