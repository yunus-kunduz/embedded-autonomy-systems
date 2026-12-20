# DFM / DFA Plan

- **Baseline:** P2 (2026-12-20)
- **Status:** Preliminary plan; no CAD, process routing, supplier quote or first article exists.

## 1. Manufacturing strategy

- **Pilot-to-production:** engineering unit → pilot batch (10-100) → production. No mass-production claim.
- **Primary structure:** CFRP layup (autoclave or out-of-autoclave) with ply books, NDI and cure records; titanium/steel fittings; 7075-T6 machined parts.
- **Prototype parts:** additive manufacturing (PA-CF/ASA/PETG/TPU) for fit checks only, clearly marked not flight-qualified.
- **Production polymer parts:** SLS/MJF PA12, injection-moulded ASA/POM, compression-moulded silicone/TPU gaskets.
- **CNC:** 3/4/5-axis milling and turning for aluminium and titanium; cut dimensions and tolerances are released in P3 drawings.
- **Fasteners:** positive-lock hardware, torque specifications, witness marks and threadlocker.

## 2. Process tree (concept)

```text
Airframe
├── CFRP detail parts → layup → cure → NDI → trim → drill
├── Metal fittings → CNC → deburr → heat treat → surface finish → inspect
├── Sub-assemblies → jigs → sealant → fasten → torque → check
└── Final assembly → systems install → fuel/electrical test → engine install

Payload system
├── Bay structure → assemble → door rig → lock check
├── Gate assembly → non-pyrotechnic actuator → latch test → safe/arm interlock
└── Cells → serialise → mass check → install → inventory test
```

## 3. DFM rules

- Minimum wall thickness and draft for each process; radii and tool access for CNC; ply-drop rules for CFRP.
- Standard fasteners and inserts; minimise unique part numbers.
- Tolerances only as tight as the function requires; interface control for mating parts.
- Surface treatments per corrosion and galvanic pairing (CFRP/aluminium isolation, titanium interfaces).
- Sealing: gaskets, breather, drain paths and IP67 target.
- Additive parts are not used in flight-primary or safety-critical load paths without qualification.

## 4. DFA rules

- Modular line-replaceable units (LRUs) with keyed connectors and single-tool access.
- One-way assembly and poka-yoke features; no hidden fasteners.
- Access panels for payload, battery, brakes and sensors.
- Left/right distinguishability where relevant.
- Assembly sequence with torque/threadlocker callouts and inspection points.
- Crew-accessible payload safe/arm and inhibit controls are installed and checked as a final assembly item.

## 5. DFM/DFA review checklist

| # | Check | Status |
| :--- | :--- | :--- |
| 1 | Process routed for each part class | PASS (plan) |
| 2 | Materials and finishes specified | PASS (concept) |
| 3 | CNC cut dimensions released | OPEN — P3 drawings |
| 4 | CFRP ply book and NDI plan | OPEN — P3 |
| 5 | Additive parts marked prototype only | PASS |
| 6 | Tolerance stack performed | OPEN — P3 |
| 7 | Fastener and torque standard | PASS (plan) |
| 8 | Galvanic corrosion isolation | PASS (concept) |
| 9 | Sealing and IP67 path | OPEN — P3/P9 |
| 10 | LRU access and connectors | PASS |
| 11 | Assembly sequence and jigs | PASS (concept) |
| 12 | Poka-yoke / one-way assembly | PASS |
| 13 | Supplier qualification plan | OPEN — P12 |
| 14 | First-article inspection plan | PASS (plan) |
| 15 | Lot/serial traceability | PASS (plan) |
| 16 | Cost and tooling estimate | OPEN — P12 |

Summary: 8 PASS, 8 OPEN at concept level. No manufacturing release is claimed.

## 6. Limitations

No machine, tool, printer, layup facility, supplier or first article is available in this environment. All manufacturing outputs are documents and process plans until executed by a qualified shop.
