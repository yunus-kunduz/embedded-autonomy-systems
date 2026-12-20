/* Project 03 target pin map - STM32H743/H747-class MCU.
 *
 * Design intent for the flight-control computer board. No target binary has
 * been built or run: the ARM toolchain and STM32CubeH7 package are absent and
 * the target build is BLOCKED_NOT_EXECUTED.
 */
#ifndef CSA_TARGET_PINMAP_H
#define CSA_TARGET_PINMAP_H

#define CSA_GPIO_PORT_A 0u
#define CSA_GPIO_PORT_B 1u
#define CSA_GPIO_PORT_C 2u
#define CSA_GPIO_PORT_D 3u

/* Payload safe/arm and release energy outputs. */
#define CSA_PIN_RELEASE_RAIL_EN_PORT CSA_GPIO_PORT_B
#define CSA_PIN_RELEASE_RAIL_EN 0u
#define CSA_PIN_CELL_DRIVER_FIRST_PORT CSA_GPIO_PORT_C
#define CSA_PIN_CELL_DRIVER_FIRST 0u
#define CSA_PIN_CELL_DRIVER_COUNT 8u

/* Inputs. */
#define CSA_PIN_PHYSICAL_ARM_PORT CSA_GPIO_PORT_A
#define CSA_PIN_PHYSICAL_ARM 0u
#define CSA_PIN_RELEASE_CONFIRM_FIRST_PORT CSA_GPIO_PORT_D
#define CSA_PIN_RELEASE_CONFIRM_FIRST 0u

/* Independent watchdog. */
#define CSA_IWDG_BASE UINT32_C(0x58004800)

#endif /* CSA_TARGET_PINMAP_H */
