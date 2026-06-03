/**
 * Lightweight in-memory state store for hypervisor system data.
 * Provides a typed interface to system state that UI components can query.
 */

export type VMStatus = "running" | "stopped" | "paused";

export interface VirtualMachine {
  id: string;
  name: string;
  status: VMStatus;
  cpuCount: number;
  memoryMb: number;
}

export interface SystemStats {
  totalVms: number;
  runningVms: number;
  totalMemoryMb: number;
  usedMemoryMb: number;
}

const vmStore: VirtualMachine[] = [];

export function listVMs(): VirtualMachine[] {
  return [...vmStore];
}

export function getSystemStats(): SystemStats {
  const running = vmStore.filter((vm) => vm.status === "running");
  return {
    totalVms: vmStore.length,
    runningVms: running.length,
    totalMemoryMb: vmStore.reduce((sum, vm) => sum + vm.memoryMb, 0),
    usedMemoryMb: running.reduce((sum, vm) => sum + vm.memoryMb, 0),
  };
}
