from datetime import date

import pytest

from influencer_in_a_box.scheduler import PacingError, Scheduler


def test_rotation_matches_week_template():
    sched = Scheduler()
    monday = date(2026, 11, 23)  # a Monday
    pillars = [sched.pillar_for(date(2026, 11, 23 + i)) for i in range(7)]
    assert pillars == ["gym", "life", "gym", "life", "gym", "style", "cozy"]
    assert monday.weekday() == 0


def test_default_schedule_is_one_per_day():
    sched = Scheduler()
    plan = sched.build_schedule(start=date(2026, 11, 23), days=7)
    assert len(plan) == 7


def test_scheduler_refuses_above_cap_cadence():
    sched = Scheduler()  # default cap: 1/day
    with pytest.raises(PacingError):
        sched.build_schedule(start=date(2026, 11, 23), days=7, posts_per_day=10)


def test_scheduler_refuses_farm_ceiling_at_construction():
    with pytest.raises(PacingError):
        Scheduler(max_per_day=20)


def test_configured_cap_of_three_is_allowed_but_not_four():
    sched = Scheduler(max_per_day=3)
    plan = sched.build_schedule(start=date(2026, 11, 23), days=2, posts_per_day=3)
    assert len(plan) == 6
    with pytest.raises(PacingError):
        sched.build_schedule(start=date(2026, 11, 23), days=1, posts_per_day=4)
