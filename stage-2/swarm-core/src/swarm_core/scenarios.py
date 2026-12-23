"""End-to-end swarm scenarios: the three projects working as one system.

Every scenario is deterministic, host-reference software only. A PASS means the
shared contract, navigation frame, reference authentication, tasking, payload
authority and lost-link independence behave as specified. It is not flight,
bench, HIL or certification evidence.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from swarm_core.allocator import MemberCapability, allocate_task, propose_payload_member
from swarm_core.auth import ReferenceSigner, ReferenceVerifier
from swarm_core.brain import ProposalRecord, SwarmBrain, TaskRecord
from swarm_core.frames import (
    Geofence,
    GeoOrigin,
    GeoPoint,
    LocalPoint,
    geo_to_local,
    horizontal_distance,
    local_to_geo,
)
from swarm_core.member import MemberConfig, SwarmMember
from swarm_core.messages import SwarmMessage
from swarm_core.protocol import ProtocolError

ORIGIN = GeoOrigin(39.9250, 32.8369)
FENCE = Geofence(center=LocalPoint(2000.0, 1300.0), radius_m=1800.0)
BRAIN_ID = "CS-01"
BRAIN_POSITION = LocalPoint(2100.0, 1300.0)


def _secret(label: str) -> bytes:
    return hashlib.sha256(f"reference::{label}".encode()).digest()


@dataclass
class SwarmRig:
    brain: SwarmBrain
    members: dict[str, SwarmMember] = field(default_factory=dict)

    def heartbeat(self, now_s: float) -> None:
        sent = self.brain.broadcast_heartbeat(
            now_s=now_s,
            position=BRAIN_POSITION,
            heading_deg=90.0,
            authority_mode="HITL",
            swarm_mode="COORDINATED",
        )
        for member_id, raw in sent.items():
            self.members[member_id].receive(raw, now_s=now_s)

    def issue(
        self, member_id: str, task_kind: str, target: LocalPoint, *, now_s: float, **kwargs: Any
    ) -> TaskRecord:
        record, raw = self.brain.issue_task(member_id, task_kind, target, now_s=now_s, **kwargs)
        self.members[member_id].receive(raw, now_s=now_s)
        return record

    def decide(
        self,
        proposal_id: str,
        *,
        now_s: float,
        approved: bool = True,
        reason: str = "crew approved",
    ) -> ProposalRecord:
        proposal, raw = self.brain.decide_payload(
            proposal_id, approved=approved, reason=reason, now_s=now_s
        )
        self.members[proposal.member_id].receive(raw, now_s=now_s)
        return proposal

    def step(self, now_s: float, dt: float = 1.0, *, deliver: bool = True) -> None:
        for member_id, member in self.members.items():
            member.step(dt, now_s)
            if not deliver:
                continue
            # Deliver in send order: acknowledgements and proposals precede the
            # periodic state report, otherwise anti-replay would reject them.
            for outbound in list(member.outbox):
                try:
                    self.brain.receive(member_id, outbound, now_s=now_s)
                except ProtocolError:
                    pass
            member.outbox.clear()
            raw = member.send_state(now_s)
            try:
                self.brain.receive(member_id, raw, now_s=now_s)
            except ProtocolError:
                pass
        if deliver:
            for proposal in self.brain.pending_proposals():
                self.decide(
                    proposal.proposal_id, now_s=now_s, approved=True, reason="crew approved"
                )

    def pump(
        self,
        *,
        now_s: float,
        steps: int,
        dt: float = 1.0,
        heartbeat_every: int = 2,
        deliver: bool = True,
    ) -> None:
        for index in range(steps):
            t = now_s + index * dt
            if deliver and index % heartbeat_every == 0:
                self.heartbeat(t)
            self.step(t, dt, deliver=deliver)


def _rig(
    specs: list[tuple[str, str, LocalPoint, int]],
    lost_link_actions: dict[str, str] | None = None,
) -> SwarmRig:
    brain_signer = ReferenceSigner("brain-key-1", _secret("brain"))
    member_keys = {member_id: _secret(member_id) for member_id, _, _, _ in specs}
    brain_verifier = ReferenceVerifier(
        {f"member-key-{member_id}": key for member_id, key in member_keys.items()}
    )
    brain = SwarmBrain(
        brain_id=BRAIN_ID,
        fence=FENCE,
        signer=brain_signer,
        verifier=brain_verifier,
        heartbeat_timeout_s=3.0,
    )
    rig = SwarmRig(brain=brain)
    for member_id, role, start, payload in specs:
        member_signer = ReferenceSigner(f"member-key-{member_id}", member_keys[member_id])
        brain_side_verifier = ReferenceVerifier({f"member-key-{member_id}": member_keys[member_id]})
        member_side_verifier = ReferenceVerifier({"brain-key-1": _secret("brain")})
        brain.register_member(
            member_id,
            role,
            member_signer=member_signer,
            member_verifier=brain_side_verifier,
        )
        rig.members[member_id] = SwarmMember(
            MemberConfig(
                member_id=member_id,
                role=role,
                start=start,
                fence=FENCE,
                payload_available=payload,
                rally_point=LocalPoint(400.0, 500.0, 0.0),
                lost_link_action=(lost_link_actions or {}).get(member_id, "RETURN_HOME"),
            ),
            signer=member_signer,
            verifier=member_side_verifier,
            brain_id=BRAIN_ID,
        )
    return rig


def _check(checks: list[tuple[str, bool, str]], check_id: str, passes: bool, detail: str) -> None:
    checks.append((check_id, bool(passes), detail))


@dataclass(frozen=True)
class ScenarioResult:
    name: str
    purpose: str
    checks: tuple[tuple[str, bool, str], ...]
    metrics: dict[str, Any] = field(default_factory=dict)

    @property
    def passes(self) -> bool:
        return all(item[1] for item in self.checks)

    def as_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "purpose": self.purpose,
            "passes": self.passes,
            "checks": [
                {"id": check_id, "passes": passes, "detail": detail}
                for check_id, passes, detail in self.checks
            ],
            "metrics": self.metrics,
            "honesty": "Host-reference software scenario only; no physical evidence.",
        }


# ---------------------------------------------------------------------------
# Scenarios
# ---------------------------------------------------------------------------


def scenario_joint_navigation() -> ScenarioResult:
    rig = _rig(
        [
            ("SW-01", "UNCREWED_AIRCRAFT", LocalPoint(1500.0, 1200.0), 4),
            ("R-01", "GROUND_ROBOT", LocalPoint(1000.0, 1500.0), 2),
        ]
    )
    checks: list[tuple[str, bool, str]] = []
    aircraft_task = rig.issue("SW-01", "INSPECT", LocalPoint(2200.0, 1400.0), now_s=0.0)
    robot_task = rig.issue(
        "R-01",
        "PAYLOAD_DROP",
        LocalPoint(2400.0, 1000.0),
        now_s=0.0,
        payload_required=True,
        crew_approved=True,
    )
    rig.pump(now_s=0.0, steps=60)
    aircraft = rig.members["SW-01"]
    robot = rig.members["R-01"]
    aircraft_target = LocalPoint(2200.0, 1400.0)
    robot_target = LocalPoint(2400.0, 1000.0)
    _check(
        checks,
        "JN-01",
        rig.brain.task_status(aircraft_task.task_id) == "ACKED",
        "aircraft task acknowledged",
    )
    _check(
        checks,
        "JN-02",
        rig.brain.task_status(robot_task.task_id) == "ACKED",
        "robot task acknowledged",
    )
    _check(
        checks,
        "JN-03",
        robot.released == 1 and robot.payload_available == 1,
        f"robot released once through the single gate (released={robot.released}, left={robot.payload_available})",
    )
    proposals = len(rig.brain.pending_proposals()) + robot.proposal_count
    _check(checks, "JN-04", robot.proposal_count >= 1, f"robot proposed payload ({proposals})")
    _check(
        checks,
        "JN-05",
        horizontal_distance(aircraft.position, aircraft_target) <= 50.0,
        "aircraft reached the assigned coordinate",
    )
    _check(
        checks,
        "JN-06",
        horizontal_distance(robot.position, robot_target) <= 60.0,
        f"robot reached the release radius ({horizontal_distance(robot.position, robot_target):.1f} m)",
    )
    separation = rig.brain.separation_check(50.0)
    _check(checks, "JN-07", not separation, f"no separation conflict ({separation})")
    states = [member.last_state for member in rig.brain.members()]
    _check(
        checks,
        "JN-08",
        all(state is not None for state in states),
        "brain received every member state",
    )
    return ScenarioResult(
        "joint-navigation",
        "Project 03 brain tasks Project 01 aircraft and Project 02 ground robot in one shared frame.",
        tuple(checks),
        {
            "brain": rig.brain.summary(),
            "aircraft": aircraft.summary(),
            "robot": robot.summary(),
        },
    )


def scenario_payload_delegation() -> ScenarioResult:
    checks: list[tuple[str, bool, str]] = []
    members = [
        MemberCapability("SW-01", "UNCREWED_AIRCRAFT", LocalPoint(0.0, 0.0), payload_available=4),
        MemberCapability("R-01", "GROUND_ROBOT", LocalPoint(100.0, 0.0), payload_available=1),
        MemberCapability(BRAIN_ID, "CREWED_BRAIN", LocalPoint(0.0, 100.0), payload_available=6),
    ]
    _check(
        checks,
        "PD-01",
        propose_payload_member(members, 3) == "UNCREWED",
        "uncrewed member has enough payload",
    )
    _check(
        checks,
        "PD-02",
        propose_payload_member(members, 6) == "CREWED",
        "insufficient uncrewed payload -> crewed proposal",
    )
    allocation = allocate_task(
        members, "PAYLOAD_DROP", LocalPoint(120.0, 0.0), payload_required=True
    )
    _check(
        checks,
        "PD-03",
        allocation is not None and allocation.member_id == "R-01",
        f"nearest capable member chosen ({allocation})",
    )
    brain_only = allocate_task([members[2]], "PAYLOAD_DROP", LocalPoint(0.0, 0.0))
    _check(checks, "PD-04", brain_only is None, "brain is never allocated a release task")
    rig = _rig([("SW-01", "UNCREWED_AIRCRAFT", LocalPoint(1500.0, 1200.0), 4)])
    try:
        rig.brain.issue_task(
            "SW-01",
            "PAYLOAD_DROP",
            LocalPoint(1600.0, 1200.0),
            now_s=0.0,
            payload_required=True,
        )
        denied = False
    except ValueError:
        denied = True
    _check(checks, "PD-05", denied, "payload task without crew approval is refused")
    return ScenarioResult(
        "payload-delegation",
        "Uncrewed aircraft or robot first when sufficient, crewed otherwise; crew approval always required.",
        tuple(checks),
        {
            "allocation": allocation.member_id if allocation else "",
            "proposal_3": propose_payload_member(members, 3),
        },
    )


def scenario_lost_link() -> ScenarioResult:
    rig = _rig(
        [
            ("SW-01", "UNCREWED_AIRCRAFT", LocalPoint(1500.0, 1200.0), 4),
            ("R-01", "GROUND_ROBOT", LocalPoint(1000.0, 1500.0), 2),
        ]
    )
    checks: list[tuple[str, bool, str]] = []
    rig.pump(now_s=0.0, steps=5)
    start = {member_id: member.position for member_id, member in rig.members.items()}
    rig.pump(now_s=5.0, steps=15, deliver=False)
    lost = rig.brain.detect_lost_links(20.0)
    _check(
        checks,
        "LL-01",
        sorted(lost) == ["R-01", "SW-01"],
        f"brain detects both lost links ({lost})",
    )
    for member_id, member in rig.members.items():
        plan = member.lost_link_plan
        _check(
            checks,
            f"LL-02-{member_id}",
            plan is not None and plan["action"] == "RETURN_HOME",
            f"own plan for {member_id}",
        )
        moved = (
            member.position.x_m != start[member_id].x_m
            or member.position.y_m != start[member_id].y_m
        )
        _check(
            checks,
            f"LL-03-{member_id}",
            moved,
            f"{member_id} executes its plan without brain input",
        )
    return ScenarioResult(
        "lost-link",
        "Each member keeps navigating on its own lost-link plan; the brain is not required.",
        tuple(checks),
        {"detected": lost, "members": {k: v.summary() for k, v in rig.members.items()}},
    )


def scenario_link_security() -> ScenarioResult:
    rig = _rig([("SW-01", "UNCREWED_AIRCRAFT", LocalPoint(1500.0, 1200.0), 4)])
    checks: list[tuple[str, bool, str]] = []
    member = rig.members["SW-01"]
    record = rig.brain.members()[0]
    body = {
        "position": BRAIN_POSITION.as_dict(),
        "heading_deg": 90.0,
        "authority_mode": "HITL",
        "swarm_mode": "COORDINATED",
        "members_expected": 1,
    }
    raw = record.link.send("BRAIN_HEARTBEAT", body, timestamp_s=1.0)
    received: SwarmMessage = member.receive(raw, now_s=1.0)
    _check(checks, "LS-01", received.kind == "BRAIN_HEARTBEAT", "authenticated message accepted")
    try:
        member.receive(raw, now_s=1.0)
        replay_rejected = False
    except ProtocolError as exc:
        replay_rejected = exc.reason == "REPLAY"
    _check(checks, "LS-02", replay_rejected, "replayed sequence rejected")
    tampered = raw.replace('"heading_deg":90.0', '"heading_deg":91.0')
    try:
        member.receive(tampered, now_s=1.0)
        tamper_rejected = False
    except ProtocolError as exc:
        tamper_rejected = exc.reason == "AUTH_FAILED"
    _check(checks, "LS-03", tamper_rejected, "tampered payload rejected")
    fresh_old = record.link.send("BRAIN_HEARTBEAT", body, timestamp_s=1.0)
    try:
        member.receive(fresh_old, now_s=100.0)
        stale_rejected = False
    except ProtocolError as exc:
        stale_rejected = exc.reason == "STALE"
    _check(checks, "LS-04", stale_rejected, "stale message rejected")
    _check(
        checks,
        "LS-05",
        member.link.summary()["crypto_validation"] is False,
        "reference auth is not claimed as validated cryptography",
    )
    return ScenarioResult(
        "link-security",
        "Reference authenticated link rejects replay, tampering and stale traffic.",
        tuple(checks),
        {"link": member.link.summary()},
    )


def scenario_geofence_and_authority() -> ScenarioResult:
    rig = _rig([("SW-01", "UNCREWED_AIRCRAFT", LocalPoint(1500.0, 1200.0), 4)])
    checks: list[tuple[str, bool, str]] = []
    brain = rig.brain
    member = rig.members["SW-01"]
    try:
        brain.issue_task("SW-01", "INSPECT", LocalPoint(3900.0, 1300.0), now_s=0.0)
        brain_denied = False
    except ValueError:
        brain_denied = True
    _check(checks, "GA-01", brain_denied, "brain refuses a target outside the fence")
    record = brain.members()[0]
    raw = record.link.send(
        "TASK_DIRECTIVE",
        {
            "task_id": "TASK-BAD-1",
            "task_kind": "INSPECT",
            "target": LocalPoint(3900.0, 1300.0).as_dict(),
            "radius_m": 50.0,
            "payload_required": False,
            "crew_approved": False,
            "authority_mode": "AUTONOMOUS",
            "expires_at_s": 100.0,
            "priority": 3,
            "notes": "bypass check",
        },
        timestamp_s=0.0,
    )
    member.receive(raw, now_s=0.0)
    _check(
        checks,
        "GA-02",
        member.active_task is None,
        "member independently refuses the same target",
    )
    raw2 = record.link.send(
        "TASK_DIRECTIVE",
        {
            "task_id": "TASK-OK-2",
            "task_kind": "PAYLOAD_DROP",
            "target": LocalPoint(1600.0, 1200.0).as_dict(),
            "radius_m": 50.0,
            "payload_required": True,
            "crew_approved": True,
            "authority_mode": "AUTONOMOUS",
            "expires_at_s": 100.0,
            "priority": 3,
            "notes": "crew-approved payload task",
        },
        timestamp_s=0.0,
    )
    member.receive(raw2, now_s=0.0)
    _check(
        checks,
        "GA-03",
        member.active_task is not None,
        "aircraft accepts a crew-approved payload task",
    )
    _check(
        checks,
        "GA-04",
        brain.summary()["release_authority"] == "NONE_ADVISORY_ONLY_TO_CARRYING_PLATFORM_GATE",
        "brain has no release authority",
    )
    return ScenarioResult(
        "geofence-and-authority",
        "Both brain and member validate the fence; the brain never releases.",
        tuple(checks),
        {"member": member.summary(), "brain": brain.summary()},
    )


def scenario_separation_and_frames() -> ScenarioResult:
    rig = _rig(
        [
            ("SW-01", "UNCREWED_AIRCRAFT", LocalPoint(1000.0, 1000.0), 4),
            ("SW-02", "UNCREWED_AIRCRAFT", LocalPoint(1030.0, 1000.0), 4),
        ]
    )
    checks: list[tuple[str, bool, str]] = []
    for member_id, member in rig.members.items():
        raw = member.send_state(1.0)
        rig.brain.receive(member_id, raw, now_s=1.0)
    findings = rig.brain.separation_check(50.0)
    _check(
        checks,
        "SF-01",
        len(findings) == 1 and findings[0]["status"] == "CONFLICT",
        f"30 m pair flagged ({findings})",
    )
    point = LocalPoint(1234.5, -678.9, 120.0)
    geo = local_to_geo(point, ORIGIN)
    back = geo_to_local(geo, ORIGIN)
    _check(
        checks,
        "SF-02",
        abs(back.x_m - point.x_m) < 1e-6 and abs(back.y_m - point.y_m) < 1e-6,
        "WGS-84 tangent-plane round trip is exact to 1e-6 m",
    )
    _check(
        checks,
        "SF-03",
        isinstance(geo, GeoPoint) and abs(geo.lat_deg - ORIGIN.lat_deg) < 0.01,
        "local point maps to a nearby WGS-84 coordinate",
    )
    return ScenarioResult(
        "separation-and-frames",
        "Shared navigation frame round-trips and separation conflicts are detected.",
        tuple(checks),
        {"findings": findings, "geo": [geo.lat_deg, geo.lon_deg, geo.alt_m]},
    )


def scenario_underwater_member() -> ScenarioResult:
    rig = _rig(
        [
            ("AUV-01", "UNDERWATER_VEHICLE", LocalPoint(800.0, 900.0, -20.0), 2),
            ("SW-01", "UNCREWED_AIRCRAFT", LocalPoint(1500.0, 1200.0), 4),
        ],
        lost_link_actions={"AUV-01": "SURFACE"},
    )
    checks: list[tuple[str, bool, str]] = []
    target = LocalPoint(1800.0, 1000.0, -80.0)
    task = rig.issue("AUV-01", "MAP", target, now_s=0.0)
    rig.pump(now_s=0.0, steps=50)
    auv = rig.members["AUV-01"]
    _check(
        checks,
        "UW-01",
        rig.brain.task_status(task.task_id) == "ACKED",
        "underwater member acknowledged the task",
    )
    _check(
        checks,
        "UW-02",
        horizontal_distance(auv.position, target) < 1.0 and auv.position.z_m == -80.0,
        f"underwater member reached the 3-D coordinate (z={auv.position.z_m:.1f} m)",
    )
    _check(
        checks,
        "UW-03",
        rig.brain.members()[0].last_state is not None
        or rig.brain.members()[1].last_state is not None,
        "brain received states from the mixed air/underwater swarm",
    )
    depth_before = auv.position.z_m
    rig.pump(now_s=50.0, steps=20, deliver=False)
    plan = auv.lost_link_plan
    _check(
        checks,
        "UW-04",
        plan is not None and plan["action"] == "SURFACE",
        "underwater lost-link plan is to surface, not to fly home",
    )
    _check(
        checks,
        "UW-05",
        auv.position.z_m > depth_before,
        f"underwater member ascends on its own (z {depth_before:.1f} -> {auv.position.z_m:.1f} m)",
    )
    return ScenarioResult(
        "underwater-member",
        "AUV joins the swarm as an underwater member with its own surface lost-link plan.",
        tuple(checks),
        {"auv": auv.summary(), "brain": rig.brain.summary()},
    )


def run_all() -> list[ScenarioResult]:
    return [
        scenario_joint_navigation(),
        scenario_payload_delegation(),
        scenario_lost_link(),
        scenario_link_security(),
        scenario_geofence_and_authority(),
        scenario_separation_and_frames(),
        scenario_underwater_member(),
    ]


def main() -> int:
    results = run_all()
    lines = ["| Scenario | Checks | Result |", "| :--- | :--- | :--- |"]
    for result in results:
        passed = sum(1 for _, ok, _ in result.checks if ok)
        lines.append(
            f"| {result.name} | {passed}/{len(result.checks)} | {'PASS' if result.passes else 'FAIL'} |"
        )
    print("\n".join(lines))
    evidence = {
        "schema": "stage2.swarm.evidence.v1",
        "status": "PASS_HOST_REFERENCE" if all(r.passes for r in results) else "FAIL",
        "scenarios": [result.as_dict() for result in results],
        "honesty": (
            "Host-reference software scenarios only. No hardware, HIL, bench, flight or "
            "certification evidence is claimed."
        ),
    }
    output = Path(__file__).resolve().parents[2] / "evidence" / "swarm_scenarios.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"evidence: {output}")
    return 0 if all(result.passes for result in results) else 1
