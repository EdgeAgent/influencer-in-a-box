"""Build a sample dashboard page from a demo run of the gate.

Runs one persona's pipeline end to end — a post that makes it all the
way to posted, one approved and waiting, one QC-passed, one draft, and
one quarantined by the anatomy check — then renders the dashboard to
``examples/dashboard.html``.

Run:  python examples/build_dashboard.py
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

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
    reviewer="Demo Reviewer",
)


def build_demo_gate() -> QCGate:
    gate = QCGate()

    posted = gate.create_candidate(
        persona_id="nova-ellis", image_ref="nova-gym-01.jpg",
        caption="Monday strength session. Strong, soft life. [AI-generated persona]",
        pillar="gym",
    )
    gate.record_qc(posted.id, QCRecord(**GOOD_QC))
    gate.approve(posted.id, approver="Demo Operator", timestamp="2026-11-28T07:00:00-05:00")
    gate.execute_post(posted.id, timestamp="2026-11-28T07:05:00-05:00")

    approved = gate.create_candidate(
        persona_id="nova-ellis", image_ref="nova-street-02.jpg",
        caption="Golden hour downtown. [AI-generated persona]",
        pillar="life",
    )
    gate.record_qc(approved.id, QCRecord(**GOOD_QC))
    gate.approve(approved.id, approver="Demo Operator", timestamp="2026-11-28T07:10:00-05:00")

    passed = gate.create_candidate(
        persona_id="nova-ellis", image_ref="nova-gym-03.jpg",
        caption="Form check Friday. [AI-generated persona]",
        pillar="gym",
    )
    gate.record_qc(passed.id, QCRecord(**GOOD_QC))

    gate.create_candidate(
        persona_id="nova-ellis", image_ref="nova-home-04.jpg",
        caption="Slow Sunday planning. [AI-generated persona]",
        pillar="cozy",
    )

    bad = gate.create_candidate(
        persona_id="nova-ellis", image_ref="nova-gym-05.jpg",
        caption="Extra arm day, apparently. [AI-generated persona]",
        pillar="gym",
    )
    gate.record_qc(bad.id, QCRecord(**{**GOOD_QC, "arms_count": 3,
                                      "anatomy_notes": "three arms visible in frame"}))
    return gate


def main() -> None:
    gate = build_demo_gate()
    scheduler = Scheduler()
    page = render_dashboard(
        gate,
        scheduler,
        persona_name="Nova Ellis",
        persona_handle="@novaellis (demo persona)",
        week_start=date(2026, 11, 30),  # a Monday
    )
    out = Path(__file__).resolve().parent / "dashboard.html"
    out.write_text(page, encoding="utf-8")
    print(f"Dashboard written to {out} ({len(page)} bytes)")


if __name__ == "__main__":
    main()
