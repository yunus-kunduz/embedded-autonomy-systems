# Release Checklist

- **Operational release authorized:** `false`.
- **Certification claimed:** `false`.
- **Airworthiness claimed:** `false`.

| ID | Category | Rule | Status | Blocking |
| :--- | :--- | :--- | :--- | :--- |
| REL-01 | BOUNDARY_AND_SCOPE | boundary_audit | PASS_HOST_REFERENCE | False |
| REL-02 | SAFETY_CASE | safety_requirements_traced | PASS_HOST_REFERENCE | False |
| REL-03 | SAFETY_CASE | fmea_complete | PASS_WITH_LIMITATION | False |
| REL-04 | SAFETY_CASE | fta_complete | PASS_WITH_LIMITATION | False |
| REL-05 | SECURITY_CASE | stride_complete | PASS_WITH_LIMITATION | False |
| REL-06 | RISK | residual_risk_acceptance | EXTERNAL_ACTION_REQUIRED | True |
| REL-07 | COMPLIANCE | external_compliance_evidence | EXTERNAL_ACTION_REQUIRED | True |
| REL-08 | TEST | environmental_and_emc_testing | BLOCKED_NOT_EXECUTED | True |
| REL-09 | TEST | hil_bench_flight_testing | BLOCKED_NOT_EXECUTED | True |
| REL-10 | SECURITY | crypto_validation | EXTERNAL_ACTION_REQUIRED | True |
| REL-11 | SUPPLY_CHAIN | supplier_qualification | EXTERNAL_ACTION_REQUIRED | True |
| REL-12 | RELEASE | operational_release | BLOCKED_NOT_EXECUTED | True |

Blocking items: 7. Release is not authorized.
