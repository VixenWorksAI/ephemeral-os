"""
Integration tests verifying the wiring between OS image selection UI
and the hypervisor execution pathway.
"""

from pathlib import Path
import re

PROJECT_ROOT = Path(__file__).resolve().parents[2]
COMPONENTS_DIR = PROJECT_ROOT / "components"
LIB_DIR = PROJECT_ROOT / "lib"
APP_DIR = PROJECT_ROOT / "app"
HYPERVISOR_UI_DIR = PROJECT_ROOT / "hypervisor" / "ui-components"

OS_IMAGES_PAGE = APP_DIR / "os-images" / "page.tsx"
OS_IMAGE_SELECTOR = COMPONENTS_DIR / "OsImageSelector.tsx"
OS_IMAGE_CARD = COMPONENTS_DIR / "OsImageCard.tsx"
OS_IMAGES_LIB = LIB_DIR / "os-images.ts"
EXECUTE_BUTTON = HYPERVISOR_UI_DIR / "ExecuteButton.tsx"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def extract_imports(source: str) -> list[str]:
    return re.findall(r'from\s+["\']([^"\']+)["\']', source)


# ── OS Images page wiring ─────────────────────────────────────────────────────


def test_os_images_page_file_exists() -> None:
    assert OS_IMAGES_PAGE.is_file()


def test_os_images_page_imports_os_image_selector() -> None:
    assert "OsImageSelector" in read(OS_IMAGES_PAGE)


def test_os_images_page_imports_list_os_images() -> None:
    assert "listOsImages" in read(OS_IMAGES_PAGE)


def test_os_images_page_calls_list_os_images() -> None:
    assert "listOsImages()" in read(OS_IMAGES_PAGE)


def test_os_images_page_passes_images_to_selector() -> None:
    source = read(OS_IMAGES_PAGE)
    assert "images=" in source or "images =" in source


def test_os_images_page_has_main_landmark() -> None:
    assert 'role="main"' in read(OS_IMAGES_PAGE)


def test_os_images_page_has_metadata_export() -> None:
    assert "export const metadata" in read(OS_IMAGES_PAGE)


def test_os_images_page_exports_default_function() -> None:
    assert "export default function" in read(OS_IMAGES_PAGE)


# ── Selector → ExecuteButton wiring ──────────────────────────────────────────


def test_selector_calls_execute_os_image_in_ram() -> None:
    assert "executeOsImageInRam" in read(OS_IMAGE_SELECTOR)


def test_selector_imports_from_os_images_lib() -> None:
    imports = extract_imports(read(OS_IMAGE_SELECTOR))
    assert any("os-images" in imp for imp in imports)


def test_card_imports_execute_button_from_hypervisor_ui() -> None:
    imports = extract_imports(read(OS_IMAGE_CARD))
    assert any("ui-components" in imp for imp in imports)


def test_card_renders_execute_button_for_selected_state() -> None:
    source = read(OS_IMAGE_CARD)
    assert "ExecuteButton" in source and "isSelected" in source


def test_execute_button_invokes_on_execute_callback() -> None:
    source = read(EXECUTE_BUTTON)
    assert "onExecute(imageId)" in source


def test_execute_button_is_in_hypervisor_ui_components() -> None:
    assert EXECUTE_BUTTON.is_file()
    assert EXECUTE_BUTTON.parent.name == "ui-components"


# ── Data flow integration ─────────────────────────────────────────────────────


def test_list_os_images_provides_data_to_page() -> None:
    page_source = read(OS_IMAGES_PAGE)
    lib_source = read(OS_IMAGES_LIB)
    assert "listOsImages" in page_source
    assert "export function listOsImages" in lib_source


def test_execute_os_image_in_ram_uses_in_memory_store() -> None:
    source = read(OS_IMAGES_LIB)
    assert "activeExecutions" in source
    assert "Map" in source


def test_execute_os_image_in_ram_does_not_persist() -> None:
    source = read(OS_IMAGES_LIB)
    assert "localStorage" not in source
    assert "sessionStorage" not in source
    assert "database" not in source.lower()
    assert "fs.write" not in source


def test_execute_os_image_in_ram_validates_image_exists() -> None:
    source = read(OS_IMAGES_LIB)
    assert "findOsImage" in source
    assert "throw" in source or "return -1" in source or "Error" in source


def test_catalog_has_both_linux_and_windows_entries() -> None:
    source = read(OS_IMAGES_LIB)
    assert 'osType: "linux"' in source
    assert 'osType: "windows"' in source


def test_os_image_execution_sets_ram_only_true() -> None:
    source = read(OS_IMAGES_LIB)
    assert "ramOnly: true" in source


def test_selector_updates_execution_state_on_execute() -> None:
    source = read(OS_IMAGE_SELECTOR)
    assert "setActiveExecution" in source


def test_selector_passes_on_execute_to_list() -> None:
    source = read(OS_IMAGE_SELECTOR)
    assert "onExecute=" in source or "onExecute =" in source or "handleExecute" in source
