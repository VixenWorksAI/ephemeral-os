"""Unit tests verifying OS image selection UI components and data model."""

from pathlib import Path
import re

PROJECT_ROOT = Path(__file__).resolve().parents[2]
COMPONENTS_DIR = PROJECT_ROOT / "components"
LIB_DIR = PROJECT_ROOT / "lib"
HYPERVISOR_UI_DIR = PROJECT_ROOT / "hypervisor" / "ui-components"

OS_IMAGES_LIB = LIB_DIR / "os-images.ts"
OS_IMAGE_CARD = COMPONENTS_DIR / "OsImageCard.tsx"
OS_IMAGE_LIST = COMPONENTS_DIR / "OsImageList.tsx"
OS_IMAGE_SELECTOR = COMPONENTS_DIR / "OsImageSelector.tsx"
EXECUTE_BUTTON = HYPERVISOR_UI_DIR / "ExecuteButton.tsx"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


# ── lib/os-images.ts ─────────────────────────────────────────────────────────


def test_os_images_lib_file_exists() -> None:
    assert OS_IMAGES_LIB.is_file()


def test_os_images_lib_exports_list_os_images() -> None:
    assert "export function listOsImages" in read(OS_IMAGES_LIB)


def test_os_images_lib_exports_find_os_image() -> None:
    assert "export function findOsImage" in read(OS_IMAGES_LIB)


def test_os_images_lib_exports_execute_os_image_in_ram() -> None:
    assert "export function executeOsImageInRam" in read(OS_IMAGES_LIB)


def test_os_images_lib_exports_os_image_interface() -> None:
    assert "export interface OsImage" in read(OS_IMAGES_LIB)


def test_os_images_lib_exports_os_image_execution_interface() -> None:
    assert "export interface OsImageExecution" in read(OS_IMAGES_LIB)


def test_os_image_interface_has_id_field() -> None:
    assert "id: string" in read(OS_IMAGES_LIB)


def test_os_image_interface_has_name_field() -> None:
    assert "name: string" in read(OS_IMAGES_LIB)


def test_os_image_interface_has_version_field() -> None:
    assert "version: string" in read(OS_IMAGES_LIB)


def test_os_image_interface_has_os_type_field() -> None:
    assert "osType: OsType" in read(OS_IMAGES_LIB)


def test_os_image_interface_has_file_path_field() -> None:
    assert "filePath: string" in read(OS_IMAGES_LIB)


def test_os_image_interface_has_size_mb_field() -> None:
    assert "sizeMb: number" in read(OS_IMAGES_LIB)


def test_os_type_includes_linux() -> None:
    assert '"linux"' in read(OS_IMAGES_LIB)


def test_os_type_includes_windows() -> None:
    assert '"windows"' in read(OS_IMAGES_LIB)


def test_catalog_contains_linux_images() -> None:
    source = read(OS_IMAGES_LIB)
    assert 'osType: "linux"' in source


def test_catalog_contains_windows_images() -> None:
    source = read(OS_IMAGES_LIB)
    assert 'osType: "windows"' in source


def test_execution_uses_ram_only_flag() -> None:
    assert "ramOnly" in read(OS_IMAGES_LIB)


def test_in_memory_execution_uses_map() -> None:
    assert "Map" in read(OS_IMAGES_LIB)


def test_list_os_images_returns_copy() -> None:
    source = read(OS_IMAGES_LIB)
    assert "[...OS_IMAGE_CATALOG]" in source


def test_os_images_lib_exports_get_active_execution() -> None:
    assert "export function getActiveExecution" in read(OS_IMAGES_LIB)


def test_os_images_lib_exports_stop_execution() -> None:
    assert "export function stopExecution" in read(OS_IMAGES_LIB)


# ── hypervisor/ui-components/ExecuteButton.tsx ───────────────────────────────


def test_execute_button_file_exists() -> None:
    assert EXECUTE_BUTTON.is_file()


def test_execute_button_exports_default_component() -> None:
    assert "export default function ExecuteButton" in read(EXECUTE_BUTTON)


def test_execute_button_accepts_image_id_prop() -> None:
    assert "imageId" in read(EXECUTE_BUTTON)


def test_execute_button_accepts_on_execute_prop() -> None:
    assert "onExecute" in read(EXECUTE_BUTTON)


def test_execute_button_accepts_disabled_prop() -> None:
    assert "disabled" in read(EXECUTE_BUTTON)


def test_execute_button_renders_button_element() -> None:
    assert "<button" in read(EXECUTE_BUTTON)


def test_execute_button_has_aria_label() -> None:
    assert "aria-label=" in read(EXECUTE_BUTTON)


def test_execute_button_has_test_id() -> None:
    assert 'data-testid="execute-button"' in read(EXECUTE_BUTTON)


def test_execute_button_disabled_style() -> None:
    assert "execute-btn--disabled" in read(EXECUTE_BUTTON)


# ── components/OsImageCard.tsx ────────────────────────────────────────────────


def test_os_image_card_file_exists() -> None:
    assert OS_IMAGE_CARD.is_file()


def test_os_image_card_exports_default_component() -> None:
    assert "export default function OsImageCard" in read(OS_IMAGE_CARD)


def test_os_image_card_imports_os_image_type() -> None:
    assert "OsImage" in read(OS_IMAGE_CARD)


def test_os_image_card_imports_execute_button() -> None:
    assert "ExecuteButton" in read(OS_IMAGE_CARD)


def test_os_image_card_accepts_is_selected_prop() -> None:
    assert "isSelected" in read(OS_IMAGE_CARD)


def test_os_image_card_accepts_on_select_prop() -> None:
    assert "onSelect" in read(OS_IMAGE_CARD)


def test_os_image_card_accepts_on_execute_prop() -> None:
    assert "onExecute" in read(OS_IMAGE_CARD)


def test_os_image_card_has_role_option() -> None:
    assert 'role="option"' in read(OS_IMAGE_CARD)


def test_os_image_card_has_aria_selected() -> None:
    assert "aria-selected=" in read(OS_IMAGE_CARD)


def test_os_image_card_has_test_id() -> None:
    assert 'data-testid="os-image-card"' in read(OS_IMAGE_CARD)


def test_os_image_card_renders_name() -> None:
    assert "image.name" in read(OS_IMAGE_CARD)


def test_os_image_card_renders_version() -> None:
    assert "image.version" in read(OS_IMAGE_CARD)


def test_os_image_card_renders_os_type_badge() -> None:
    assert "OsTypeBadge" in read(OS_IMAGE_CARD)


def test_os_image_card_shows_execute_button_when_selected() -> None:
    source = read(OS_IMAGE_CARD)
    assert "isSelected" in source and "ExecuteButton" in source


def test_os_image_card_has_selected_css_class() -> None:
    assert "os-image-card--selected" in read(OS_IMAGE_CARD)


def test_os_image_card_renders_size() -> None:
    assert "sizeMb" in read(OS_IMAGE_CARD)


# ── components/OsImageList.tsx ────────────────────────────────────────────────


def test_os_image_list_file_exists() -> None:
    assert OS_IMAGE_LIST.is_file()


def test_os_image_list_exports_default_component() -> None:
    assert "export default function OsImageList" in read(OS_IMAGE_LIST)


def test_os_image_list_renders_listbox_role() -> None:
    assert 'role="listbox"' in read(OS_IMAGE_LIST)


def test_os_image_list_has_aria_label() -> None:
    assert "aria-label=" in read(OS_IMAGE_LIST)


def test_os_image_list_has_test_id() -> None:
    assert 'data-testid="os-image-list"' in read(OS_IMAGE_LIST)


def test_os_image_list_renders_os_image_card() -> None:
    assert "OsImageCard" in read(OS_IMAGE_LIST)


def test_os_image_list_maps_over_images() -> None:
    assert "images.map" in read(OS_IMAGE_LIST)


def test_os_image_list_renders_empty_state() -> None:
    assert "EmptyState" in read(OS_IMAGE_LIST)


def test_os_image_list_empty_state_has_test_id() -> None:
    assert 'data-testid="os-image-empty-state"' in read(OS_IMAGE_LIST)


def test_os_image_list_accepts_selected_id_prop() -> None:
    assert "selectedId" in read(OS_IMAGE_LIST)


# ── components/OsImageSelector.tsx ───────────────────────────────────────────


def test_os_image_selector_file_exists() -> None:
    assert OS_IMAGE_SELECTOR.is_file()


def test_os_image_selector_exports_default_component() -> None:
    assert "export default function OsImageSelector" in read(OS_IMAGE_SELECTOR)


def test_os_image_selector_is_client_component() -> None:
    assert '"use client"' in read(OS_IMAGE_SELECTOR)


def test_os_image_selector_uses_use_state() -> None:
    assert "useState" in read(OS_IMAGE_SELECTOR)


def test_os_image_selector_imports_execute_os_image_in_ram() -> None:
    assert "executeOsImageInRam" in read(OS_IMAGE_SELECTOR)


def test_os_image_selector_renders_os_image_list() -> None:
    assert "OsImageList" in read(OS_IMAGE_SELECTOR)


def test_os_image_selector_has_section_element() -> None:
    assert "<section" in read(OS_IMAGE_SELECTOR)


def test_os_image_selector_has_aria_label() -> None:
    assert 'aria-label=' in read(OS_IMAGE_SELECTOR)


def test_os_image_selector_has_test_id() -> None:
    assert 'data-testid="os-image-selector"' in read(OS_IMAGE_SELECTOR)


def test_os_image_selector_handles_selection_toggle() -> None:
    source = read(OS_IMAGE_SELECTOR)
    assert "handleSelect" in source


def test_os_image_selector_handles_execution() -> None:
    source = read(OS_IMAGE_SELECTOR)
    assert "handleExecute" in source


def test_os_image_selector_renders_execution_status() -> None:
    assert "ExecutionStatus" in read(OS_IMAGE_SELECTOR)


def test_os_image_selector_renders_validation_error() -> None:
    assert "ValidationError" in read(OS_IMAGE_SELECTOR)


def test_os_image_selector_execution_status_has_test_id() -> None:
    assert 'data-testid="execution-status"' in read(OS_IMAGE_SELECTOR)


def test_os_image_selector_error_has_role_alert() -> None:
    assert 'role="alert"' in read(OS_IMAGE_SELECTOR)


def test_os_image_selector_handles_execute_error_gracefully() -> None:
    source = read(OS_IMAGE_SELECTOR)
    assert "catch" in source or "setError" in source
