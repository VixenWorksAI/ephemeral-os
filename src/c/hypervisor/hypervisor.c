#include "hypervisor.h"
#include <stddef.h>

static int   hypervisor_initialized = 0;
static uint32_t next_vm_id = 1;

int hypervisor_init(void) {
    hypervisor_initialized = 1;
    next_vm_id = 1;
    return 0;
}

void hypervisor_shutdown(void) {
    hypervisor_initialized = 0;
}

int hypervisor_create_vm(VirtualMachine *vm, uint64_t memory_bytes, uint32_t vcpu_count) {
    if (!hypervisor_initialized || vm == NULL) {
        return -1;
    }
    vm->vm_id        = next_vm_id++;
    vm->memory_bytes = memory_bytes;
    vm->vcpu_count   = vcpu_count;
    vm->running      = 0;
    return 0;
}

int hypervisor_start_vm(VirtualMachine *vm) {
    if (vm == NULL || vm->running) {
        return -1;
    }
    vm->running = 1;
    return 0;
}

void hypervisor_stop_vm(VirtualMachine *vm) {
    if (vm == NULL) {
        return;
    }
    vm->running = 0;
}

void hypervisor_destroy_vm(VirtualMachine *vm) {
    if (vm == NULL) {
        return;
    }
    hypervisor_stop_vm(vm);
    vm->vm_id        = 0;
    vm->memory_bytes = 0;
    vm->vcpu_count   = 0;
}
