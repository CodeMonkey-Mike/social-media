"""Pins how the longform graph judges a spine file, while longform_graph.py is split into one module per stage (Mike's
order D3-1, roadmap D3): each reason to refuse one, which reason is shown when several hold, and verify_spine, which
judges the final spine. The reasons are read off the nodes that show them.

No program runs, and the made-up project is in pytest's temp folder: a film is an empty file, and `subprocess.run`, which
the graph asks ffprobe with, is replaced by one that knows a made-up answer for each. A node that would need its agent
fails the test.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-edited/graph/test_spine_check.py
"""
from __future__ import annotations

import json
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

import pytest

GRAPH = Path(__file__).resolve().parent
sys.path.insert(0, str(GRAPH))
import common as C  # noqa: E402
import longform_graph as G  # noqa: E402

PROXY, A, B, COARSE = "ALL.lowbps.mp4", "ALL.a.defumbled.mp4", "ALL.b.blackout.mp4", "ALL.c.desilenced.mp4"
COVER_MAP, CUT_MAP = f"{B}.cover.json", "ALL.c.desilenced.map.json"
TIGHT, WORDS = "ALL.d.desilenced.mp4", "ALL.d.desilenced.medium-words.json"
DRIFT = "A/V duration drift over 60 ms (beyond what its input already carried)"


class Film(NamedTuple):
    """What ffprobe says about a film: its length, its frame rate for each stream, and when its streams start and how long
    they last, the picture first."""
    length: str
    rates: str = "30/1 0/0"
    streams: str = "0.0 60.0 0.0 60.0"


def drifting(seconds: float, length: str = "60.0") -> Film:
    """A film whose picture ends so many seconds after its sound."""
    return Film(length, streams=f"0.0 {60 + seconds:.6f} 0.0 60.000000")


class FakeFilms:
    """subprocess.run, for ffprobe: answers from a table of films in the project's spine folder, and keeps each question."""

    def __init__(self, spine: Path) -> None:
        self.spine = spine
        self.films: dict[str, Film] = {}
        self.asked: list[str] = []

    def write(self, files: dict[str, Film | str]) -> None:
        for name, what in files.items():
            (self.spine / name).write_text(what if isinstance(what, str) else "", encoding="utf-8")
            if not isinstance(what, str):
                self.films[name] = what

    def __call__(self, cmd: list[str], **_options: object) -> subprocess.CompletedProcess[str]:
        entries, path = cmd[4], Path(cmd[-1])
        assert cmd[0] == "ffprobe" and path.parent == self.spine
        self.asked.append(f"{entries} {path.name}")
        film = self.films.get(path.name, Film("", "", ""))
        answer = {"format=duration": film.length, "stream=r_frame_rate": film.rates,
                  "stream=start_time,duration": film.streams}[entries]
        return subprocess.CompletedProcess(cmd, 0, "\n".join(answer.split()), "")


@pytest.fixture
def project(tmp_path: Path) -> Path:
    folder = tmp_path / "judged-video"
    (folder / "spine").mkdir(parents=True)
    return folder


@pytest.fixture(autouse=True)
def films(monkeypatch: pytest.MonkeyPatch, project: Path) -> FakeFilms:
    def no_agent(*_args: object) -> tuple[int, str]:
        pytest.fail("the node sent its agent, so it found no file to judge")

    fake = FakeFilms(project / "spine")
    monkeypatch.setattr(subprocess, "run", fake)
    monkeypatch.setattr(C, "spawn_agent", no_agent)
    return fake


def run_node(project: Path, name: str) -> C.NodeUpdate:
    return G.NODES[name]({"project": project.name, "project_dir": str(project), "stub": "", "until": ""})


JUDGED = {"defumble": A, "cover_blackout": B, "desilence_coarse": COARSE}


def refusal(project: Path, node: str) -> str | None:
    """Why the node refuses the file it finds on the disk, or None when it keeps it."""
    update = run_node(project, node)
    if update.get("status") != "failed":
        return None
    begin = f"{node}: {JUDGED[node]} on disk is not acceptable: "
    said = update.get("error", "")
    assert said.startswith(begin)
    return said.removeprefix(begin)


# ── one reason at a time ────────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("length", ["", "N/A", "0.000000"])
def test_a_film_without_a_length_is_refused(project: Path, films: FakeFilms, length: str) -> None:
    films.write({PROXY: Film("100.0"), A: Film(length)})
    assert refusal(project, "defumble") == "unreadable / zero duration"
    assert films.asked == [f"format=duration {A}"]


@pytest.mark.parametrize(("rates", "why"), [
    ("30/1 0/0", None), ("30000/1000 0/0", None), ("", None),
    ("30000/1001 0/0", "fps 30000/1001 (expected 30/1; comp-build.md section 1)"),
    ("0/0 30/1", "fps 0/0 (expected 30/1; comp-build.md section 1)")])   # the sound first
def test_the_frame_rate(project: Path, films: FakeFilms, rates: str, why: str | None) -> None:
    films.write({PROXY: Film("100.0"), A: Film("90.0", rates=rates)})
    assert refusal(project, "defumble") == why


@pytest.mark.parametrize(("streams", "why"), [
    ("0.0 60.055 0.0 60.0", None), ("0.0 60.0 0.0 60.055", None), ("0.0 60.065 0.0 60.0", DRIFT), ("0.0 60.0 0.0 60.065", DRIFT),
    ("0.023 1143.058 0.0 1143.122", None),                           # every-job: 64 ms apart in length, 41 ms at the end
    ("0.0 N/A 0.0 N/A", None), ("0.0 60.0 0.0 N/A", DRIFT),          # N/A counts as 0
    ("0.0 60.0 0.0 60.0 0.0 90.0", None),                            # only the first two streams count
    ("60.0 60.055 9.0", None), ("60.0 60.065", DRIFT), ("0.0 60.0", DRIFT),   # under four numbers: the first two, compared
    ("60.0", None), ("", None), ("one two three four", None),        # nothing to compare
])
def test_the_two_streams_end_together(project: Path, films: FakeFilms, streams: str, why: str | None) -> None:
    films.write({PROXY: Film("100.0"), A: Film("90.0", streams=streams)})
    assert refusal(project, "defumble") == why


@pytest.mark.parametrize(("of_input", "of_film", "why"), [
    (0.066, 0.072, None),     # inference: the gap was there before the step
    (0.040, 0.095, None), (0.030, 0.095, DRIFT), (-0.030, 0.040, None), (-0.066, 0.066, DRIFT), (0.500, 0.065, DRIFT),
    (0.200, -0.034, None),    # only-18-months-left: a step that takes the gap out again
])
def test_only_the_drift_a_step_added_counts(project: Path, films: FakeFilms, of_input: float, of_film: float,
                                            why: str | None) -> None:
    films.write({PROXY: drifting(of_input, "100.0"), A: drifting(of_film, "90.0")})
    assert refusal(project, "defumble") == why


def test_the_input_is_asked_about_its_drift_only_when_it_matters(project: Path, films: FakeFilms) -> None:
    judged = [f"format=duration {A}", f"stream=r_frame_rate {A}", f"stream=start_time,duration {A}"]
    films.write({PROXY: Film("100.0"), A: drifting(0.055, "90.0")})
    assert refusal(project, "defumble") is None
    assert films.asked == [*judged, f"format=duration {PROXY}"]
    films.asked.clear()
    films.write({PROXY: drifting(0.066, "100.0"), A: drifting(0.066, "90.0")})
    assert refusal(project, "defumble") is None
    assert films.asked == [*judged, f"stream=start_time,duration {PROXY}", f"format=duration {PROXY}"]


def test_an_input_that_says_nothing_explains_no_drift(project: Path, films: FakeFilms) -> None:
    films.write({PROXY: Film("", streams=""), A: drifting(0.066, "90.0")})
    assert refusal(project, "defumble") == DRIFT
    (project / "spine" / PROXY).unlink()
    films.films[PROXY] = drifting(0.066, "100.0")
    films.asked.clear()
    assert refusal(project, "defumble") == DRIFT
    assert len(films.asked) == 3   # a file that isn't there is not asked about


@pytest.mark.parametrize(("of_input", "of_film", "why"), [
    ("90.0", "89.99", None), ("90.0", "90.0", "90.0s is not shorter than its input 90.0s"),
    ("90.04", "95.06", "95.1s is not shorter than its input 90.0s"), ("N/A", "95.0", None)])
def test_a_step_that_cuts_makes_the_film_shorter(project: Path, films: FakeFilms, of_input: str, of_film: str,
                                                 why: str | None) -> None:
    films.write({PROXY: Film(of_input), A: Film(of_film)})
    assert refusal(project, "defumble") == why


@pytest.mark.parametrize(("of_input", "of_film", "why"), [
    ("90.0", "90.04", None), ("90.0", "89.96", None), ("N/A", "95.0", None),
    ("90.0", "90.06", "90.06s != input 90.00s (blackout paints, never cuts)"),
    ("90.0", "89.94", "89.94s != input 90.00s (blackout paints, never cuts)")])
def test_the_blackout_keeps_the_length(project: Path, films: FakeFilms, of_input: str, of_film: str, why: str | None) -> None:
    films.write({A: Film(of_input), B: Film(of_film), COVER_MAP: "{}"})
    assert refusal(project, "cover_blackout") == why


# ── several reasons at once ─────────────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize(("node", "source", "length_reason", "sidecar"), [
    ("cover_blackout", A, "95.00s != input 90.00s (blackout paints, never cuts)", COVER_MAP),
    ("desilence_coarse", B, "95.0s is not shorter than its input 90.0s", CUT_MAP)])
def test_the_first_reason_is_the_one_shown(project: Path, films: FakeFilms, node: str, source: str, length_reason: str,
                                           sidecar: str) -> None:
    """A film with every fault at once. Each round mends the fault that was shown, and the next one shows."""
    bad = Film("N/A", "25/1 0/0", "0.0 61.0 0.0 60.0")
    films.write({source: Film("90.0")})
    shown: list[str | None] = []
    for film in (bad, bad._replace(length="95.0"), Film("95.0", streams=bad.streams), Film("95.0"),
                 Film("90.0" if node == "cover_blackout" else "80.0")):
        films.write({JUDGED[node]: film})
        shown.append(refusal(project, node))
    assert shown == ["unreadable / zero duration", "fps 25/1 (expected 30/1; comp-build.md section 1)", DRIFT, length_reason,
                     f"sidecar missing: {sidecar}"]
    films.write({sidecar: "{}"})
    assert refusal(project, node) is None


def test_what_no_step_asks_for_at_once(project: Path, films: FakeFilms) -> None:
    check: Callable[..., str | None] = getattr(G, "_spine_check")   # by the name the graph's own code calls it
    spine = project / "spine"
    films.write({PROXY: Film("60.0"), A: Film("60.0"), B: drifting(0.5, "61.0"), COARSE: drifting(0.5), COVER_MAP: "{}"})
    given = {"shorter_than": spine / PROXY, "same_as": spine / A}
    assert check(spine / B, **given) == DRIFT
    assert check(spine / B, **given, drift_ref=spine / COARSE) == "61.0s is not shorter than its input 60.0s"
    assert check(spine / B, same_as=spine / COARSE) == "61.00s != input 60.00s (blackout paints, never cuts)"
    assert check(spine / A, sidecars=[spine / COVER_MAP, spine / CUT_MAP, spine / WORDS]) == f"sidecar missing: {CUT_MAP}"
    assert check(spine / A) is None


# ── verify_spine, the last look at the final spine ──────────────────────────────────────────────────────────────────
SEGMENTS = [{"words": [{"word": "So"}, {"word": "let's"}, {"word": "go."}]}, {"words": [{"word": "Now."}]}, {}]


def verdict(project: Path) -> str:
    """What verify_spine says of a spine it passes."""
    update = run_node(project, "verify_spine")
    assert "status" not in update and "error" not in update
    done = update.get("steps", {})["verify_spine"]
    assert done["status"] == "ran"
    return done["detail"]


@pytest.mark.parametrize(("words", "counted"), [
    (json.dumps({"segments": SEGMENTS}), "4"), (json.dumps(SEGMENTS), "4"), ("no JSON", "?"),
    (json.dumps([{"text": "So let's go."}, {}]), "2"), ("{}", "0")])   # no words anywhere: the segments are counted
def test_verify_spine_counts_the_words(project: Path, films: FakeFilms, words: str, counted: str) -> None:
    films.write({PROXY: Film("100.0"), TIGHT: Film("70.04"), WORDS: words})
    assert verdict(project) == f"{TIGHT} ok (70.0s), {counted} words, fps 30, chain lowbps+d"
    assert films.asked == [f"format=duration {TIGHT}", f"stream=r_frame_rate {TIGHT}", f"stream=start_time,duration {TIGHT}",
                           f"format=duration {TIGHT}"]


def test_verify_spine_names_the_whole_chain(project: Path, films: FakeFilms) -> None:
    films.write({name: Film("70.0") for name in (PROXY, A, B, COARSE, "ALL.d.cleaned.mp4", "ALL.e.desilenced.mp4")})
    films.write({"ALL.e.desilenced.medium-words.json": "[]"})
    assert verdict(project) == "ALL.e.desilenced.mp4 ok (70.0s), 0 words, fps 30, chain lowbps+a+b+c+e"


def test_verify_spine_needs_the_spine_and_its_words(project: Path, films: FakeFilms) -> None:
    missing = "verify_spine: final spine or its .medium-words.json missing"
    assert run_node(project, "verify_spine").get("error") == missing
    films.write({TIGHT: Film("70.0"), "ALL.c.desilenced.medium-words.json": "[]"})   # the words of an older spine
    assert run_node(project, "verify_spine").get("error") == missing


def test_verify_spine_judges_the_drift_of_the_whole_chain(project: Path, films: FakeFilms) -> None:
    films.write({PROXY: drifting(0.066), COARSE: drifting(0.120), TIGHT: drifting(0.120), WORDS: "[]"})
    assert verdict(project).startswith(f"{TIGHT} ok")   # 54 ms more than the proxy had
    films.write({TIGHT: drifting(0.130)})
    assert run_node(project, "verify_spine").get("error") == f"verify_spine: {TIGHT}: {DRIFT}"
    films.write({TIGHT: Film("70.0", rates="30000/1001 0/0")})
    assert run_node(project, "verify_spine").get("error") == (
        f"verify_spine: {TIGHT}: fps 30000/1001 (expected 30/1; comp-build.md section 1)")
