#ifndef EPHEMERAL_OS_DRIVERS_H
#define EPHEMERAL_OS_DRIVERS_H

typedef enum {
    DRIVER_TYPE_CONSOLE,
    DRIVER_TYPE_BLOCK,
    DRIVER_TYPE_NETWORK,
} DriverType;

typedef struct {
    DriverType type;
    int        registered;
} Driver;

int  drivers_init(void);
void drivers_shutdown(void);
int  drivers_register(Driver *driver, DriverType type);
void drivers_unregister(Driver *driver);

#endif /* EPHEMERAL_OS_DRIVERS_H */
