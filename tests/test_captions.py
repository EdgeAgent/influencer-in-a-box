import pytest

from influencer_in_a_box.captions import build_caption
from influencer_in_a_box.claims_linter import lint_caption


@pytest.mark.parametrize("pillar", ["gym", "life", "style", "cozy"])
def test_caption_builder_output_passes_linter(pillar):
    caption = build_caption(pillar)
    assert lint_caption(caption).ok, caption
    assert "Virtual creator" in caption  # disclosure is in every caption
    assert "#" in caption  # hashtag set present


def test_caption_builder_unknown_pillar():
    with pytest.raises(ValueError):
        build_caption("crypto")
