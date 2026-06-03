#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

setup_python_env() {
    python -m venv "$PROJECT_ROOT/.venv"
    "$PROJECT_ROOT/.venv/bin/pip" install --upgrade pip
    "$PROJECT_ROOT/.venv/bin/pip" install -r "$PROJECT_ROOT/requirements.txt"
}

configure_cmake() {
    cmake -B "$PROJECT_ROOT/build" -DCMAKE_BUILD_TYPE=Release "$PROJECT_ROOT"
}

build_c() {
    cmake --build "$PROJECT_ROOT/build"
}

main() {
    echo "Bootstrapping Ephemeral-OS..."
    setup_python_env
    configure_cmake
    build_c
    echo "Bootstrap complete."
}

main "$@"
