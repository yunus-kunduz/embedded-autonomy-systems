# Mechanical Architecture (design intent)

- **Baseline:** P2-RevA
- **Status:** Conceptual only. No CAD kernel, FEA or pressure test exists.

## Layout

- **Pressure hull:** cylindrical Al 6061-T6 body, Ø300 mm class, 1.5-2.0 m long, with two domed end caps and O-ring sealed penetrators.
- **Internal frame:** battery tray, electronics stack (main control, power distribution, BMS, safety, sensor interface, comms, thruster interface, logger, leak board), payload bay.
- **External:** two skids/fins, vertical and horizontal thruster ducts, forward sonar window, camera/light ports, lifting eye, ballast/trim.
- **Payload bay:** 5 kg capacity, individual cells, one fail-closed gate driven by a guarded actuator.

## Material trade

| Material | Advantage | Design constraint |
| :--- | :--- | :--- |
| Al 6061-T6 | Light, machinable | Corrosion management |
| Al 6082-T6 | Good mechanical properties | Surface protection |
| Titanium Grade 5 | Strength and corrosion | Cost |
| Stainless 316L | Marine use | Mass, crevice corrosion |
| POM | Easy machining | Creep |
| Acrylic PMMA | Optical clarity | Cracking, fatigue |
| Carbon fibre | Specific strength | Manufacturing, failure analysis |

## Sealing

- Double O-ring grooves on end caps, one O-ring per penetrator, pressure-rated connectors.
- Leak sensors in every dry compartment plus humidity monitoring.
- Hydrostatic test at 1.25 × design pressure before wet operation; the test facility is external.

## Mass and buoyancy interface

Buoyancy, CG/CB and the righting moment are computed in `03-mechanical-and-hydrodynamics/`. Any payload change re-opens the mass/buoyancy/trim analysis.

## Honesty

No CAD drawing, mesh, tolerance stack, manufacturing drawing or hydrostatic test exists. These are P3 external actions.
