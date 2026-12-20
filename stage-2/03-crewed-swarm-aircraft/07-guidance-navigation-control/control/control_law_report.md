# Control Law Report

- **Status:** Host-reference linear analysis; no control-law code on target, no PIL/HIL.
- **Claim:** No certification or airworthiness claim.

## Structure

```text
Pitch: e_c = clamp(Kp_q (q_cmd - q) + Ki_q * integral, +/- q_limit) -> elevator
Roll:  a_c = clamp(Kp_p (p_cmd - p) + Ki_p * integral, +/- p_limit) -> aileron
Yaw:   r_c = clamp(Kp_r (r_cmd - r) + Ki_r * integral, +/- r_limit) -> rudder
Actuator: G_act(s) = wa^2 / (s^2 + 2 za wa s + wa^2), wa=30 rad/s, za=0.7
Envelope limiter: command = clamp(command, structural/aero limit)
```

## Modes

- **Normal law:** full envelope protection, gain-scheduled attitude/rate command.
- **Alternate law:** simplified protection after a sensor or FCC degradation.
- **Direct law:** proportional surface command with reduced protection, explicitly annunciated.
- **Crew takeover:** always available; selects direct law and records latency.

## Gains and limits

| Axis | Kp | Ki | Rate limit deg/s | Other limit |
| :--- | :--- | :--- | :--- | :--- |
| Pitch | 1.2 | 0.4 | 20.0 | alpha 15.0 deg / 9.0 g |
| Roll | 0.25 | 0.05 | 120.0 | phi 60.0 deg |
| Yaw | 0.8 | 0.1 | 20.0 | beta 10.0 deg |

## Envelope protection

| ID | Parameter | Limit | Command | Protected | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| EP-01 | angle of attack | 15.0 deg | 22.0 deg | 15.0 deg | LIMITED |
| EP-02 | load factor | 9.0 g | 12.0 g | 9.0 g | LIMITED |
| EP-03 | roll angle | 60.0 deg | 90.0 deg | 60.0 deg | LIMITED |
| EP-04 | airspeed low | 70.0 m/s | 55.0 m/s | 70.0 m/s | LIMITED |
| EP-05 | airspeed high | 420.0 m/s | 460.0 m/s | 420.0 m/s | LIMITED |
| EP-06 | pitch rate | 20.0 deg/s | 35.0 deg/s | 20.0 deg/s | LIMITED |

Limited: **6/6**.

## Limitations

Linear models, no nonlinear aerodynamics, no structural flexibility, no actuator nonlinearity beyond lag/limits, no pilot model and no HIL or flight data.
