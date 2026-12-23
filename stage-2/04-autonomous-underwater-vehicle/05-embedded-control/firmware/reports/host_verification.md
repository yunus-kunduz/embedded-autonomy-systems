# P5 Host Firmware Verification

- **Target:** host build only (`gcc -std=c11 -Wall -Wextra -Werror -pedantic`)
- **Runtime checks:** UBSan (`-fsanitize=undefined -fno-sanitize-recover=all`)
- **Target build:** `BLOCKED_NOT_EXECUTED` (no STM32 toolchain or hardware)
- **Result:** `PASS`
- **Checks:** 57; **failures:** 0

## Modules exercised

- Depth cascade PI control (clamp, reset, ascend/descend sign)
- 8-thruster allocation (vertical sharing, saturation, thruster failure)
- Safety monitor (leak, over-depth, over-temperature, watchdog, operator inhibit)
- Single payload gate (arm, interlocks, release once, latch-out, inhibit)
- Watchdog (kick and timeout)

## Captured output

```text
make[1]: Entering directory '/root/chat/2026-12-23/session-5190a580-324d-42fb-9c4b-2b442bfc28fd/embedded-autonomy-systems/stage-2/04-autonomous-underwater-vehicle/05-embedded-control/firmware'
mkdir -p build
cc -std=c11 -Wall -Wextra -Werror -pedantic -Iinclude -fsanitize=undefined -fno-sanitize-recover=all -o build/test_auv src/depth_control.c src/thruster_alloc.c src/leak_safety.c src/payload_gate.c src/watchdog.c tests/test_main.c -lm
./build/test_auv
AUV host firmware: 57 checks, 0 failures
make[1]: Leaving directory '/root/chat/2026-12-23/session-5190a580-324d-42fb-9c4b-2b442bfc28fd/embedded-autonomy-systems/stage-2/04-autonomous-underwater-vehicle/05-embedded-control/firmware'
make[1]: warning: jobserver unavailable: using -j1.  Add '+' to parent make rule.
```

## Honesty

Host-reference software only. No target build, hardware, HIL, pressure chamber, pool or sea test was executed. No certification or seaworthiness claim is made.
