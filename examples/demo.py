#!/usr/bin/env python3
"""Influencer in a Box — end-to-end demo (stdlib only).

Run it from the repo root:

    python examples/demo.py

Walks one candidate through the whole system — caption built and linted,
QC recorded, human approval recorded, posted through the single choke
point — then fires every guard on purpose so you can watch them refuse:

  1. an income-claim caption is rejected by the claims linter
  2. a quarantined candidate (three arms) can never be posted
  3. a 20-posts/day schedule is refused by the pacing guard
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from influencer_in_a_box.captions import build_caption
from influencer_in_a_box.claims_linter import ClaimsError, lint_caption
from influencer_in_a_box.qc_gate import GateError, QCGate, QCRecord
from influencer_in_a_box.scheduler import PacingError, Scheduler

APPROVER = "Demo Operator"


def good_qc(**over) -> QCRecord:
    base = dict(
        identity_traits_present=True, hands_count=2, arms_count=2,
        anatomy_notes="two hands, two arms, no extras",
        camera_holder="tripod", hands_occupied=False,
        camera_logic_ok=True, anchor_compared=True, anchor_match=True,
        reviewer=APPROVER,
    )
    base.update(over)
    return QCRecord(**base)


def main() -> int:
    print("=" * 68)
    print("INFLUENCER IN A BOX — one candidate, end to end")
    print("=" * 68)

    # -- 1. A caption is built from the pillar template and linted --------------
    caption = build_caption("gym")
    print("\n[1] Caption built for pillar 'gym' (linter runs before it returns):")
    print("-" * 68)
    print(caption)
    print("-" * 68)
    print(f"    Linter verdict: {'clean' if lint_caption(caption).ok else 'REJECTED'}")

    # -- 2. The candidate walks the gate: draft -> QC -> approval -> posted -----
    gate = QCGate()
    cand = gate.create_candidate(
        persona_id="nova-ellis",  # the fictional demo persona in persona/EXAMPLE-BIBLE.md
        image_ref="images/nova-001.webp",
        caption=caption,
        pillar="gym",
    )
    print(f"\n[2] Candidate {cand.id} created — status: {cand.status}")
    gate.record_qc(cand.id, good_qc())
    print(f"    QC recorded (identity, anatomy 2 hands/2 arms, tripod camera logic,")
    print(f"    anchor compared + matched) — status: {cand.status}")
    gate.approve(cand.id, approver=APPROVER, timestamp="2026-11-28T07:10:00-05:00")
    print(f"    Human approval recorded: {cand.approver} at {cand.approved_at} — status: {cand.status}")
    entry = gate.execute_post(cand.id)
    print(f"    Posted through the gate — status: {cand.status}")
    print(f"    Posted log entry: {entry}")

    # -- 3. The plan for the week ------------------------------------------------
    plan = Scheduler().build_schedule(start=date(2026, 11, 30), days=7)
    print(f"\n[3] This week's schedule (cap: 1 post/day): "
          + ", ".join(f"{p.day.strftime('%a')}={p.pillar}" for p in plan))

    print("\n" + "=" * 68)
    print("NOW THE GUARDS — each one refuses, on purpose")
    print("=" * 68)

    # -- Guard 1: the claims linter ----------------------------------------------
    bad_caption = "Ask me how I made $1,200 last month from my phone!!"
    result = lint_caption(bad_caption)
    print(f"\n[Guard 1] Income-claim caption: {bad_caption!r}")
    print(f"          Linter verdict: REJECTED — {result.summary()}")
    try:
        from influencer_in_a_box.claims_linter import assert_clean
        assert_clean(bad_caption)
    except ClaimsError as e:
        print(f"          assert_clean raised ClaimsError, as designed.")

    # -- Guard 2: quarantine is terminal ------------------------------------------
    bad = gate.create_candidate(
        persona_id="nova-ellis", image_ref="images/nova-002.webp",
        caption=build_caption("life"), pillar="life",
    )
    gate.record_qc(bad.id, good_qc(arms_count=3, anatomy_notes="three arms visible"))
    print(f"\n[Guard 2] Candidate {bad.id} failed QC (three arms) — status: {bad.status}")
    print(f"          Quarantine reason: {gate.quarantine[-1]['reason']}")
    try:
        gate.approve(bad.id, approver=APPROVER)
        gate.execute_post(bad.id)
        print("          ERROR: quarantined candidate posted!")
        return 1
    except GateError as e:
        print(f"          Posting refused: {e}")

    # -- Guard 3: the pacing guard --------------------------------------------------
    print(f"\n[Guard 3] Farm cadence: build a schedule at 20 posts/day")
    try:
        Scheduler(max_per_day=20)
        print("          ERROR: farm config accepted!")
        return 1
    except PacingError as e:
        print(f"          Refused at configuration: {e}")
    try:
        Scheduler().build_schedule(start=date(2026, 11, 30), days=1, posts_per_day=20)
        print("          ERROR: farm schedule accepted!")
        return 1
    except PacingError as e:
        print(f"          Refused at scheduling: {e}")

    print("\n" + "=" * 68)
    print("Demo complete: 1 posted through the gate, 3 guards fired, 0 bypasses.")
    print("=" * 68)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
