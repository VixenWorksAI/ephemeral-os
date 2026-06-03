"""Integration tests verifying navigation components link to correct routes."""

from pathlib import Path
import re

NAV_FILE = Path(__file__).resolve().parents[2] / "components" / "Nav.tsx"
HOME_FILE = Path(__file__).resolve().parents[2] / "components" / "HomePage.tsx"


def extract_hrefs(source: str) -> list[str]:
    return re.findall(r'href:\s*["\']([^"\']+)["\']', source)


def test_nav_includes_home_route() -> None:
    hrefs = extract_hrefs(NAV_FILE.read_text(encoding="utf-8"))
    assert "/" in hrefs


def test_nav_includes_vms_route() -> None:
    hrefs = extract_hrefs(NAV_FILE.read_text(encoding="utf-8"))
    assert "/vms" in hrefs


def test_nav_includes_networking_route() -> None:
    hrefs = extract_hrefs(NAV_FILE.read_text(encoding="utf-8"))
    assert "/networking" in hrefs


def test_nav_includes_storage_route() -> None:
    hrefs = extract_hrefs(NAV_FILE.read_text(encoding="utf-8"))
    assert "/storage" in hrefs


def test_nav_includes_settings_route() -> None:
    hrefs = extract_hrefs(NAV_FILE.read_text(encoding="utf-8"))
    assert "/settings" in hrefs


def test_nav_has_at_least_four_routes() -> None:
    hrefs = extract_hrefs(NAV_FILE.read_text(encoding="utf-8"))
    assert len(hrefs) >= 4


def test_home_page_links_to_vm_creation() -> None:
    hrefs = extract_hrefs(HOME_FILE.read_text(encoding="utf-8"))
    assert any("vms" in h for h in hrefs)


def test_home_page_links_to_networking() -> None:
    hrefs = extract_hrefs(HOME_FILE.read_text(encoding="utf-8"))
    assert any("networking" in h for h in hrefs)


def test_home_page_links_to_storage() -> None:
    hrefs = extract_hrefs(HOME_FILE.read_text(encoding="utf-8"))
    assert any("storage" in h for h in hrefs)


def test_nav_placeholder_routes_are_marked() -> None:
    source = NAV_FILE.read_text(encoding="utf-8")
    placeholder_lines = [line for line in source.splitlines() if "placeholder: true" in line]
    assert len(placeholder_lines) >= 1


def test_all_nav_hrefs_start_with_slash() -> None:
    hrefs = extract_hrefs(NAV_FILE.read_text(encoding="utf-8"))
    for href in hrefs:
        assert href.startswith("/"), f"Nav href '{href}' must be an absolute path"


def test_nav_home_item_is_not_placeholder() -> None:
    source = NAV_FILE.read_text(encoding="utf-8")
    lines = source.splitlines()
    home_line_idx = next(
        (i for i, line in enumerate(lines) if 'href: "/"' in line or "href: '/'" in line),
        None,
    )
    if home_line_idx is None:
        return
    nearby = " ".join(lines[max(0, home_line_idx - 1): home_line_idx + 2])
    assert "placeholder: true" not in nearby
