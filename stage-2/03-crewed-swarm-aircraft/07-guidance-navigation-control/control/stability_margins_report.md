# Stability Margins Report

- **Targets:** gain margin >= 6 dB, phase margin >= 45 deg.
- **Result:** 5 GM pass, 5 PM pass, all pass=False; min GM 4.5 dB, min PM 23.84 deg.

| Condition | Axis | Gain cross rad/s | GM dB | Phase cross rad/s | PM deg | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| FC-01 | pitch | 0.558 | 34.5 | 21.3597 | 72.49 | PASS |
| FC-01 | roll | 4.111 | 20.24 | 30.1606 | 82.12 | PASS |
| FC-02 | pitch | 0.6066 | 34.96 | 24.8971 | 75.12 | PASS |
| FC-02 | roll | 9.883 | 12.59 | 30.0914 | 63.4 | PASS |
| FC-03 | pitch | 0.6159 | 36.1 | 27.5691 | 75.74 | PASS |
| FC-03 | roll | 22.3821 | 4.5 | 30.2295 | 23.84 | FAIL_OPEN_ACTION |

Failing loops: **['FC-03/roll']**. Failures become open actions, not waived results.
