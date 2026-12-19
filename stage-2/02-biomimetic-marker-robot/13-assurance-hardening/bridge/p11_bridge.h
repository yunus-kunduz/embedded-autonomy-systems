/* SPDX-License-Identifier: MIT
 * P11 host-only SIL feasibility bridge to the P5 single placement gate.
 *
 * This bridge is a thin ctypes-callable adapter around pg_init(), pg_step(),
 * the P5 deterministic simulated HAL and the P5 event log. It adds no release
 * path, no HAL caller and no release authority of its own: every energy
 * request still flows through the single fail-closed placement gate in
 * payload_gate.c. The bridge is compiled on the host only and is not a target
 * build, hardware timing measurement or bench/HIL result.
 */
#ifndef P11_GATE_BRIDGE_H
#define P11_GATE_BRIDGE_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

void p11_bridge_init(uint64_t now_us, int arm_switch_armed);
void p11_bridge_set_arm_switch(int arm_switch_armed);
int p11_bridge_step(uint32_t flags, uint8_t target_cell, uint32_t approval_age_ms,
                    uint32_t approval_timeout_ms, uint64_t now_us, uint32_t presence_mask);
int p11_bridge_state(void);
uint8_t p11_bridge_active_mask(void);
uint8_t p11_bridge_latched_mask(void);
uint32_t p11_bridge_release_count(void);
uint32_t p11_bridge_deny_count(void);
uint32_t p11_bridge_fault_count(void);
uint32_t p11_bridge_last_deny_reason(void);
uint32_t p11_bridge_last_fault_reason(void);
int p11_bridge_rail_powered(void);
int p11_bridge_any_driver_on(void);

#ifdef __cplusplus
}
#endif

#endif /* P11_GATE_BRIDGE_H */
