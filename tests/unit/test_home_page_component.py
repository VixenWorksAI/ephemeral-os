"""Unit tests verifying the HomePage component structure and content."""

from pathlib import Path

HOME_FILE = Path(__file__).resolve().parents[2] / "components" / "HomePage.tsx"
PAGE_FILE = Path(__file__).resolve().parents[2] / "app" / "page.tsx"
LAYOUT_FILE = Path(__file__).resolve().parents[2] / "app" / "layout.tsx"


def read_home() -> str:
    return HOME_FILE.read_text(encoding="utf-8")


def read_page() -> str:
    return PAGE_FILE.read_text(encoding="utf-8")


def read_layout() -> str:
    return LAYOUT_FILE.read_text(encoding="utf-8")


def test_home_page_component_file_exists() -> None:
    assert HOME_FILE.is_file()


def test_page_file_exists() -> None:
    assert PAGE_FILE.is_file()


def test_layout_file_exists() -> None:
    assert LAYOUT_FILE.is_file()


def test_home_page_exports_default_component() -> None:
    assert "export default function HomePage" in read_home()


def test_home_page_renders_main_element() -> None:
    assert 'role="main"' in read_home()


def test_home_page_renders_title() -> None:
    assert "Ephemeral-OS" in read_home()


def test_home_page_has_stats_section() -> None:
    assert "stats" in read_home().lower()


def test_home_page_renders_stat_card() -> None:
    assert "StatCard" in read_home()


def test_home_page_has_quick_actions_section() -> None:
    assert "Quick Actions" in read_home()


def test_home_page_renders_quick_action_links() -> None:
    assert "QuickAction" in read_home()


def test_home_page_accepts_stats_prop() -> None:
    assert "SystemStats" in read_home()


def test_page_imports_home_page_component() -> None:
    assert "HomePage" in read_page()


def test_page_imports_get_system_stats() -> None:
    assert "getSystemStats" in read_page()


def test_layout_imports_nav_component() -> None:
    assert "Nav" in read_layout()


def test_layout_renders_app_layout_class() -> None:
    assert "app-layout" in read_layout()


def test_layout_wraps_children() -> None:
    assert "children" in read_layout()


def test_layout_sets_html_lang() -> None:
    assert 'lang="en"' in read_layout()


def test_layout_exports_metadata() -> None:
    assert "metadata" in read_layout()
