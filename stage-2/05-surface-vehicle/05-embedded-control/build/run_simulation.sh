#!/bin/bash
# Simulation script for Proje 05 USV Python code
# Runs host-reference simulation of mission computer, swarm, navigation, guidance

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"

echo "[SIM] Proje 05 USV Host-Reference Simulation"
echo "[SIM] Project dir: $PROJECT_DIR"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "[SIM] ERROR: python3 not found"
    exit 1
fi

# Run ESKF simulation
echo "[SIM] Running ESKF navigation simulation..."
cd "$PROJECT_DIR/06-navigation-and-fusion/src"
python3 esckf_py.py 2>&1 || {
    echo "[SIM] WARNING: ESKF simulation failed"
}

# Run autopilot simulation
echo "[SIM] Running autopilot simulation..."
cd "$PROJECT_DIR/07-guidance-and-control/src"
python3 autopilot.py 2>&1 || {
    echo "[SIM] WARNING: Autopilot simulation failed"
}

# Run thruster allocation simulation
echo "[SIM] Running thruster allocation simulation..."
python3 thruster_alloc_py.py 2>&1 || {
    echo "[SIM] WARNING: Thruster allocation simulation failed"
}

# Run COLREGs simulation
echo "[SIM] Running COLREGs simulation..."
python3 colregs.py 2>&1 || {
    echo "[SIM] WARNING: COLREGs simulation failed"
}

# Run lost-link simulation
echo "[SIM] Running lost-link simulation..."
python3 lost_link.py 2>&1 || {
    echo "[SIM] WARNING: Lost-link simulation failed"
}

# Run mission computer simulation
echo "[SIM] Running mission computer simulation..."
cd "$PROJECT_DIR/08-mission-and-swarm/mission/src"
python3 main.py 2>&1 || {
    echo "[SIM] WARNING: Mission computer simulation failed"
}

# Run swarm adapter simulation
echo "[SIM] Running swarm adapter simulation..."
cd "$PROJECT_DIR/08-mission-and-swarm/swarm"
python3 usv_link.py 2>&1 || {
    echo "[SIM] WARNING: Swarm adapter simulation failed"
}

echo "[SIM] Simulation complete"

exit 0