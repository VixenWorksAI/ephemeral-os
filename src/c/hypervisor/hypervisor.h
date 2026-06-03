#ifndef EPHEMERAL_OS_HYPERVISOR_H
#define EPHEMERAL_OS_HYPERVISOR_H

#include <stdint.h>

typedef struct {
    uint32_t vm_id;
    uint64_t memory_bytes;
    uint32_t vcpu_count;
    int      running;
} VirtualMachine;

int hypervisor_init(void);
void hypervisor_shutdown(void);
int  hypervisor_create_vm(VirtualMachine *vm, uint64_t memory_bytes, uint32_t vcpu_count);
int  hypervisor_start_vm(VirtualMachine *vm);
void hypervisor_stop_vm(VirtualMachine *vm);
void hypervisor_destroy_vm(VirtualMachine *vm);
int  hypervisor_reallocate_vm_resources(VirtualMachine *vm, const struct AllocationPolicy *policy);

#endif /* EPHEMERAL_OS_HYPERVISOR_H */
