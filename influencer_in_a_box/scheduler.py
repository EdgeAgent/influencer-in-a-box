"""Scheduler — pillar rotation + rate-safe pacing guard.

The pacing guard is the anti-farm guardrail in code: it REFUSES any
schedule above the cap. Default is 1 post/day. The configurable ceiling
is 3/day — asking for more than that raises, it does not warn.

Why: on 2026-11-28 a burst of 10 posts in ~9 minutes on a real,
established account triggered an Instagram "confirm you're human"
verification checkpoint (mobile-number verification). Pacing is a
feature, not a limitation.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

ABSOLUTE_CEILING_PER_DAY = 3
DEFAULT_MAX_PER_DAY = 1

# Example 7-day rotation (Mon..Sun). Configure per persona in its bible.
DEFAULT_ROTATION: list[str] = ["gym", "life", "gym", "life", "gym", "style", "cozy"]


class PacingError(RuntimeError):
    """Raised when a schedule would exceed the pacing cap."""


@dataclass
class ScheduledPost:
    day: date
    pillar: str
    slot: int  # 1-based slot within the day


class Scheduler:
    def __init__(self, *, rotation: list[str] | None = None, max_per_day: int = DEFAULT_MAX_PER_DAY) -> None:
        if max_per_day < 1:
            raise PacingError("max_per_day must be at least 1.")
        if max_per_day > ABSOLUTE_CEILING_PER_DAY:
            raise PacingError(
                f"REFUSED: max_per_day={max_per_day} exceeds the absolute ceiling of "
                f"{ABSOLUTE_CEILING_PER_DAY}/day. Influencer in a Box does not do farm cadence."
            )
        self.rotation = list(rotation) if rotation else list(DEFAULT_ROTATION)
        if len(self.rotation) != 7:
            raise PacingError("rotation must have exactly 7 entries (Mon..Sun).")
        self.max_per_day = max_per_day

    def pillar_for(self, day: date) -> str:
        return self.rotation[day.weekday()]  # Monday = 0

    def build_schedule(self, *, start: date, days: int, posts_per_day: int = 1) -> list[ScheduledPost]:
        if posts_per_day < 1:
            raise PacingError("posts_per_day must be at least 1.")
        if posts_per_day > self.max_per_day:
            raise PacingError(
                f"REFUSED: {posts_per_day} posts/day exceeds this persona's cap of "
                f"{self.max_per_day}/day. Raise the cap explicitly (max {ABSOLUTE_CEILING_PER_DAY}) "
                "or slow down — bursts get accounts flagged."
            )
        out: list[ScheduledPost] = []
        for i in range(days):
            d = start + timedelta(days=i)
            for slot in range(1, posts_per_day + 1):
                out.append(ScheduledPost(day=d, pillar=self.pillar_for(d), slot=slot))
        return out
