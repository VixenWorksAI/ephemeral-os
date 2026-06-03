import type { OsImage } from "./os-images";
import type { ValidationResult } from "../tools/image-validation";

export interface ImageLoadRequest {
  image: OsImage;
  ramBytes: number;
}

export interface LoadedImage {
  imageId: string;
  format: string;
  sizeBytes: number;
  loadedAt: number;
  ramOnly: true;
}

export type HypervisorErrorCode =
  | "VALIDATION_FAILED"
  | "INSUFFICIENT_RAM"
  | "LOAD_FAILED"
  | "NOT_FOUND";

export interface HypervisorCoreError {
  code: HypervisorErrorCode;
  message: string;
}

const MB_TO_BYTES = 1024 * 1024;
const HYPERVISOR_MIN_RAM_MB = 512;

const loadedImages: Map<string, LoadedImage> = new Map();

export function megabytesToBytes(mb: number): number {
  return mb * MB_TO_BYTES;
}

export function validateRamCapacity(ramBytes: number, imageSizeMb: number): HypervisorCoreError | null {
  const requiredBytes = megabytesToBytes(imageSizeMb);
  if (ramBytes < megabytesToBytes(HYPERVISOR_MIN_RAM_MB)) {
    return {
      code: "INSUFFICIENT_RAM",
      message: `RAM below hypervisor minimum of ${HYPERVISOR_MIN_RAM_MB} MB`,
    };
  }
  if (ramBytes < requiredBytes) {
    return {
      code: "INSUFFICIENT_RAM",
      message: `Insufficient RAM: image requires ${requiredBytes} bytes, ${ramBytes} available`,
    };
  }
  return null;
}

export function applyValidationResult(result: ValidationResult): HypervisorCoreError | null {
  if (!result.valid) {
    return {
      code: "VALIDATION_FAILED",
      message: result.errorMessage ?? "Image validation failed",
    };
  }
  return null;
}

export function buildLoadedImage(request: ImageLoadRequest, format: string): LoadedImage {
  return {
    imageId: request.image.id,
    format,
    sizeBytes: megabytesToBytes(request.image.sizeMb),
    loadedAt: Date.now(),
    ramOnly: true,
  };
}

export function loadImageIntoRam(
  request: ImageLoadRequest,
  validationResult: ValidationResult,
): LoadedImage {
  const validationError = applyValidationResult(validationResult);
  if (validationError) {
    throw new Error(validationError.message);
  }
  const ramError = validateRamCapacity(request.ramBytes, request.image.sizeMb);
  if (ramError) {
    throw new Error(ramError.message);
  }
  const loaded = buildLoadedImage(request, validationResult.format ?? "unknown");
  loadedImages.set(request.image.id, loaded);
  return loaded;
}

export function getLoadedImage(imageId: string): LoadedImage | undefined {
  return loadedImages.get(imageId);
}

export function unloadImage(imageId: string): void {
  loadedImages.delete(imageId);
}

export function listLoadedImages(): LoadedImage[] {
  return [...loadedImages.values()];
}
