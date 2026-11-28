"""The QC + approval gate is the product. These tests prove it holds."""

import pytest

from influencer_in_a_box.qc_gate import GateError, QCGate, QCRecord


def _good_qc(**over):
    base = dict(
        identity_traits_present=True, hands_count=2, arms_count=2,
        anatomy_notes="two hands, two arms, no extras",
        camera_holder="tripod", hands_occupied=False,
        camera_logic_ok=True, anchor_compared=True, anchor_match=True,
        reviewer="Operator",
    )
    base.update(over)
    return QCRecord(**base)


def _draft(gate):
    return gate.create_candidate(persona_id="demo", image_ref="img.webp", caption="hi", pillar="gym")


def test_gate_blocks_unapproved_posting():
    gate = QCGate()
    cand = _draft(gate)
    with pytest.raises(GateError):
        gate.execute_post(cand.id)  # still a draft — never QC'd, never approved


def test_gate_blocks_qc_passed_but_unapproved():
    gate = QCGate()
    cand = _draft(gate)
    gate.record_qc(cand.id, _good_qc())
    assert cand.status == "qc_passed"
    with pytest.raises(GateError):
        gate.execute_post(cand.id)


def test_approval_requires_name_and_qc_pass():
    gate = QCGate()
    cand = _draft(gate)
    with pytest.raises(GateError):
        gate.approve(cand.id, approver="Operator")  # no QC yet
    gate.record_qc(cand.id, _good_qc())
    with pytest.raises(GateError):
        gate.approve(cand.id, approver="  ")  # blank approver name
    gate.approve(cand.id, approver="Operator", timestamp="2026-11-28T07:00:00-05:00")
    assert cand.approver == "Operator"
    assert cand.approved_at == "2026-11-28T07:00:00-05:00"


def test_approved_posts_once_only():
    gate = QCGate()
    cand = _draft(gate)
    gate.record_qc(cand.id, _good_qc())
    gate.approve(cand.id, approver="Operator")
    entry = gate.execute_post(cand.id)
    assert entry["candidate_id"] == cand.id
    with pytest.raises(GateError):
        gate.execute_post(cand.id)  # no double-post


def test_quarantine_is_terminal_for_posting():
    gate = QCGate()
    cand = _draft(gate)
    gate.record_qc(cand.id, _good_qc(arms_count=3, anatomy_notes="three arms visible"))
    assert cand.status == "quarantined"
    assert gate.quarantine and gate.quarantine[0]["candidate_id"] == cand.id
    with pytest.raises(GateError):
        gate.approve(cand.id, approver="Operator")
    with pytest.raises(GateError):
        gate.execute_post(cand.id)


def test_selfie_with_both_hands_occupied_fails_qc():
    gate = QCGate()
    cand = _draft(gate)
    gate.record_qc(cand.id, _good_qc(camera_holder="selfie", hands_occupied=True))
    assert cand.status == "quarantined"
    assert "selfie" in gate.quarantine[0]["reason"]


def test_anchor_not_compared_fails_qc():
    gate = QCGate()
    cand = _draft(gate)
    gate.record_qc(cand.id, _good_qc(anchor_compared=False, anchor_match=False))
    assert cand.status == "quarantined"


def test_rejected_can_never_post():
    gate = QCGate()
    cand = _draft(gate)
    gate.record_qc(cand.id, _good_qc())
    gate.reject(cand.id, reviewer="Operator", reason="off-brand")
    with pytest.raises(GateError):
        gate.execute_post(cand.id)
