export type OsType = "linux" | "windows";

export interface OsImage {
  id: string;
  name: string;
  version: string;
  osType: OsType;
  filePath: string;
  sizeMb: number;
}

export interface OsImageExecution {
  imageId: string;
  startedAt: number;
  ramOnly: true;
}

const OS_IMAGE_CATALOG: OsImage[] = [
  {
    id: "ubuntu-22.04",
    name: "Ubuntu",
    version: "22.04 LTS",
    osType: "linux",
    filePath: "/images/ubuntu-22.04.iso",
    sizeMb: 1024,
  },
  {
    id: "fedora-39",
    name: "Fedora",
    version: "39",
    osType: "linux",
    filePath: "/images/fedora-39.iso",
    sizeMb: 2048,
  },
  {
    id: "debian-12",
    name: "Debian",
    version: "12 Bookworm",
    osType: "linux",
    filePath: "/images/debian-12.iso",
    sizeMb: 512,
  },
  {
    id: "windows-11",
    name: "Windows",
    version: "11",
    osType: "windows",
    filePath: "/images/windows-11.iso",
    sizeMb: 5120,
  },
  {
    id: "windows-server-2022",
    name: "Windows Server",
    version: "2022",
    osType: "windows",
    filePath: "/images/windows-server-2022.iso",
    sizeMb: 6144,
  },
];

const activeExecutions: Map<string, OsImageExecution> = new Map();

export function listOsImages(): OsImage[] {
  return [...OS_IMAGE_CATALOG];
}

export function findOsImage(id: string): OsImage | undefined {
  return OS_IMAGE_CATALOG.find((img) => img.id === id);
}

export function executeOsImageInRam(imageId: string): OsImageExecution {
  const image = findOsImage(imageId);
  if (!image) {
    throw new Error(`OS image not found: ${imageId}`);
  }
  const execution: OsImageExecution = {
    imageId,
    startedAt: Date.now(),
    ramOnly: true,
  };
  activeExecutions.set(imageId, execution);
  return execution;
}

export function getActiveExecution(imageId: string): OsImageExecution | undefined {
  return activeExecutions.get(imageId);
}

export function stopExecution(imageId: string): void {
  activeExecutions.delete(imageId);
}
