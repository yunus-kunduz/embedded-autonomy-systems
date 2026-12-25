# P2 — State Machines

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P2 — System & Standards Architecture  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** USV mode/state machines (surface, transit, survey, hold, return-home, emergency, payload-armed, latched)  
**Honesty boundary:** Host-reference planning only. No physical state machine tested.

---

## 1. Purpose

Mode and state machines for Project 05 USV. Defines the 10-state mission surface analogue and mode transitions across all phases (P2–P12).

---

## 2. Mission state machine (10 states)

```
  SURFACE ──► TRANSIT ──► SURVEY ──► HOLD ──► RETURN_HOME
     ▲           ▲           ▲           ▲           ▲
     │           │           │           │           │
  EMERGENCY ◄── PAYLOAD_ARMED ◄── PAYLOAD_LATCHED ◄── ABORT
     ▲           │           ▲
     │           │           │
     └───────────┴───────────┘ RECOVERY
```

| State | Description | Entry condition | Exit condition |
|---|---|---|---|
| SURFACE | USV on surface, idle, waiting for task | System power-on; recovery complete | Task directive received |
| TRANSIT | Moving to survey/inspection site | Task accepted; geofence validated | Site reached; task change |
| SURVEY | Executing survey/inspection pattern | Survey start | Survey complete; task change |
| HOLD | Station-keeping at current position | Hold command; lost-link default | Hold release; task change |
| RETURN_HOME | Returning to surface rally point | Return-home command; lost-link; low battery | Home reached; task change |
| EMERGENCY | Emergency state (leak, grounding, critical fault) | Fault detected; watchdog timeout | Fault cleared; manual reset |
| PAYLOAD_ARMED | Payload gate armed; awaiting crew approval | Payload task with `crew_approved=true` | Approval granted/denied |
| PAYLOAD_LATCHED | Payload released; cell latched out | Release executed | Latch-out; new crew cycle required |
| ABORT | Mission aborted; safe return | Abort command; safety violation | Safe state reached |
| RECOVERY | Post-mission recovery; dock/beacon | Mission complete; abort complete | System power-off |

---

## 3. Mode state machines (subsystem level)

### Propulsion mode

| Mode | Description | Thrust | Steering |
|---|---|---|---|
| OFF | Thrusters disabled | 0 | Centre |
| IDLE | Ready; minimal power | 0 | Centre |
| ACTIVE | Normal thrust | As allocated | As allocated |
| DEGRADED | Single-thruster failure | Reduced | Limited |
| SAFE | Fault state | 0 | Centre |

### Power mode

| Mode | Description | Bus state |
|---|---|---|
| NORMAL | All systems powered | 48 V DC nominal |
| LOW_POWER | Non-essential loads shed | 48 V DC; reduced house load |
| EMERGENCY | Safety-critical only | 48 V DC; thrusters off |

### Navigation mode

| Mode | Description | GNSS status |
|---|---|---|
| NAV | Normal navigation | RTK fix valid |
| DR | Dead reckoning | GNSS dropout; bounded drift |
| HOLD | Station-keeping | GNSS fix for position hold |

---

## 4. State transition rules

1. **Every state has defined entry and exit conditions.**
2. **Safety-critical transitions** (EMERGENCY, SAFE) can be triggered by safety MCU independently of mission computer.
3. **Payload transitions** (PAYLOAD_ARMED → PAYLOAD_LATCHED) require `crew_approved=true` and single fail-closed gate evaluation.
4. **Lost-link transitions** (any state → HOLD or RETURN_HOME) execute on heartbeat timeout without waiting for brain.
5. **Invalid transitions** are rejected and logged; state machine never enters undefined state.

---

## 5. Out of scope (state machines)

- No physical state machine testing; simulation only in P8/P9.
- No HIL deployment of state machine logic.
- No class certification of state machine behavior.

---

**Honesty boundary:** These state machines are host-reference planning. No physical state machine has been tested.