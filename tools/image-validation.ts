export type ImageFormat = "iso9660" | "qcow2" | "raw" | "vmdk" | "vhd" | "vhdx";
export type OsFamily = "linux" | "windows";

export interface ImageFormatSpec {
  format: ImageFormat;
  magicBytes: readonly number[];
  magicOffset: number;
  supportedFamilies: readonly OsFamily[];
}

export interface ValidationResult {
  valid: boolean;
  format: ImageFormat | null;
  osFamily: OsFamily | null;
  errorMessage: string | null;
}

const FORMAT_SPECS: readonly ImageFormatSpec[] = [
  {
    format: "iso9660",
    magicBytes: [0x43, 0x44, 0x30, 0x30, 0x31],
    magicOffset: 32769,
    supportedFamilies: ["linux", "windows"],
  },
  {
    format: "qcow2",
    magicBytes: [0x51, 0x46, 0x49, 0xfb],
    magicOffset: 0,
    supportedFamilies: ["linux", "windows"],
  },
  {
    format: "vmdk",
    magicBytes: [0x4b, 0x44, 0x4d, 0x56],
    magicOffset: 0,
    supportedFamilies: ["linux", "windows"],
  },
  {
    format: "vhd",
    magicBytes: [0x63, 0x6f, 0x6e, 0x65, 0x63, 0x74, 0x69, 0x78],
    magicOffset: 0,
    supportedFamilies: ["windows"],
  },
  {
    format: "vhdx",
    magicBytes: [0x76, 0x68, 0x64, 0x78, 0x66, 0x69, 0x6c, 0x65],
    magicOffset: 0,
    supportedFamilies: ["windows"],
  },
];

const EXTENSION_FORMAT_MAP: Readonly<Record<string, ImageFormat>> = {
  iso: "iso9660",
  qcow2: "qcow2",
  vmdk: "vmdk",
  vhd: "vhd",
  vhdx: "vhdx",
  img: "raw",
  raw: "raw",
};

export const SUPPORTED_FORMATS: readonly ImageFormat[] = FORMAT_SPECS.map((s) => s.format);

export function findFormatSpec(format: ImageFormat): ImageFormatSpec | undefined {
  return FORMAT_SPECS.find((s) => s.format === format);
}

export function familiesForFormat(format: ImageFormat): readonly OsFamily[] {
  return findFormatSpec(format)?.supportedFamilies ?? [];
}

export function isSupportedFormat(format: string): format is ImageFormat {
  return SUPPORTED_FORMATS.includes(format as ImageFormat);
}

export function formatFromExtension(ext: string): ImageFormat | null {
  return EXTENSION_FORMAT_MAP[ext.toLowerCase().replace(/^\./, "")] ?? null;
}

export function buildUnsupportedResult(errorMessage: string): ValidationResult {
  return { valid: false, format: null, osFamily: null, errorMessage };
}

export function buildValidResult(format: ImageFormat, osFamily: OsFamily): ValidationResult {
  return { valid: true, format, osFamily, errorMessage: null };
}

export function validateImageFormat(filePath: string, declaredOsFamily: OsFamily): ValidationResult {
  const ext = filePath.split(".").pop() ?? "";
  const format = formatFromExtension(ext);

  if (!format) {
    return buildUnsupportedResult(`Unsupported image format: .${ext}`);
  }

  const supportedFamilies = familiesForFormat(format);
  if (!supportedFamilies.includes(declaredOsFamily)) {
    return buildUnsupportedResult(
      `Format ${format} is not compatible with OS family: ${declaredOsFamily}`,
    );
  }

  return buildValidResult(format, declaredOsFamily);
}
