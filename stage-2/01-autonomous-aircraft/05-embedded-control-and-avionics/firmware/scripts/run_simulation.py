#!/usr/bin/env python3
"""
run_simulation.py — Host reference simulation runner
Proje 01 — Autonomous Aircraft (USV), Stage 2 Embedded Autonomy Systems
Host-reference only: fiziksel donanıma yüklenebilir hale getirmek için
cross-compile ve donanım testi gereklidir.
"""

import os
import sys
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]  # Go up to stage-2/01-autonomous-aircraft
MISSION_DIR = PROJECT_ROOT / "08-mission-autonomy-and-failsafe"
NAV_DIR = PROJECT_ROOT / "06-estimation-and-sensor-fusion"
GUIDANCE_DIR = PROJECT_ROOT / "07-guidance-and-control"

def run_command(cmd, cwd=None):
    """Run a command and return returncode and output."""
    result = subprocess.run(cmd, shell=True, cwd=cwd, capture_output=True, text=True)
    return result.returncode, result.stdout + result.stderr

def run_esckf_simulation():
    """Run ESKF navigation fusion simulation."""
    print("Running ESKF navigation fusion simulation...")
    esckf_dir = NAV_DIR
    cmd = f"python3 {esckf_dir / 'src' / 'esckf_py.py'}"
    returncode, output = run_command(cmd, cwd=str(esckf_dir))
    print(output)
    return returncode == 0

def run_autopilot_simulation():
    """Run autopilot control simulation."""
    print("Running autopilot control simulation...")
    gnc_dir = GUIDANCE_DIR
    cmd = f"python3 {gnc_dir / 'src' / 'autopilot.py'}"
    returncode, output = run_command(cmd, cwd=str(gnc_dir))
    print(output)
    return returncode == 0

def run_thruster_alloc_simulation():
    """Run thruster allocation simulation."""
    print("Running thruster allocation simulation...")
    gnc_dir = GUIDANCE_DIR
    cmd = f"python3 {gnc_dir / 'src' / 'thruster_alloc_py.py'}"
    returncode, output = run_command(cmd, cwd=str(gnc_dir))
    print(output)
    return returncode == 0

def run_colregs_simulation():
    """Run COLREGs equivalent simulation."""
    print("Running COLREGs equivalent simulation...")
    gnc_dir = GUIDANCE_DIR
    cmd = f"python3 {gnc_dir / 'src' / 'colregs.py'}"
    returncode, output = run_command(cmd, cwd=str(gnc_dir))
    print(output)
    return returncode == 0

def run_lost_link_simulation():
    """Run lost-link fail-safe simulation."""
    print("Running lost-link fail-safe simulation...")
    gnc_dir = GUIDANCE_DIR
    cmd = f"python3 {gnc_dir / 'src' / 'lost_link.py'}"
    returncode, output = run_command(cmd, cwd=str(gnc_dir))
    print(output)
    return returncode == 0

def main():
    print("=" * 60)
    print("Host Reference Simulation Runner - Proje 01")
    print("=" * 60)

    all_passed = True

    print("\n--- ESKF Navigation Fusion Simulation ---")
    all_passed &= run_esckf_simulation()

    print("\n--- Autopilot Control Simulation ---")
    all_passed &= run_autopilot_simulation()

    print("\n--- Thruster Allocation Simulation ---")
    all_passed &= run_thruster_alloc_simulation()

    print("\n--- COLREGs Equivalent Simulation ---")
    all_passed &= run_colregs_simulation()

    print("\n--- Lost-Link Fail-Safe Simulation ---")
    all_passed &= run_lost_link_simulation()

    print("\n" + "=" * 60)
    if all_passed:
        print("All host reference simulations PASSED")
        return 0
    else:
        print("Some host reference simulations FAILED")
        return 1

if __name__ == "__main__":
    sys.exit(main())