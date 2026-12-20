# Terrain Awareness and DAA

- **Status:** Host-reference geometric models; advisory to the crew.
- **Claim:** No certification or airworthiness claim.

## Terrain

| x m | Terrain m | Own altitude m | Clearance m | Status |
| :--- | :--- | :--- | :--- | :--- |
| 0 | 0 | 500.0 | 500.0 | OK |
| 1000 | 50 | 500.0 | 450.0 | OK |
| 2000 | 120 | 500.0 | 380.0 | OK |
| 3000 | 350 | 500.0 | 150.0 | CAUTION |
| 4000 | 420 | 500.0 | 80.0 | WARNING |
| 5000 | 460 | 500.0 | 40.0 | WARNING |

Minimum clearance **40.0 m**; 2 warnings and 1 cautions over a 5000.0 m look-ahead.

## DAA encounters

| ID | Name | Initial range m | t CPA s | CPA m | Alert | Resolution az deg | Below 50 m |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| DAA-01 | head-on | 800.56 | 4.0 | 30.0 | WARNING | 90.0 | True |
| DAA-02 | crossing | 587.28 | 4.15 | 21.21 | WARNING | 135.0 | True |
| DAA-03 | overtaking | 200.56 | 10.0 | 15.0 | WARNING | 90.0 | True |

Minimum CPA **15.0 m**; 3 warning, 0 caution, 3 encounter(s) below the 50 m separation target. DAA guidance is advisory only; the crew remains responsible for traffic avoidance and see-and-avoid.

## Limitations

2-D constant-velocity intruders, no sensor error, no human response time, no TCAS or airspace rules.
