"""Make the project sources and the shared swarm-core importable in tests."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
STAGE2 = PROJECT.parent
for source in sorted(PROJECT.glob("*/src")):
    sys.path.insert(0, str(source))
sys.path.insert(0, str(STAGE2 / "swarm-core" / "src"))
