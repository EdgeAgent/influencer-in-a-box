"""Influencer in a Box — one credible persona, run with discipline."""

from .captions import build_caption
from .claims_linter import BANNED_PATTERNS, ClaimsError, assert_clean, lint_caption
from .qc_gate import Candidate, GateError, QCGate, QCRecord
from .scheduler import ABSOLUTE_CEILING_PER_DAY, DEFAULT_ROTATION, PacingError, Scheduler

__all__ = [
    "ABSOLUTE_CEILING_PER_DAY",
    "BANNED_PATTERNS",
    "Candidate",
    "ClaimsError",
    "DEFAULT_ROTATION",
    "GateError",
    "PacingError",
    "QCGate",
    "QCRecord",
    "Scheduler",
    "assert_clean",
    "build_caption",
    "lint_caption",
]
__version__ = "0.1.0"
