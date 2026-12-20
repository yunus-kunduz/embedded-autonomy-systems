# Navigation Integrity Report

- **Status:** Host-reference integrity monitor; no real GNSS receiver.
- **Claim:** No certification or airworthiness claim.

## Method

- Innovation gate with a configured threshold; consecutive rejects exclude the GNSS source.
- Protection level derived from the position covariance and a multiplier; alert when it exceeds the alert limit.
- After exclusion, inertial dead-reckoning continues with growing covariance and explicit crew annunciation.
- Fail-closed: invalid or ambiguous data never improves the estimate.

## Scenarios

| ID | Scenario | Accepted | Rejected | Excluded | Max error m | Max PL m | Alert |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| GN-01 | nominal | 1197 | 3 | False | 1.683 | 5.154 | False |
| GN-02 | spoof step 5 m | 1195 | 5 | False | 6.925 | 5.154 | False |
| GN-03 | spoof ramp 20 m | 1197 | 3 | False | 21.683 | 5.154 | False |
| GN-04 | 60 s dropout | 399 | 201 | True | 29.432 | 573.086 | True |
| GN-05 | multipath bias 3 m | 1197 | 3 | False | 4.683 | 5.154 | False |
| GN-06 | jam loss | 399 | 1 | True | 29.518 | 573.086 | True |

Step-spoof within 10 m: **True**; ramp-spoof detected: **False** (open action if false); dropout scenarios excluded: **True**; nominal max error **1.683 m**.

## Hysteresis

Fault latch trips after 3 consecutive bad samples and resets after 5 good samples: **1 trip / 1 reset**, final latched=False.

## Limitations

Seeded 2-D simulation with Gaussian noise, no multipath model, no real receiver, no jamming hardware and no flight data.
