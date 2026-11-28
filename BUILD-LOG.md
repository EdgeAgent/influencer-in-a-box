# Build Log — Influencer in a Box

## Lineage

- **Hypothesis:** The AI-persona play from the viral "content farm" reel
  (hundreds of generated personas, ~20 posts/day each, revenue screenshots)
  inverts into a better, durable system when run as ONE labeled persona:
  locked anchor identity, a written Character Bible, QC + human approval
  enforced in code, claims linting, and pacing caps the scheduler refuses
  to exceed. Proof of the method: a live labeled virtual persona run with
  this exact discipline — 18 posts on Instagram, human approval on every post.
- **Built:** `influencer_in_a_box/` package (stdlib only) — `qc_gate.py`
  (candidate state machine, quarantine terminal, single `execute_post`
  choke point, approval requires recorded approver name + timestamp),
  `claims_linter.py` (banned patterns as data: income, medical/results,
  real-person deception, engagement bait), `scheduler.py` (7-day pillar
  rotation + pacing guard, default 1/day, absolute ceiling 3/day),
  `captions.py` (pillar templates, disclosure in every caption, linted
  before returning). Plus `persona/` (bible template + fictional example
  persona Nova Ellis), `docs/platform-rules.md`, and `examples/demo.py`
  (runnable end-to-end demo; all three guards fire on purpose).
- **Metric / result:** test suite green (below); demo exits 0 with the
  happy path posting through the gate and all three guards refusing.
- **Decision: KEEP.** Shipped as v0.1.0 local repo.
- **Name history:** built as "Persona Engine"; renamed at Kevin's direction
  to **Influencer in a Box** (`~/workspace/influencer-in-a-box`, package
  `influencer_in_a_box`) before the first commit, so git history starts clean.

## Test run — 2026-11-28 (real output)

Environment note: system Python is PEP-668 externally-managed and has no
pytest, so the suite was run in a throwaway venv (`/tmp/iib-venv`) with
pytest installed. The engine itself has zero dependencies.

```
$ python -m pytest -q
.........................                                                [100%]
25 passed in 1.28s
```

Coverage: gate blocks unapproved posting (draft + QC-passed states),
approval requires a recorded name and a prior QC pass, approved posts
exactly once, quarantine is terminal, selfie-with-both-hands-occupied
fails QC, anchor-not-compared fails QC, rejected can never post; linter
catches an income claim, a results claim, real-person deception, and
engagement bait, and passes a clean captioned disclosure; scheduler
rotation matches the 7-day template and refuses above-cap cadence both
at scheduling and at construction (no farm configs); every pillar's
built caption passes the linter with disclosure present; the shipped
demo runs clean via subprocess (`tests/test_demo.py`).

## Demo run — 2026-11-28 (real output, abridged)

```
$ python examples/demo.py
INFLUENCER IN A BOX — one candidate, end to end
[1] Caption built for pillar 'gym' ... Linter verdict: clean
[2] Candidate cand-0001: draft -> qc_passed -> approved (Demo Operator,
    2026-11-28T07:10:00-05:00) -> posted
[3] Week schedule at 1/day: Mon=gym, Tue=life, Wed=gym, Thu=life, Fri=gym,
    Sat=style, Sun=cozy
[Guard 1] Income-claim caption REJECTED by the linter ($1,200 matched)
[Guard 2] Three-armed candidate quarantined; posting refused (terminal)
[Guard 3] 20 posts/day refused at configuration AND at scheduling
Demo complete: 1 posted through the gate, 3 guards fired, 0 bypasses. (exit 0)
```

## Next steps (not done here)

- **Push to GitHub: NOT done.** Repo creation needs Kevin's signed-in
  browser session (same constraint as agent-company-os). Local commit is
  the backup-on-finish state; push queues for the next repo-creation moment.
- Suggested remote name: `influencer-in-a-box` under the same account as
  agent-company-os, public, MIT.

## Visual identity — 2026-11-28
- Hypothesis: a cinematic banner + a minimal gate/persona icon at the Company OS standard makes the repo read as a finished product, not a code dump — Kevin's standing bar (flat template art rejected 2026-11-28).
- Built: assets/banner.png (1600px wide, persona in a spotlight facing a doorway of golden light, navy + gold, no baked-in text), assets/icon.png (gold persona silhouette inside a glowing gate arch on navy), assets/social-preview.png (1200×630 center crop of the banner).
- QC: both images viewed by eye before wiring — no garbled text (none present), no broken anatomy, palette matches the Edge brand family. KEEP.
- Wiring: banner centered at the top of README.md, icon right-aligned beside the title, same layout pattern as agent-company-os.

## Dashboard — 2026-11-28
- Kevin's ask: "make it like a dashboard — like he had it" (the farm play's control panel), rebuilt our way.
- Built: influencer_in_a_box/dashboard.py renders one self-contained HTML page from LIVE QCGate + Scheduler state — stat cards (posted / approved / in pipeline / quarantined / hard pacing cap), pipeline board by status, 7-day pillar rotation, posted log with named approvers, quarantine list with reasons. All user text HTML-escaped (tested with a script-tag caption). Navy + gold styling on the repo's own banner/icon art.
- Demo: examples/build_dashboard.py runs a demo gate (1 posted, 1 approved, 1 QC-passed, 1 draft, 1 quarantined on a 3-arm frame) and writes examples/dashboard.html; README links it in the new Dashboard section.
- Tests: 29 passed (4 new dashboard tests: counts, escaping, quarantine/posted-log content, week rotation). KEEP.
