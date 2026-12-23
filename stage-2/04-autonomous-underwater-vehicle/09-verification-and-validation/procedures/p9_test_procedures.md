# P9 Test Procedures

Industrial survey AUV - verification and validation procedures.
Generated deterministically by `analysis/run_p9_analysis.py` from the card definitions; no timestamp, host or platform state is recorded.

## 1. Purpose and evidence classes

This document defines the host-executed procedures (evidence: committed analysis and host firmware reports) and the physical procedures that are **NOT_EXECUTED** at this baseline. A procedure is not evidence: only an executed, recorded and reviewed run is.

- **Host-executed:** MIL wrappers over the P3/P4/P6/P7 matrices, the P5 host firmware report and the reduced-order Monte Carlo screening.
- **Physical (NOT_EXECUTED):** pressure chamber, leak, pool, sea trial, EMC, battery abuse, vibration, HIL and launch/recovery.
- Requirement closure stays **OPEN** for every requirement until physical evidence exists.

## 2. Records policy

Every card carries execution fields (`executed_by`, `executed_at`, `location`). They are blank in `data/p9_test_cards.csv` at this baseline because no physical execution has occurred. A physical run is recorded only with a signed test record, raw data and a reviewed pass/abort decision.

## 3. Host-executed procedures

### 3.1 TC-HOST-P3-PRESSURE - Pressure, hydrostatics and hull-strength cross-check (P3)

- **Category:** HOST
- **Requirement IDs:** SYS-HUL-001
- **Preconditions:** 03-mechanical-and-hydrodynamics/data/p3_results.json at the committed revision; Python 3.10+ with the standard library only

**Steps**

1. Run `python3 analysis/run_p9_analysis.py` from 09-verification-and-validation.
2. Confirm MIL-P3-CHK-PRS-01 and MIL-P3-CHK-PRS-02 pass with the 1 Pa tolerance.
3. Confirm MIL-P3-CHK-STR-02 keeps the selected hull buckling factor above 2.0.
4. Archive data/p9_mil_results.csv as the host evidence record.

**Pass criteria:** All P3 pressure and strength MIL rows pass with the original check IDs preserved.

**Abort criteria:** A source value changed, a check ID is missing, or any MIL row fails.

- **Execution fields:** `executed_by` blank, `executed_at` blank, `location` blank.

### 3.2 TC-HOST-P3-DRAG - Drag, propulsion power and Reynolds cross-check (P3)

- **Category:** HOST
- **Requirement IDs:** SYS-PRP-001
- **Preconditions:** 03-mechanical-and-hydrodynamics/data/p3_results.json at the committed revision; Python 3.10+ with the standard library only

**Steps**

1. Run `python3 analysis/run_p9_analysis.py` from 09-verification-and-validation.
2. Confirm MIL-P3-CHK-DYN-01 reproduces 28.828125 N at 1.5 m/s.
3. Confirm MIL-P3-CHK-DYN-02 reproduces 96.09375 W electrical and MIL-P3-CHK-DYN-03 the Reynolds number.
4. Archive data/p9_mil_results.csv as the host evidence record.

**Pass criteria:** All three hydrodynamic MIL rows pass within 0.05 N, 0.5 W and 10000 Reynolds.

**Abort criteria:** Any hydrodynamic MIL row fails or the source check no longer passes.

- **Execution fields:** `executed_by` blank, `executed_at` blank, `location` blank.

### 3.3 TC-HOST-P4-ENERGY - Mission energy, pack margin and peak-current cross-check (P4)

- **Category:** HOST
- **Requirement IDs:** SYS-PWR-001; SYS-PWR-002
- **Preconditions:** 04-power-and-energy/data/p4_results.json at the committed revision; Python 3.10+ with the standard library only

**Steps**

1. Run `python3 analysis/run_p9_analysis.py` from 09-verification-and-validation.
2. Confirm MIL-P4-CHK-07 reproduces the 159.36 Wh nominal margin and keeps it non-negative.
3. Confirm MIL-P4-CHK-08 reproduces 50.833 A at 48 V and MIL-P4-CHK-13 the held ascent energy.
4. Archive data/p9_mil_results.csv as the host evidence record.

**Pass criteria:** All P4 energy MIL rows pass and the nominal margin stays positive.

**Abort criteria:** A P4 MIL row fails or the nominal margin becomes negative.

- **Execution fields:** `executed_by` blank, `executed_at` blank, `location` blank.

### 3.4 TC-HOST-P4-BMS - BMS protection matrix and actuator safety (P4)

- **Category:** HOST
- **Requirement IDs:** SAF-003; SYS-PWR-003
- **Preconditions:** 04-power-and-energy/data/p4_results.json at the committed revision; Python 3.10+ with the standard library only

**Steps**

1. Run `python3 analysis/run_p9_analysis.py` from 09-verification-and-validation.
2. Confirm MIL-P4-CHK-15 recomputes payload-release inhibition for all BMS rows.
3. Confirm every protective BMS row commands a safe thruster state.
4. Archive data/p9_mil_results.csv as the host evidence record.

**Pass criteria:** All BMS rows inhibit payload release and all protective rows leave thrusters safe.

**Abort criteria:** Any BMS row can release the payload or leaves thrusters energized on a protective trip.

- **Execution fields:** `executed_by` blank, `executed_at` blank, `location` blank.

### 3.5 TC-HOST-P5-FIRMWARE - Host firmware verification under UBSan (P5)

- **Category:** HOST
- **Requirement IDs:** SAF-002; SAF-004; SAF-006; SAF-007; SAF-008; SAF-011; SAF-012; SWR-ARC-003; SWR-PAY-001; SWR-PAY-002; SYS-HUL-002; SYS-PAY-002; SYS-SAF-001; SYS-SAF-002
- **Preconditions:** 05-embedded-control/firmware/reports/host_verification.md at the committed revision; No STM32 toolchain or target hardware is claimed

**Steps**

1. Run `python3 analysis/run_p9_analysis.py` from 09-verification-and-validation.
2. Confirm the SIL rows report host build PASS with 57 checks and 0 failures.
3. Confirm UBSan is recorded as active in the host build.
4. Confirm the target build row stays BLOCKED_NOT_EXECUTED.
5. Archive data/p9_sil_results.csv as the host evidence record.

**Pass criteria:** Host build PASS, 57 checks, 0 failures, UBSan active, target build BLOCKED_NOT_EXECUTED.

**Abort criteria:** A host check fails, UBSan is missing, or a target execution is claimed.

- **Execution fields:** `executed_by` blank, `executed_at` blank, `location` blank.

### 3.6 TC-HOST-P6-ESKF - ESKF navigation accuracy cross-check (P6)

- **Category:** HOST
- **Requirement IDs:** SWR-NAV-001; SYS-NAV-001; SYS-NAV-002
- **Preconditions:** 06-navigation-and-fusion/data/p6_results.json at the committed revision; Python 3.10+ with the standard library only

**Steps**

1. Run `python3 analysis/run_p9_analysis.py` from 09-verification-and-validation.
2. Confirm MIL-P6-NAV-TGT-01 recomputes 0.469 % from 2.125448 m over 453.526264 m.
3. Confirm the recomputed percentage stays below the 0.5 % target and the source check passes.
4. Archive data/p9_mil_results.csv as the host evidence record.

**Pass criteria:** The ESKF percentage of distance is reproduced within 0.001 and stays below 0.5 %.

**Abort criteria:** The percentage differs or moves above 0.5 %.

- **Execution fields:** `executed_by` blank, `executed_at` blank, `location` blank.

### 3.7 TC-HOST-P6-DROPOUT - DVL dropout, uncertainty and outlier gate (P6)

- **Category:** HOST
- **Requirement IDs:** SAF-010; SWR-NAV-002; SWR-NAV-003; SYS-NAV-003
- **Preconditions:** 06-navigation-and-fusion/data/p6_results.json at the committed revision; Python 3.10+ with the standard library only

**Steps**

1. Run `python3 analysis/run_p9_analysis.py` from 09-verification-and-validation.
2. Confirm MIL-P6-NAV-DRP-07 shows the warning decision from max std 4.921247 m against 2.0 m.
3. Confirm the warning time lies inside the 120-180 s dropout window.
4. Confirm the source NAV-GATE-04 row still rejects the injected 3 m/s DVL outlier.

**Pass criteria:** The uncertainty warning is reproduced and the outlier gate remains closed.

**Abort criteria:** No warning, a warning outside the dropout window, or an accepted outlier.

- **Execution fields:** `executed_by` blank, `executed_at` blank, `location` blank.

### 3.8 TC-HOST-P7-CONTROL - Depth and heading step response (P7)

- **Category:** HOST
- **Requirement IDs:** SAF-001; SWR-ARC-002; SWR-CTL-001; SWR-CTL-002; SYS-CTL-001; SYS-CTL-002; SYS-PRP-003
- **Preconditions:** 07-guidance-and-control/data/p7_results.json at the committed revision; Python 3.10+ with the standard library only

**Steps**

1. Run `python3 analysis/run_p9_analysis.py` from 09-verification-and-validation.
2. Confirm MIL-P7-GNC-DEP-01 keeps the -0.0012 m steady error inside +/-0.10 m.
3. Confirm MIL-P7-GNC-HEA-01 keeps the 0.006604 deg steady error inside +/-2 deg.
4. Confirm the overshoot and settling source checks still pass.

**Pass criteria:** Depth and heading steady-state errors stay inside their acceptance bands.

**Abort criteria:** Either steady-state error leaves its acceptance band.

- **Execution fields:** `executed_by` blank, `executed_at` blank, `location` blank.

### 3.9 TC-HOST-P7-ALLOCATION - Thruster allocation rank, saturation and failure (P7)

- **Category:** HOST
- **Requirement IDs:** SWR-CTL-003; SYS-PRP-002
- **Preconditions:** 07-guidance-and-control/data/p7_results.json at the committed revision; Python 3.10+ with the standard library only

**Steps**

1. Run `python3 analysis/run_p9_analysis.py` from 09-verification-and-validation.
2. Confirm MIL-P7-GNC-ALL-01 recomputes rank 4 from the committed 4x8 matrix.
3. Confirm MIL-P7-GNC-ALL-02 keeps the pseudo-inverse identity residual at numerical noise.
4. Confirm the source one-thruster failure rows keep heave and yaw controllable.

**Pass criteria:** Rank 4, identity residual <= 1e-12 and one-thruster failure rows pass.

**Abort criteria:** Rank loss, a residual above 1e-12, or a failure row losing heave or yaw.

- **Execution fields:** `executed_by` blank, `executed_at` blank, `location` blank.

## 4. Physical procedures

### 4.1 TC-PHYS-HYDROSTATIC_PRESSURE - Hydrostatic pressure test of the pressure hull and penetrators to 1.25 x design pressure

- **Category:** HYDROSTATIC_PRESSURE
- **Requirement IDs:** SYS-HUL-001; SYS-HUL-003; SYS-HUL-004
- **Status:** NOT_EXECUTED

**Preconditions**

- Hull and penetrators assembled and inspected
- Pressure chamber available, calibrated and operated by a qualified crew
- No battery or energized electronics installed
- Strain, leak and reference pressure instrumentation connected
- Test director and chamber operator present
- Test plan approved for the 125 m equivalent (1.25 x 100 m design)

**Procedure**

1. Record the hull serial number, penetrator list, chamber certificate and instrument calibration; confirm no battery or energized electronics are installed.
2. Install the hull in the chamber with leak sensors, strain gauges and a reference pressure transducer connected and zeroed.
3. Close and secure the chamber; pressurize to 0.25 MPa (about 25 m equivalent) at no more than 0.10 MPa/min; hold 5 min and record leak and strain channels.
4. Continue to 0.63 MPa (about 62.5 m, 0.5 x design); hold 10 min; record pressure, strain and leak channels.
5. Continue to 1.01 MPa (100 m, 1.0 x design); hold 15 min; record.
6. Continue to 1.26 MPa (125 m, 1.25 x design); hold 30 min; record pressure, strain, temperature and leak channels every minute.
7. Depressurize at no more than 0.10 MPa/min; open the chamber and inspect seals, penetrators, windows and hull surfaces for water ingress or permanent deformation.
8. If any seal creep appears, repeat a 10 min hold at 1.01 MPa as a second-cycle check; dry and document the hull.
9. Sign the test record pass or abort, attach the raw instrument files and update the verification report.

**Pass criteria:** No leak alarm, no water ingress, no permanent strain offset above 0.05 %, penetrator torque within specification and a stable 30 min hold at 125 m equivalent within +/-2 % pressure.

**Abort criteria:** Any leak alarm, acoustic-emission event, strain beyond the yield indication, uncontrolled pressure loss, water in the instrumentation path or chamber fault.

**Execution record (blank until executed)**

| Field | Value |
| :--- | :--- |
| executed_by | |
| executed_at | |
| location | |
| result | NOT_EXECUTED |

### 4.2 TC-PHYS-LEAK - Leak detection and fail-safe reaction test in every dry compartment

- **Category:** LEAK
- **Requirement IDs:** SAF-002; SYS-HUL-002
- **Status:** NOT_EXECUTED

**Preconditions**

- Vehicle assembled without the propulsion battery
- Leak sensors installed in every dry compartment
- Safety MCU connected to a host test console
- Payload simulator and thruster load simulators connected
- No wet operation

**Procedure**

1. Verify that each dry compartment has at least one leak sensor reporting to the safety MCU and record the channel list.
2. Inject a wet signal at the electronics-compartment sensor; confirm thrusters disable, the payload locks and emergency ascent is commanded within the specified reaction time.
3. Repeat the injection in the battery compartment; confirm the BMS leak interlock opens the main contactor in addition to the safety reaction.
4. Repeat in the payload bay; confirm the payload gate stays fail-closed and latched.
5. Verify the operator display shows the leak event, the affected compartment and the ascent command, and that the event reaches persistent storage.
6. Clear the fault, dry the sensor and confirm a manual reset is required before the vehicle can re-arm.
7. Record reaction times, channel IDs and pass or abort.

**Pass criteria:** Every compartment detects the injected leak; thrusters off, payload locked and ascent commanded; event logged; manual reset required.

**Abort criteria:** An undetected compartment, a delayed reaction, a possible payload release, no ascent command or no log entry.

**Execution record (blank until executed)**

| Field | Value |
| :--- | :--- |
| executed_by | |
| executed_at | |
| location | |
| result | NOT_EXECUTED |

### 4.3 TC-PHYS-POOL - Shallow pool test: buoyancy, trim, depth hold, heading hold and emergency ascent

- **Category:** POOL
- **Requirement IDs:** SAF-001; SAF-005; SAF-012; SYS-CTL-001; SYS-CTL-002; SYS-PAY-001; SYS-PRP-001; SYS-SAF-001
- **Status:** NOT_EXECUTED

**Preconditions**

- Ballasted vehicle with a dummy payload
- Pool at least 5 m deep with safety divers or a tether
- Propellers guarded
- Emergency ascent weight or ballast drop installed
- Leak sensors verified
- Operator console and dead-man switch available

**Procedure**

1. Weigh and trim the vehicle for neutral buoyancy in the pool; record mass, trim and reserve buoyancy.
2. Lower the vehicle to 2 m; hold depth for 10 min and record depth error, pitch and roll.
3. Command 1 m depth steps up and down; record the steady-state error against the +/-0.10 m acceptance.
4. Command a 30 deg heading step; record the steady-state error against the +/-2 deg acceptance.
5. Drop the dead-man switch; confirm the safety path commands emergency ascent and the vehicle surfaces within the specified time.
6. Inject a leak sensor signal; confirm thrusters stop, the payload locks and ascent occurs.
7. Verify the operator can inhibit payload release and command ascent at any time during the test.
8. Recover, rinse, dry and record all results.

**Pass criteria:** Depth within +/-0.10 m steady state, heading within +/-2 deg, emergency ascent from 2-5 m succeeds, leak reaction correct and operator authority verified.

**Abort criteria:** Loss of depth or heading authority, failure to ascend, water ingress, uncommanded thruster run or any payload release.

**Execution record (blank until executed)**

| Field | Value |
| :--- | :--- |
| executed_by | |
| executed_at | |
| location | |
| result | NOT_EXECUTED |

### 4.4 TC-PHYS-SEA_TRIAL - Open-water sea trial: navigation, endurance, communications, swarm link and payload gate

- **Category:** SEA_TRIAL
- **Requirement IDs:** SAF-009; SAF-010; SWR-LOG-001; SWR-SEC-001; SWR-SWM-001; SWR-SWM-002; SWR-SWM-003; SYS-COM-001; SYS-COM-002; SYS-NAV-001; SYS-NAV-002; SYS-NAV-003; SYS-PWR-002; SYS-SWM-001; SYS-SWM-002; SYS-SWM-003
- **Status:** NOT_EXECUTED

**Preconditions**

- Range permit and traffic coordination
- Support vessel with recovery gear
- Pressure hull released by the hydrostatic test
- Full battery pack with a verified reserve policy
- Leak and emergency ascent verified in the pool
- Weather and current within the trial limits
- Operators briefed; inert payload only

**Procedure**

1. Complete the pre-dive checklist: hull seal, penetrators, battery state, emergency ascent, acoustic modem, GNSS, DVL, leak sensors and payload gate locked.
2. Conduct a 5 m checkout dive; verify depth hold, heading hold, DVL bottom lock and telemetry.
3. Run a 30 min survey pattern at 20-50 m; log navigation error against the 0.5 % of distance target while DVL is available.
4. Force a DVL dropout of at least 60 s; verify uncertainty growth, the mission-manager warning and the surface or abort action.
5. Run the 4 h endurance profile at cruise, or the shorter scaled profile approved for the trial; verify the reserve policy and energy margin.
6. Exercise the acoustic link at range, the loss-of-link surface plan and the beacon.
7. At a surveyed coordinate verify the payload gate rejects release without arm, interlocks or operator approval; no release occurs during the trial.
8. Recover, inspect, download the logs and record the results.

**Pass criteria:** Depth and heading within acceptance, navigation error below target with DVL available, dropout handled safely, endurance and reserve respected, lost-link surfacing works and no payload release occurs.

**Abort criteria:** Leak, over-depth, loss of ascent capability, navigation divergence, telemetry loss beyond the plan or any uncommanded payload action.

**Execution record (blank until executed)**

| Field | Value |
| :--- | :--- |
| executed_by | |
| executed_at | |
| location | |
| result | NOT_EXECUTED |

### 4.5 TC-PHYS-EMC - EMC emission and immunity test of the vehicle in its operating modes

- **Category:** EMC
- **Requirement IDs:** SWR-SEC-001; SWR-SEC-002; SYS-COM-001; SYS-COM-002
- **Status:** NOT_EXECUTED

**Preconditions**

- EMC facility with an accredited test plan
- Representative vehicle configuration
- Thrusters on load simulators or in a shielded enclosure
- Battery at nominal voltage
- Communication and payload simulators available
- No wet operation

**Procedure**

1. Record the configuration, cable routing, enclosure state and operating modes.
2. Measure radiated and conducted emissions in survey, transit, communication and payload modes against the applicable limit.
3. Apply immunity exposures: electrostatic discharge, radiated RF, fast transients, surge and conducted RF at the planned levels.
4. During each exposure monitor depth hold, heading hold, navigation validity, safety MCU state and payload gate state.
5. Confirm no uncommanded thruster output, no payload release, no safety MCU reset and no loss of the ascent path.
6. Verify the event log records any upset and that recovery is automatic or manual as specified.
7. Record emissions, immunity results and pass or abort.

**Pass criteria:** Emissions below the limit; no unsafe upset in any mode; safety functions remain available; payload gate stays closed.

**Abort criteria:** Uncommanded actuator output, payload release, safety MCU upset, navigation failure without isolation or emissions above the limit.

**Execution record (blank until executed)**

| Field | Value |
| :--- | :--- |
| executed_by | |
| executed_at | |
| location | |
| result | NOT_EXECUTED |

### 4.6 TC-PHYS-BATTERY_ABUSE - Battery abuse testing: overcharge, over-discharge, over-temperature, short circuit and crush

- **Category:** BATTERY_ABUSE
- **Requirement IDs:** SAF-003; SYS-PWR-001; SYS-PWR-003
- **Status:** NOT_EXECUTED

**Preconditions**

- Qualified battery test laboratory with fire suppression
- Cell and pack samples from the selected lot
- BMS configured as in the vehicle
- Remote operation; no people or vehicle in the test cell
- Test plan approved to a recognized cell-level standard

**Procedure**

1. Record cell and pack lots, capacity, impedance and BMS configuration.
2. Overcharge one sample beyond the specified limit until the BMS trips or the sample vents; record voltage, current, temperature and BMS reaction.
3. Over-discharge one sample below the cut-off; record the BMS reaction and cell condition.
4. Heat one sample in a thermal chamber to the abuse limit; record venting and propagation to adjacent cells.
5. Short-circuit one sample externally; record current, fuse or contactor reaction and temperature.
6. Crush or penetrate one sample if the approved plan requires it; record propagation.
7. For each case confirm the BMS disconnects the pack and inhibits propulsion and payload release; document residue and disposal.

**Pass criteria:** The BMS trips in each abuse case, no fire or thermal runaway beyond the containment allowance and no sustained propulsion or payload output.

**Abort criteria:** Runaway beyond containment, fire outside suppression, BMS failure to isolate or any sustained output after the trip.

**Execution record (blank until executed)**

| Field | Value |
| :--- | :--- |
| executed_by | |
| executed_at | |
| location | |
| result | NOT_EXECUTED |

### 4.7 TC-PHYS-VIBRATION - Vibration and shock test of hull, mounts, thrusters and electronics

- **Category:** VIBRATION
- **Requirement IDs:** SYS-HUL-004; SYS-PRP-002
- **Status:** NOT_EXECUTED

**Preconditions**

- Vibration shaker or shock sled available
- Flight-like mass and mounts installed
- Accelerometers and data acquisition connected
- Launch and transit spectrum approved
- Battery removed unless the test article requires it

**Procedure**

1. Record the test spectrum, axes, duration and instrument channels.
2. Run a low-level resonance survey and identify modes and mounting resonances.
3. Run the qualification random vibration test in each axis at the specified levels.
4. After each axis inspect the hull, mounts, penetrators, harness and thruster attachments; verify torque.
5. Run the shock test at the launch and recovery level if required.
6. Functionally test the leak sensors, safety MCU, payload gate and thruster commutation afterwards.
7. Record accelerations, resonances, damage and pass or abort.

**Pass criteria:** No structural damage, no loose fasteners, no harness chafe and no functional degradation; resonances stay inside the mounting envelope.

**Abort criteria:** Cracking, a penetration leak path, a loose mount, harness damage or a functional failure.

**Execution record (blank until executed)**

| Field | Value |
| :--- | :--- |
| executed_by | |
| executed_at | |
| location | |
| result | NOT_EXECUTED |

### 4.8 TC-PHYS-HIL - Hardware-in-the-loop test of the real-time controller, safety MCU and payload gate

- **Category:** HIL
- **Requirement IDs:** SAF-004; SAF-005; SAF-006; SAF-007; SAF-008; SAF-011; SWR-ARC-001; SWR-ARC-003; SWR-LOG-001; SWR-LOG-002; SWR-PAY-001; SWR-PAY-002; SWR-SEC-002; SYS-PAY-002; SYS-PRP-003; SYS-SAF-001; SYS-SAF-002
- **Status:** NOT_EXECUTED

**Preconditions**

- Flight-representative controller boards and safety MCU
- HIL simulator with plant and sensor models
- Payload and thruster loads
- Fault injection available
- Harness built to the ICD
- No wet operation

**Procedure**

1. Verify the harness, signal levels and pin map against 02-architecture/icd/icd.md.
2. Run nominal depth and heading control with the simulated plant; record steady-state error and saturation.
3. Inject sensor faults: DVL dropout, pressure spike, compass dropout and IMU bias; verify isolation and validity flags.
4. Inject leak, over-depth, over-temperature and watchdog faults; verify thrusters off, payload locked and ascent commanded.
5. Exercise the payload gate: no release without arm, interlocks and operator approval; release once; confirm latch-out; attempt a second release and confirm it is impossible without service.
6. Verify the mission computer is advisory and cannot command thrusters or release directly.
7. Verify the event log, its monotonicity and survival across a controller reset.
8. Record traces and pass or abort.

**Pass criteria:** All injected faults handled as specified; payload released at most once; no second path; logs survive reset.

**Abort criteria:** Unhandled fault, payload release without interlocks, a second release, loss of ascent command or log loss.

**Execution record (blank until executed)**

| Field | Value |
| :--- | :--- |
| executed_by | |
| executed_at | |
| location | |
| result | NOT_EXECUTED |

### 4.9 TC-PHYS-LAUNCH_RECOVERY - Launch and recovery demonstration including handling loads and payload installation

- **Category:** LAUNCH_RECOVERY
- **Requirement IDs:** SYS-HUL-003; SYS-PAY-001
- **Status:** NOT_EXECUTED

**Preconditions**

- Lifting gear rated and inspected
- Support vessel or crane available
- Launch frame and recovery net ready
- Vehicle ballasted
- Sea state within limits
- Crew briefed; no live payload

**Procedure**

1. Inspect the slings, shackles, crane and emergency release; verify the load calculation.
2. Install the dummy payload through the single gate interface; verify the latch is safe and the mass and CG record is updated.
3. Lift the vehicle from the cradle; record sling loads and check for hull or mount deformation.
4. Lower into the water or pool; release the lifting gear; verify trim and the descent command.
5. Recover with the net or crane; record loads and inspect the hull and penetrators.
6. Repeat at the maximum rated sea state or the documented limit; verify the emergency release works.
7. Record results and pass or abort.

**Pass criteria:** No permanent deformation, no water ingress, controlled lift and recovery, emergency release works and the payload latch stays safe.

**Abort criteria:** Sling or crane overload, hull contact damage, water ingress, uncontrolled descent or emergency release failure.

**Execution record (blank until executed)**

| Field | Value |
| :--- | :--- |
| executed_by | |
| executed_at | |
| location | |
| result | NOT_EXECUTED |

## 5. Closure

Every requirement maps to at least one card, but the physical cards are NOT_EXECUTED, so requirement closure remains **OPEN**. No certification, class approval, seaworthiness or airworthiness claim is made.
