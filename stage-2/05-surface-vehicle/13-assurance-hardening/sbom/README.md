# P11 — SBOM (Software Bill of Materials)

**Project:** 05 — Autonomous Surface Vehicle (USV), Stage 2 Embedded Autonomy Systems  
**Phase:** P11 — Assurance Hardening (planned)  
**Status:** Planned (host-reference only)  
**Date:** 2026-12-23  
**Applies to:** Software Bill of Materials (35-component reference SBOM)  
**Honesty boundary:** Host-reference assurance only. No physical SBOM generated.

---

## 1. Purpose

Software Bill of Materials for Project 05 USV. Defines component inventory, versions, hashes, suppliers, and security qualification status consistent with IEC 62443 SL-2 target.

---

## 2. SBOM component summary

| Component category | Count | Example components | Supplier-qualified |
|---|---|---|---|
| Operating system | 1 | Embedded Linux (Yocto/Buildroot) | 0 |
| RTOS | 1 | FreeRTOS / Zephyr | 0 |
| Middleware | 3 | swarm-core, MQTT client, OPC UA SDK | 0 |
| Libraries | 8 | OpenSSL/mbedTLS, matrix math, ESKF, JSON, CSV | 0 |
| Applications | 12 | Mission computer, autopilot, ESKF, swarm adapter, watchdog | 0 |
| Firmware | 5 | STM32H7, STM32L4/TMS570, BMS, ESC, safety MCU | 0 |
| Tools | 5 | ruff, mypy, pytest, UBSan, CMake | 0 |
| **Total** | **35** | — | **0 (reference only)** |

---

## 3. SBOM fields (per component)

| Field | Description |
|---|---|
| Component name | Software/hardware component name |
| Version | Version string |
| Hash | SHA-256 hash (if applicable) |
| Supplier | Supplier or origin |
| License | Software license |
| Security qualification | 0 (none — reference only) |
| CVE status | To be assessed |
| Patch status | To be assessed |

---

## 4. SBOM status

| Attribute | Baseline value |
|---|---|
| Total components | 35 |
| Components with hashes | 23 |
| Supplier-qualified | 0 |
| Security qualification | Reference only |
| SBOM version | 1.0 (draft) |

---

## 5. Out of scope (SBOM)

- No supplier-qualified components.
- No CVE assessment performed.
- No patch management process.
- No physical SBOM artifact.

---

**Honesty boundary:** SBOM is host-reference only. 0 supplier-qualified components. No physical SBOM artifact exists.