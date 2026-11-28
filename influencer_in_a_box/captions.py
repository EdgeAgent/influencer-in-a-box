"""Caption builder — pillar templates -> hook + body + hashtags.

Every caption is run through the claims linter before it is returned.
A template that produces a banned claim fails loudly here, at build
time, instead of at the platform.
"""

from __future__ import annotations

from .claims_linter import assert_clean

DISCLOSURE = "Virtual creator — AI-made, human-run."

PILLAR_TEMPLATES: dict[str, dict] = {
    "gym": {
        "hooks": ["Strong session, simple plan.", "Showed up. That's the whole secret."],
        "body": "Kept it honest today — good form, steady pace, done before the playlist ended.",
        "hashtags": ["#gymlife", "#trainingday", "#strongnotsilent"],
    },
    "life": {
        "hooks": ["City day, no agenda.", "Out and about."],
        "body": "Coffee, a long walk, and nowhere I had to be. The soft days count too.",
        "hashtags": ["#citydays", "#slowliving", "#weekdaywanders"],
    },
    "style": {
        "hooks": ["Saturday fit check.", "Kept it simple tonight."],
        "body": "Pieces I actually reach for, on repeat. Comfort first, always.",
        "hashtags": ["#ootd", "#styleinspo", "#effortlessstyle"],
    },
    "cozy": {
        "hooks": ["Sunday reset.", "Couch, planner, quiet."],
        "body": "Looking back at the week and setting up the next one. Nothing fancy, just steady.",
        "hashtags": ["#sundayreset", "#cozyhome", "#weeklyrecap"],
    },
}

COMMON_HASHTAGS = ["#VirtualCreator", "#AIMade"]


def build_caption(pillar: str, *, detail: str = "", hook_index: int = 0) -> str:
    """Build a linter-clean caption for a pillar. Raises on unknown pillar
    or if the assembled caption fails the claims linter."""
    tpl = PILLAR_TEMPLATES.get(pillar)
    if tpl is None:
        raise ValueError(f"Unknown pillar '{pillar}'. Known: {sorted(PILLAR_TEMPLATES)}")
    hook = tpl["hooks"][hook_index % len(tpl["hooks"])]
    body = detail.strip() if detail.strip() else tpl["body"]
    tags = " ".join(tpl["hashtags"] + COMMON_HASHTAGS)
    caption = f"{hook}\n\n{body}\n\n{DISCLOSURE}\n{tags}"
    return assert_clean(caption)
