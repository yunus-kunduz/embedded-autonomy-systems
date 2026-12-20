/* Project 03 target HAL mapping - STM32H743/H747-class MCU.
 *
 * Design intent only: this file is not compiled on the host and is not built
 * for the target (no ARM toolchain / STM32CubeH7). The host build uses
 * src/hal_sim.c instead. Safety rule: only src/payload_gate.c may call
 * csa_hal_release_rail_set() or csa_hal_set_cell_driver(); no other firmware
 * module may request payload energy.
 */
#include <stddef.h>
#include <stdint.h>

#include "csa_hal.h"
#include "target_pinmap.h"

#define CSA_GPIO_BASE UINT32_C(0x58020000)
#define CSA_GPIO_STRIDE UINT32_C(0x0400)
#define CSA_GPIO_MODER_OFFSET UINT32_C(0x00)
#define CSA_GPIO_ODR_OFFSET UINT32_C(0x14)
#define CSA_GPIO_IDR_OFFSET UINT32_C(0x10)

static volatile uint32_t *gpio_reg(uint8_t port, uint32_t offset)
{
    return (volatile uint32_t *)(uintptr_t)(
        CSA_GPIO_BASE + ((uint32_t)port * CSA_GPIO_STRIDE) + offset
    );
}

static void gpio_mode_output(uint8_t port, uint8_t pin)
{
    volatile uint32_t *moder = gpio_reg(port, CSA_GPIO_MODER_OFFSET);
    *moder = (*moder & ~(UINT32_C(3) << (2u * pin))) | (UINT32_C(1) << (2u * pin));
}

static void gpio_write(uint8_t port, uint8_t pin, bool value)
{
    volatile uint32_t *odr = gpio_reg(port, CSA_GPIO_ODR_OFFSET);
    if (value) {
        *odr |= (UINT32_C(1) << pin);
    } else {
        *odr &= ~(UINT32_C(1) << pin);
    }
}

static bool gpio_read(uint8_t port, uint8_t pin)
{
    return ((*gpio_reg(port, CSA_GPIO_IDR_OFFSET)) & (UINT32_C(1) << pin)) != 0u;
}

bool csa_hal_init(void)
{
    gpio_mode_output(CSA_PIN_RELEASE_RAIL_EN_PORT, CSA_PIN_RELEASE_RAIL_EN);
    for (uint8_t cell = 0u; cell < CSA_PIN_CELL_DRIVER_COUNT; cell++) {
        gpio_mode_output(CSA_PIN_CELL_DRIVER_FIRST_PORT, (uint8_t)(CSA_PIN_CELL_DRIVER_FIRST + cell));
    }
    gpio_write(CSA_PIN_RELEASE_RAIL_EN_PORT, CSA_PIN_RELEASE_RAIL_EN, false);
    return true;
}

bool csa_hal_read_state(csa_state_t *state)
{
    if (state == NULL) {
        return false;
    }
    state->valid = false;
    return false;
}

void csa_hal_write_surface(uint8_t channel, float command)
{
    (void)channel;
    (void)command;
}

bool csa_hal_release_rail_set(bool enabled)
{
    gpio_write(CSA_PIN_RELEASE_RAIL_EN_PORT, CSA_PIN_RELEASE_RAIL_EN, enabled);
    return true;
}

bool csa_hal_set_cell_driver(uint8_t cell, bool enabled)
{
    if (cell >= CSA_PIN_CELL_DRIVER_COUNT) {
        return false;
    }
    gpio_write(CSA_PIN_CELL_DRIVER_FIRST_PORT, (uint8_t)(CSA_PIN_CELL_DRIVER_FIRST + cell), enabled);
    return true;
}

bool csa_hal_read_release_confirm(uint8_t cell)
{
    if (cell >= CSA_PIN_CELL_DRIVER_COUNT) {
        return false;
    }
    return gpio_read(CSA_PIN_RELEASE_CONFIRM_FIRST_PORT, (uint8_t)(CSA_PIN_RELEASE_CONFIRM_FIRST + cell));
}

bool csa_hal_physical_arm(void)
{
    return gpio_read(CSA_PIN_PHYSICAL_ARM_PORT, CSA_PIN_PHYSICAL_ARM);
}

void csa_hal_set_physical_arm(bool armed)
{
    (void)armed;
}

void csa_hal_set_release_confirm(uint8_t cell, bool confirmed)
{
    (void)cell;
    (void)confirmed;
}

bool csa_hal_release_rail(void)
{
    return false;
}

bool csa_hal_cell_driver(uint8_t cell)
{
    (void)cell;
    return false;
}

void csa_hal_inject_state(float pitch_rate, bool valid)
{
    (void)pitch_rate;
    (void)valid;
}
