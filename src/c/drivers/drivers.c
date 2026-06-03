#include "drivers.h"
#include <stddef.h>

static int drivers_initialized = 0;

int drivers_init(void) {
    drivers_initialized = 1;
    return 0;
}

void drivers_shutdown(void) {
    drivers_initialized = 0;
}

int drivers_register(Driver *driver, DriverType type) {
    if (!drivers_initialized || driver == NULL) {
        return -1;
    }
    driver->type       = type;
    driver->registered = 1;
    return 0;
}

void drivers_unregister(Driver *driver) {
    if (driver == NULL) {
        return;
    }
    driver->registered = 0;
}
