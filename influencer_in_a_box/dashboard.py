"""Dashboard — the control panel for one persona, rendered from live gate state.

His version of this play had a dashboard too: hundreds of personas,
thousands of posts, revenue screenshots. This one shows the opposite
numbers — one persona, every candidate's state, who approved what, what
got quarantined and why, and a pacing cap that cannot be exceeded.

``render_dashboard`` takes the actual :class:`QCGate` and
:class:`Scheduler` objects and returns one self-contained HTML page.
No server, no JavaScript framework, no external assets beyond the
repo's own banner/icon. Everything user-supplied is HTML-escaped.
"""

from __future__ import annotations

import html
from datetime import date, timedelta

from .qc_gate import QCGate
from .scheduler import Scheduler

PIPELINE_STAGES: list[tuple[str, str]] = [
    ("draft", "Draft"),
    ("qc_passed", "QC Passed"),
    ("approved", "Approved — ready"),
    ("posted", "Posted"),
]

_STATUS_LABEL = {
    "draft": "Draft",
    "qc_passed": "QC Passed",
    "approved": "Approved",
    "posted": "Posted",
    "quarantined": "Quarantined",
    "qc_failed": "QC Failed",
    "rejected": "Rejected",
}


def _esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def _candidate_card(cand) -> str:
    caption = cand.caption.strip()
    if len(caption) > 140:
        caption = caption[:137] + "..."
    approver_line = ""
    if cand.approver:
        approver_line = f'<div class="meta">Approved by {_esc(cand.approver)}</div>'
    return (
        '<div class="card">'
        f'<div class="card-top"><span class="cid">{_esc(cand.id)}</span>'
        f'<span class="pillar">{_esc(cand.pillar)}</span></div>'
        f'<div class="caption">{_esc(caption)}</div>'
        f"{approver_line}"
        "</div>"
    )


def render_dashboard(
    gate: QCGate,
    scheduler: Scheduler,
    *,
    persona_name: str,
    persona_handle: str,
    week_start: date,
    asset_prefix: str = "../assets",
) -> str:
    """Render the full dashboard page for one persona from live state."""
    candidates = list(gate.candidates.values())
    counts = {
        "posted": sum(1 for c in candidates if c.status == "posted"),
        "approved": sum(1 for c in candidates if c.status == "approved"),
        "in_pipeline": sum(1 for c in candidates if c.status in ("draft", "qc_passed")),
        "quarantined": len(gate.quarantine),
    }

    columns = []
    for status, label in PIPELINE_STAGES:
        cards = "".join(_candidate_card(c) for c in candidates if c.status == status)
        if not cards:
            cards = '<div class="empty">—</div>'
        columns.append(
            f'<section class="col"><h3>{_esc(label)}</h3>{cards}</section>'
        )

    schedule = scheduler.build_schedule(start=week_start, days=7, posts_per_day=1)
    day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    week_rows = "".join(
        "<tr>"
        f"<td>{day_names[entry.day.weekday()]}</td>"
        f"<td>{entry.day.isoformat()}</td>"
        f"<td>{_esc(entry.pillar)}</td>"
        f"<td>slot {entry.slot} of {scheduler.max_per_day}/day cap</td>"
        "</tr>"
        for entry in schedule
    )

    quarantine_rows = "".join(
        "<tr>"
        f"<td>{_esc(item['candidate_id'])}</td>"
        f"<td>{_esc(item['reason'])}</td>"
        "</tr>"
        for item in gate.quarantine
    ) or '<tr><td colspan="2">Nothing quarantined. The gate is doing its job quietly.</td></tr>'

    posted_rows = "".join(
        "<tr>"
        f"<td>{_esc(entry['candidate_id'])}</td>"
        f"<td>{_esc(entry['pillar'])}</td>"
        f"<td>{_esc(entry['approver'])}</td>"
        f"<td>{_esc(entry['posted_at'])}</td>"
        "</tr>"
        for entry in gate.posted_log
    ) or '<tr><td colspan="4">Nothing posted yet.</td></tr>'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_esc(persona_name)} — Influencer in a Box Dashboard</title>
<style>
  :root {{
    --navy:#0a1230; --navy2:#111c46; --panel:#131f4d;
    --gold:#d9a441; --gold2:#f0cd7e; --ink:#eef1ff; --muted:#9aa5cc;
    --red:#e0685f; --green:#5cc98a; --line:#26336e;
  }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--navy); color:var(--ink);
         font-family:Georgia,'Times New Roman',serif; }}
  .banner {{ width:100%; display:block; }}
  header {{ padding:20px 28px 4px; display:flex; align-items:center; gap:16px; }}
  header img {{ width:64px; height:64px; border-radius:14px; }}
  h1 {{ font-size:26px; margin:0; color:var(--gold2); }}
  .handle {{ color:var(--muted); font-size:15px; margin-top:2px; }}
  .rule {{ margin-left:auto; text-align:right; color:var(--gold); font-size:14px;
           border:1px solid var(--gold); border-radius:10px; padding:8px 12px; }}
  main {{ padding:16px 28px 36px; }}
  .stats {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
            gap:12px; margin:14px 0 22px; }}
  .stat {{ background:var(--panel); border:1px solid var(--line); border-radius:12px;
           padding:14px 16px; }}
  .stat .n {{ font-size:30px; color:var(--gold2); }}
  .stat .l {{ color:var(--muted); font-size:13px; text-transform:uppercase;
              letter-spacing:.08em; }}
  h2 {{ color:var(--gold2); font-size:19px; margin:26px 0 10px; }}
  .board {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:12px; }}
  .col {{ background:var(--navy2); border:1px solid var(--line); border-radius:12px; padding:12px; }}
  .col h3 {{ margin:2px 0 10px; font-size:14px; text-transform:uppercase;
             letter-spacing:.08em; color:var(--muted); }}
  .card {{ background:var(--panel); border:1px solid var(--line); border-left:3px solid var(--gold);
           border-radius:10px; padding:10px 12px; margin-bottom:10px; }}
  .card-top {{ display:flex; justify-content:space-between; font-size:12px; color:var(--muted); }}
  .pillar {{ color:var(--gold2); text-transform:uppercase; letter-spacing:.06em; }}
  .caption {{ font-size:14px; margin-top:6px; line-height:1.45; }}
  .meta {{ font-size:12px; color:var(--green); margin-top:6px; }}
  .empty {{ color:var(--muted); text-align:center; padding:8px; }}
  table {{ width:100%; border-collapse:collapse; background:var(--navy2);
           border:1px solid var(--line); border-radius:12px; overflow:hidden; }}
  th, td {{ text-align:left; padding:9px 12px; font-size:14px; border-bottom:1px solid var(--line); }}
  th {{ color:var(--muted); text-transform:uppercase; font-size:12px; letter-spacing:.08em; }}
  .q td {{ color:#f0b8b3; }}
  footer {{ color:var(--muted); font-size:13px; padding:0 28px 28px; }}
</style>
</head>
<body>
<img class="banner" src="{_esc(asset_prefix)}/banner.png" alt="Influencer in a Box">
<header>
  <img src="{_esc(asset_prefix)}/icon.png" alt="">
  <div>
    <h1>{_esc(persona_name)}</h1>
    <div class="handle">{_esc(persona_handle)} — one persona, run through the gate</div>
  </div>
  <div class="rule">THE ONE RULE<br>Nothing posts without QC + a named human approval.</div>
</header>
<main>
  <div class="stats">
    <div class="stat"><div class="n">{counts['posted']}</div><div class="l">Posted</div></div>
    <div class="stat"><div class="n">{counts['approved']}</div><div class="l">Approved — ready</div></div>
    <div class="stat"><div class="n">{counts['in_pipeline']}</div><div class="l">In pipeline</div></div>
    <div class="stat"><div class="n">{counts['quarantined']}</div><div class="l">Quarantined</div></div>
    <div class="stat"><div class="n">{scheduler.max_per_day}/day</div><div class="l">Pacing cap (hard)</div></div>
  </div>

  <h2>Pipeline</h2>
  <div class="board">
    {''.join(columns)}
  </div>

  <h2>This week — pillar rotation</h2>
  <table>
    <tr><th>Day</th><th>Date</th><th>Pillar</th><th>Pacing</th></tr>
    {week_rows}
  </table>

  <h2>Posted log</h2>
  <table>
    <tr><th>Candidate</th><th>Pillar</th><th>Approved by</th><th>Posted at</th></tr>
    {posted_rows}
  </table>

  <h2>Quarantine</h2>
  <table class="q">
    <tr><th>Candidate</th><th>Why it can never post</th></tr>
    {quarantine_rows}
  </table>
</main>
<footer>Generated from live gate state by Influencer in a Box. Farms get banned. Personas get followed.</footer>
</body>
</html>
"""
