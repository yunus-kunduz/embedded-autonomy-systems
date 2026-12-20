# AESA Civil Modes

- **Status:** Mode allocation only; no radar hardware or signal processing.
- **Claim:** No certification or airworthiness claim. No electronic-attack mode is implemented.

| Mode | Status | Civil use only | Electronic attack |
| :--- | :--- | :--- | :--- |
| WEATHER | HOST_REFERENCE | True | False |
| WIND_SHEAR | HOST_REFERENCE | True | False |
| TURBULENCE | HOST_REFERENCE | True | False |
| GROUND_MAPPING | HOST_REFERENCE | True | False |
| TRAFFIC | HOST_REFERENCE | True | False |
| ECM | NOT_IMPLEMENTED | True | False |

5 civil modes are host-reference allocations; ECM is **NOT_IMPLEMENTED**. Electronic attack is not implemented, consistent with the civil boundary.

## Civil limits

Radar power, duty cycle, band and emission limits are subject to spectrum authorisation and EMC; no EIRP or range is claimed.
