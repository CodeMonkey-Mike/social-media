"""Pins what clip_evals.py's reading commands print, letter for letter (order D3-1): `score`, `list` and
`dashboard-data`, and when `score` saves the score. A made-up record (fake_record.py) in a temp folder; each command runs
through main() in this process.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/skills/clip-evals/test_clip_evals_tables.py
"""
from __future__ import annotations

import json
import sys
from collections.abc import Callable, Generator
from functools import partial
from pathlib import Path

import pytest

import clip_evals as ce
from fake_evals import FakeEvals, command, fake_evals
from fake_record import RECORD, REPLAYS, put_all, put_record, put_replays, verdict

SAVED = "evals/scores.jsonl"
Run = Callable[..., tuple[int, str, str]]
BROKEN_REPLAY = "[clip-evals] WARNING: broken.json is not JSON, skipped\n"
BROKEN_SCORE = "[clip-evals] WARNING: line 1 of scores.jsonl is not JSON, skipped\n"

RECORD_HEAD = """\
FROM THE GATE RECORD (what was proposed, and what was kept or killed)
  prompt version | model                       batches judged  kept kill 4b precision kill 2nd   final         recall
"""
DEMO_ROW = """\
  aaaaaaaaaaaa | fable/max                           1      4     3       1     75.0%        1   25.0%   60.0% (1 b.)
"""
OTHER_ROWS = """\
  aaaaaaaaaaaa | unknown                             1      1     1       0    100.0%        0  100.0%  100.0% (1 b.)
  bbbbbbbbbbbb | a-model-with-a-name-longer-th       0      0     0       0         -        0       -   not reviewed
  not recorded | unknown                             1      1     0       1      0.0%        0       -       - (1 b.)
  left out (a kill that cannot be tied to a proposal): old
"""
REPLAYS_HEAD = """\

REPLAYS (old transcripts re-run under a later prompt, matched to the 4b verdicts)
  prompt version | model                       replays picks  kept killed misses  new precision kept found kills repicked
"""
ALL_REPLAYS = """\
  bbbbbbbbbbbb | fable/max                           4     9     3      1      3    2     85.7%      42.9%          50.0%
  unknown | unknown                                  1     2     1      0      0    1    100.0%      33.3%           0.0%
"""
DEMO_REPLAYS = """\
  bbbbbbbbbbbb | fable/max                           2     7     2      1      3    1     83.3%      33.3%          50.0%
  unknown | unknown                                  1     2     1      0      0    1    100.0%      33.3%           0.0%
"""
DEMO_PICKS = """\

  demo--bbbbbbbbbbbb--r1.json
      56.0s  one-again                                      matches kept clip 1 (one)
      53.0s  two-again                                      re-picks KILLED clip 2 (two)
      50.0s  the-rant                                       finds a recorded miss (the rant)
      60.1s  new                                            no verdict on record (new territory)
      20.0s  near-the-time                                  finds a recorded miss (no note)

  demo--bbbbbbbbbbbb--r2.json
      65.0s  one-and-some-of-two-with-a-name-longer-than-it matches kept clip 1 (one); also reuses 15 s of killed clip 2
      50.0s  the-rant                                       finds a recorded miss (the rant)

  demo--unknown--r1.json
      60.0s  three-again                                    matches kept clip 3 (three)
      19.5s  too-far-from-the-time                          no verdict on record (new territory)
"""
OTHER_PICKS = """\

  late--bbbbbbbbbbbb--r1.json
      29.0s  late-again                                     matches kept clip 1 (late)

  nowhere--bbbbbbbbbbbb--r1.json
      30.0s  of-no-batch-on-record                          no verdict on record (new territory)
"""
NOTHING = (RECORD_HEAD + "  (nothing on record yet)\n" + REPLAYS_HEAD
           + "  (no replays yet: python clip_evals.py replay --batch <batch>)\n")
LIST_HEAD = """\
  batch                      prompt version model                    4b kept/killed 2nd kept/killed kills why    misses transcript replays
"""
LIST_ROWS = """\
  demo                       aaaaaaaaaaaa   fable/max                           3/1             1/1       2/2         2      saved       3
  late                       aaaaaaaaaaaa   unknown                             1/0             1/0         -         0       gone       1
  old                        aaaaaaaaaaaa   fable/max                           1/1               -       0/1         1       gone       0
  second-gate-only-with-a-na bbbbbbbbbbbb   a-model-with-a-name-long              -             0/1       0/1 not asked       gone       0
"""


@pytest.fixture(autouse=True)
def evals(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Generator[FakeEvals]:
    with fake_evals(monkeypatch, tmp_path) as made_up:
        yield made_up


@pytest.fixture
def run(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> Run:
    return partial(command, monkeypatch, capsys)


# ── score ───────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_score_of_everything_is_printed_and_saved_once(run: Run, evals: FakeEvals) -> None:
    put_all(evals)
    before = evals.text(SAVED)
    table = (RECORD_HEAD + DEMO_ROW + OTHER_ROWS + REPLAYS_HEAD + ALL_REPLAYS + DEMO_PICKS + OTHER_PICKS)
    assert run("score") == (0, table + f"\nsaved to {evals.root / 'evals' / 'scores.jsonl'}\n", BROKEN_REPLAY + BROKEN_SCORE)
    assert evals.watch.files() == {SAVED}
    rows = {"record": ce.score_record(RECORD)["rows"], "replays": ce.score_replays(RECORD)["rows"]}
    assert evals.text(SAVED) == before + json.dumps({"v": 1, "at": "tick 1", **rows}, separators=(",", ":")) + "\n"
    assert run("score")[:2] == (0, table)
    assert evals.watch.files() == set(), "the same score was saved twice"


def test_the_score_of_one_batch_is_printed_and_not_saved(run: Run, evals: FakeEvals) -> None:
    put_all(evals)
    assert run("score", "--batch", "demo") == (
        0, RECORD_HEAD + DEMO_ROW + REPLAYS_HEAD + DEMO_REPLAYS + DEMO_PICKS, BROKEN_REPLAY)
    assert run("score", "--batch", "gone") == (0, NOTHING, BROKEN_REPLAY)
    assert evals.watch.files() == set()


def test_the_score_as_json_is_saved_without_a_word(run: Run, evals: FakeEvals) -> None:
    put_record(evals, RECORD)
    put_replays(evals, REPLAYS)
    code, printed, said = run("score", "--json")
    score = {"record": ce.score_record(RECORD), "replays": ce.score_replays(RECORD)}
    assert (code, printed, said) == (0, json.dumps(score, indent=2, ensure_ascii=False) + "\n", "")
    assert evals.text(SAVED).startswith('{"v":1,"at":"tick 1","record":[{"group":"aaaaaaaaaaaa | fable/max",')
    evals.watch.files()
    demo = json.loads(run("score", "--json", "--batch", "demo")[1])
    assert [len(demo["record"]["rows"]), len(demo["replays"]["replays"])] == [1, 3]
    assert evals.watch.files() == set()


def test_a_score_with_nothing_in_it_is_not_saved(run: Run, evals: FakeEvals) -> None:
    assert run("score") == (0, NOTHING, "")
    assert json.loads(run("score", "--json")[1]) == {
        "record": {"rows": [], "unmatched": [], "left_out_batches": []}, "replays": {"rows": [], "replays": []}}
    assert not (evals.root / "evals").exists()


def test_a_replay_alone_is_a_score_to_save(run: Run, evals: FakeEvals) -> None:
    evals.put("evals/replays/one.json", '{"batch": "b", "plan": {"clips": []}}')
    assert run("score") == (0, RECORD_HEAD + "  (nothing on record yet)\n" + REPLAYS_HEAD + (
        "  unknown | unknown                                  1     0     0      0      0    0         -          -"
        "              -\n\n  one.json\n") + f"\nsaved to {evals.root / 'evals' / 'scores.jsonl'}\n", "")


def test_the_picks_are_printed_only_when_asked(capsys: pytest.CaptureFixture[str], evals: FakeEvals) -> None:
    put_replays(evals, REPLAYS)
    ce.print_score(ce.score_record(RECORD), ce.score_replays(RECORD), detail=False)
    assert capsys.readouterr().out == RECORD_HEAD + DEMO_ROW + OTHER_ROWS + REPLAYS_HEAD + ALL_REPLAYS


def test_a_score_is_saved_when_it_differs_from_the_last_one(evals: FakeEvals) -> None:
    rec, rep = ce.score_record(RECORD), ce.score_replays(RECORD)
    none = ce.score_record([])
    assert [ce.save_score(*score) for score in ((rec, rep), (rec, rep), (none, rep), (none, rep), (rec, rep))] == [
        True, False, True, False, True]
    assert [json.loads(line)["at"] for line in evals.text(SAVED).splitlines()] == ["tick 1", "tick 2", "tick 3"]
    evals.put(SAVED, '{"at": "x", "record": [], "replays": [], "more": 1}\nnot json\n')
    assert ce.save_score(none, rep) is False, "only the record and the replays are compared, with the last line that is JSON"
    evals.put(SAVED, "[1]\n")
    with pytest.raises(AttributeError):
        ce.save_score(none, rep)
    assert evals.text(SAVED) == "[1]\n"


# ── list ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def test_what_is_on_record_batch_by_batch(run: Run, evals: FakeEvals) -> None:
    put_all(evals)
    assert run("list") == (0, f"{evals.record}: 23 lines, 4 batches\n" + LIST_HEAD + LIST_ROWS, BROKEN_REPLAY)
    assert evals.watch.files() == set()


def test_an_empty_record_is_listed_too(run: Run, evals: FakeEvals) -> None:
    assert run("list") == (0, f"{evals.record}: 0 lines, 0 batches\n" + LIST_HEAD, "")


def test_the_first_version_and_model_of_a_batch_and_a_kill_counted_once(run: Run, evals: FakeEvals) -> None:
    put_record(evals, [verdict("b", 1, "4b", "maybe", None), verdict("b", 2, "4b", "killed", None, prompt_version="v2"),
                       verdict("b", 2, "2nd", "killed", None), verdict("b", 3, "4b", "killed", None, prompt_version="v3",
                                                                       model="m"),
                       {"type": "reason", "batch": "b", "clip_id": 2, "reason": "x"}])
    assert run("list")[1].splitlines()[2] == (
        "  b                          v2             m                                   0/2             0/1       1/2"
        " not asked       gone       0")


def test_a_batch_without_a_prompt_version_says_so(run: Run, evals: FakeEvals) -> None:
    put_record(evals, [verdict("b", 1, "4b", "kept", None)])
    assert run("list")[1].splitlines()[2] == (
        "  b                          not recorded   unknown                             1/0               -         -"
        " not asked       gone       0")


@pytest.mark.parametrize(("bad", "error", "printed"), [
    (verdict("c", 1, "4b", "kept", None, prompt_version=5), ValueError, 3),      # the rows before it are printed
    (verdict("c", 1, "4b", "kept", None, model=5), TypeError, 3),
    ({"type": "verdict"}, KeyError, 0), ({**verdict("c", 1, "4b", "kept", None), "batch": 5}, TypeError, 0)])
def test_a_malformed_record_breaks_the_list_at_the_same_line(
        bad: dict[str, object], error: type[Exception], printed: int, evals: FakeEvals, monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str]) -> None:
    put_record(evals, [verdict("b", 1, "4b", "kept", None), bad])
    evals.put("evals/replays/broken.json", "x")
    monkeypatch.setattr(sys, "argv", ["clip_evals.py", "list"])
    with pytest.raises(error):
        ce.main()
    out = capsys.readouterr()
    assert len(out.out.splitlines()) == printed
    assert out.err == ("" if error is KeyError else BROKEN_REPLAY)


# ── dashboard-data, and the options ─────────────────────────────────────────────────────────────────────────────────
def test_the_pages_data_is_printed_as_it_is_served(run: Run, evals: FakeEvals) -> None:
    put_all(evals)
    code, printed, said = run("dashboard-data")
    page = {**ce.dashboard_data(), "generated_at": "tick 1"}
    assert (code, printed) == (0, json.dumps(page, indent=2, ensure_ascii=False) + "\n")
    assert said == BROKEN_REPLAY * 2 + BROKEN_SCORE and evals.watch.files() == set()


@pytest.mark.parametrize("args", [(), ("list", "--batch", "b"), ("replay",), ("nothing",)])
def test_a_command_that_is_not_there_ends_with_two(
        args: tuple[str, ...], monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(sys, "argv", ["clip_evals.py", *args])
    with pytest.raises(SystemExit) as stop:
        ce.main()
    assert stop.value.code == 2 and capsys.readouterr().err.startswith("usage: clip_evals.py ")
