# Dual-Processor Partition and IPC

- **Status:** Design baseline; host-tested IPC reference only.
- **Claim:** No certification or airworthiness claim.

## Partition

- The real-time flight-control computer owns flight-critical actuators and the payload gate.
- The mission/application SoC runs mission management, swarm advisory, AESA processing and the crew interface; it has no direct actuator or release authority.
- A hardware monitor/watchdog can remove actuator and payload energy independently.

## IPC

- 6 messages, **44.48 kbit/s** total, max payload **44 B**; every message has a timeout.
- Frame: magic, version, message ID, sequence, length, payload and CRC-32. Bad CRC, sequence, version or length is rejected.

## Memory

- 6 regions, 146 / 768 KiB used; heap 0 KiB (no dynamic allocation); all regions fit: **True**.

## Limitations

No target board, SoC, SPI hardware, memory measurement or HIL exists. The IPC is exercised by host unit tests only.
