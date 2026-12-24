"""Deterministic task allocation across heterogeneous swarm members."""

from __future__ import annotations

from dataclasses import dataclass

from swarm_core.frames import LocalPoint, horizontal_distance
from swarm_core.messages import MEMBER_ROLES, TASK_KINDS

# Which roles can execute which task. The crewed brain is a coordinator only:
# it never executes payload or survey tasks and it remains the release authority.
TASK_CAPABILITY: dict[str, frozenset[str]] = {
    "INSPECT": frozenset({"UNCREWED_AIRCRAFT", "UNDERWATER_VEHICLE", "SURFACE_VEHICLE"}),
    "MAP": frozenset({"UNCREWED_AIRCRAFT", "UNDERWATER_VEHICLE", "RELAY_NODE", "SURFACE_VEHICLE"}),
    "RELAY": frozenset(
        {"UNCREWED_AIRCRAFT", "UNDERWATER_VEHICLE", "RELAY_NODE", "SURFACE_VEHICLE"}
    ),
    "PAYLOAD_DROP": frozenset(
        {"UNCREWED_AIRCRAFT", "GROUND_ROBOT", "UNDERWATER_VEHICLE", "SURFACE_VEHICLE"}
    ),
    "HANDOFF": frozenset(
        {"UNCREWED_AIRCRAFT", "GROUND_ROBOT", "UNDERWATER_VEHICLE", "SURFACE_VEHICLE"}
    ),
    "RETURN_HOME": frozenset(
        {"UNCREWED_AIRCRAFT", "GROUND_ROBOT", "UNDERWATER_VEHICLE", "SURFACE_VEHICLE"}
    ),
    "SCREEN": frozenset({"UNCREWED_AIRCRAFT"}),
}

MIN_LINK_QUALITY = 0.5
MIN_ENERGY_PCT = 20.0


@dataclass(frozen=True)
class MemberCapability:
    """What one swarm member can offer right now."""

    member_id: str
    role: str
    position: LocalPoint
    speed_mps: float = 60.0
    payload_available: int = 0
    link_quality: float = 1.0
    energy_pct: float = 100.0

    def __post_init__(self) -> None:
        if self.role not in MEMBER_ROLES:
            raise ValueError(f"unknown role {self.role!r}")
        if self.speed_mps < 0:
            raise ValueError("speed must be non-negative")
        if self.payload_available < 0:
            raise ValueError("payload must be non-negative")
        if not 0.0 <= self.link_quality <= 1.0:
            raise ValueError("link quality must be 0..1")
        if not 0.0 <= self.energy_pct <= 100.0:
            raise ValueError("energy must be 0..100")


@dataclass(frozen=True)
class Allocation:
    member_id: str
    score: float
    reason: str


def _eligible(member: MemberCapability, task_kind: str, payload_required: bool) -> str:
    if task_kind not in TASK_KINDS:
        return "UNKNOWN_TASK"
    if member.role not in TASK_CAPABILITY[task_kind]:
        return "ROLE_NOT_CAPABLE"
    if member.link_quality < MIN_LINK_QUALITY:
        return "LINK_LOW"
    if member.energy_pct < MIN_ENERGY_PCT:
        return "ENERGY_LOW"
    if payload_required and member.payload_available < 1:
        return "NO_PAYLOAD"
    return "OK"


def allocate_task(
    members: list[MemberCapability],
    task_kind: str,
    target: LocalPoint,
    *,
    payload_required: bool = False,
) -> Allocation | None:
    """Return the best member for a task, deterministically tie-broken by ID."""

    scored: list[tuple[float, str]] = []
    for member in members:
        if _eligible(member, task_kind, payload_required) != "OK":
            continue
        distance = horizontal_distance(member.position, target)
        proximity = 1.0 / (1.0 + distance / 500.0)
        payload = 1.0 + min(member.payload_available, 6) * 0.05
        score = proximity * member.link_quality * (member.energy_pct / 100.0) * payload
        scored.append((score, member.member_id))
    if not scored:
        return None
    scored.sort(key=lambda item: (-item[0], item[1]))
    best_score, best_id = scored[0]
    return Allocation(
        member_id=best_id,
        score=round(best_score, 6),
        reason=f"capable for {task_kind}; best proximity/link/energy/payload score",
    )


def propose_payload_member(members: list[MemberCapability], payload_count: int) -> str:
    """Advisory payload delegation: UNCREWED when sufficient, else CREWED.

    The crew always approves the release; this function only proposes.
    """

    if payload_count < 1:
        raise ValueError("payload count must be >= 1")
    uncrewed = [
        member
        for member in members
        if member.role
        in {"UNCREWED_AIRCRAFT", "GROUND_ROBOT", "UNDERWATER_VEHICLE", "SURFACE_VEHICLE"}
        and member.payload_available >= payload_count
        and member.link_quality >= MIN_LINK_QUALITY
        and member.energy_pct >= MIN_ENERGY_PCT
    ]
    return "UNCREWED" if uncrewed else "CREWED"
