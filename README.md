# Ephemeral-OS

A hypervisor operating system project implementing lightweight virtualization primitives.

## Overview

Ephemeral-OS provides a minimal hypervisor environment with a clean separation between:
- **Kernel**: Core OS primitives and memory management
- **Hypervisor**: VM lifecycle management and hardware virtualization
- **Drivers**: Device abstraction and I/O subsystems
- **Python tooling**: Build orchestration, testing, and management utilities

## Requirements

### System
- Linux x86_64 (primary target)
- GCC 12+ or Clang 15+
- CMake 3.25+
- Python 3.11+

### C Build
```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

### Python Environment
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Project Structure

```
Ephemeral-OS/
├── src/
│   ├── c/
│   │   ├── hypervisor/   # VM lifecycle and hardware virtualization
│   │   ├── kernel/       # Memory management and core primitives
│   │   ├── drivers/      # Device abstraction layer
│   │   └── main.c        # Entry point
│   └── python/
│       └── ephemeral_os/ # Python management tooling
├── include/
│   └── ephemeral_os/     # Public C headers
├── tests/
│   ├── unit/             # Unit tests
│   ├── integration/      # Integration tests
│   └── e2e/              # End-to-end tests
├── docs/                 # Architecture and API documentation
├── scripts/              # Build and utility scripts
└── template/             # Cookiecutter template for project scaffolding
```

## Bootstrapping with Cookiecutter

To scaffold a new hypervisor OS project from the included template:

```bash
pip install cookiecutter
cookiecutter template/
```

## Running Tests

```bash
pytest tests/
```

## License

MIT License — see [LICENSE](LICENSE) for details.
