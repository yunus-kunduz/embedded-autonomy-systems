# Kalman Filter Report

- **Status:** Host-reference 2-D constant-velocity Kalman filter; no target execution.
- **Claim:** No certification or airworthiness claim.

## Model

State `x = [px, py, vx, vy]`.

```text
x_k = F x_(k-1) + B u_k + w_k,   w ~ N(0, Q)
z_k = H x_k + v_k,               v ~ N(0, R)
F = [[1,0,dt,0],[0,1,0,dt],[0,0,1,0],[0,0,0,1]]
B = [[dt^2/2,0],[0,dt^2/2],[dt,0],[0,dt]]
H = [[1,0,0,0],[0,1,0,0]]
```

Predict: `x = F x + B u`, `P = F P F^T + Q`.

Update: `S = H P H^T + R`, `K = P H^T S^-1`, `x = x + K (z - H x)`, `P = (I - K H) P`.

## Parameters

q_pos=0.01, q_vel=0.1, r_pos=2.25, P0=4.0, alpha(complementary)=0.98.

## Results

| Metric | Value |
| :--- | :--- |
| Kalman position RMSE | 0.6754 m |
| Kalman velocity RMSE | 0.3209 m/s |
| Complementary position RMSE | 0.3922 m |
| Dead-reckoning position RMSE | 0.9748 m |
| Kalman better than dead-reckoning | True |
| Kalman meets position target | True |
| Kalman meets velocity target | True |

## Limitations

Linear-Gaussian model, constant-velocity process, no attitude coupling, no real IMU/GNSS data and no target execution. Altitude/vertical fusion is P7 work.
