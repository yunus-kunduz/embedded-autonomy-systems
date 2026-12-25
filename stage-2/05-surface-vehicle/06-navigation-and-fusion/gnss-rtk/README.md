# P6 — GNSS/RTK

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P6 — Navigation & Fusion  
**Status:** Draft (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** RTK-GNSS interface and RTCM 10403 corrections  
**Honesty boundary:** Host-reference planning only.

---

## 1. Purpose

GNSS/RTK interface design for Project 05 USV. Defines RTK-GNSS receiver interface, RTCM 10403 correction input, and NMEA 0183/2000 interface notes.

---

## 2. GNSS/RTK baseline

| Attribute | Baseline value | Notes |
|---|---|---|
| Receiver | u-blox ZED-F9P class (or Septentrio) | RTK-capable GNSS module |
| Accuracy | ±0.5 m (1σ) with RTK corrections | CONOPS §2 baseline |
| Update rate | 1–10 Hz | Configurable |
| Correction input | RTCM 10403 (v3.1 / v3.3) | From reference station or NTRIP |
| Interface | UART (NMEA / UBX) | 115.2 kbps |
| PPS output | 1 pulse per second | Time synchronization |

---

## 3. RTCM 10403 correction messages

| Message type | Description | Usage |
|---|---|---|
| RTCM 1001 | L1-only GPS RTK observables | GPS observations |
| RTCM 1004 | L1/L2 GLONASS RTK observables | GLONASS observations |
| RTCM 1005 | Stationary RTK reference station ARP | Reference position |
| RTCM 1007 | Antenna descriptor | Antenna information |
| RTCM 1033 | Receiver and antenna descriptor | Receiver information |

**Correction source:** NTRIP caster or local reference station via radio/Internet.

---

## 4. NMEA 0183 / 2000 interface

| Standard | Usage | Notes |
|---|---|---|
| NMEA 0183 (IEC 61162-1) | GNSS position sentences ($GNGGA, $GNRMC) | Serial interface to real-time controller |
| NMEA 2000 (IEC 61162-3) | PGN 129029 (GNSS Position Data) | CAN bus marine network |

---

## 5. Out of scope (GNSS/RTK)

- No real GNSS receiver hardware.
- No RTK base station; corrections simulated.
- No NTRIP caster deployment.
- No physical antenna installation.

---

**Honesty boundary:** GNSS/RTK design is host-reference only. No physical GNSS/RTK validation exists.