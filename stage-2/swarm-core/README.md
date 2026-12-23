# Stage 2 / Swarm core

Shared interoperability package for the Stage 2 projects:

- **Project 03** (`03-crewed-swarm-aircraft`) is the crewed coordination brain.
- **Project 01** (`01-autonomous-aircraft`) is an autonomous uncrewed aircraft member.
- **Project 02** (`02-biomimetic-marker-robot`) is an autonomous ground robot member.
- **Project 04** (`04-autonomous-underwater-vehicle`) is an autonomous underwater member with acoustic-link latency and a surface lost-link plan.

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

## Quick checks

```bash
cd stage-2/swarm-core
make check        # scenarios + tests
make lint
make typecheck
```

The scenario runner writes deterministic evidence to `evidence/swarm_scenarios.json`.
