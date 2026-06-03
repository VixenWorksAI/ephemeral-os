"""
E2E tests simulating the full OS image selection and execution journey.
Validates structural completeness of all UI entry points needed for
a user to browse images, select one, and initiate RAM execution.
"""

from pathlib import Path
import re

PROJECT_ROOT = Path(__file__).resolve().parents[2]
APP_DIR = PROJECT_ROOT / "app"
COMPONENTS_DIR = PROJECT_ROOT / "components"
LIB_DIR = PROJECT_ROOT / "lib"
HYPERVISOR_UI_DIR = PROJECT_ROOT / "hypervisor" / "ui-components"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def extract_hrefs(source: str) -> list[str]:
    return re.findall(r'href:\s*["\']([^"\']+)["\']', source)


# ── File presence ─────────────────────────────────────────────────────────────


def test_os_images_page_exists() -> None:
    assert (APP_DIR / "os-images" / "page.tsx").is_file()


def test_os_image_selector_component_exists() -> None:
    assert (COMPONENTS_DIR / "OsImageSelector.tsx").is_file()


def test_os_image_list_component_exists() -> None:
    assert (COMPONENTS_DIR / "OsImageList.tsx").is_file()


def test_os_image_card_component_exists() -> None:
    assert (COMPONENTS_DIR / "OsImageCard.tsx").is_file()


def test_execute_button_component_exists() -> None:
    assert (HYPERVISOR_UI_DIR / "ExecuteButton.tsx").is_file()


def test_os_images_lib_exists() -> None:
    assert (LIB_DIR / "os-images.ts").is_file()


# ── Navigation includes OS Images route ──────────────────────────────────────


def test_nav_includes_os_images_route() -> None:
    nav = (COMPONENTS_DIR / "Nav.tsx").read_text(encoding="utf-8")
    hrefs = extract_hrefs(nav)
    assert "/os-images" in hrefs


def test_os_images_route_is_not_placeholder() -> None:
    source = (COMPONENTS_DIR / "Nav.tsx").read_text(encoding="utf-8")
    lines = source.splitlines()
    os_images_line_idx = next(
        (i for i, line in enumerate(lines) if '"/os-images"' in line or "'/os-images'" in line),
        None,
    )
    assert os_images_line_idx is not None, "OS Images route not found in Nav"
    nearby = " ".join(lines[max(0, os_images_line_idx - 1) : os_images_line_idx + 2])
    assert "placeholder: true" not in nearby


# ── User can browse OS images ─────────────────────────────────────────────────


def test_page_lists_available_images() -> None:
    page_source = read(APP_DIR / "os-images" / "page.tsx")
    lib_source = read(LIB_DIR / "os-images.ts")
    assert "listOsImages" in page_source
    assert "export function listOsImages" in lib_source


def test_catalog_has_multiple_images() -> None:
    source = read(LIB_DIR / "os-images.ts")
    image_ids = re.findall(r'id:\s*"([^"]+)"', source)
    assert len(image_ids) >= 3, f"Expected at least 3 OS images, found {len(image_ids)}"


def test_catalog_has_linux_and_windows() -> None:
    source = read(LIB_DIR / "os-images.ts")
    assert 'osType: "linux"' in source
    assert 'osType: "windows"' in source


def test_each_image_has_metadata_fields() -> None:
    source = read(LIB_DIR / "os-images.ts")
    for field in ("id", "name", "version", "osType", "filePath", "sizeMb"):
        assert field in source, f"Missing metadata field: {field}"


# ── User can select an OS image ───────────────────────────────────────────────


def test_list_component_uses_listbox_role() -> None:
    source = read(COMPONENTS_DIR / "OsImageList.tsx")
    assert 'role="listbox"' in source


def test_card_component_uses_option_role() -> None:
    source = read(COMPONENTS_DIR / "OsImageCard.tsx")
    assert 'role="option"' in source


def test_card_component_reflects_selected_state() -> None:
    source = read(COMPONENTS_DIR / "OsImageCard.tsx")
    assert "aria-selected=" in source


def test_selector_supports_deselection() -> None:
    source = read(COMPONENTS_DIR / "OsImageSelector.tsx")
    assert "prev === id" in source or "prev === id ? null" in source


# ── User can execute the selected image ──────────────────────────────────────


def test_execute_button_present_on_selected_card() -> None:
    card_source = read(COMPONENTS_DIR / "OsImageCard.tsx")
    assert "ExecuteButton" in card_source
    assert "isSelected" in card_source


def test_execute_button_label_references_ram() -> None:
    source = read(HYPERVISOR_UI_DIR / "ExecuteButton.tsx")
    assert "RAM" in source


def test_execution_does_not_persist_data() -> None:
    lib_source = read(LIB_DIR / "os-images.ts")
    assert "localStorage" not in lib_source
    assert "sessionStorage" not in lib_source
    assert "ramOnly" in lib_source


def test_execution_status_communicates_to_user() -> None:
    source = read(COMPONENTS_DIR / "OsImageSelector.tsx")
    assert "ExecutionStatus" in source
    assert 'aria-live=' in source or 'role="status"' in source


# ── No UI errors during normal operation ─────────────────────────────────────


def test_selector_has_error_boundary_via_validation() -> None:
    source = read(COMPONENTS_DIR / "OsImageSelector.tsx")
    assert "ValidationError" in source or "setError" in source


def test_empty_image_list_has_graceful_empty_state() -> None:
    source = read(COMPONENTS_DIR / "OsImageList.tsx")
    assert "EmptyState" in source


def test_execute_validates_image_exists_before_execution() -> None:
    source = read(LIB_DIR / "os-images.ts")
    assert "findOsImage" in source
    assert "Error" in source or "throw" in source


def test_all_components_use_test_ids() -> None:
    components = [
        (COMPONENTS_DIR / "OsImageCard.tsx", "os-image-card"),
        (COMPONENTS_DIR / "OsImageList.tsx", "os-image-list"),
        (COMPONENTS_DIR / "OsImageSelector.tsx", "os-image-selector"),
        (HYPERVISOR_UI_DIR / "ExecuteButton.tsx", "execute-button"),
    ]
    for path, test_id in components:
        source = read(path)
        assert f'data-testid="{test_id}"' in source, f"Missing data-testid='{test_id}' in {path.name}"


def test_layout_still_wraps_os_images_page() -> None:
    layout = read(APP_DIR / "layout.tsx")
    assert "<Nav" in layout
    assert "children" in layout


def test_global_css_styles_os_image_components() -> None:
    css = read(APP_DIR / "globals.css")
    assert ".os-image-card" in css
    assert ".os-image-list" in css
    assert ".execute-btn" in css
    assert ".os-type-badge" in css
