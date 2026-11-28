"""Claims linter — captions are rejected in code, not by good intentions.

Scans caption text and REJECTS:
  * income / money claims
  * medical / health / results claims
  * "real person" deception (a persona must stay labelled virtual)
  * engagement-bait spam patterns

The banned-pattern list is data (``BANNED_PATTERNS``) so it can be audited,
extended, and tested without touching logic.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field


class ClaimsError(RuntimeError):
    """Raised when a caption fails the claims linter."""


# (category, regex, reason) — order matters only for reporting.
BANNED_PATTERNS: list[tuple[str, str, str]] = [
    # --- income / money claims -------------------------------------------------
    ("income_claim", r"\$\s?\d[\d,]*\s*(k|/month|per month|a month|a day|/day)?",
     "dollar amounts / income figures are never allowed in a persona caption"),
    ("income_claim", r"make (money|\$\d)", "income promise"),
    ("income_claim", r"earn(ed|ing)?\s+\$?\d", "earnings claim"),
    ("income_claim", r"\d+\s*k\s*/\s*month|\d+k a month|six figures|passive income",
     "income claim"),
    ("income_claim", r"quit your (day )?job|financial freedom|get rich",
     "income / lifestyle-money promise"),
    # --- medical / health / results claims ------------------------------------
    ("results_claim", r"lose \d+\s*(lbs?|kg|pounds|inches)", "weight-loss result claim"),
    ("results_claim", r"burn fat|melt fat|drop \d+\s*(lbs?|kg)", "body-result claim"),
    ("results_claim", r"transform your body in \d+", "transformation-timeline claim"),
    ("results_claim", r"guaranteed results|results guaranteed|guaranteed to work",
     "guaranteed-results claim"),
    ("results_claim", r"before and after|before/after", "before-and-after result framing"),
    ("medical_claim", r"cures?\b|heals?\b (your|my)|fixes your (back|knee|gut|hormones)",
     "medical claim"),
    ("medical_claim", r"clinically proven|doctor approved|detox(es|ing)? your",
     "medical claim"),
    # --- real-person deception --------------------------------------------------
    ("deception", r"i'?m a real (person|woman|girl|human|model)", "claims to be a real person"),
    ("deception", r"not ai\b|not a\.?i\.?\b|100% real|real human|no filter,? just me in real life",
     "denies being AI / claims to be a real human"),
    ("deception", r"i was born in|my real name is", "fabricated real-person biography claim"),
    # --- engagement-bait spam ---------------------------------------------------
    ("engagement_bait", r"comment\s+['\"][A-Z]{2,}['\"]\s+(and|to) (get|receive|win)",
     "comment-to-get bait"),
    ("engagement_bait", r"dm me ['\"][A-Z]{2,}['\"] (for|to get)", "DM-keyword bait"),
    ("engagement_bait", r"follow for follow|f4f|like for like|sub for sub",
     "follow-exchange spam"),
    ("engagement_bait", r"link in bio to (buy|get rich|earn)", "sales-funnel bait"),
]

_COMPILED = [(cat, re.compile(pat, re.IGNORECASE), reason) for cat, pat, reason in BANNED_PATTERNS]


@dataclass
class Violation:
    category: str
    pattern: str
    reason: str
    matched: str


@dataclass
class LintResult:
    ok: bool
    violations: list[Violation] = field(default_factory=list)

    def summary(self) -> str:
        if self.ok:
            return "clean"
        return "; ".join(f"[{v.category}] {v.reason} (matched: {v.matched!r})" for v in self.violations)


def lint_caption(text: str) -> LintResult:
    """Return a LintResult; never raises. Use assert_clean() at choke points."""
    if not text or not text.strip():
        return LintResult(ok=False, violations=[Violation("empty", "", "caption is empty", "")])
    violations: list[Violation] = []
    for category, regex, reason in _COMPILED:
        m = regex.search(text)
        if m:
            violations.append(Violation(category, regex.pattern, reason, m.group(0)))
    return LintResult(ok=not violations, violations=violations)


def assert_clean(text: str) -> str:
    """Return text unchanged if clean, else raise ClaimsError."""
    result = lint_caption(text)
    if not result.ok:
        raise ClaimsError(f"Caption rejected by claims linter: {result.summary()}")
    return text
