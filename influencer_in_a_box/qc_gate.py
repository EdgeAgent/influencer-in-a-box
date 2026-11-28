"""THE QC + APPROVAL GATE — the core rule of Influencer in a Box, enforced in code.

State machine for every candidate post:

    draft -> qc_passed -> approved -> posted
    draft -> qc_failed -> quarantined   (terminal for posting)
    draft / qc_passed -> rejected       (terminal for posting)

Rules that are architecture, not policy text:

* QC is a recorded checklist, not a vibe: identity traits present, an
  anatomy check (hands/arms counted), a camera-logic check (who is
  supposedly holding the camera vs. which hands are occupied), and an
  anchor comparison against the locked reference portrait.
* Both hands occupied + a selfie arm in frame = automatic QC failure.
* Nothing reaches ``approved`` without a recorded human approver name
  AND timestamp.
* :func:`QCGate.execute_post` is the single choke point to ``posted``.
  It refuses anything that is not ``approved``, refuses quarantined /
  rejected / failed items forever, and refuses double-posting.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


class GateError(RuntimeError):
    """Raised when something tries to bypass the QC / approval gate."""


TERMINAL_FOR_POSTING = {"quarantined", "qc_failed", "rejected", "posted"}


@dataclass
class QCRecord:
    identity_traits_present: bool
    hands_count: int
    arms_count: int
    anatomy_notes: str
    camera_holder: str            # e.g. "selfie", "tripod", "partner", "mirror"
    hands_occupied: bool
    camera_logic_ok: bool
    anchor_compared: bool
    anchor_match: bool
    reviewer: str

    def failures(self) -> list[str]:
        reasons: list[str] = []
        if not self.identity_traits_present:
            reasons.append("locked identity traits not present / not verifiable")
        if not self.anatomy_notes.strip():
            reasons.append("anatomy check has no recorded notes")
        if self.hands_count < 0 or self.arms_count < 0:
            reasons.append("anatomy counts are invalid")
        if self.arms_count > 2:
            reasons.append(f"anatomy: {self.arms_count} arms in frame (max 2 for one person)")
        if self.hands_count > 2:
            reasons.append(f"anatomy: {self.hands_count} hands in frame (max 2 for one person)")
        # Camera logic: a selfie implies a free hand holding the camera.
        if self.camera_holder == "selfie" and self.hands_occupied:
            reasons.append("camera logic: both hands occupied but frame is a selfie (no free hand holds the camera)")
        if not self.camera_logic_ok:
            reasons.append("camera-logic check failed (who holds the camera does not match the frame)")
        if not self.anchor_compared:
            reasons.append("anchor comparison not recorded")
        elif not self.anchor_match:
            reasons.append("anchor comparison: face does not match the locked anchor portrait")
        if not self.reviewer.strip():
            reasons.append("QC reviewer name not recorded")
        return reasons


@dataclass
class Candidate:
    id: str
    persona_id: str
    image_ref: str
    caption: str
    pillar: str
    status: str = "draft"  # draft | qc_passed | qc_failed | quarantined | approved | rejected | posted
    qc: QCRecord | None = None
    approver: str | None = None
    approved_at: str | None = None
    posted_at: str | None = None
    history: list[str] = field(default_factory=list)


class QCGate:
    """In-memory gate. Persist candidates however you like; route every
    state change through this class so the rules cannot be skipped."""

    def __init__(self) -> None:
        self.candidates: dict[str, Candidate] = {}
        self.quarantine: list[dict] = []
        self.posted_log: list[dict] = []
        self._seq = 0

    # -- creation ---------------------------------------------------------------
    def create_candidate(self, *, persona_id: str, image_ref: str, caption: str, pillar: str) -> Candidate:
        self._seq += 1
        cand = Candidate(
            id=f"cand-{self._seq:04d}",
            persona_id=persona_id,
            image_ref=image_ref,
            caption=caption,
            pillar=pillar,
        )
        cand.history.append("created as draft")
        self.candidates[cand.id] = cand
        return cand

    # -- QC ---------------------------------------------------------------------
    def record_qc(self, candidate_id: str, qc: QCRecord) -> Candidate:
        cand = self._must_find(candidate_id)
        if cand.status != "draft":
            raise GateError(f"{candidate_id} is '{cand.status}', not draft — QC can only run once, on a draft.")
        cand.qc = qc
        failures = qc.failures()
        if failures:
            cand.status = "qc_failed"
            cand.history.append(f"QC FAILED: {'; '.join(failures)}")
            self.quarantine.append({"candidate_id": cand.id, "reason": "; ".join(failures), "image_ref": cand.image_ref})
            cand.status = "quarantined"
        else:
            cand.status = "qc_passed"
            cand.history.append(f"QC passed by {qc.reviewer}")
        return cand

    # -- human approval -----------------------------------------------------------
    def approve(self, candidate_id: str, *, approver: str, timestamp: str | None = None) -> Candidate:
        cand = self._must_find(candidate_id)
        if cand.status in TERMINAL_FOR_POSTING:
            raise GateError(f"{candidate_id} is '{cand.status}' — terminal for posting, can never be approved.")
        if cand.status != "qc_passed":
            raise GateError(f"{candidate_id} is '{cand.status}', not qc_passed — cannot approve before QC passes.")
        if not approver or not approver.strip():
            raise GateError("Approval requires a recorded human approver name.")
        ts = timestamp or datetime.now().astimezone().isoformat(timespec="seconds")
        cand.approver = approver.strip()
        cand.approved_at = ts
        cand.status = "approved"
        cand.history.append(f"approved by {cand.approver} at {ts}")
        return cand

    def reject(self, candidate_id: str, *, reviewer: str, reason: str = "") -> Candidate:
        cand = self._must_find(candidate_id)
        if cand.status == "posted":
            raise GateError(f"{candidate_id} is already posted — cannot reject.")
        cand.status = "rejected"
        cand.history.append(f"rejected by {reviewer}: {reason}".strip())
        return cand

    # -- THE choke point ------------------------------------------------------------
    def execute_post(self, candidate_id: str, *, timestamp: str | None = None) -> dict:
        """Mark a candidate posted — ONLY if a human approved it after QC.

        This is the single execution path. There is no other way to reach
        ``posted`` through this class.
        """
        cand = self._must_find(candidate_id)
        if cand.status in ("quarantined", "qc_failed", "rejected"):
            raise GateError(
                f"BLOCKED: {candidate_id} is '{cand.status}'. Quarantined/rejected items can never be posted."
            )
        if cand.status != "approved":
            raise GateError(
                f"BLOCKED: {candidate_id} has status '{cand.status}'. "
                "Nothing posts without QC pass + recorded human approval."
            )
        if not cand.approver or not cand.approved_at:
            raise GateError(f"BLOCKED: {candidate_id} has no recorded approver/timestamp.")
        cand.status = "posted"
        cand.posted_at = timestamp or datetime.now().astimezone().isoformat(timespec="seconds")
        entry = {"candidate_id": cand.id, "persona_id": cand.persona_id, "pillar": cand.pillar,
                 "approver": cand.approver, "approved_at": cand.approved_at, "posted_at": cand.posted_at}
        self.posted_log.append(entry)
        cand.history.append(f"posted at {cand.posted_at}")
        return entry

    # -- helpers ---------------------------------------------------------------------
    def _must_find(self, candidate_id: str) -> Candidate:
        cand = self.candidates.get(candidate_id)
        if cand is None:
            raise GateError(f"No candidate with id '{candidate_id}'.")
        return cand
