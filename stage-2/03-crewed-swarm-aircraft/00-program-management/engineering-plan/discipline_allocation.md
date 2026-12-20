# Engineering Discipline Allocation

- **Baseline:** P2 (2026-12-20)
- **Purpose:** Fix where each requested engineering discipline and output lives in the V-model so nothing is duplicated or silently dropped.

| Discipline / output | Phase and directory | Planned artefact |
| :--- | :--- | :--- |
| CONOPS, SYS/SWR/SAF, ADRs, traceability | P1 / `01-requirements` | Requirement documents and matrix |
| System, airframe, power, avionics, software, crew-station and payload architecture; ICD; state machines; EMC matrix; standards baseline; budgets; DFM/DFA plan; PDR | P2 / `02-architecture` | Architecture baseline and PDR checklist |
| Aerodynamics, performance, stability/control derivatives, loads, structures, mass/CG, CAD-as-code/STL, CNC cut dimensions, BOM/material list, print profiles, tolerance, DFM/DFA | P3 / `03-flight-dynamics-and-aerodynamics` | Aero/structural/CAD/manufacturing baseline |
| Engine cycle and internals (compressor, combustor, turbine, nozzle stations), ISG, fuel system, electrical generation/distribution (270 V/28 V), converters/inverters, amplifiers, thermal management, environmental envelope | P4 / `04-propulsion-power-and-environment` | Propulsion/power/thermal baseline |
| Sensor selection and operating states, embedded C11 flight-critical software, C++/Python services, IPC, PCB design intent (KiCad/Altium-class), host tests, static analysis, coverage | P5 / `05-sensors-and-embedded-software` | Embedded/avionics/software baseline |
| Estimation, Kalman/complementary filters, differential-equation models, hysteresis curves, sensor fusion, navigation integrity, terrain awareness, DAA, raw-data fusion, AESA civil modes | P6 / `06-estimation-and-sensor-fusion` | Estimation and sensor-fusion baseline |
| Fly-by-wire control laws, stability margins, envelope protection, autopilot modes, mode transitions, crew takeover, MATLAB/Simulink-compatible models | P7 / `07-guidance-navigation-control` | GNC/FBW baseline |
| Swarm protocol and formation management, mission autonomy, datalink, crew-station HMI, cockpit layout and reach, payload gate, anti-tamper/secure-boot reference, SBOM | P8 / `08-mission-autonomy-and-crew-station` | Mission/swarm/HMI/payload baseline |
| MIL/SIL/digital twin, Monte Carlo, HIL/bench/environmental/EMC/drop/Iron Bird/flight test cards, procedures, requirement coverage | P9 / `09-verification-and-validation` | Verification and validation baseline |
| FMEA/FTA, STRIDE, safety case, compliance roadmap, release checklist/manifest | P10 / `10-safety-and-security` | Safety/security/compliance baseline |
| Traceability audit, SBOM, secure-update verifier, SIL bridge, boundary audit | P11 / `13-assurance-hardening` | Assurance-hardening package |
| Campaign dossiers, toolchain/qualification plan, security roadmap, regulatory tracker, readiness gates | P12 / `14-external-validation-readiness` | External-validation readiness package |

## Tool honesty

| Requested tool | Availability | Handling |
| :--- | :--- | :--- |
| Python, C/C++ (GCC), MATLAB-compatible `.m` (Octave), Make, pytest, mypy, ruff | Reference host | Executed where a phase requires them |
| KiCad / Altium Designer / Proteus | Not installed | Design intent and netlist-style artefacts are produced; EDA execution is an external action |
| AutoCAD / SolidWorks | Not installed | CAD-as-code and drawing artefacts are produced; native CAD release is an external action |
| MATLAB/Simulink native | Not installed | MATLAB-compatible `.m` scripts in Octave, or Python reference models; native execution is an external action |
| ARM cross-toolchain / STM32Cube | Not installed | Target build marked `BLOCKED_NOT_EXECUTED`; host reference build only |
| CNC machining, 3D printing, composite layup | No machine access | Process plans, tolerances and drawings only; fabrication is an external action |
| Environmental / EMC chamber, HIL, Iron Bird, flight test | Not available | Planned in P12 and marked `NOT_EXECUTED` |

Missing tools are limitations, never substituted claims.
