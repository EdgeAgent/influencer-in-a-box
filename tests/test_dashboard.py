"""Dashboard tests — the page must reflect real gate state, escaped and counted."""

from datetime import date

from influencer_in_a_box.dashboard import render_dashboard
from influencer_in_a_box.qc_gate import QCGate, QCRecord
from influencer_in_a_box.scheduler import Scheduler

GOOD_QC = dict(
    identity_traits_present=True,
    hands_count=2,
    arms_count=2,
    anatomy_notes="two arms, two hands, all natural",
    camera_holder="tripod",
    hands_occupied=False,
    camera_logic_ok=True,
    anchor_compared=True,
    anchor_match=True,
    reviewer="Test Reviewer",
)


def _gate_with_states() -> QCGate:
    gate = QCGate()
    posted = gate.create_candidate(persona_id="p1", image_ref="a.jpg",
                                   caption="hello <script>alert(1)</script>", pillar="gym")
    gate.record_qc(posted.id, QCRecord(**GOOD_QC))
    gate.approve(posted.id, approver="Kevin", timestamp="2026-11-28T07:00:00-05:00")
    gate.execute_post(posted.id, timestamp="2026-11-28T07:05:00-05:00")
    bad = gate.create_candidate(persona_id="p1", image_ref="b.jpg",
                                caption="bad frame", pillar="gym")
    gate.record_qc(bad.id, QCRecord(**{**GOOD_QC, "arms_count": 3,
                                       "anatomy_notes": "three arms"}))
    gate.create_candidate(persona_id="p1", image_ref="c.jpg",
                          caption="still a draft", pillar="cozy")
    return gate


def _render(gate: QCGate) -> str:
    return render_dashboard(
        gate,
        Scheduler(),
        persona_name="Nova Ellis",
        persona_handle="@novaellis",
        week_start=date(2026, 11, 30),
    )


def test_dashboard_shows_persona_and_counts():
    page = _render(_gate_with_states())
    assert "Nova Ellis" in page
    assert "@novaellis" in page
    # stat cards: 1 posted, 1 quarantined
    assert '<div class="n">1</div><div class="l">Posted</div>' in page
    assert '<div class="n">1</div><div class="l">Quarantined</div>' in page
    # hard pacing cap is displayed, not promised away
    assert "1/day" in page


def test_dashboard_escapes_caption_html():
    page = _render(_gate_with_states())
    assert "<script>alert(1)</script>" not in page
    assert "&lt;script&gt;" in page


def test_dashboard_quarantine_reason_and_posted_log():
    page = _render(_gate_with_states())
    assert "3 arms in frame" in page
    assert "Kevin" in page  # approver named in the posted log
    assert "still a draft" in page


def test_dashboard_week_rotation_renders_seven_days():
    page = _render(_gate_with_states())
    for pillar in ("gym", "life", "style", "cozy"):
        assert pillar in page
    assert "2026-11-30" in page and "2026-12-06" in page
