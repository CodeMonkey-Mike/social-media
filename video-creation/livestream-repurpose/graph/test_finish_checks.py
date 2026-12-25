"""Pins what the four verify nodes of the finish graph find wrong, letter for letter, and what they look at before they say
so (Mike's order D3-1, roadmap D3), the same before and after that graph has modules of its own. What the graph starts and
how a run goes: test_finish_graph.py.

Each node is taken out of the graph of shorts_graph.py's builder. ffprobe and setup_render_assets.py are stand-ins
(fake_shorts.py), and the batch is a made-up one (fake_finish.py).

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_finish_checks.py
"""
from __future__ import annotations

import sys
from collections.abc import Generator
from pathlib import Path

import pytest

from fake_finish import (ETF_FINAL, ETF_STAGED, ETF_WORDS, FILLERS, FINAL, FINALIZED, FOR_THE_BUILD,
                         HALVING_SAYS, LOG, LOG_PATH, PAGE, SPINES, SPINES_ON_DISK, STAGED, TRANSCRIBED, WORDS,
                         after_the_scripts, batch_after_the_2nd_review, call, summary)
from fake_shorts import GONE, Broken, FakeShorts, as_text, by_error, without


@pytest.fixture(name="world")
def made_up_batch(tmp_path: Path) -> Generator[FakeShorts]:
    """The files of a run that went well, the words written down after the spines."""
    with batch_after_the_2nd_review(tmp_path) as world:
        world.put({**LOG, **SPINES_ON_DISK, **TRANSCRIBED, **FINALIZED})
        yield world


def is_wrong(world: FakeShorts, name: str, broken: Broken) -> None:
    """The node ends with nothing but this error, and has asked ffprobe no more than `broken` says."""
    world.break_it(broken)
    said = {key: world.tidied(holds) for key, holds in call(name, after_the_scripts(world, **broken.state)).items()}
    assert as_text(said) == as_text({"status": "failed", "error": broken.error})
    assert broken.asked in (None, world.asked)


# ── verify_fillers ──────────────────────────────────────────────────────────────────────────────────────────────────
BOTH_FINALS = [f"length of {FINAL}", f"length of {ETF_FINAL}"]


def test_good_fillers(world: FakeShorts) -> None:
    assert as_text(call("verify_fillers", after_the_scripts(world))) == as_text({"fillers_out": {
        "clips_finished": 2, "fillers": FILLERS, "log": LOG_PATH, "output_tail": "tail", "total_s": 61.8},
        "status": "running"})
    assert world.asked == BOTH_FINALS


def one_clip(base_s: float, removed_s: float, n_spans: int) -> dict[str, object]:
    return {"expected": [{"n": 1, "slug": "halving-2028", "base_s": base_s, "removed_s": removed_s, "n_spans": n_spans}]}


ONE_LOGGED = {"filler_log.json": [{"slug": "halving-2028"}]}


@pytest.mark.parametrize(("base_s", "removed_s", "n_spans", "length"), [
    (21.0, 0.0, 0, 21.15), (21.0, 0.0, 0, 20.85), (40.0, 1.0, 1, 39.5), (40.0, 1.0, 1, 38.5), (42.0, 1.2, 2, 41.49),
    (42.0, 1.2, 2, 40.11), (50.0, 4.0, 1, 45.9)])
def test_on_a_limit_is_still_good(world: FakeShorts, base_s: float, removed_s: float, n_spans: int, length: float) -> None:
    """0.15 s off without a span, 0.3 and 0.2 a span with them, and 92% of the base less 0.1 s."""
    world.put(ONE_LOGGED)
    world.lengths[FINAL] = length
    assert call("verify_fillers", after_the_scripts(world, **one_clip(base_s, removed_s, n_spans)))["status"] == "running"


@pytest.mark.parametrize(("base_s", "removed_s", "n_spans", "length", "error"), [
    (21.0, 0.0, 0, 21.151, "final 21.15s != expected 21.00s (±0.15s — wrong spans cut?)"),
    (21.0, 0.0, 0, 20.849, "final 20.85s != expected 21.00s (±0.15s — wrong spans cut?)"),
    (40.0, 1.0, 1, 39.501, "final 39.50s != expected 39.00s (±0.50s — wrong spans cut?)"),
    (40.0, 1.0, 1, 38.499, "final 38.50s != expected 39.00s (±0.50s — wrong spans cut?)"),
    (42.0, 1.2, 2, 41.501, "final 41.50s != expected 40.80s (±0.70s — wrong spans cut?)"),
    (50.0, 4.0, 1, 45.899, "final 45.90s is under 92% of the base 50.00s — the 5C ceiling was breached"),
    (50.0, 10.0, 1, 39.0, "final 39.00s != expected 40.00s (±0.50s — wrong spans cut?)"),
    (42.0, 1.2, 2, 0.0, "final 0.00s != expected 40.80s (±0.70s — wrong spans cut?)"),
])
def test_past_a_limit(world: FakeShorts, base_s: float, removed_s: float, n_spans: int, length: float, error: str) -> None:
    world.put(ONE_LOGGED)
    is_wrong(world, "verify_fillers", Broken(f"halving-2028: {error}", lengths={FINAL: length},
                                             state=one_clip(base_s, removed_s, n_spans), asked=BOTH_FINALS[:1]))


def test_no_clip_expected_and_none_finished(world: FakeShorts) -> None:
    world.put({"filler_log.json": []})
    assert as_text(call("verify_fillers", without(after_the_scripts(world), "expected", "fillers_out"))) == as_text(
        {"fillers_out": {"total_s": 0.0}, "status": "running"})


NO_LOG = "filler_log.json missing or has no entries for 2 clips"
UNREPORTED = {"fillers_out": {"fillers": [FILLERS[1]]}}


@pytest.mark.parametrize("broken", [
    Broken(NO_LOG, {"filler_log.json": GONE}, asked=[]),
    Broken(NO_LOG, {"filler_log.json": ""}),
    Broken(NO_LOG, {"filler_log.json": "not JSON"}),
    Broken(NO_LOG, {"filler_log.json": "null"}),
    Broken(NO_LOG, {"filler_log.json": {"slug": 1, "n": 2}}),
    Broken("filler_log.json missing or has 1 entries for 2 clips", {"filler_log.json": [{}]}),
    Broken("filler_log.json missing or has 3 entries for 2 clips", {"filler_log.json": [1, 2, 3]}),
    Broken("halving-2028: no filler_log.json entry", {"filler_log.json": [{"slug": "etf"}, {}]}, {FINAL: None},
           state=UNREPORTED, asked=[]),
    Broken("halving-2028: on disk but never reported by finish_batch (output parsing broke?)", lengths={FINAL: None},
           state=UNREPORTED, asked=[]),
    Broken("halving-2028: on disk but never reported by finish_batch (output parsing broke?)", state={"fillers_out": {}}),
    Broken("etf: no filler_log.json entry", {"filler_log.json": [{"slug": "halving-2028"}, {}]}, asked=BOTH_FINALS[:1]),
    Broken(f"final spine missing/unreadable: <folder>/{FINAL}", lengths={FINAL: None, ETF_FINAL: None},
           asked=BOTH_FINALS[:1]),
    Broken(f"final spine missing/unreadable: <folder>/{ETF_FINAL}", lengths={ETF_FINAL: None}, asked=BOTH_FINALS),
], ids=by_error)
def test_what_is_wrong_with_the_fillers(world: FakeShorts, broken: Broken) -> None:
    is_wrong(world, "verify_fillers", broken)


def test_a_log_of_another_shape_breaks_the_node(world: FakeShorts) -> None:
    world.put({"filler_log.json": ["halving-2028", "etf"]})
    with pytest.raises(AttributeError, match="'str' object has no attribute 'get'"):
        call("verify_fillers", after_the_scripts(world))


# ── verify_transcribe ───────────────────────────────────────────────────────────────────────────────────────────────
def test_a_good_transcribe(world: FakeShorts) -> None:
    assert as_text(call("verify_transcribe", after_the_scripts(world))) == as_text({"transcribe_out": {
        "output_tail": "tail", "words": {"halving-2028": 3, "etf": 1}}, "status": "running"})
    assert world.asked == BOTH_FINALS
    assert as_text(call("verify_transcribe", without(after_the_scripts(world), "expected", "transcribe_out"))) == as_text(
        {"transcribe_out": {"words": {}}, "status": "running"})


def ends_at(*ends: object) -> dict[str, object]:
    """What Whisper wrote down of one segment with a word for each end."""
    return {"segments": [{"text": "a segment without words"}, {"words": [{"word": "a", "end": end} for end in ends]}]}


@pytest.mark.parametrize(("spoken", "length"), [
    (ends_at(42.81), 40.81),                            # 2.0 s past the end
    (ends_at(1.9), None), (ends_at(2.0), None),         # a spine ffprobe can't read is 0 s long
    ({"segments": [{"words": [{"word": "without an end"}]}]}, None)])
def test_the_last_word_may_end_a_little_past_the_spine(world: FakeShorts, spoken: object, length: float | None) -> None:
    world.put({WORDS: spoken})
    world.lengths[FINAL] = length
    assert call("verify_transcribe", after_the_scripts(world))["status"] == "running"


@pytest.mark.parametrize(("after", "status"), [(0.0, "running"), (5.0, "running"), (-0.5, "failed")])
def test_the_words_are_no_older_than_the_spine(world: FakeShorts, after: float, status: str) -> None:
    world.date(FINAL, 1_800_000_000.0)
    world.date(WORDS, 1_800_000_000.0 + after)
    assert call("verify_transcribe", after_the_scripts(world))["status"] == status


OLD = "halving-2028: whisper-words.json is OLDER than the -final spine (transcribed off a stale spine?)"
UNREADABLE = "halving-2028: whisper-words.json unparseable"
NO_WORDS = "halving-2028: whisper-words.json has no words"


@pytest.mark.parametrize("broken", [
    Broken("halving-2028: whisper-words.json missing", {WORDS: GONE, FINAL: GONE, ETF_WORDS: GONE}, asked=[]),
    Broken("etf: whisper-words.json missing", {ETF_WORDS: GONE}, asked=BOTH_FINALS[:1]),
    Broken(UNREADABLE, {WORDS: ""}, asked=[]),
    Broken(UNREADABLE, {WORDS: "not JSON"}),
    Broken(UNREADABLE, {WORDS: "null"}),
    Broken(UNREADABLE, {WORDS: [HALVING_SAYS]}),
    Broken(NO_WORDS, {WORDS: {}}, {FINAL: None}, asked=[]),
    Broken(NO_WORDS, {WORDS: {"segments": []}}),
    Broken(NO_WORDS, {WORDS: {"segments": [{}, {"words": []}]}}),
    Broken("halving-2028: last word at 42.9s but the spine is 40.8s — transcribed the wrong file?",
           {WORDS: ends_at(42.9, 3.0)}, asked=BOTH_FINALS[:1]),
    Broken("halving-2028: last word at 42.8s but the spine is 40.8s — transcribed the wrong file?",
           {WORDS: ends_at(1.0, 42.8101)}),
    Broken("halving-2028: last word at 40.2s but the spine is 0.0s — transcribed the wrong file?", lengths={FINAL: None}),
    Broken("etf: last word at 20.5s but the spine is 18.4s — transcribed the wrong file?", lengths={ETF_FINAL: 18.4},
           asked=BOTH_FINALS),
], ids=by_error)
def test_what_is_wrong_with_the_words(world: FakeShorts, broken: Broken) -> None:
    is_wrong(world, "verify_transcribe", broken)


def test_words_that_are_too_old_and_unreadable(world: FakeShorts) -> None:
    """Their age comes first, and the next clip is not looked at."""
    world.put({WORDS: "not JSON", ETF_WORDS: GONE})
    world.date(WORDS, 1_800_000_000.0)
    world.date(FINAL, 1_800_000_009.0)
    is_wrong(world, "verify_transcribe", Broken(OLD, asked=[]))


def test_words_without_their_spine_break_the_node(world: FakeShorts) -> None:
    world.put({FINAL: GONE, WORDS: "not JSON"})
    with pytest.raises(FileNotFoundError):
        call("verify_transcribe", after_the_scripts(world))
    assert world.asked == []


@pytest.mark.parametrize(("spoken", "crash", "asked"), [
    ({"segments": None}, "'NoneType' object is not iterable", []),
    ({"segments": ["Kaspa wins"]}, "'str' object has no attribute 'get'", []),
    ({"segments": [{"words": None}]}, "object of type 'NoneType' has no len()", []),
    ({"segments": [{"words": ["Kaspa"]}]}, "'str' object has no attribute 'get'", BOTH_FINALS[:1]),
    (ends_at(1.0, None), "'>' not supported between instances of 'NoneType' and 'float'", BOTH_FINALS[:1])])
def test_words_of_another_shape_break_the_node(world: FakeShorts, spoken: object, crash: str, asked: list[str]) -> None:
    world.put({WORDS: spoken})
    with pytest.raises((AttributeError, TypeError)) as raised:
        call("verify_transcribe", after_the_scripts(world))
    assert (str(raised.value), world.asked) == (crash, asked)


# ── verify_assets ───────────────────────────────────────────────────────────────────────────────────────────────────
ALL_ASKED = [f"length of {STAGED}", f"length of {FINAL}", f"gop of {STAGED}",
             f"length of {ETF_STAGED}", f"length of {ETF_FINAL}", f"gop of {ETF_STAGED}"]
SCRIPTS = str(Path(__file__).resolve().parents[1] / "scripts")


def test_good_assets(world: FakeShorts) -> None:
    """verify_gop is setup_render_assets.py's own: the scripts' folder goes in front of sys.path for it, each time."""
    folders = [*sys.path]
    assert as_text(call("verify_assets", after_the_scripts(world))) == as_text(
        {"assets_out": {"spines": SPINES, "output_tail": "tail", "verified": True}, "status": "running"})
    assert (world.asked, sys.path) == (ALL_ASKED, [SCRIPTS, *folders])
    assert as_text(call("verify_assets", without(after_the_scripts(world), "expected", "assets_out"))) == as_text(
        {"assets_out": {"verified": True}, "status": "running"})
    assert sys.path == [SCRIPTS, SCRIPTS, *folders]


@pytest.mark.parametrize(("staged", "final"), [(40.0, 40.25), (40.25, 40.0)])
def test_a_quarter_of_a_second_off_is_still_good(world: FakeShorts, staged: float, final: float) -> None:
    world.lengths |= {STAGED: staged, FINAL: final}
    assert call("verify_assets", after_the_scripts(world))["status"] == "running"


def staged_from(src: str) -> dict[str, object]:
    return {"assets_out": {"spines": [{"slug": "halving-2028", "src": src, "dur": 40.8}]}}


CAN_NOT_SEEK = "keyframe gap 250 packets in the probed window (want <=25)"
BAD_GOP: dict[str, str | None] = {STAGED: CAN_NOT_SEEK}


@pytest.mark.parametrize("broken", [
    Broken("halving-2028: no SPINE line reported (staging skipped it?)", lengths={STAGED: None},
           state={"assets_out": {"spines": [SPINES[0]]}}, asked=[]),
    Broken("halving-2028: no SPINE line reported (staging skipped it?)", state={"assets_out": {}}),
    Broken("etf: no SPINE line reported (staging skipped it?)", state={"assets_out": {"spines": [SPINES[1]]}},
           asked=ALL_ASKED[:3]),
    Broken("halving-2028: staged from tightened.mp4, expected halving-2028-final.mp4 (stale spine selection)",
           lengths={STAGED: None}, state=staged_from("tightened.mp4"), asked=[]),
    Broken("halving-2028: staged from etf-final.mp4, expected halving-2028-final.mp4 (stale spine selection)",
           state=staged_from("etf-final.mp4")),
    Broken(f"staged spine missing/unreadable: <folder>/{STAGED}", lengths={STAGED: None, FINAL: None},
           asked=ALL_ASKED[:2]),
    Broken("halving-2028: staged 40.80s != final spine Nones (±0.25s)", lengths={FINAL: None}, asked=ALL_ASKED[:2]),
    Broken("halving-2028: staged 40.00s != final spine 40.251s (±0.25s)", lengths={STAGED: 40.0, FINAL: 40.251},
           gops=BAD_GOP, asked=ALL_ASKED[:2]),
    Broken("etf: staged 21.25s != final spine 21.0s (±0.25s)", lengths={ETF_STAGED: 21.251}, asked=ALL_ASKED[:5]),
    Broken(f"halving-2028: staged spine fails the GOP check — {CAN_NOT_SEEK}", gops=BAD_GOP, asked=ALL_ASKED[:3]),
    Broken("etf: staged spine fails the GOP check — has_b_frames=2 (want 0)", gops={ETF_STAGED: "has_b_frames=2 (want 0)"},
           asked=ALL_ASKED),
], ids=by_error)
def test_what_is_wrong_with_the_assets(world: FakeShorts, broken: Broken) -> None:
    is_wrong(world, "verify_assets", broken)


# ── verify_finalize ─────────────────────────────────────────────────────────────────────────────────────────────────
def test_a_good_finalize(world: FakeShorts) -> None:
    """The clip deleted at the 2nd gate still stands in progress.json, at another phase: only the finished ones count."""
    assert as_text(call("verify_finalize", after_the_scripts(world))) == as_text(
        {"finish": summary(world), "status": "done"})
    known = after_the_scripts(world, test_sandbox="scratch", transcribe_out={"words": {"etf": 1}}, fillers_out={
        "total_s": 61.8, "fillers": [{**FILLERS[0], "slug": "a"}, FILLERS[1], {**FILLERS[0], "slug": "b"}]})
    assert as_text(call("verify_finalize", known)) == as_text({"finish": summary(
        world, sandbox=True, total_s=61.8, filler_cuts=2, words={"etf": 1},
        clip_durations={"a": 40.812, "etf": 21.0, "b": 40.812}), "status": "done"})


def test_only_the_mode_cut_is_a_filler_cut(world: FakeShorts) -> None:
    said = [{**FILLERS[0], "mode": mode} for mode in ("cut", "passthrough", "recut", "Cut", None)]
    update = call("verify_finalize", after_the_scripts(world, fillers_out={"fillers": said}))
    assert update["finish"]["filler_cuts"] == 1


NO_PAGE = "dashboard missing/empty: <folder>/dashboard.html"
NO_PROGRESS = "progress.json missing/unparseable in <folder>"
NOTHING: dict[str, object] = {"progress.json": GONE}


def rows(*clips: dict[str, object], phase: str = "6-transcribed") -> dict[str, object]:
    return {"progress.json": {"phase": phase, "clips": [*clips]}}


@pytest.mark.parametrize("broken", [
    Broken(NO_PAGE, {**NOTHING, "dashboard.html": GONE}),
    Broken(NO_PAGE, {**NOTHING, "dashboard.html": ""}),
    Broken("dashboard.html carries no 'filler-cut (final)' status — rebuilt from the wrong stage?",
           {**NOTHING, "dashboard.html": PAGE.replace("filler-cut (final)", "filler-cut")}),
    Broken("dashboard.html does not reference halving-2028's final spine",
           {**NOTHING, "dashboard.html": f"filler-cut (final) {FINAL.replace('-final', '')} Clip 1"}),
    Broken("dashboard.html does not reference etf's final spine",
           {**NOTHING, "dashboard.html": f"filler-cut (final) {FINAL} Clip 1"}),
    Broken("dashboard.html has no 'Clip 1' chip (numbering broke?)",
           {**NOTHING, "dashboard.html": f"filler-cut (final) {FINAL}"}),
    Broken("dashboard.html has no 'Clip 12' chip (numbering broke?)",
           {**NOTHING, "dashboard.html": f"filler-cut (final) {FINAL} {ETF_FINAL} Clip 1 Clip 2"}),
    Broken(NO_PROGRESS, {"progress.json": GONE}),
    Broken(NO_PROGRESS, {"progress.json": ""}),
    Broken(NO_PROGRESS, {"progress.json": "not JSON"}),
    Broken(NO_PROGRESS, {"progress.json": "null"}),
    Broken(NO_PROGRESS, {"progress.json": [{"phase": "6-transcribed"}]}),
    Broken("progress.json phase None != '6-transcribed'", {"progress.json": {"clips": []}}),
    Broken("progress.json phase '5C-final' != '6-transcribed'", rows(phase="5C-final")),
    Broken("progress.json clips not at the ready-for-build gate: ['halving-2028', 'etf']",
           {"progress.json": {"phase": "6-transcribed"}}),
    Broken("progress.json clips not at the ready-for-build gate: ['etf']",
           rows({"slug": "halving-2028", **FOR_THE_BUILD}, {"slug": "etf", **FOR_THE_BUILD},
                {"slug": "etf", **FOR_THE_BUILD, "phase": "7-built"})),
    Broken("progress.json clips not at the ready-for-build gate: ['halving-2028']",
           rows({"slug": "halving-2028", **FOR_THE_BUILD, "gate": "awaiting-2nd-review"},
                {"slug": "etf", **FOR_THE_BUILD})),
], ids=by_error)
def test_what_is_wrong_with_a_finalize(world: FakeShorts, broken: Broken) -> None:
    is_wrong(world, "verify_finalize", broken)


def test_clip_1_is_found_in_clip_12(world: FakeShorts) -> None:
    """As it is today: the number of a clip that isn't on the page is taken from a longer one."""
    world.put({"dashboard.html": PAGE.replace("Clip 1<", "<")})
    assert call("verify_finalize", after_the_scripts(world))["status"] == "done"


@pytest.mark.parametrize(("clips", "crash"), [
    (None, "'NoneType' object is not iterable"), (["halving-2028"], "'str' object has no attribute 'get'"),
    ([{"slug": []}], "unhashable type: 'list'")])
def test_a_progress_of_another_shape_breaks_the_node(world: FakeShorts, clips: object, crash: str) -> None:
    world.put({"progress.json": {"phase": "6-transcribed", "clips": clips}})
    with pytest.raises((AttributeError, TypeError)) as raised:
        call("verify_finalize", after_the_scripts(world))
    assert str(raised.value) == crash


@pytest.mark.parametrize("name", ["verify_fillers", "verify_transcribe", "verify_assets", "verify_finalize"])
def test_a_state_without_the_folder_breaks(world: FakeShorts, name: str) -> None:
    with pytest.raises(KeyError, match="^'out_base'$"):
        call(name, without(after_the_scripts(world), "out_base"))
