# Ephemeral-OS Architecture

## Subsystems

### Kernel (`src/c/kernel/`)
Core OS primitives. Responsible for memory region allocation and lifecycle management.

### Hypervisor (`src/c/hypervisor/`)
VM lifecycle management. Creates, starts, stops, and destroys virtual machines.

### Drivers (`src/c/drivers/`)
Device abstraction layer. Registers and unregisters console, block, and network drivers.

### Python Tooling (`src/python/ephemeral_os/`)
Build orchestration, dependency inspection, and management CLI.

## Build System

CMake is used for the C components. Python packaging uses `pyproject.toml` with setuptools.

## Project Scaffolding

New hypervisor OS projects can be scaffolded from the Cookiecutter template in `template/`:

```bash
cookiecutter template/
```
