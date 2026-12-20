# Metal Parts Specification

- **Status:** Reference specification only - **NOT RELEASED FOR PRODUCTION**.
- CNC cut dimensions, tolerances and material callouts are preliminary and must be verified against P3 CAD and supplier capability.

## Material summary

| Material | Parts | Process | Notes |
| :--- | :--- | :--- | :--- |
| AL7075_T6 | 8 | 3/5-axis CNC milling | Anodise per drawing; isolate from CFRP |
| TITANIUM_6AL4V | 10 | 5-axis CNC / forming | Passivate; no cadmium |
| STEEL_300M | 6 | Forging + machining | Shot-peen; corrosion-protective finish |

## CNC reference dimensions

| Part | Material | Qty | Reference dimension (mm) | Tolerance |
| :--- | :--- | :--- | :--- | :--- |
| Fuselage frame | AL7075_T6 | 16 | see P3 drawing | +/-0.05 general; +/-0.02 interface |
| Keel beam | TITANIUM_6AL4V | 1 | see P3 drawing | +/-0.05 general; +/-0.02 interface |
| Payload rack rail | AL7075_T6 | 8 | see P3 drawing | +/-0.05 general; +/-0.02 interface |
| Payload gate housing | AL7075_T6 | 1 | see P3 drawing | +/-0.05 general; +/-0.02 interface |
| Payload gate lever | TITANIUM_6AL4V | 2 | see P3 drawing | +/-0.05 general; +/-0.02 interface |
| Main gear strut | STEEL_300M | 2 | see P3 drawing | +/-0.05 general; +/-0.02 interface |
| Nose gear strut | STEEL_300M | 1 | see P3 drawing | +/-0.05 general; +/-0.02 interface |
| Wheel and brake assembly | STEEL_300M | 6 | see P3 drawing | +/-0.05 general; +/-0.02 interface |
| Engine mount | TITANIUM_6AL4V | 2 | see P3 drawing | +/-0.05 general; +/-0.02 interface |
| Canopy frame | TITANIUM_6AL4V | 1 | see P3 drawing | +/-0.05 general; +/-0.02 interface |
| Crew seat frame | AL7075_T6 | 2 | see P3 drawing | +/-0.05 general; +/-0.02 interface |
| Avionics tray | AL7075_T6 | 6 | see P3 drawing | +/-0.05 general; +/-0.02 interface |

## Print profiles

- STL reference parts: **8** definitions / **70** units; watertight=True, manifold=True.
- Polymer print profiles are in `print_profiles.csv`; they are prototype/fit-check only.

## Tolerance stacks

| Stack | Name | Worst case mm | Limit mm | Margin mm | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| TOL-001 | Wing spar-to-fuselage attachment | 0.28 | 0.5 | 0.22 | PASS |
| TOL-002 | Payload cell alignment | 1.1 | 2.0 | 0.9 | PASS |
| TOL-003 | Landing gear axle track | 0.9 | 1.5 | 0.6 | PASS |
| TOL-004 | Control surface hinge line | 0.35 | 0.6 | 0.25 | PASS |
| TOL-005 | Cockpit seat rail | 1.8 | 2.5 | 0.7 | PASS |

## Limitations

No machine shop, CNC program, fixture, first article or material certificate exists. Drawings are reference only and are not released for production.
