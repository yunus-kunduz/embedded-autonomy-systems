#!/usr/bin/env python3
"""Build and run the AUV host firmware tests, then write the verification report."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

FIRMWARE_DIR = Path(__file__).resolve().parents[1]
REPORT_PATH = FIRMWARE_DIR / "reports" / "host_verification.md"
SUMMARY_RE = re.compile(r"AUV host firmware: (\d+) checks, (\d+) failures")


def main() -> int:
    subprocess.run(["make", "clean"], cwd=FIRMWARE_DIR, check=True, capture_output=True, text=True)
    proc = subprocess.run(
        ["make", "test"], cwd=FIRMWARE_DIR, check=False, capture_output=True, text=True
    )
    output = (proc.stdout + proc.stderr).strip()
    match = SUMMARY_RE.search(output)
    checks = int(match.group(1)) if match else 0
    failures = int(match.group(2)) if match else -1
    status = "PASS" if proc.returncode == 0 and failures == 0 else "FAIL"
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(
        "\n".join(
            [
                "# P5 Host Firmware Verification",
                "",
                "- **Target:** host build only (`gcc -std=c11 -Wall -Wextra -Werror -pedantic`)",
                "- **Runtime checks:** UBSan (`-fsanitize=undefined -fno-sanitize-recover=all`)",
                "- **Target build:** `BLOCKED_NOT_EXECUTED` (no STM32 toolchain or hardware)",
                f"- **Result:** `{status}`",
                f"- **Checks:** {checks}; **failures:** {max(failures, 0)}",
                "",
                "## Modules exercised",
                "",
                "- Depth cascade PI control (clamp, reset, ascend/descend sign)",
                "- 8-thruster allocation (vertical sharing, saturation, thruster failure)",
                "- Safety monitor (leak, over-depth, over-temperature, watchdog, operator inhibit)",
                "- Single payload gate (arm, interlocks, release once, latch-out, inhibit)",
                "- Watchdog (kick and timeout)",
                "",
                "## Captured output",
                "",
                "```text",
                output,
                "```",
                "",
                "## Honesty",
                "",
                "Host-reference software only. No target build, hardware, HIL, pressure chamber, pool or sea test was executed. No certification or seaworthiness claim is made.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    print(f"P5 host firmware: {status} · {checks} checks · {max(failures, 0)} failures")
    print(f"report: {REPORT_PATH}")
    return 0 if status == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
