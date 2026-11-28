import pytest

from influencer_in_a_box.claims_linter import ClaimsError, assert_clean, lint_caption


def test_linter_catches_income_claim():
    result = lint_caption("I made $1,200 last month doing this!!")
    assert not result.ok
    assert any(v.category == "income_claim" for v in result.violations)


def test_linter_catches_results_claim():
    result = lint_caption("Lose 10 lbs in two weeks — guaranteed results!")
    assert not result.ok
    assert any(v.category in ("results_claim", "medical_claim") for v in result.violations)


def test_linter_catches_real_person_deception():
    result = lint_caption("I'm a real person, not AI, just me!")
    assert not result.ok
    assert any(v.category == "deception" for v in result.violations)


def test_linter_catches_engagement_bait():
    result = lint_caption('Comment "MCP" to get my free workflow')
    assert not result.ok
    assert any(v.category == "engagement_bait" for v in result.violations)


def test_clean_caption_passes():
    text = "Strong session, simple plan.\n\nVirtual creator — AI-made, human-run."
    assert lint_caption(text).ok
    assert assert_clean(text) == text


def test_assert_clean_raises():
    with pytest.raises(ClaimsError):
        assert_clean("Ask me how to earn $500 a day")
