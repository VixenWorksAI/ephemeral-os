"""Unit tests verifying the Nav component structure and navigation links."""

from pathlib import Path
import re

NAV_FILE = Path(__file__).resolve().parents[2] / "components" / "Nav.tsx"


def read_nav() -> str:
    return NAV_FILE.read_text(encoding="utf-8")


def test_nav_file_exists() -> None:
    assert NAV_FILE.is_file()


def test_nav_exports_default_function() -> None:
    assert "export default function Nav" in read_nav()


def test_nav_defines_nav_item_interface() -> None:
    assert "interface NavItem" in read_nav()


def test_nav_item_has_label_field() -> None:
    assert "label: string" in read_nav()


def test_nav_item_has_href_field() -> None:
    assert "href: string" in read_nav()


def test_nav_item_has_placeholder_field() -> None:
    assert "placeholder" in read_nav()


def test_nav_exposes_default_nav_items() -> None:
    assert "DEFAULT_NAV_ITEMS" in read_nav()


def test_default_nav_items_includes_home() -> None:
    source = read_nav()
    assert '{ label: "Home"' in source or "label: 'Home'" in source


def test_default_nav_items_include_future_placeholders() -> None:
    source = read_nav()
    placeholder_count = source.count("placeholder: true")
    assert placeholder_count >= 3, "Expect at least 3 placeholder items for future pages"


def test_nav_uses_role_navigation() -> None:
    assert 'role="navigation"' in read_nav()


def test_nav_uses_aria_label() -> None:
    assert 'aria-label=' in read_nav()


def test_nav_marks_active_link_with_aria_current() -> None:
    assert 'aria-current=' in read_nav()


def test_nav_accepts_items_prop() -> None:
    assert "items" in read_nav()


def test_nav_accepts_current_path_prop() -> None:
    assert "currentPath" in read_nav()


def test_nav_renders_brand_logo() -> None:
    source = read_nav()
    assert "Ephemeral-OS" in source


def test_nav_renders_unordered_list_for_links() -> None:
    assert "app-nav__links" in read_nav()
