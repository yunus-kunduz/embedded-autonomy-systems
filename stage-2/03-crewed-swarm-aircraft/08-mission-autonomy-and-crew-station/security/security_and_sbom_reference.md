# Security and SBOM Reference

- **Status:** Reference inventory only; not supplier-qualified, not a production BOM, no vulnerability scan or licence audit.
- **Claim:** No certification or airworthiness claim.

| Component | Version | License | Source | Supplier qualified |
| :--- | :--- | :--- | :--- | :--- |
| csa_firmware | P5-RevA | project | internal | False |
| python_stdlib | 3.10-3.12 | PSF-2.0 | system | False |
| pytest | CI | MIT | CI | False |
| ruff | CI | MIT | CI | False |
| mypy | CI | MIT | CI | False |
| octave | 8.4.0 | GPL-3.0 | host | False |
| stm32h7_mcu | TBD | hardware | supplier TBD | False |
| jetson_or_imx8_soc | TBD | hardware | supplier TBD | False |
| aesa_radar | TBD | hardware | supplier TBD | False |
| secure_element | TBD | hardware | supplier TBD | False |

Components **10**; supplier-qualified **0**; hardware entries **4**.

## Controls

- Secure boot/update reference with signed-image hooks (stand-in only).
- Key lifecycle, non-destructive tamper zeroization and safe lock (reference).
- Boundary audit of supplier binaries and runtime images is an external action.
