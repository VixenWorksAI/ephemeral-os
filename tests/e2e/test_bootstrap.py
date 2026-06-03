"""E2E tests: verify the project can bootstrap and run simple Python/C programs."""

import subprocess
import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_python_main_runs() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "ephemeral_os.main"],
        capture_output=True,
        text=True,
        cwd=PROJECT_ROOT,
    )
    assert result.returncode == 0
    assert "Ephemeral-OS" in result.stdout


def test_python_main_prints_version() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "ephemeral_os.main"],
        capture_output=True,
        text=True,
        cwd=PROJECT_ROOT,
    )
    assert "0.1.0" in result.stdout


def test_cmake_lists_exists() -> None:
    assert (PROJECT_ROOT / "CMakeLists.txt").is_file()


def test_cookiecutter_template_exists() -> None:
    template_dir = PROJECT_ROOT / "template" / "{{cookiecutter.project_name}}"
    assert template_dir.is_dir()


def test_cookiecutter_json_exists() -> None:
    assert (PROJECT_ROOT / "cookiecutter.json").is_file()


def test_c_source_entry_point_exists() -> None:
    assert (PROJECT_ROOT / "src" / "c" / "main.c").is_file()


def test_c_build_system_is_valid() -> None:
    result = subprocess.run(
        ["cmake", "--version"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, "CMake is not installed"


@pytest.mark.skipif(
    not (PROJECT_ROOT / "build" / "src" / "c" / "ephemeral-os").exists()
    and not (PROJECT_ROOT / "build" / "ephemeral-os").exists(),
    reason="C binary not built — run 'cmake -B build && cmake --build build' first",
)
def test_c_binary_runs() -> None:
    binary = next(
        p for p in [
            PROJECT_ROOT / "build" / "src" / "c" / "ephemeral-os",
            PROJECT_ROOT / "build" / "ephemeral-os",
        ]
        if p.exists()
    )
    result = subprocess.run([str(binary)], capture_output=True, text=True)
    assert result.returncode == 0
    assert "Ephemeral-OS" in result.stdout
