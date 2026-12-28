# Stage 2 / Swarm core

[![Stage 2 Swarm Core CI](https://github.com/yunus-kunduz/embedded-autonomy-systems/actions/workflows/stage-2-swarm-ci.yml/badge.svg)](https://github.com/yunus-kunduz/embedded-autonomy-systems/actions/workflows/stage-2-swarm-ci.yml)

Shared interoperability package for the Stage 2 projects:

- **Project 03** (`03-crewed-swarm-aircraft`) is the crewed coordination brain.
- **Project 01** (`01-autonomous-aircraft`) is an autonomous uncrewed aircraft member.
- **Project 02** (`02-biomimetic-marker-robot`) is an autonomous ground robot member.
- **Project 04** (`04-autonomous-underwater-vehicle`) is an autonomous underwater member with acoustic-link latency and a surface lost-link plan.
- **Project 05** (`05-surface-vehicle`) is an autonomous surface vehicle member with draft/grounding limits and a return-home lost-link plan.

The package gives every member the same versioned message contract, the same
`LOCAL_NED` navigation frame (with a WGS-84 tangent-plane bridge for Project 01),
a reference authenticated link with anti-replay, deterministic task allocation,
and a brain/member pair where each member makes its own decisions.

## Honesty boundary

Host-reference software only. The link authentication is an HMAC-SHA256
reference stand-in, **not validated cryptography**. No hardware, HIL, bench,
flight or certification evidence is claimed, and this package grants no release
authority: the single payload gate on the carrying platform remains the only
release path.

## Package layout

| Path | Contents |
| :--- | :--- |
| `src/swarm_core/messages.py` | Versioned message envelope (`stage2.swarm.v1`) and per-kind body validation |
| `src/swarm_core/frames.py` | `LOCAL_NED` local frame, WGS-84 tangent-plane bridge, geofence |
| `src/swarm_core/protocol.py` | Reference authenticated link session (encode/decode, anti-replay) |
| `src/swarm_core/auth.py` | Reference HMAC-SHA256 signer/verifier stand-in |
| `src/swarm_core/allocator.py` | Deterministic advisory task allocation and payload delegation |
| `src/swarm_core/brain.py`, `member.py` | Crew-authority brain and per-member state handling |
| `src/swarm_core/scenarios.py` | Deterministic scenario evidence runner |
| `tests/` | Contract, frame, allocator, protocol and scenario tests |
| `evidence/swarm_scenarios.json` | Generated scenario evidence (deterministic) |
| `docs/swarm-icd.md` | Interface control document for the shared contract |

## Usage

The package is used from source (no published distribution):

```bash
cd stage-2/swarm-core
PYTHONPATH=src python3 -c "from swarm_core import LocalPoint; print(LocalPoint(1.0, 2.0).as_dict())"
PYTHONPATH=src python3 -m swarm_core   # deterministic scenario evidence
```

Member projects place `swarm-core/src` on `PYTHONPATH`/`MYPYPATH` and talk to the
contract through their own adapters (for example `usv_link.py`, `auv_link.py`,
`robot_link.py` in Projects 05, 04 and 02).

## Quick checks

```bash
cd stage-2/swarm-core
make check        # scenarios + tests
make lint
make typecheck
```

The scenario runner writes deterministic evidence to `evidence/swarm_scenarios.json`.
