"""Entry point for the Ephemeral-OS CLI."""

from ephemeral_os import __project__, __version__


def print_banner() -> None:
    print(f"{__project__} v{__version__}")


def main() -> None:
    print_banner()
    print("Ephemeral-OS management CLI ready.")


if __name__ == "__main__":
    main()
