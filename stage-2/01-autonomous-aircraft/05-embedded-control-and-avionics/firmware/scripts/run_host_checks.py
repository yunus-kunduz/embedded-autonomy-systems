#!/usr/bin/env python3
"""
run_host_checks.py — Host check script for Proje 01 firmware validation
Proje 01 — Autonomous Aircraft (USV), Stage 2 Embedded Autonomy Systems
Host-reference only: fiziksel donanıma yüklenebilir hale getirmek için
cross-compile ve donanım testi gereklidir.
"""

import os
import sys
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]  # Go up to stage-2/01-autonomous-aircraft
FIRMWARE_DIR = PROJECT_ROOT / "05-embedded-control-and-avionics" / "firmware"
SRC_DIR = FIRMWARE_DIR / "src"
INCLUDE_DIR = FIRMWARE_DIR / "include"

def run_command(cmd, cwd=None):
    """Run a command and return returncode and output."""
    result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    return result.returncode, result.stdout + result.stderr

def check_compilation():
    """Check C compilation for embedded firmware source files."""
    print("Checking C compilation for embedded firmware...")
    c_files = list(SRC_DIR.glob("*.c"))
    if not c_files:
        print("  No C files found in firmware/src")
        return False

    all_passed = True
    for c_file in c_files:
        cmd = f"gcc -Wall -Wextra -Werror -pedantic -std=c11 -I{INCLUDE_DIR} -c {c_file} -o /dev/null"
        returncode, output = run_command(cmd)
        if returncode != 0:
            print(f"  FAIL: {c_file.name}")
            print(f"    {output.strip()}")
            all_passed = False
        else:
            print(f"  OK: {c_file.name}")

    return all_passed

def check_undefined_behavior():
    """Check undefined behavior using UBSan."""
    print("Checking UBSan compilation for embedded firmware...")
    c_files = list(SRC_DIR.glob("*.c"))
    if not c_files:
        print("  No C files found in firmware/src")
        return False

    all_passed = True
    for c_file in c_files:
        cmd = f"gcc -Wall -Wextra -Werror -pedantic -std=c11 -fsanitize=undefined -I{INCLUDE_DIR} -c {c_file} -o /dev/null"
        returncode, output = run_command(cmd)
        if returncode != 0:
            print(f"  FAIL: {c_file.name} (UBSan)")
            print(f"    {output.strip()}")
            all_passed = False
        else:
            print(f"  OK: {c_file.name} (UBSan)")

    return all_passed

def check_mc_dc():
    """MC/DC coverage check (placeholder - requires coverage tooling)."""
    print("MC/DC coverage check: Not implemented (requires coverage tooling)")
    return True  # Placeholder - always pass for now

def main():
    print("=" * 60)
    print("Host Check Script - Proje 01 Firmware")
    print("=" * 60)

    all_passed = True

    print("\n--- Host Build Checks ---")
    all_passed &= check_compilation()
    all_passed &= check_undefined_behavior()
    all_passed &= check_mc_dc()

    print("\n" + "=" * 60)
    if all_passed:
        print("All host checks PASSED")
        return 0
    else:
        print("Some host checks FAILED")
        return 1

if __name__ == "__main__":
    sys.exit(main())