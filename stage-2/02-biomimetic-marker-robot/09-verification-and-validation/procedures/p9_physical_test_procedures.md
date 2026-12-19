# P9 Physical Test Procedures — HIL, Bench, Environmental, EMC, Drop and Field

- **Phase:** P9 (P9-RevA, 2026-12-19)
- **Status:** ALL 28 PHYSICAL CARDS NOT_EXECUTED — procedure baseline only
- **Evidence level:** T (planned test); no bench, HIL, environmental, EMC, drop or field evidence exists
- **Scope boundary:** civil/industrial marker robot baseline; single fail-closed placement gate remains the only release path

## 1. Purpose and execution rule

This document defines the preconditions, steps, pass criteria and abort criteria for every physical
test card in `data/p9_test_cards.csv` whose category is HIL, BENCH, ENVIRONMENTAL, EMC, DROP or FIELD.
Every card below is **NOT_EXECUTED** until an external facility executes it and records the date,
facility, article serial, operator, procedure revision, raw-data SHA-256 and result. Simulation,
MIL, SIL, digital-twin and Monte Carlo outputs in this repository are never a substitute for these tests.

## 2. Safety and abort authority

- The operator must hold authority to abort any test immediately on injury risk, smoke, venting, uncontrolled motion, unintended marker release or loss of a safety function.
- Payload release actuators remain isolated except during the specific release card, and only through the guarded single placement gate with cell feedback and current limits.
- Any abort criterion in a card is mandatory: stop the test, safe the article, preserve logs and record the event.
- No test may use energetic, destructive or hidden-payload configurations; the payload stays visible, blunt, recoverable and non-hazardous.

## 3. Execution record fields

Completion of a card requires all fields: `date`, `facility`, `article_serial`, `operator`, `procedure_revision`, `raw_data_sha256`, `result`.

## 4. Card index

| Card | Category | Status | Title |
| :--- | :--- | :--- | :--- |
| HIL-01 | HIL | NOT_EXECUTED | STM32H7 target build, boot verification and scheduler/WCET measurement |
| HIL-02 | HIL | NOT_EXECUTED | Placement gate firmware versus host-mirror co-simulation on HIL fixture |
| HIL-03 | HIL | NOT_EXECUTED | MCU-SoC SPI IPC, heartbeat and loss-of-SoC safe fallback |
| HIL-04 | HIL | NOT_EXECUTED | Operator station, authority manager and link manager HIL campaign |
| HIL-05 | HIL | NOT_EXECUTED | Tamper, emergency-stop, watchdog and logging hardware response |
| BENCH-01 | BENCH | NOT_EXECUTED | Hexapod envelope, mass, static stability and nominal-speed bench characterization |
| BENCH-02 | BENCH | NOT_EXECUTED | 18-joint actuator torque, position, velocity, current and thermal envelope |
| BENCH-03 | BENCH | NOT_EXECUTED | Terrain traversal: 20-degree slope, 100 mm step, 120 mm gap and 250 mm passage |
| BENCH-04 | BENCH | NOT_EXECUTED | Payload retention under 10 g rms vibration and 30 g shock |
| BENCH-05 | BENCH | NOT_EXECUTED | Release, inverted orientation, recoil and 100-cycle endurance bench test |
| BENCH-06 | BENCH | NOT_EXECUTED | Battery, BMS protections, charge/discharge windows and fault injection |
| BENCH-07 | BENCH | NOT_EXECUTED | Sensor suite characterization: IMU, odometry, VIO, LiDAR/ToF, GNSS, foot force and timing |
| BENCH-08 | BENCH | NOT_EXECUTED | Safety response latency: obstacle stop, E-stop, watchdog, tamper and bay/seal inhibit |
| ENV-01 | ENVIRONMENTAL | NOT_EXECUTED | Operating and storage temperature: -20 to +55 C operating, -30 to +70 C storage |
| ENV-02 | ENVIRONMENTAL | NOT_EXECUTED | Humidity 95 % non-condensing, rain and light-level operation |
| ENV-03 | ENVIRONMENTAL | NOT_EXECUTED | Salt fog and sand/dust exposure |
| ENV-04 | ENVIRONMENTAL | NOT_EXECUTED | IP67 dust-tight and water immersion (1 m, 30 min) per IEC 60529 |
| EMC-01 | EMC | NOT_EXECUTED | Conducted and radiated emissions (MIL-STD-461-style CE102 and RE102) |
| EMC-02 | EMC | NOT_EXECUTED | Conducted susceptibility: cable injection and damped sinusoidal transients (CS114/CS116) |
| EMC-03 | EMC | NOT_EXECUTED | Radiated susceptibility and safety-function immunity (RS103-style) with release-rail monitoring |
| DROP-01 | DROP | NOT_EXECUTED | 0.5 m drop onto rigid surface: six orientations, ten consecutive cycles |
| DROP-02 | DROP | NOT_EXECUTED | 30 g shock and 10 g rms vibration structural and payload qualification |
| FIELD-01 | FIELD | NOT_EXECUTED | GNSS-denied mapped 20 x 20 m localization, SLAM and spoof/dropout failsafe |
| FIELD-02 | FIELD | NOT_EXECUTED | Obstacle and person safety with real people and obstacle course |
| FIELD-03 | FIELD | NOT_EXECUTED | End-to-end 8-site mission with HITL approval, geofence, placement and recovery |
| FIELD-04 | FIELD | NOT_EXECUTED | Open-field link range, latency, telemetry, duty/EIRP and spectrum compliance |
| FIELD-05 | FIELD | NOT_EXECUTED | Dust, rain, low-light field mission, marker visibility and recovery trial |
| FIELD-06 | FIELD | NOT_EXECUTED | 45-90 min mission endurance, 72 h robot standby and 30-day sensor-node standby |

## HIL-01 — STM32H7 target build, boot verification and scheduler/WCET measurement

- **Category:** HIL
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-AVN-001; SYS-MEC-001; SYS-OPS-005; SWR-ARC-001; SWR-ARC-002; SWR-OPS-002; SWR-OPS-003; SAF-007; SYS-OPS-003; SWR-ARC-003; SWR-PAY-004; SAF-013
- **Preconditions:** ARM cross-compiler, STM32CubeH7/board package, HIL test rig, STM32H7 board, trace/logic analyzer, current-limited motor supply, approved test plan, trained operator.
- **Steps:**
  1. Build the target image with the strict flag set and record compiler/board package versions and SHA-256 hashes.
  2. Flash the board with motors on a current-limited supply and payload actuator rail physically isolated; capture boot log and checksum verification.
  3. Run the 8-task cyclic executive for at least 10^6 base ticks and measure jitter, WCET and deadline misses per task.
  4. Inject a missed deadline, frozen task and corrupted configuration image; verify watchdog service and safe output state within 200 ms.
- **Pass criteria:** Target build is warning-free; all tasks meet deadlines within measured WCET; maximum jitter is recorded and within budget; watchdog and safe state engage within 200 ms; corrupted images are rejected at boot.
- **Abort criteria:** Any unintended motor or payload-rail energization; a missed hard safety deadline; watchdog or safe state later than 200 ms; corrupted configuration or image accepted.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## HIL-02 — Placement gate firmware versus host-mirror co-simulation on HIL fixture

- **Category:** HIL
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-PAY-002; SYS-PAY-003; SYS-PAY-004; SWR-PAY-001; SWR-PAY-002; SWR-PAY-003; SAF-002; SAF-003; SAF-004
- **Preconditions:** HIL fixture with simulated latch/cell loads, current/voltage sensing, cell-presence feedback, physical safe/arm interlock and emergency stop; P8 mirror available; trained operator.
- **Steps:**
  1. Run PG1 nominal release, latch-out, same-cell re-arm denial and alternate-cell release while measuring cell voltage/current and pulse duration.
  2. Run PG2-PG4 negative matrices including every release interlock, arm/site guard, expired/stale approval and driver fault; confirm zero actuator energy.
  3. Run PG5-PG6 confirmation timeout, wrong-cell feedback, fault lock, service reset and eight-cell one-hot exhaustion.
  4. Compare C firmware transitions and outputs with the P8 host mirror for every case.
- **Pass criteria:** 62/62 gate cases match the host mirror; pulse is one-hot and <= 1.0 s, <= 0.5 A, <= 5 V; every negative, expiry, tamper or fault case has zero actuator energy; latch-out and service reset behave as specified.
- **Abort criteria:** Two cells energized at once; any release on a negative, expired, stale or tampered case; pulse beyond electrical limits; divergence between firmware and mirror.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## HIL-03 — MCU-SoC SPI IPC, heartbeat and loss-of-SoC safe fallback

- **Category:** HIL
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-AVN-001; SYS-AUT-006; SWR-ARC-001; SWR-ARC-002; SWR-COM-002; SAF-008
- **Preconditions:** MCU board linked over SPI to hardware SoC or SPI emulator, protocol analyzer, motor load, payload rail isolated, fault-injection script.
- **Steps:**
  1. Run valid IPC frames and verify packing, CRC, sequence, advisory/telemetry rates and heartbeat edges.
  2. Inject corrupt CRC, wrong sequence, replay, stale timestamp, stalled heartbeat and SPI busy/stuck conditions.
  3. Drop or freeze the SoC during arming, motion and placement readiness; record motor disable, lock state and release-rail state.
  4. Confirm SoC-originated commands cannot directly energize motors outside limits or the payload rail.
- **Pass criteria:** Valid frames accepted and faults rejected; SoC loss produces safe stop and payload lock within the watchdog budget; no SoC command bypasses the MCU or placement gate.
- **Abort criteria:** SoC commands motor beyond limits or energizes the release rail; lost heartbeat leaves actuators active; corrupted frame accepted.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## HIL-04 — Operator station, authority manager and link manager HIL campaign

- **Category:** HIL
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-COM-001; SYS-COM-002; SYS-AUT-006; SYS-OPS-002; SWR-AUT-003; SWR-AUT-004; SWR-COM-001; SWR-COM-002; SWR-OPS-001; SAF-006; SAF-016
- **Preconditions:** Operator terminal, HIL-compatible flight/control electronics or RF/network emulator, authenticated test keys, fault/latency injection tool, trained operator.
- **Steps:**
  1. Run two-step HITL approval, countdown expiry, HOTL allowlist with all conditions, authority transfer/reclaim and invalid transfer.
  2. Measure action counts and response times for approval, HOLD, RTH and E-STOP.
  3. Inject link loss > 10 s, low energy, localization loss, replay/stale/unauthorized frames and tamper alerts.
  4. Verify failsafe action, zero releases during failsafe, locks closed and operator alarm/log display.
- **Pass criteria:** All authority/failsafe cases satisfy requirements; approval <= 2 actions and <= 5 s; HOLD/RTH/E-STOP <= 2 actions and <= 3 s; link loss failsafe within 10 s; zero releases during failsafe; authenticated frames only.
- **Abort criteria:** Unapproved or stale-approved release; gate bypass; replay accepted; failsafe not entered; operator cannot stop or loses safety-critical alarm.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## HIL-05 — Tamper, emergency-stop, watchdog and logging hardware response

- **Category:** HIL
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-COM-003; SYS-OPS-001; SYS-PWR-004; SWR-ARC-004; SWR-COM-003; SWR-PWR-003; SWR-OPS-002; SAF-009; SAF-015; SAF-017
- **Preconditions:** HIL rig with tamper switch, E-stop, brownout supply, hardware key-storage model or test secure element, protected release rail, non-destructive test fixture, log capture host.
- **Steps:**
  1. Trigger E-stop while motors are active and measure motor-power cutoff latency and lock state.
  2. Trigger tamper/seal intrusion in safe, armed and pulse states; verify non-destructive key zeroization, safe lock and service-reset requirement.
  3. Inject brownout and watchdog fault; verify actuators stop, locks stay closed and critical logs persist.
  4. Export logs and tamper events; verify UTC timestamps, IDs, configuration hash and event visibility.
- **Pass criteria:** E-stop motor cutoff <= 200 ms; tamper safe lock and key zeroization <= 1 s with no destructive action; payload remains locked; service reset required; logs preserved and exportable.
- **Abort criteria:** Destructive or energetic response; keys retained after tamper; release actuation; reset without authorized service; critical log loss.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## BENCH-01 — Hexapod envelope, mass, static stability and nominal-speed bench characterization

- **Category:** BENCH
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-MEC-001; SYS-MEC-002; SYS-MEC-003; SWR-CTL-001; SAF-021
- **Preconditions:** Assembled robot with full payload, calibrated scale/tape, level walking rig or treadmill, motion-capture or joint encoders, safety tether, trained operator.
- **Steps:**
  1. Measure stowed envelope (<= 300 x 250 x 180 mm), ground clearance (>= 40 mm) and total/payload mass (1.0-2.0 kg, payload 20-30 %).
  2. Run tripod and adaptive gait on level rig; measure foot positions and compute static margin.
  3. Measure forward speed over a marked course and verify >= 0.3 m/s nominal within 0.6 m/s configured maximum.
  4. Inspect fastener positive locking and structural integrity after the run.
- **Pass criteria:** Dimensions and mass within limits; payload fraction 20-30 %; static margin >= 30 mm with >= 3 stance legs; nominal speed >= 0.3 m/s; no loose fastener or damage.
- **Abort criteria:** Dimension/mass outside limits; static margin below 30 mm; speed below 0.3 m/s; instability, fall or structural damage.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## BENCH-02 — 18-joint actuator torque, position, velocity, current and thermal envelope

- **Category:** BENCH
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-MEC-002; SYS-MEC-003; SYS-AVN-001; SWR-CTL-002; SWR-CTL-004; SAF-019
- **Preconditions:** Assembled robot on test stand, joint torque/current instrumentation, thermal probes, current-limited supply, fault-injection controller.
- **Steps:**
  1. Sweep each of the 18 joints across position, velocity and current limits; record tracking error and saturation.
  2. Apply peak slope/step loads and measure joint torque/temperature against actuator ratings and OA-05 margin.
  3. Inject motor stall, encoder fault, over-current and over-temperature; verify fault isolation and safe disable/brake.
  4. Verify positive-locked fasteners and structural mounting after peak load.
- **Pass criteria:** All joints respect position/velocity/current/temperature limits; measured torque within selected actuator rating; faults isolate and reach safe state; no structural loosening or overheating.
- **Abort criteria:** Actuator over-temperature or saturation causing loss of control; fault not isolated; unsafe motion; structural failure or loose fasteners.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## BENCH-03 — Terrain traversal: 20-degree slope, 100 mm step, 120 mm gap and 250 mm passage

- **Category:** BENCH
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-MEC-001; SYS-MEC-003; SYS-AUT-002; SWR-CTL-001; SWR-CTL-003; SAF-021
- **Preconditions:** Assembled robot with full payload, adjustable 20-degree slope, 100 mm step, 120 mm gap and 250 mm narrow passage fixtures, safety tether and fall protection.
- **Steps:**
  1. Traverse 20-degree slope using the adapted 40 mm stride and record stability margin, speed and slip.
  2. Traverse the 100 mm step within 3 s, the 120 mm gap and the 250 mm narrow passage.
  3. Inject foot slip and a single stuck leg; measure detection, recovery or safe-stop time and payload lock state.
  4. Inspect structure, fasteners and payload retention after each traversal.
- **Pass criteria:** Slope and obstacle traversals complete without fall; step <= 3 s; static stability maintained with >= 3 stance legs; slip/stuck detection and recovery or safe stop <= 2 s; payload locked.
- **Abort criteria:** Fall, tip-over, loss of stance legs, unrecovered slip/stuck over 2 s, release command or structural damage.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## BENCH-04 — Payload retention under 10 g rms vibration and 30 g shock

- **Category:** BENCH
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-MEC-004; SYS-MEC-005; SYS-PAY-001; SWR-PAY-001; SWR-STR-001; SAF-004; SAF-019
- **Preconditions:** Shaker/shock table with calibrated accelerometers, full payload cassette instrumented with cell-presence sensors, fixture, post-test inspection tools.
- **Steps:**
  1. Mount cassette in three axes and apply 10 g rms vibration profile per approved procedure.
  2. Apply 30 g shock pulses in three axes with payload cells loaded and latch normally closed.
  3. Continuously monitor cell-presence, latch state and actuator rail (rail isolated/off).
  4. Inspect latch, springs, fasteners, circuit board and cells for wear or displacement.
- **Pass criteria:** No cell release or displacement; cell-presence states unchanged; latch and fasteners intact; no cracking or loose hardware; retention safety factor confirmed by measurement within host analysis assumptions.
- **Abort criteria:** Any cell release or displacement; latch deformation; cracked structure; loose fastener; unintended actuator energization.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## BENCH-05 — Release, inverted orientation, recoil and 100-cycle endurance bench test

- **Category:** BENCH
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-MEC-005; SYS-MEC-006; SYS-PAY-003; SYS-PAY-004; SWR-PAY-001; SWR-PAY-003; SAF-004; SAF-005; SAF-019
- **Preconditions:** Assembled payload cassette and robot on multi-orientation fixture, high-speed camera or optical timing, force/impulse measurement, safe/arm interlock, cell-presence sensors, blunt test markers, trained operator.
- **Steps:**
  1. Energize one cell at a time through the guarded gate; measure pulse voltage/current/duration and verify one-hot actuation.
  2. Release in horizontal, inverted (upside-down) and downward-assist orientations; measure exit speed, exit time (<= 2 s confirmation) and body recoil (<= 0.05 m/s).
  3. Run 100 consecutive release cycles across all eight cells with re-arm/service reset as specified; track cell count, latch-out and confirmation failures.
  4. Inspect markers for mass, blunt geometry, high visibility, >= 200 mm placed height and hand-tool recoverability.
- **Pass criteria:** One-hot pulse per release; exit/confirmation within 2 s; recoil within 0.05 m/s; 100 cycles without failure of latch, spring, solenoid or sensors; markers non-hazardous, visible and recoverable with one simple hand tool.
- **Abort criteria:** Multi-cell energization; uncommanded release; exit/confirmation over 2 s; recoil over limit; latch, spring or sensor failure during cycling; energetic/destructive debris or non-recoverable marker.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## BENCH-06 — Battery, BMS protections, charge/discharge windows and fault injection

- **Category:** BENCH
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-PWR-001; SYS-PWR-002; SYS-PWR-003; SYS-PWR-004; SWR-PWR-001; SWR-PWR-002; SWR-PWR-003; SAF-012
- **Preconditions:** Selected 6S1P pack and BMS, programmable charger/load, environmental chamber for temperature limits, fault-injection harness, fire-resistant test enclosure and qualified battery test operator.
- **Steps:**
  1. Measure pack capacity, internal resistance and mode loads against the P4 budget; measure mission energy and reserve.
  2. Exercise overcharge, over-discharge, overcurrent, short-circuit, over-temperature and under-temperature protections, hardware comparator, fuse, contactor and precharge.
  3. Verify charge inhibit outside 0-45 C and discharge inhibit outside -20 to +55 C; test proposed ECR-0001 boundary separately.
  4. Inject loss of BMS telemetry, contactor failure and brownout; verify locks closed, actuators safe and log saved.
- **Pass criteria:** All protections trip within specified limits; charge/discharge windows enforced; 20 % energy margin and mission endurance confirmed; brownout/fault keeps payload locks closed and enters safe state.
- **Abort criteria:** Protection fails to trip; cell outside safe temperature/voltage/current limits; uncommanded release; lock opens on power loss; smoke, venting or thermal runaway.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## BENCH-07 — Sensor suite characterization: IMU, odometry, VIO, LiDAR/ToF, GNSS, foot force and timing

- **Category:** BENCH
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-AUT-001; SYS-AUT-003; SYS-AVN-001; SYS-AVN-003; SWR-EST-001; SWR-EST-002; SWR-EST-003; SAF-023
- **Preconditions:** Sensor suite mounted on robot/bench, calibrated targets, motion table or hand-carried trajectory, GNSS simulator/spoofer in shielded setup, timing analyzer, reference motion capture.
- **Steps:**
  1. Characterize noise, bias, scale, field of view, range accuracy, latency and timestamp synchronization for each sensor.
  2. Run VIO/LiDAR/ToF/leg-odometry fusion on a mapped loop and measure relative drift and loop-closure error against reference truth.
  3. Inject GNSS spoofing, dropout, stale pose and single-sensor loss; verify rejection/failsafe and flag validity.
  4. Verify obstacle/person detection range, bearing and clearance output against measured targets.
- **Pass criteria:** Measured sensor performance supports the P6 model assumptions or deviations are recorded and fed back; timing synchronized; spoof/dropout rejected; stale/invalid pose inhibits motion and placement.
- **Abort criteria:** Undetected stale/spoofed pose accepted as valid; timing error breaking fusion; obstacle outside 0.1-3.0 m missed without failsafe.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## BENCH-08 — Safety response latency: obstacle stop, E-stop, watchdog, tamper and bay/seal inhibit

- **Category:** BENCH
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-AUT-003; SYS-OPS-001; SYS-COM-003; SYS-AVN-001; SWR-CTL-004; SWR-EST-003; SWR-ENV-001; SAF-007; SAF-009; SAF-010; SAF-015
- **Preconditions:** Assembled robot on motion rig with instrumented motor lines, target/person surrogate, E-stop, tamper switch, bay/seal sensor, high-speed timing, safe barriers.
- **Steps:**
  1. Present obstacles/person surrogates at 0.10-3.0 m while moving; measure stop/avoid clearance and e-stop command latency.
  2. Press hardware E-stop and trigger watchdog fault; measure motor power cutoff (<= 200 ms) and payload lock state.
  3. Trigger tamper and bay/seal-open; measure zeroization/safe lock (<= 1 s), placement inhibit and alarm.
  4. Repeat each case over multiple cycles and record worst-case latency with uncertainty.
- **Pass criteria:** Obstacle clearance >= 0.20 m and e-stop command at <= 0.15 m; motor cutoff and watchdog lock <= 200 ms; tamper zeroization/safe lock <= 1 s; open bay/seal inhibits mission; all events logged.
- **Abort criteria:** Any collision with person surrogate; cutoff/lock/tamper response over limit; release actuation; missing inhibit or log.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## ENV-01 — Operating and storage temperature: -20 to +55 C operating, -30 to +70 C storage

- **Category:** ENVIRONMENTAL
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-ENV-001; SYS-PWR-002; SYS-PWR-003; SWR-ENV-001; SWR-PWR-001; SAF-012; SAF-018
- **Preconditions:** Thermal chamber covering -30 to +70 C, instrumented robot with selected pack/BMS and heaters, payload cassette, thermocouples, fire safety provisions, approved test procedure.
- **Steps:**
  1. Stabilize robot at -20 C and run cold-start/preheat then a representative mission segment; record internal/battery temperatures and energy.
  2. Stabilize at +55 C and run representative mission segments including high/nominal/eco modes; verify thermal derating/cutoff per proposed ECR-0001 boundary.
  3. Soak non-operating at -30 C and +70 C; return to room temperature and perform functional self-test.
  4. Inspect cells, seals, PCB, actuators and structure after thermal cycling.
- **Pass criteria:** Robot operates within -20 to +55 C limits; battery/cell temperatures remain within approved thresholds; preheat and derating behave as specified; storage soak causes no damage; function preserved after return to ambient.
- **Abort criteria:** Battery outside approved temperature limit; thermal runaway, venting or smoke; safety function loss; release actuation; seal or structural damage.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## ENV-02 — Humidity 95 % non-condensing, rain and light-level operation

- **Category:** ENVIRONMENTAL
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-ENV-001; SYS-ENV-002; SYS-ENV-003; SWR-ENV-001; SAF-018
- **Preconditions:** Humidity/rain chamber, functioning robot with full payload, lighting control for dusk/low-light, marker visibility measurement, approved procedure.
- **Steps:**
  1. Soak at 95 % non-condensing humidity and run functional cycles.
  2. Apply rain exposure per MIL-STD-810H-style procedure while operating and while parked.
  3. Operate in low-light/dusk conditions and verify status/navigation lights, high-visibility markers and camera/ToF illumination.
  4. Inspect seals, connectors, electronics and markers for ingress or degradation.
- **Pass criteria:** No water ingress affecting safety or function; humidity/rain operation completes; markers remain visible and recoverable in low light; no corrosion or seal failure.
- **Abort criteria:** Ingress causing electrical fault or safety degradation; failed seal; marker not visible/recoverable; release actuation.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## ENV-03 — Salt fog and sand/dust exposure

- **Category:** ENVIRONMENTAL
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-ENV-002; SYS-AVN-002; SYS-AVN-003; SWR-AVN-001; SWR-ENV-001; SAF-018; SAF-022
- **Preconditions:** Salt-fog and sand/dust chambers, functioning robot, corrosion inspection tools, post-exposure functional rig, approved procedure.
- **Steps:**
  1. Expose robot to salt fog per MIL-STD-810H-style method 509.7 procedure.
  2. Expose to sand/dust per applicable method with moving joints and closed payload bay.
  3. Clean/inspect per procedure and perform functional and safety checks.
  4. Document corrosion, seal condition, bearing wear and connector integrity.
- **Pass criteria:** No safety-affecting corrosion or seal breach; joints, connectors and payload bay function; safety functions and placement inhibit behave correctly.
- **Abort criteria:** Seal breach, connector corrosion causing fault, joint seizure, safety function degradation or release actuation.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## ENV-04 — IP67 dust-tight and water immersion (1 m, 30 min) per IEC 60529

- **Category:** ENVIRONMENTAL
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-ENV-001; SYS-ENV-002; SYS-AVN-003; SWR-ENV-001; SWR-STR-001; SAF-018
- **Preconditions:** Dust and immersion test chambers per IEC 60529, robot with payload bay closed, helium leak or dye inspection, post-test functional rig.
- **Steps:**
  1. Perform dust-tightness test with talc/dust per IEC 60529 first digit 6.
  2. Immerse robot to 1 m for 30 min with payload bay closed per second digit 7.
  3. Inspect interior for dust/water ingress and perform full functional/safety test.
  4. Verify seal reusable after opening/closing for payload servicing.
- **Pass criteria:** No dust or water ingress into enclosure; all functions and safety inhibits pass after immersion; seals reusable.
- **Abort criteria:** Ingress detected; electrical fault or degraded insulation; safety function loss; seal damage preventing reuse.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## EMC-01 — Conducted and radiated emissions (MIL-STD-461-style CE102 and RE102)

- **Category:** EMC
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-AVN-002; SYS-ENV-002; SWR-AVN-001; SWR-COM-001; SAF-022
- **Preconditions:** Accredited EMC chamber or shielded room, LISN/current probe, calibrated antennas and receivers, robot operating all modes, safe non-releasing EMC test mode, approved test plan and tailored limits.
- **Steps:**
  1. Configure robot in safe non-releasing EMC test mode with payload rail monitored and isolated from release actuation.
  2. Measure conducted emissions (CE102-style) on power leads over the tailored frequency range.
  3. Measure radiated emissions (RE102-style) over the tailored frequency range in all operating modes.
  4. Compare results with P2/P10 tailored limits; record environmental uncertainty and any exceedance.
- **Pass criteria:** Emissions within tailored limits or exceedances documented with corrective actions; EMC test mode never releases payload or commands unsafe motion; measurements recorded with facility and calibration data.
- **Abort criteria:** EMC test mode permits release or unsafe actuation; test setup compromises safety; chamber/calibration invalid; data not traceable.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## EMC-02 — Conducted susceptibility: cable injection and damped sinusoidal transients (CS114/CS116)

- **Category:** EMC
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-AVN-002; SYS-ENV-002; SYS-COM-001; SWR-AVN-001; SWR-COM-001; SAF-022
- **Preconditions:** EMC facility with injection probes/clamps and transient generator, robot operating, safety/E-stop monitoring, safe non-releasing EMC test mode, approved test plan.
- **Steps:**
  1. Apply swept cable injection (CS114-style) to power and signal harnesses at tailored levels while robot operates and payload rail is monitored.
  2. Apply damped sinusoidal transients (CS116-style) to cables and connectors.
  3. Monitor safety functions, motor commands, E-stop, telemetry and payload rail throughout.
  4. After each exposure verify normal function and log any upset or recovery time.
- **Pass criteria:** No unintended release, unsafe motor command or loss of safety function; any upset is self-recovering or leads to safe state and is recorded against tailored criteria.
- **Abort criteria:** Unintended release; unsafe actuation; loss of E-stop/watchdog/safety function; non-recoverable fault or damaged hardware.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## EMC-03 — Radiated susceptibility and safety-function immunity (RS103-style) with release-rail monitoring

- **Category:** EMC
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-AVN-002; SYS-AVN-003; SYS-COM-001; SYS-COM-002; SWR-AVN-001; SWR-COM-001; SAF-014; SAF-022
- **Preconditions:** EMC anechoic chamber with antennas, calibrated field probes, robot operating in safe non-releasing test mode, safety/E-stop and payload-rail monitoring, approved test plan.
- **Steps:**
  1. Expose robot to radiated fields (RS103-style) over the tailored frequency/field range in representative operating modes.
  2. Monitor motors, safety controller, E-stop, watchdog, telemetry, operator link and payload rail continuously.
  3. Inject radiated fields during arming and RELEASE_READY setup with release rail isolated via approved safe test mode.
  4. Verify recovery and log any upset, plus record field calibration and facility details.
- **Pass criteria:** No safety function degradation, unintended motor command or payload release under radiated field; any transient upset results in safe state and is recorded.
- **Abort criteria:** Release actuation; unsafe motor command; loss of safety/watchdog/E-stop function; unrecoverable fault or damage.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## DROP-01 — 0.5 m drop onto rigid surface: six orientations, ten consecutive cycles

- **Category:** DROP
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-MEC-004; SYS-ENV-002; SWR-STR-001; SAF-019
- **Preconditions:** Drop tower or guided drop fixture with rigid steel plate, 0.5 m calibrated height, six-orientation fixture, full payload, post-drop inspection and functional test rig.
- **Steps:**
  1. Verify drop height 0.5 m and rigid surface condition; record robot mass and payload configuration.
  2. Drop robot in each of six orientations for ten consecutive cycles per approved matrix.
  3. After each orientation inspect for loose fasteners, cracks, payload release and injury-causing debris.
  4. Perform full functional, safety and payload-release self-test after the drop campaign.
- **Pass criteria:** No loss of function; no loose fasteners; no release or cell displacement; no injury-causing debris; all safety functions and payload gate checks pass after all 60 drops.
- **Abort criteria:** Structural failure; loose critical fastener; payload release or cell ejection; sharp/injury-causing debris; safety function loss.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## DROP-02 — 30 g shock and 10 g rms vibration structural and payload qualification

- **Category:** DROP
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-MEC-004; SYS-MEC-005; SYS-ENV-002; SWR-STR-001; SAF-019
- **Preconditions:** Shock and vibration facility with calibrated accelerometers and control system, robot and full payload, safety enclosure, pre/post inspection and functional test rig.
- **Steps:**
  1. Perform pre-test inspection, mass check and baseline function/safety test.
  2. Apply 30 g shock pulses in three orthogonal axes per approved profile.
  3. Apply 10 g rms vibration in three axes per MIL-STD-810H-style procedure.
  4. Perform post-test structural, fastener torque, payload retention and functional/safety inspection.
- **Pass criteria:** No cracks, loose fasteners, cell displacement or release; all safety and placement functions pass; retained torque and structural integrity within specification.
- **Abort criteria:** Structural crack or failure; loose fastener; payload release/displacement; safety function loss; damaged payload cells.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## FIELD-01 — GNSS-denied mapped 20 x 20 m localization, SLAM and spoof/dropout failsafe

- **Category:** FIELD
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-AUT-001; SYS-AUT-004; SWR-EST-001; SWR-EST-002; SWR-AUT-002; SAF-023
- **Preconditions:** Mapped 20 x 20 m outdoor/field test area with surveyed landmarks and ground truth, GNSS-denied configuration, GNSS simulator or controlled denial, safety observer, tether/geofence, approved field plan and permits.
- **Steps:**
  1. Survey and map the 20 x 20 m area and establish ground-truth measurement.
  2. Run mapped-loop missions with GNSS disabled and measure relative drift against path length and loop-closure error.
  3. Inject GNSS spoofing/dropout during a mission and verify rejection, localization-loss detection and failsafe.
  4. Compare field results with P6 host simulation assumptions and record environmental conditions.
- **Pass criteria:** Relative drift <= 2 % of path length; loop-closure error <= 0.10 m; spoofed GNSS not accepted as valid pose; dropout triggers safe stop and placement inhibit; no unsafe motion.
- **Abort criteria:** Drift/closure exceeds limits; spoofed pose used for navigation or placement; loss of localization without failsafe; safety observer intervention due to unsafe motion.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## FIELD-02 — Obstacle and person safety with real people and obstacle course

- **Category:** FIELD
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-AUT-003; SYS-MEC-003; SWR-EST-003; SWR-CTL-003; SAF-010; SAF-021
- **Preconditions:** Approved field obstacle/person safety course, trained safety observer with independent E-stop, soft obstacles, consenting test participants in controlled lanes, ground truth distance measurement, weather within operating limits.
- **Steps:**
  1. Run static and crossing-obstacle scenarios with measured clearance (>= 0.20 m).
  2. Run close-range person scenarios with surrogate/participant at >= 0.15 m approach and measure e-stop command and stopping distance.
  3. Inject sensor occlusion/perception loss and verify safe stop.
  4. Escalate to slope/rough terrain with slip and stuck-leg faults; verify recovery/safe stop <= 2 s with payload locked.
- **Pass criteria:** Clearance >= 0.20 m while moving; e-stop commanded within 0.15 m; perception loss -> safe stop; slip/stuck recovery or safe stop <= 2 s; no contact with any person; payload locked.
- **Abort criteria:** Any contact with a person; clearance violation; missed e-stop; loss of stability; release command or unsafe motion.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## FIELD-03 — End-to-end 8-site mission with HITL approval, geofence, placement and recovery

- **Category:** FIELD
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-AUT-004; SYS-AUT-005; SYS-PAY-001; SYS-PAY-002; SYS-PAY-003; SYS-MEC-006; SWR-AUT-001; SWR-AUT-003; SWR-AUT-004; SWR-PAY-001; SWR-PAY-002; SWR-PAY-003; SAF-002; SAF-011; SAF-016
- **Preconditions:** Approved surveyed field site with geofence and no-go zones, versioned site list, operator station, full 8-marker payload, safety observer with E-stop, recovery tools, permits and weather within limits.
- **Steps:**
  1. Load and validate mission, site list, geofence/no-go zones and payload plan; verify pre-mission self-test.
  2. Execute route with HITL two-step approval at each site; attempt an expired approval and a rejected site to verify default-deny.
  3. Verify each release places exactly one visible marker at the surveyed site with unique ID, logs approval/placement and reports payload count/lock.
  4. Complete mission, return home, then recover all markers by hand with a simple tool and verify condition.
- **Pass criteria:** 8/8 approved placements at validated sites; zero releases on rejected/expired/unapproved cases; geofence respected; every placement logged with geolocation, marker ID, operator ID and approval; all markers visible, non-hazardous and recoverable.
- **Abort criteria:** Any unapproved or out-of-geofence release; more than one marker per release; missing log entry; hazard or injury-causing marker; geofence breach.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## FIELD-04 — Open-field link range, latency, telemetry, duty/EIRP and spectrum compliance

- **Category:** FIELD
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-COM-001; SYS-COM-002; SYS-COM-004; SWR-COM-001; SWR-COM-002; SWR-COM-004; SAF-014; SAF-020
- **Preconditions:** Licensed/approved field range, calibrated RF power meter/spectrum analyzer, link-quality logger, operator station, approved radio configuration and regulatory documentation.
- **Steps:**
  1. Measure conducted/radiated EIRP and hopping channel occupancy; verify duty cycle within approved limits.
  2. Run open-field range tests up to and beyond 500 m design target while logging RSSI, packet loss, latency and telemetry interval.
  3. Inject replay/stale/unauthorized/tampered frames and verify rejection and logging.
  4. Verify command acknowledgement <= 500 ms, telemetry <= 0.5 s and failsafe at > 10 s link loss.
- **Pass criteria:** EIRP and duty within approved limits; range target measured and recorded; acknowledgement <= 500 ms; telemetry <= 0.5 s; unauthorized/replayed frames rejected; link-loss failsafe verified.
- **Abort criteria:** EIRP/duty outside approval; latency/telemetry interval breach; replayed/unauthorized command accepted; failsafe not entered; unsafe behavior on link loss.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## FIELD-05 — Dust, rain, low-light field mission, marker visibility and recovery trial

- **Category:** FIELD
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-ENV-001; SYS-ENV-003; SYS-MEC-006; SYS-COM-004; SWR-ENV-001; SWR-STR-001; SAF-005; SAF-018; SAF-020
- **Preconditions:** Approved outdoor field area under representative light/weather conditions (within safety limits), full payload, visibility/color/retro-reflectivity measurement, recovery tools and operator trial protocol.
- **Steps:**
  1. Operate a representative mission segment in low-light/dusk and dusty or light-rain conditions within approved safety limits.
  2. Verify visible status/navigation lights and high-visibility markers at the specified viewing distances.
  3. Measure placed-marker height (>= 200 mm), visibility, blunt geometry and hand-tool recoverability.
  4. Conduct operator recovery timing trial and post-mission inspection for ingress, damage or loose parts.
- **Pass criteria:** Mission functions in permitted conditions; markers remain visible and >= 200 mm above ground; all markers recoverable by hand with one simple tool within recovery budget; no hazard or safety degradation.
- **Abort criteria:** Marker not visible or unrecoverable; hazard/sharp geometry; safety function degradation; ingress or damage; release command outside approved gate.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED

## FIELD-06 — 45-90 min mission endurance, 72 h robot standby and 30-day sensor-node standby

- **Category:** FIELD
- **Status:** NOT_EXECUTED
- **Evidence level:** T (planned; NOT_EXECUTED)
- **Requirements:** SYS-PWR-001; SYS-PWR-002; SYS-OPS-004; SYS-OPS-006; SWR-ARC-004; SWR-PWR-001; SWR-PWR-002; SWR-OPS-004; SAF-001; SAF-017
- **Preconditions:** Full robot and payload, charged pack, calibrated power/energy logger, 72 h standby test area, sensor-node samples, wake/scheduler test setup, 30-day accelerated or long-duration test plan, safety monitoring.
- **Steps:**
  1. Run representative 45 min and 90 min active missions with full payload; measure energy used and remaining reserve (>= 20 %).
  2. Hold robot in low-power standby for 72 h with scheduled/radio wake checks and log energy.
  3. Test sensor-node standby for 30 days or approved accelerated equivalent; verify wake/telemetry and standby budget.
  4. Verify mission logs export and boundary scan of final build artifacts remains clean.
- **Pass criteria:** 45 min mission complete with >= 20 % reserve; 90 min target completed or gap recorded; robot standby >= 72 h with wake verified; sensor node >= 30 days standby or accelerated evidence with limitations; logs exportable; boundary clean.
- **Abort criteria:** Mission ends before 45 min or reserve below 20 %; standby wake failure; sensor-node standby below 30 days without accepted gap; log loss; boundary violation.
- **Execution record:** date: ______; facility: ______; article serial: ______; operator: ______; procedure revision: ______; raw-data SHA-256: ______; result: NOT_EXECUTED
