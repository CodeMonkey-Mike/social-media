"""Tests for the lane-3 plan check (queue_writer.validate_lane3_plan): every queue entry the check lets through has a
key, its `id` or else its `image_id` (D1-8-T12, 2026-12-21).

run.py repurpose builds the repurpose graph's `expected_entries` ({queue key: [each entry's id, else its image_id]})
right after this check, and the graph's verify nodes look every entry up by that key; RepurposeState types the keys
`str`. That holds because the check refuses, under each of the six queue keys, an entry with neither: the x_tweets
rule asks for `image_id`, the other five ask for `id`. These tests pin it, so the type can't go stale unseen.

Stand-ins only: a made-up plan, and the check's queue and image folders are empty folders in pytest's temp folder
(its defaults are the real queues and images, which it reads for image ids already used).

Run: python -m pytest -q -p no:cacheprovider repurpose/scripts/test_lane3_plan_entry_ids.py
"""
from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import pytest

import queue_writer as qw

PLAN: dict[str, Any] = {
    "batch": "stand-in", "date": "2026-12-01", "source_transcript": "transcripts/stand-in_plain.txt",
    "images": [{"purpose": "x-tweets", "image_id": "0a1b2c3d", "slug": "fast-blocks", "prompt": "a fast block"},
               {"purpose": "ig-single", "image_id": "0a1b2c3d", "slug": "fast-blocks", "prompt": "a fast block"},
               {"purpose": "yt-posts", "image_id": "1a1b2c3d", "slug": "slide-one", "prompt": "a slide"}],
    "x_tweets": [{"tweet": "Kaspa blocks are fast.", "hook": "Fast blocks", "image_id": "0a1b2c3d"}],
    "x_threads": [{"id": "thread-stand-in", "topic": "blocks", "variation_label": "explainer",
                   "tweets": [{"text": f"Tweet {i}.", "hook": "Blocks"} for i in range(5)]}],
    "x_polls": [{"id": "poll-stand-in", "topic": "blocks", "tweet_text": "Which is faster?", "hook": "Speed",
                 "options": ["Kaspa", "Other"], "duration": "1d", "eligible_topic": "kaspa"}],
    "yt_posts": [{"id": "yt-post-stand-in", "topic": "blocks", "variation_label": "carousel", "body_style": "short",
                  "cta_target": "channel", "body": "Blocks.", "images": [{"image_id": "1a1b2c3d"}]}],
    "yt_text_polls": [{"id": "yt-text-poll-stand-in", "topic": "blocks", "question_text": "Faster?",
                       "options": ["Yes", "No"]}],
    "ig_single": [{"id": "ig-kaspa-stand-in", "caption": "Kaspa blocks.", "hook": "Fast", "hashtags": "#kaspa",
                   "image_id": "0a1b2c3d", "kaspa_subject": True}],
}


def check(plan: dict[str, Any], tmp_path: Path) -> list[dict[str, Any]]:
    """The plan check, with its queue and image folders in the temp folder."""
    (tmp_path / "data").mkdir(exist_ok=True)
    (tmp_path / "images").mkdir(exist_ok=True)
    return qw.validate_lane3_plan(plan, data_dir=tmp_path / "data", images_base=tmp_path / "images")


def test_the_stand_in_plan_passes_and_every_entry_has_a_key(tmp_path: Path) -> None:
    plan = copy.deepcopy(PLAN)
    assert check(plan, tmp_path) == plan["images"]
    for key in qw.QUEUE_FILES:
        assert all(isinstance(e.get("id") or e.get("image_id"), str) for e in plan[key]), key


def test_an_entry_with_neither_id_is_refused_under_every_queue_key(tmp_path: Path) -> None:
    for key in qw.QUEUE_FILES:
        plan = copy.deepcopy(PLAN)
        for name in ("id", "image_id"):
            plan[key][0].pop(name, None)
        with pytest.raises(SystemExit) as refused:
            check(plan, tmp_path)
        message = str(refused.value)
        assert message.startswith(f"lane3-plan INVALID: {key}[0]: missing "), message
        assert ("'image_id'" if key == "x_tweets" else "'id'") in message, message
