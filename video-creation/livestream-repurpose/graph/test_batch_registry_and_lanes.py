"""Pins what batch_graph.py does with a batch's entry in batches.json, with the posting queues and in the lanes status
report (Mike's order D3-1, roadmap D3): the same before and after that code is cut into modules of its own.

Every call goes through batch_graph's own names, because run.py and the graph's nodes call those. The `world` fixture runs
before each test: it points every path batch_graph would read or write into pytest's temp folder, stops the clock's date
and puts it all back afterwards. So the real batches.json and the queues are never read or written, and nothing live runs.
A step's time ("at") is the one value not compared.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_batch_registry_and_lanes.py
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any, Self, cast

import pytest

import batch_graph as bg

SCRIPTS = Path(__file__).resolve().parents[3] / "repurpose" / "scripts"   # the real queue_writer.py: it only defines things
QUEUES = Path("schedule-tweets") / "data"
UPDATED = "already registered (briefs/pipelines updated)"
PASS_GATE = "self-QA PASS"


class FixedDate(date):
    @classmethod
    def today(cls) -> Self:
        return cls(2026, 12, 23)


@pytest.fixture(autouse=True)
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The made-up repo: an empty folder that batch_graph takes for the real one until the test is over."""
    def no_beat(state: object, node: str, event: str) -> None:
        return None

    swaps: dict[str, object] = {
        "REPO_ROOT": tmp_path, "BATCHES": tmp_path / "batches.json", "SHORTS": tmp_path / "shorts",
        "MEDIA": tmp_path / "media", "TRANSCRIPTS": tmp_path / "transcripts", "LANE3_OUT": tmp_path / "lane3",
        "SHORTS_QUEUE": tmp_path / QUEUES / "shorts.json", "LONGS_FILE": tmp_path / QUEUES / "longs.json",
        "date": FixedDate, "_beat": no_beat}
    for name, value in swaps.items():
        monkeypatch.setattr(bg, name, value)
    monkeypatch.syspath_prepend(SCRIPTS)
    return tmp_path


def text(data: object, indent: int = 2) -> str:
    return json.dumps(data, indent=indent, ensure_ascii=False)


def put(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def put_batches(world: Path, *entries: dict[str, Any]) -> None:
    put(world / "batches.json", text({"batches": list(entries)}))


# ── the registry: reg_entry, reg_write, pipelines ───────────────────────────────────────────────────────────────────
def test_reg_entry_gives_the_batchs_own_entry(world: Path) -> None:
    put_batches(world, {"batch": "nvidia", "date": "2026-11-24"}, {"batch": "kaspa", "date": "2026-09-10"})
    assert bg.reg_entry("kaspa") == {"batch": "kaspa", "date": "2026-09-10"}
    assert bg.reg_entry("kas") is None


@pytest.mark.parametrize("content", [None, '[{"batch": "kaspa"}]', '{"batches": [{"bat', '{"about": "no batches yet"}'])
def test_reg_entry_finds_nothing_in_a_file_that_holds_no_registry(world: Path, content: str | None) -> None:
    if content is not None:
        put(world / "batches.json", content)
    assert bg.reg_entry("kaspa") is None


@pytest.mark.parametrize("indent", [2, 4])
def test_reg_write_replaces_the_entry_in_place_and_keeps_the_files_form(world: Path, indent: int) -> None:
    one, two, new = {"batch": "one"}, {"batch": "kaspa", "title": "old", "note": "x"}, {"batch": "kaspa", "title": "Más 🚀"}
    put(world / "batches.json", text({"$doc": "señal 📋", "batches": [one, two, {"batch": "last"}]}, indent))
    bg.reg_write(new)
    raw = (world / "batches.json").read_bytes()
    assert raw == text({"$doc": "señal 📋", "batches": [one, new, {"batch": "last"}]}, indent).encode("utf-8")
    assert "Más 🚀".encode("utf-8") in raw
    assert b"\r" not in raw


def test_reg_write_appends_a_new_entry_and_gives_a_one_line_file_an_indent_of_two(world: Path) -> None:
    put(world / "batches.json", '{"batches": [{"batch": "one"}]}')
    bg.reg_write({"batch": "kaspa"})
    assert (world / "batches.json").read_bytes() == text({"batches": [{"batch": "one"}, {"batch": "kaspa"}]}).encode("utf-8")


def test_pipelines_is_an_empty_dict_when_there_are_none(world: Path) -> None:
    put_batches(world, {"batch": "kaspa", "pipelines": {"shorts": "active"}}, {"batch": "bare"},
                {"batch": "null", "pipelines": None})
    assert bg.pipelines("kaspa") == {"shorts": "active"}
    assert (bg.pipelines("bare"), bg.pipelines("null"), bg.pipelines("not-there")) == ({}, {}, {})


# ── the register node ───────────────────────────────────────────────────────────────────────────────────────────────
def register(**extras: object) -> tuple[str, str]:
    """Runs the node for batch `kaspa`. It returns its step and nothing else: here that step's status and detail."""
    out = bg.register(cast(bg.BatchState, {"batch": "kaspa", "source": None, **extras}))
    assert list(out) == ["steps"]
    step = out.get("steps", {})["register"]
    assert list(step) == ["status", "detail", "at"]
    return step["status"], step["detail"]


def new_entry(shorts: str = "active", longform: str = "done", **changes: object) -> dict[str, Any]:
    return {"batch": "kaspa", "track": "livestream-repurpose", "status": "active", "date": "2026-12-23",
            "livestream_title": "kaspa LOW BPS VERTICAL", "title": None, "shorts_source": None,
            "source_media": "media/kaspa/kaspa LOW BPS VERTICAL.mp4",
            "transcript_plain": "transcripts/kaspa LOW BPS VERTICAL/kaspa LOW BPS VERTICAL_plain.txt",
            "transcripts_dir": "transcripts/kaspa LOW BPS VERTICAL",
            "dashboard": None, "directories": ["video-creation/shorts/kaspa"],
            "pipelines": {"shorts": shorts, "repurpose": "pending", "longform": longform},
            "note": "registered by the batch orchestrator 2026-12-23", **changes}


@pytest.mark.parametrize(("extras", "detail", "entry"), [
    ({}, "batches.json entry created", new_entry()),
    ({"skip_shorts": True}, "batches.json entry created", new_entry(shorts="skip")),
    ({"skip_longform": True}, "batches.json entry created", new_entry(longform="skip")),
    ({"lane3_brief": "no polls", "clip_brief": "only do 4 clips"}, "batches.json entry created (+briefs)",
     new_entry(briefs={"lane3": "no polls", "clips": "only do 4 clips"})),
    ({"lane3_brief": None, "clip_brief": "only do 4 clips"}, "batches.json entry created (+briefs)",
     new_entry(briefs={"clips": "only do 4 clips"})),
    ({"lane3_brief": "", "clip_brief": None}, "batches.json entry created", new_entry()),
])
def test_register_writes_a_new_batchs_entry(world: Path, extras: dict[str, object], detail: str,
                                            entry: dict[str, Any]) -> None:
    put_batches(world, {"batch": "one"})
    assert register(**extras) == ("ran", detail)
    assert (world / "batches.json").read_text(encoding="utf-8") == text({"batches": [{"batch": "one"}, entry]})


def test_a_new_entry_takes_its_names_from_the_recordings_folder_and_its_title_from_the_meta_file(world: Path) -> None:
    put_batches(world)
    put(world / "recordings" / "Kaspa Night" / "longform-meta.json", text({"title": "¡Kaspa! 🚀"}))
    assert register(source=str(world / "recordings" / "Kaspa Night" / "raw.mkv")) == ("ran", "batches.json entry created")
    name = "Kaspa Night LOW BPS VERTICAL"
    assert bg.reg_entry("kaspa") == new_entry(
        livestream_title=name, title="¡Kaspa! 🚀", source_media=f"recordings/Kaspa Night/{name}.mp4",
        transcript_plain=f"transcripts/{name}/{name}_plain.txt", transcripts_dir=f"transcripts/{name}")


ACTIVE = {"shorts": "active", "repurpose": "done"}


@pytest.mark.parametrize(("pipelines", "briefs", "extras"), [
    (ACTIVE, {}, {}),
    (ACTIVE, {}, {"skip_longform": True}),
    ({"shorts": "skip", "repurpose": "pending"}, {}, {"skip_shorts": True}),
    (ACTIVE, {"lane3": "no polls", "clips": "4 clips"}, {"lane3_brief": "no polls", "clip_brief": "4 clips"}),
    (ACTIVE, {"lane3": "no polls"}, {"lane3_brief": None, "clip_brief": ""}),
])
def test_register_leaves_a_registered_batch_alone_when_nothing_changed(
        world: Path, pipelines: dict[str, str], briefs: dict[str, str], extras: dict[str, object]) -> None:
    on_one_line = json.dumps({"batches": [{"batch": "kaspa", "pipelines": pipelines, "briefs": briefs}]})
    put(world / "batches.json", on_one_line)
    assert register(**extras) == ("skipped", "already registered")
    assert (world / "batches.json").read_text(encoding="utf-8") == on_one_line      # not even written again


@pytest.mark.parametrize(("before", "extras", "after"), [
    ({"pipelines": {"shorts": "active"}}, {}, {"pipelines": {"shorts": "active", "repurpose": "pending"}}),
    ({"note": "by hand"}, {}, {"note": "by hand", "pipelines": {"repurpose": "pending"}}),
    ({"pipelines": ACTIVE}, {"skip_shorts": True}, {"pipelines": {"shorts": "skip", "repurpose": "done"}}),
    ({"pipelines": {"repurpose": "done"}}, {"skip_shorts": True}, {"pipelines": {"repurpose": "done", "shorts": "skip"}}),
    ({"pipelines": ACTIVE}, {"lane3_brief": "no polls"}, {"pipelines": ACTIVE, "briefs": {"lane3": "no polls"}}),
    ({"briefs": {"clips": "4 clips", "lane3": "no polls"}, "pipelines": ACTIVE},
     {"clip_brief": "5 clips", "lane3_brief": "no polls"},
     {"briefs": {"clips": "5 clips", "lane3": "no polls"}, "pipelines": ACTIVE}),
])
def test_register_brings_a_registered_batchs_entry_up_to_date(
        world: Path, before: dict[str, Any], extras: dict[str, object], after: dict[str, Any]) -> None:
    put_batches(world, {"batch": "kaspa", **before})
    assert register(**extras) == ("ran", UPDATED)
    assert (world / "batches.json").read_text(encoding="utf-8") == text({"batches": [{"batch": "kaspa", **after}]})


def test_register_in_stub_mode_reads_and_writes_nothing(world: Path) -> None:
    assert register(stub="ok", skip_shorts=True) == ("stub", "")
    assert list(world.iterdir()) == []


# ── the posting queues ──────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("content", "queued"), [
    ('{"longs": [{"id": "1-kaspa", "batch": "other"}, "a note"]}', True),
    ('{"longs": [{"id": "1", "batch": "kaspa"}]}', True),
    ('[{"batch": "kaspa"}]', True),
    ('{"longs": [{"id": "kaspa-1"}, {"id": "1kaspa"}, {"title": "kaspa"}]}', False),
    ('{"batch": "kaspa"}', False),
    (None, False),
])
def test_longs_has_finds_a_batch_by_its_batch_field_or_the_end_of_the_id(
        world: Path, content: str | None, queued: bool) -> None:
    if content is not None:
        put(world / QUEUES / "longs.json", content)
    assert bg.longs_has("kaspa") is queued


SHORTS_ROWS: list[object] = [
    {"batch": "other", "id": "1-20260101-x", "source_clip": "not-ours"}, "a note",
    {"batch": "kaspa", "id": "by hand", "source_clip": "from-source", "slug": "a", "video_path": "shorts/k/1.mp4"},
    {"batch": "kaspa", "id": "2-20261203-b", "source_clip": None, "slug": "from-slug", "video_path": "shorts/k/2.mp4"},
    {"batch": "kaspa", "id": "3-2026-12-05-c", "video_path": "shorts/k/3-from-file.mp4"}]


@pytest.mark.parametrize("queue", [{"shorts": SHORTS_ROWS}, SHORTS_ROWS])
def test_a_batchs_shorts_are_counted_and_named(world: Path, queue: object) -> None:
    put(world / QUEUES / "shorts.json", text(queue))
    assert bg.shorts_queued("kaspa") == 3
    assert getattr(bg, "_queued_slugs")("kaspa") == {"from-source", "from-slug", "3-from-file"}


@pytest.mark.parametrize("content", [None, '{"about": "no shorts list"}', '{"shorts": []}'])
def test_a_shorts_queue_without_rows_has_nothing_of_the_batch(world: Path, content: str | None) -> None:
    if content is not None:
        put(world / QUEUES / "shorts.json", content)
    assert bg.shorts_queued("kaspa") == 0
    assert getattr(bg, "_queued_slugs")("kaspa") == set()
    assert getattr(bg, "_queued_date")("kaspa") is None


@pytest.mark.parametrize(("ids", "first"), [
    (["2-20261203-b", "3-20261209-c"], "2026-12-03"),
    (["3-2026-12-05-c"], "2026-12-05"),
    (["by hand", "3-2026-12-05-c"], "2026-12-05"),
    (["by hand"], None),
])
def test_queued_date_is_the_first_date_in_the_batchs_ids(world: Path, ids: list[str], first: str | None) -> None:
    rows = [{"batch": "other", "id": "1-20260101-x"}] + [{"batch": "kaspa", "id": i} for i in ids]
    put(world / QUEUES / "shorts.json", text({"shorts": rows}))
    assert getattr(bg, "_queued_date")("kaspa") == first


def test_queue_counts_a_row_by_its_key_in_the_lane_3_plan_or_by_its_batch(world: Path) -> None:
    put(world / QUEUES / "x-tweets.json", text({"tweets": [
        {"image_id": "a1b2c3d4", "tweet": "with an image"}, {"tweet": "plain words"}, "a note",
        {"tweet": "someone else's"}, {"note": "no key at all"}, {"tweet": "not in the plan", "batch": "kaspa"}]}))
    put(world / QUEUES / "yt-posts.json", text([{"id": "yt-1"}, {"id": "yt-2"}]))
    put(world / QUEUES / "x-polls.json", text({"about": "no polls list"}))
    keyless = {"x-tweets": 1, "x-threads": 0, "x-polls": 0, "yt-posts": 0, "yt-text-polls": 0, "ig-single-image": 0}
    assert bg.queue_counts("kaspa") == keyless      # no plan on disk: only the row that names its batch
    put(world / "lane3" / "kaspa-lane3-plan.json", text({
        "x_tweets": [{"image_id": "a1b2c3d4", "tweet": "edited since"}, {"tweet": "plain words"}, {"why": "no key"}, "x"],
        "x_threads": [{"id": "held-back"}], "x_polls": None, "yt_posts": [{"id": "yt-2"}]}))
    assert list(bg.queue_counts("kaspa").items()) == list({**keyless, "x-tweets": 3, "yt-posts": 1}.items())


# ── the lanes status report ─────────────────────────────────────────────────────────────────────────────────────────
def clip(slug: str, phase: str = "5B", gate: str = "") -> dict[str, str]:
    return {"slug": slug, "phase": phase, "gate": gate}


def built(slug: str) -> dict[str, str]:
    return clip(slug, "7-built", PASS_GATE)


def put_progress(world: Path, clips: list[dict[str, str]], **rest: object) -> None:
    put(world / "shorts" / "kaspa" / "progress.json", text({"clips": clips, **rest}))


def put_queued(world: Path, *slugs: str) -> None:
    put(world / QUEUES / "shorts.json", text({"shorts": [{"batch": "kaspa", "slug": s} for s in slugs]}))


@pytest.mark.parametrize(("clips", "rest", "queued", "words"), [
    ([clip("a"), clip("b"), clip("gone", gate="deleted-4b")], {}, ["a", "b"], "published (queue staged)"),
    ([clip("a"), built("b"), clip("c")], {}, ["a"], "1/3 staged, 0 built awaiting publish, 2 building; PENDING"),
    ([built("a"), built("b"), clip("c")], {"phase": "6-transcribed"}, ["a"],
     "1/3 staged, 1 built awaiting publish, 1 building; PENDING"),
    ([built("a"), built("b")], {"phase": "6-transcribed"}, [], "built, publish PENDING"),
    ([built("a"), clip("b", "7-built", "FAIL"), clip("c", "7-render", PASS_GATE)], {"phase": "6-transcribed"}, [],
     "finished, builds PENDING"),
    ([clip("a")], {"phase": "5B-desilenced", "gates": {"4b": {}, "2nd": {}}}, [], "tightened, 2nd review approved"),
    ([clip("a")], {"phase": "5B-desilenced", "gates": {"4b": {}}}, [], "tightened, 2nd review PENDING (HITL)"),
    ([clip("a")], {"phase": "4-cut", "gates": {"4b": {}}}, [], "cut, 4b review approved"),
    ([clip("a")], {"gates": None}, [], "cut, 4b review PENDING (HITL)"),
    ([clip("gone", gate="deleted-4b")], {}, ["gone"], "PENDING (no clip-plan)"),
])
def test_lane_2_in_words_from_its_shorts(world: Path, clips: list[dict[str, str]], rest: dict[str, object],
                                         queued: list[str], words: str) -> None:
    put_batches(world, {"batch": "kaspa"})
    put_progress(world, clips, **rest)
    put_queued(world, *queued)
    status = bg.lanes_status("kaspa")
    assert status["lane2_shorts"] == words
    assert ("lane2" in status["pending"]) is ("PENDING" in words)


@pytest.mark.parametrize(("entry", "plan", "words", "pending"), [
    ({"batch": "kaspa", "pipelines": {"shorts": "skip"}}, True, "clip-plan on disk, cut PENDING", True),
    ({"batch": "kaspa", "pipelines": {"shorts": "skip"}}, False, "skipped", False),
    ({"batch": "kaspa", "pipelines": None}, False, "PENDING (no clip-plan)", True),
    ({"batch": "other"}, False, "PENDING (batch not registered)", True),
])
def test_lane_2_in_words_before_any_clip_is_cut(world: Path, entry: dict[str, Any], plan: bool, words: str,
                                                pending: bool) -> None:
    put_batches(world, entry)
    if plan:
        put(world / "shorts" / "kaspa" / "clip-plan.json", "{}")
    status = bg.lanes_status("kaspa")
    assert status["lane2_shorts"] == words
    assert ("lane2" in status["pending"]) is pending


@pytest.mark.parametrize(("pipelines", "plan", "words", "pending"), [
    ({"repurpose": "done"}, False, "done", False),
    ({"repurpose": "partial"}, True, "PARTIAL: queued, some entries held back (re-run lane3) PENDING", True),
    ({"repurpose": "pending"}, True, "plan on disk, repurpose graph PENDING", True),
    ({}, False, "PENDING (no plan)", True),
])
def test_lane_3_in_words(world: Path, pipelines: dict[str, str], plan: bool, words: str, pending: bool) -> None:
    put_batches(world, {"batch": "kaspa", "pipelines": pipelines})
    if plan:
        put(world / "lane3" / "kaspa-lane3-plan.json", "{}")
    status = bg.lanes_status("kaspa")
    assert status["lane3_repurpose"] == words
    assert ("lane3" in status["pending"]) is pending


@pytest.mark.parametrize(("longform", "queue", "words"), [
    ("skip", [{"batch": "kaspa"}], "queued"),
    ("skip", [], "skipped"),
    ("done", [], "PENDING"),
])
def test_lane_1_in_words(world: Path, longform: str, queue: list[dict[str, str]], words: str) -> None:
    put_batches(world, {"batch": "kaspa", "pipelines": {"longform": longform}})
    put(world / QUEUES / "longs.json", text({"longs": queue}))
    status = bg.lanes_status("kaspa")
    assert status["lane1_longform"] == words
    assert ("lane1" in status["pending"]) is (words == "PENDING")


def test_the_status_of_a_batch_nobody_registered(world: Path) -> None:
    status = bg.lanes_status("kaspa")
    assert list(status.items()) == [
        ("lane1_longform", "PENDING"), ("lane2_shorts", "PENDING (batch not registered)"),
        ("lane3_repurpose", "PENDING (no plan)"), ("pending", ["lane1", "lane2", "lane3"])]


def test_the_footer_names_the_lanes_still_pending(world: Path, capsys: pytest.CaptureFixture[str]) -> None:
    put_batches(world, {"batch": "kaspa", "pipelines": {"longform": "skip", "repurpose": "pending"}})
    put_progress(world, [built("a")])
    bg.print_lanes_footer("kaspa")
    assert capsys.readouterr().out == (
        "  --------------------------------------------------------------------\n"
        "  BATCH LANES · kaspa\n"
        "    lane 1 longform : skipped\n"
        "    lane 2 shorts   : built, publish PENDING\n"
        "    lane 3 repurpose: PENDING (no plan)\n"
        "  ** STILL PENDING: lane2, lane3 — the batch is NOT done. "
        "`run.py batch --batch kaspa --resume` drives every lane to the end.\n"
        "  --------------------------------------------------------------------\n")


def test_the_footer_of_a_batch_with_nothing_pending(world: Path, capsys: pytest.CaptureFixture[str]) -> None:
    put_batches(world, {"batch": "kaspa", "pipelines": {"longform": "done", "repurpose": "done"}})
    put(world / QUEUES / "longs.json", text({"longs": [{"batch": "kaspa"}]}))
    put_progress(world, [built("a")])
    put_queued(world, "a")
    bg.print_lanes_footer("kaspa")
    assert capsys.readouterr().out == (
        "  --------------------------------------------------------------------\n"
        "  BATCH LANES · kaspa\n"
        "    lane 1 longform : queued\n"
        "    lane 2 shorts   : published (queue staged)\n"
        "    lane 3 repurpose: done\n"
        "  all three lanes complete.\n"
        "  --------------------------------------------------------------------\n")


def test_a_status_that_raises_costs_the_footer_and_never_the_run(
        world: Path, capsys: pytest.CaptureFixture[str]) -> None:
    put_batches(world, {"batch": "kaspa", "pipelines": "not a dict"})
    bg.print_lanes_footer("kaspa")
    assert capsys.readouterr().out == "  (lanes footer unavailable: 'str' object has no attribute 'get')\n"
