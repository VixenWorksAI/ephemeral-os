"""Integration tests validating that dependencies listed in requirements.txt are importable."""

import importlib
import importlib.util

import pytest
from ephemeral_os.dependencies import load_project_requirements


def package_name_from_requirement(requirement: str) -> str:
    return requirement.split(">=")[0].split("==")[0].split("[")[0].strip()


def normalize_package_name(name: str) -> str:
    return name.replace("-", "_").lower()


IMPORTABLE_PACKAGES = {
    "pytest": "pytest",
    "pytest_cov": "pytest_cov",
    "cookiecutter": "cookiecutter",
    "ruff": "ruff",
    "mypy": "mypy",
}


@pytest.mark.parametrize("package,import_name", list(IMPORTABLE_PACKAGES.items()))
def test_package_is_importable(package: str, import_name: str) -> None:
    spec = importlib.util.find_spec(import_name)
    assert spec is not None, f"Package '{package}' is not installed (import '{import_name}' failed)"


def test_requirements_are_non_empty() -> None:
    reqs = load_project_requirements()
    assert len(reqs) >= 4


def test_all_requirement_entries_have_version_specifier() -> None:
    reqs = load_project_requirements()
    for req in reqs:
        assert any(op in req for op in (">=", "==", "~=", "<=", "!=")), (
            f"Requirement '{req}' has no version specifier"
        )
