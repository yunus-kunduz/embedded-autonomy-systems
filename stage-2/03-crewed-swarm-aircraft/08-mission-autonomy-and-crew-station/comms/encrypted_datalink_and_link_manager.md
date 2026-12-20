# Encrypted Datalink and Link Manager

- **Crypto status:** `REFERENCE_AEAD_STANDIN_NOT_AES_GCM`; crypto_validation=**False**.
- **Claim:** The reference AEAD is not validated AES-256-GCM and no RF measurement was made.

## Message budget

| Message | Direction | Bytes | Rate Hz | Bandwidth bit/s | Latency budget ms |
| :--- | :--- | :--- | :--- | :--- | :--- |
| CREW_COMMAND | Ground -> Aircraft | 48 | 10 | 3840 | 150 |
| TELEMETRY | Aircraft -> Ground | 96 | 10 | 7680 | 150 |
| SWARM_STATE | Aircraft <-> Swarm | 64 | 20 | 10240 | 100 |
| SWARM_TASK | Aircraft -> Swarm | 32 | 5 | 1280 | 100 |
| PAYLOAD_STATUS | Aircraft <-> Swarm | 24 | 5 | 960 | 100 |
| REMOTE_ID | Aircraft -> Ground | 32 | 1 | 256 | 500 |

Total **24.26 kbit/s**; max latency budget 500 ms; duty 2.5 % <= 5.0 %: **True**; EIRP 18.0 dBm <= 20.0 dBm: **True**.

## Link manager

- Health score from packet error rate, latency and received power.
- Lost-link timeout hands a deterministic state to the failsafe manager.
- Frequency hopping is a reference model only; no anti-jam validation exists.

## Limitations

No radio hardware, spectrum measurement, cryptographic validation or penetration test exists.
