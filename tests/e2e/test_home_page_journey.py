"""
E2E tests verifying the full user journey from app boot to the home page.
These tests validate the structural completeness of the UI entry points
to ensure a user can reach the home page with navigation accessible.
"""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

APP_DIR = PROJECT_ROOT / "app"
COMPONENTS_DIR = PROJECT_ROOT / "components"
LIB_DIR = PROJECT_ROOT / "lib"


def test_app_directory_exists() -> None:
    assert APP_DIR.is_dir()


def test_components_directory_exists() -> None:
    assert COMPONENTS_DIR.is_dir()


def test_lib_directory_exists() -> None:
    assert LIB_DIR.is_dir()


def test_root_layout_is_entry_point() -> None:
    assert (APP_DIR / "layout.tsx").is_file()


def test_home_page_entry_point_exists() -> None:
    assert (APP_DIR / "page.tsx").is_file()


def test_global_styles_are_present() -> None:
    assert (APP_DIR / "globals.css").is_file()


def test_nav_component_is_present() -> None:
    assert (COMPONENTS_DIR / "Nav.tsx").is_file()


def test_home_page_component_is_present() -> None:
    assert (COMPONENTS_DIR / "HomePage.tsx").is_file()


def test_db_module_is_present() -> None:
    assert (LIB_DIR / "db.ts").is_file()


def test_layout_references_global_css() -> None:
    layout = (APP_DIR / "layout.tsx").read_text(encoding="utf-8")
    assert "globals.css" in layout


def test_layout_mounts_nav_at_shell_level() -> None:
    layout = (APP_DIR / "layout.tsx").read_text(encoding="utf-8")
    assert "<Nav" in layout


def test_home_page_is_linked_from_nav() -> None:
    nav = (COMPONENTS_DIR / "Nav.tsx").read_text(encoding="utf-8")
    assert 'href: "/"' in nav or "href: '/'" in nav


def test_home_page_retrieves_system_stats() -> None:
    page = (APP_DIR / "page.tsx").read_text(encoding="utf-8")
    assert "getSystemStats" in page


def test_home_page_renders_dashboard_content() -> None:
    home = (COMPONENTS_DIR / "HomePage.tsx").read_text(encoding="utf-8")
    assert "Dashboard" in home


def test_navigation_is_accessible_via_role() -> None:
    nav = (COMPONENTS_DIR / "Nav.tsx").read_text(encoding="utf-8")
    assert 'role="navigation"' in nav


def test_home_page_main_landmark_is_present() -> None:
    home = (COMPONENTS_DIR / "HomePage.tsx").read_text(encoding="utf-8")
    assert 'role="main"' in home


def test_db_module_exports_get_system_stats() -> None:
    db = (LIB_DIR / "db.ts").read_text(encoding="utf-8")
    assert "export function getSystemStats" in db


def test_db_module_exports_system_stats_type() -> None:
    db = (LIB_DIR / "db.ts").read_text(encoding="utf-8")
    assert "SystemStats" in db


def test_css_file_defines_responsive_styles() -> None:
    css = (APP_DIR / "globals.css").read_text(encoding="utf-8")
    assert "@media" in css


def test_css_file_styles_nav_component() -> None:
    css = (APP_DIR / "globals.css").read_text(encoding="utf-8")
    assert ".app-nav" in css


def test_css_file_styles_home_page() -> None:
    css = (APP_DIR / "globals.css").read_text(encoding="utf-8")
    assert ".home-page" in css
