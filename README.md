<p align="center"><img src="assets/banner.png" alt="Influencer in a Box — one persona, one gate" width="100%"></p>

# Influencer in a Box

<img align="right" src="assets/icon.png" alt="Influencer in a Box icon" width="110">

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Tests](https://img.shields.io/badge/tests-29%20passing-brightgreen)
![Dependencies](https://img.shields.io/badge/dependencies-stdlib%20only-green)
![QC Gate](https://img.shields.io/badge/QC%20%2B%20approval%20gate-enforced%20in%20code-red)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

**One credible persona beats 500 disposable ones.**

The viral version of this play goes like this: wire an image generator to an LLM, spin up hundreds of AI "girls," post ~20 videos a day from each, and screenshot the revenue. Influencer in a Box is the opposite bet — the anti-content-farm. One persona. A locked identity anchored to a single reference portrait. A written Character Bible. A QC checklist enforced in code. A human approver, by name, on every post. Pacing caps the scheduler *refuses* to exceed. AI labeling always on.

That discipline is not theory. It is the exact system behind a live, labeled virtual persona with 18 posts on Instagram — anchor-locked identity, human approval on every single post, zero selling during the growth phase. This repo is that system, open-sourced and cleaned up so anyone can run it the same way.

> **Farms get banned. Personas get followed.**

## Why pacing is a feature, not a limitation

On **2026-11-28**, a burst of **10 posts in ~9 minutes** on a real, weeks-old, otherwise well-behaved Instagram account triggered a **"confirm you're human" verification checkpoint** — mobile-number verification, account locked until a human cleared it. Ten posts. Nine minutes. A farm cadence (20/day × hundreds of accounts) doesn't scale past that wall; it runs straight into it. Influencer in a Box's scheduler defaults to **1 post/day** and has a hard ceiling of **3/day** that it refuses to exceed — in code, not in a README promise.

## The one rule

> **Nothing posts without a QC pass and a recorded human approval.**

Every candidate moves through one state machine (`influencer_in_a_box/qc_gate.py`): `draft → qc_passed → approved → posted`. Fail QC and the candidate is **quarantined** — terminal for posting, forever. `execute_post` is the single choke point to `posted`, and it refuses drafts, QC-passed-but-unapproved candidates, quarantined items, rejected items, and double-posts. The test suite proves each of those refusals.

## Features

- **Character Bible system** (`persona/`) — locked identity traits, one anchor feature checked in every frame, voice, pillar rotation, never-do list, and monetization gates that open strictly in order. Ships with a blank template and a filled example for a fictional demo persona.
- **QC gate enforced in code** (`influencer_in_a_box/qc_gate.py`) — identity traits present, anatomy check recorded (hands/arms counted — a third arm is an automatic fail), camera-logic check (who is supposedly holding the camera vs. which hands are occupied — both hands busy + selfie framing = automatic fail), and anchor comparison recorded. Approval requires a human approver **name + timestamp**.
- **Claims linter** (`influencer_in_a_box/claims_linter.py`) — scans every caption and rejects income/money claims, medical/health/results claims, "real person" deception, and engagement-bait spam patterns. The banned-pattern list is auditable data, not buried regex.
- **Rate-safe scheduler** (`influencer_in_a_box/scheduler.py`) — 7-day pillar rotation (gym / life / gym / life / gym / style / cozy in the example config) plus a pacing guard: default max 1 post/day, configurable ceiling 3/day, and any schedule above the cap is **refused**, not warned about.
- **Caption builder** (`influencer_in_a_box/captions.py`) — hook + body + hashtag set from pillar templates, with the virtual-creator disclosure line in every caption — and every caption runs through the claims linter before it is returned.
- **Platform rules, written down** (`docs/platform-rules.md`) — AI labeling always on, disclosure to audiences/sponsors/buyers, why mass automation gets flagged and banned, and human-in-the-loop posting via official routes only. Influencer in a Box deliberately ships **no auto-poster**.

## Dashboard

The farm version of this play had a dashboard too — hundreds of personas, thousands of posts, revenue screenshots. This one shows the opposite numbers: one persona, every candidate's state, who approved what, what got quarantined and why, and the pacing cap that cannot be exceeded.

`influencer_in_a_box/dashboard.py` renders a single self-contained HTML page from the **live** gate and scheduler state — pipeline board (draft → QC passed → approved → posted), the week's pillar rotation, the posted log with named approvers, and the quarantine list with reasons. No server, no framework.

<p align="center"><img src="assets/dashboard.png" alt="Influencer in a Box dashboard — pipeline, pacing cap, posted log and quarantine, rendered from live gate state" width="100%"></p>

See it live: **[examples/dashboard.html](examples/dashboard.html)** — regenerate it from a demo run of the gate any time:

```bash
python examples/build_dashboard.py
```

## Architecture

```mermaid
flowchart TD
    BIBLE["Character Bible<br/>locked identity · anchor feature · voice · pillars"]
    GEN["Generation<br/>from the anchor portrait only"]
    QC{{"QC GATE<br/>identity · anatomy · camera logic · anchor"}}
    LINT["Claims Linter<br/>no income / medical / results / deception / bait"]
    SCHED["Scheduler<br/>pillar rotation · pacing cap enforced"]
    HUMAN["Human approver<br/>name + timestamp, exact image + caption"]
    POST["Posted<br/>via official app/UI, by a person"]
    QUAR["Quarantine<br/>terminal — can never post"]

    BIBLE --> GEN --> QC
    QC -->|fail| QUAR
    QC -->|pass| LINT --> SCHED --> HUMAN
    HUMAN -->|approve| POST
    HUMAN -->|reject| QUAR
```

## Quickstart (under 2 minutes)

No API keys. No dependencies — Python 3.10+ standard library only.

```bash
git clone <this-repo>
cd influencer-in-a-box

python examples/demo.py      # watch one candidate go through the whole system — and every guard fire
python3 -m pytest            # prove the gates hold
```

**Start with the demo.** [`examples/demo.py`](examples/demo.py) walks one candidate end-to-end — caption built and linted, QC recorded, human approval recorded by name, posted through the single choke point — then fires the guards on purpose: an income-claim caption rejected by the linter, a quarantined three-armed candidate refused at posting, and a 20-posts/day farm schedule refused by the pacing guard. Exact run command, from the repo root:

```bash
python examples/demo.py
```

Use it in code:

```python
from datetime import date
from influencer_in_a_box.qc_gate import QCGate, QCRecord
from influencer_in_a_box.captions import build_caption
from influencer_in_a_box.scheduler import Scheduler

gate = QCGate()
cand = gate.create_candidate(
    persona_id="nova-ellis",               # the fictional demo persona
    image_ref="images/nova-001.webp",
    caption=build_caption("gym"),          # linter-clean, disclosure included
    pillar="gym",
)
gate.record_qc(cand.id, QCRecord(
    identity_traits_present=True, hands_count=2, arms_count=2,
    anatomy_notes="two hands, two arms, no extras",
    camera_holder="tripod", hands_occupied=False,
    camera_logic_ok=True, anchor_compared=True, anchor_match=True,
    reviewer="Operator",
))
gate.approve(cand.id, approver="Operator")  # a name + timestamp, recorded
gate.execute_post(cand.id)                  # the only road to "posted"

Scheduler().build_schedule(start=date(2026, 11, 30), days=7)  # 7 posts, 1/day
Scheduler().build_schedule(start=date(2026, 11, 30), days=7, posts_per_day=10)
# -> PacingError: REFUSED. That's the point.
```

## Run the tests

```bash
pip install pytest   # the only dev dependency; the engine itself is stdlib-only
python3 -m pytest
# fallback: python3 tests/run_tests.py
```

Tests cover (25 tests): the gate blocks unapproved posting (draft and QC-passed states), approval requires a recorded name, approved posts exactly once, quarantine is terminal for posting, the selfie/both-hands-occupied frame fails QC, the linter catches an income claim, a results claim, real-person deception, and engagement bait, the scheduler refuses above-cap cadence (including at construction — no farm configs), and every pillar's built caption passes the linter with disclosure present.

## The method, in short

1. **Write the bible before you generate anything.** Locked traits, one anchor feature, voice, pillars, never-do list.
2. **Generate from the anchor, only.** Every image uses the single anchor portrait as its identity reference.
3. **QC by eye, recorded in code.** Anatomy, camera logic, anchor match — written down per candidate, not eyeballed and forgotten.
4. **Lint every caption.** No claims the persona can't cash. No deception. No bait.
5. **A human approves the exact post.** Name + timestamp. Approval covers only what the approver actually saw.
6. **Post like a person.** 1/day by default. Through the official app, by hand.
7. **Monetization gates open in order, never early.** Growth first. No selling, no funnels, no income claims — ever.

## Honest limits

| Piece | Status |
|---|---|
| QC + approval gate, claims linter, scheduler, caption builder | **Real.** Enforced in code, covered by tests. |
| Character Bible template + example | **Real documents.** The example persona (Nova Ellis) is fictional — no accounts, no posts, no audience. |
| Image generation | **Not included.** Influencer in a Box starts where generation ends: bring your own generator, always generating from your anchor portrait. |
| Posting | **Deliberately manual.** No auto-poster, no unofficial APIs, no credential handling. The last step is a human in the official app — on purpose. |
| Account safety | **No guarantees.** Pacing, labeling, and human posting reduce platform risk; they cannot eliminate it. A checkpoint can still happen (see above — it happened to us at 10 posts). |
| Revenue | **Not claimed.** There are no income figures in this repo because there is nothing honest to put there. Any version of this play that leads with a revenue screenshot is selling you the screenshot. |
| The live proof persona | **Real, and not included.** Her bible, images, and account details are private and are not in this repo. What ships here is the method and the machinery, not her files. |

## Layout

```
README.md                  this file
BUILD-LOG.md               build lineage: hypothesis, test output, keep/discard
persona/
  BIBLE-TEMPLATE.md        the Character Bible template — fill it, lock it
  EXAMPLE-BIBLE.md         filled bible for Nova Ellis, a fictional demo persona
influencer_in_a_box/
  __init__.py              public API
  qc_gate.py               THE gate: draft -> qc_passed -> approved -> posted; quarantine is terminal
  claims_linter.py         caption scanner: income / medical / results / deception / bait — rejected in code
  scheduler.py             pillar rotation + pacing guard (default 1/day, ceiling 3/day, refuses above cap)
  captions.py              pillar caption builder; every caption linted before it returns
docs/
  platform-rules.md        labeling, disclosure, why farms get banned, human-in-the-loop posting
examples/
  demo.py                  runnable end-to-end demo: one candidate through the gate + every guard firing
tests/
  test_qc_gate.py          gate enforcement tests
  test_claims_linter.py    linter tests
  test_scheduler.py        rotation + pacing refusal tests
  test_captions.py         builder output passes the linter
  run_tests.py             fallback runner
```

## License

MIT
