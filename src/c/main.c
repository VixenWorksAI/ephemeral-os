#include <stdio.h>
#include "ephemeral_os/version.h"
#include "kernel/kernel.h"
#include "hypervisor/hypervisor.h"
#include "drivers/drivers.h"

static int initialize_subsystems(void) {
    if (kernel_init() != 0) {
        return -1;
    }
    if (hypervisor_init() != 0) {
        kernel_shutdown();
        return -1;
    }
    if (drivers_init() != 0) {
        hypervisor_shutdown();
        kernel_shutdown();
        return -1;
    }
    return 0;
}

static void shutdown_subsystems(void) {
    drivers_shutdown();
    hypervisor_shutdown();
    kernel_shutdown();
}

int main(void) {
    printf("Ephemeral-OS v%s\n", EPHEMERAL_OS_VERSION_STRING);

    if (initialize_subsystems() != 0) {
        fprintf(stderr, "Failed to initialize subsystems\n");
        return 1;
    }

    printf("Subsystems initialized successfully\n");
    shutdown_subsystems();
    printf("Ephemeral-OS shut down cleanly\n");
    return 0;
}
