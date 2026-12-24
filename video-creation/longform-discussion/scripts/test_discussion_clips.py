"""`discussion.py clips` pinned: which clips it captures, the capture command letter for letter, what it makes of the tool's
answer, and the player page a captured clip opens in (order D3-1, ticket T25, 2026-12-24).

Every case runs the command line (main) on a made-up session in a temp folder. Nothing is downloaded: subprocess.run is a
stand-in that records the command and answers as capture_clip_insert.py would, and Popen fails the test.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-discussion/scripts/test_discussion_clips.py
"""
import json
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

import discussion
from discussion_types import Json

CAPTURE = Path(__file__).resolve().parents[2] / "longform-edited" / "skills" / "clip-inserts" / "capture_clip_insert.py"
PULLED = "CLIP-INSERT-PULLED method=section src=raw.mp4\n"
Answer = tuple[int, str]        # the tool's exit code, and what it printed


def clip(cid: str, **more: object) -> Json:
    return {"kind": "clip", "label": f"The founder, {cid}", "id": cid, "url": f"https://example.com/v?x={cid}", "start": "1:10",
            "end": "1:25.5", "words": "it just works", "caption": "The founder, 2026", "context": "asked about speed", **more}


def topic(tid: int, *tabs: Json, status: str = "APPROVED") -> Json:
    return {"id": tid, "title": f"Topic {tid}", "status": status, "tabs": list(tabs)}


def ok(out: str, words: str = 'words="it just works"') -> Answer:
    return 0, f"{PULLED}CLIP-INSERT-OK file={out} dur=15.500 audio=yes {words}\n"


class Desk:
    """One session's folder, the command line run on it, and the capture tool's stand-in."""
    def __init__(self, patch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], folder: Path) -> None:
        self.patch, self.capsys, self.folder = patch, capsys, folder
        self.topics, self.clips = folder / "TOPICS.json", folder / "clips"
        self.answer: Callable[[str], Answer] = ok           # the file it was asked for -> what the tool answers
        self.commands: list[list[str]] = []
        self.said_before: list[list[str]] = []              # the lines printed since the run before, at each run
        self.on_disk: list[Json] = []                       # the session as it was saved at each run

    def write(self, order: list[int], *topics: Json) -> None:
        self.topics.write_text(json.dumps({"session": "demo", "order": order, "topics": list(topics)}), encoding="utf-8")

    def saved(self) -> Json:
        return json.loads(self.topics.read_text(encoding="utf-8"))

    def capture(self, cmd: list[str], **how: object) -> "subprocess.CompletedProcess[str]":
        """subprocess.run's stand-in. It takes TOPICS.json away, so the next run finds it only if it was saved again."""
        assert how == {"capture_output": True, "text": True, "encoding": "utf-8", "errors": "replace"}
        self.commands.append(cmd)
        self.said_before.append(self.lines())
        self.on_disk.append(self.saved())
        self.topics.unlink()
        out = cmd[cmd.index("--out") + 1]
        rc, printed = self.answer(out)
        if rc == 0:
            Path(out).parent.mkdir(exist_ok=True)
            Path(out).write_bytes(b"made-up clip")
        return subprocess.CompletedProcess(cmd, rc, printed, "")

    def lines(self) -> list[str]:
        return self.capsys.readouterr().out.splitlines()

    def run(self, *argv: str) -> tuple[int, list[str]]:
        """`discussion.py clips demo <argv>` -> (its exit code, the lines printed since the last capture started)."""
        self.patch.setattr(sys, "argv", ["discussion.py", "clips", "demo", *argv])
        rc = discussion.main()
        return rc, self.lines()


@pytest.fixture
def desk(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> Desk:
    def refuse(*cmd: object, **_: object) -> None:
        raise AssertionError(f"a real process was about to start: {cmd}")
    folder = tmp_path / "media" / "demo"
    folder.mkdir(parents=True)
    made = Desk(monkeypatch, capsys, folder)
    monkeypatch.setattr(discussion, "MEDIA", tmp_path / "media")
    monkeypatch.setattr(subprocess, "run", made.capture)
    monkeypatch.setattr(subprocess, "Popen", refuse)
    return made


def command(desk: Desk, name: str, cid: str, position: str = "bottom", *more: str) -> list[str]:
    return [sys.executable, "-u", str(CAPTURE), "--url", f"https://example.com/v?x={cid}", "--start", "1:10", "--end", "1:25.5",
            "--out", str(desk.clips / name), "--caption", "The founder, 2026", "--caption-pos", position, *more]


# ── the command ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_capture_command(desk: Desk) -> None:
    """With and without the words to expect and the place of the caption."""
    desk.write([1], topic(1, clip("CLIP-1"), clip("CLIP-2", expect="it just", caption_pos="top"), clip("CLIP-3", expect="")))
    assert desk.run()[0] == 0
    assert desk.commands == [command(desk, "01-CLIP-1-the-founder-clip-1.mp4", "CLIP-1"),
                             command(desk, "01-CLIP-2-the-founder-clip-2.mp4", "CLIP-2", "top", "--expect", "it just"),
                             command(desk, "01-CLIP-3-the-founder-clip-3.mp4", "CLIP-3")]
    assert CAPTURE.is_file()


def test_the_file_s_name(desk: Desk) -> None:
    """The topic's place in the saved order (a topic he never approved keeps its place there, and one that is in it twice
    has the last), the clip's id, and its label as a slug of at most 40 characters, whatever the 40th is."""
    desk.write([12, 2, 3, 12], topic(3, clip("CLIP-7", label="  \"It JUST works!\" é, 2026: ...  ")), topic(2, clip("CLIP-8"), status="PROPOSED"),
               topic(12, clip("CLIP-9", label="The founder of the network says why it just works")))
    assert desk.run()[0] == 0
    assert [Path(c[c.index("--out") + 1]) for c in desk.commands] == [
        desk.clips / "03-CLIP-7-it-just-works-2026.mp4", desk.clips / "04-CLIP-9-the-founder-of-the-network-says-why-it-j.mp4"]
    desk.write([1], topic(1, clip("CLIP-1", label="The founder of the network says why its fast")))
    desk.run()
    assert Path(desk.commands[-1][10]).name == "01-CLIP-1-the-founder-of-the-network-says-why-its-.mp4"


# ── which clips ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_only_what_he_approved(desk: Desk) -> None:
    """The topics' order in the file, not his running order. No dropped clip, rejected topic or other kind of tab."""
    chart = {"kind": "chart", "label": "KAS", "id": "CHART-1", "url": "https://example.com/kas"}
    desk.write([2, 1], topic(1, chart, clip("CLIP-1"), clip("CLIP-2", dropped=True)), topic(2, clip("CLIP-3")),
               topic(3, clip("CLIP-4"), status="REJECTED"), topic(4, clip("CLIP-5"), status="PROPOSED"))
    rc, lines = desk.run()
    assert rc == 0 and lines[-1] == "CLIPS done, 0 failed"
    assert desk.commands == [command(desk, "02-CLIP-1-the-founder-clip-1.mp4", "CLIP-1"),
                             command(desk, "01-CLIP-3-the-founder-clip-3.mp4", "CLIP-3")]


def test_only_one_of_them(desk: Desk) -> None:
    desk.write([1], topic(1, clip("CLIP-1"), clip("CLIP-2")))
    assert desk.run("--only", "CLIP-2")[0] == 0
    assert desk.commands == [command(desk, "01-CLIP-2-the-founder-clip-2.mp4", "CLIP-2")]
    assert [t.get("heard") for t in desk.saved()["topics"][0]["tabs"]] == [None, "it just works"]
    assert desk.run("--only", "CLIP-9") == (0, ["CLIPS done, 0 failed"])          # as it is: an id that is no clip isn't said


def test_a_clip_already_on_disk(desk: Desk) -> None:
    """Skipped as long as its file is there. --force captures it again."""
    have = desk.folder / "have.mp4"
    have.write_bytes(b"")
    desk.write([1], topic(1, clip("CLIP-1", file=str(have)), clip("CLIP-2", file=str(desk.folder / "gone.mp4"))))
    rc, lines = desk.run()
    assert rc == 0 and [c[c.index("--url") + 1] for c in desk.commands] == ["https://example.com/v?x=CLIP-2"]
    assert desk.said_before[0][0] == f"SKIP CLIP-1 already captured: {have}"
    assert lines[-1] == "CLIPS done, 0 failed" and desk.saved()["topics"][0]["tabs"][0]["file"] == str(have)
    assert desk.run("--force", "--only", "CLIP-1")[0] == 0
    assert desk.commands[1:] == [command(desk, "01-CLIP-1-the-founder-clip-1.mp4", "CLIP-1")]
    assert desk.saved()["topics"][0]["tabs"][0]["file"] == str(desk.clips / "01-CLIP-1-the-founder-clip-1.mp4")


def test_before_his_ruling_one_clip_he_asked_for(desk: Desk) -> None:
    """A topic with no place in the order lends the file its id."""
    desk.write([], topic(1, clip("CLIP-1"), status="PROPOSED"), topic(7, clip("CLIP-2"), status="PROPOSED"))
    before = desk.topics.read_bytes()
    said = ["FAIL --before-ruling needs --only CLIP-N: it is for one clip Mike asked for, never the whole list"]
    assert desk.run("--before-ruling") == (2, said)
    with pytest.raises(SystemExit) as stop:
        desk.run("--only", "CLIP-2")
    assert stop.value.code == 2
    assert desk.lines() == ["GATE waiting on Mike: no approved topics in demo. Run after he rules: discussion.py approve demo --from-doc"]
    assert desk.commands == [] and desk.topics.read_bytes() == before
    assert desk.run("--before-ruling", "--only", "CLIP-2")[0] == 0
    assert desk.commands == [command(desk, "07-CLIP-2-the-founder-clip-2.mp4", "CLIP-2")]
    assert [t["status"] for t in desk.saved()["topics"]] == ["PROPOSED", "PROPOSED"]


# ── what it makes of the answer ───────────────────────────────────────────────────────────────────────────────────────
def test_a_run_with_a_clip_that_fails(desk: Desk) -> None:
    """The first clip fails, the second is captured, the third exits 0 without its OK line, the fourth fails WITH one. The
    session is saved after each, the failed ones too."""
    first, second, third, fourth = (str(desk.clips / f"01-CLIP-{n}-the-founder-clip-{n}.mp4") for n in (1, 2, 3, 4))
    answers = {first: (1, "one\ntwo\nthree\nfour\nCLIP-INSERT-FAIL file=x\n\n"), second: ok(second, 'words="he said "it just works""'),
               third: (0, PULLED), fourth: (3, ok(fourth)[1])}
    desk.answer = lambda out: answers[out]
    desk.write([1], topic(1, *(clip(f"CLIP-{n}") for n in (1, 2, 3, 4))))
    rc, last = desk.run()
    ok_2, ok_4 = f'CLIP-INSERT-OK file={second} dur=15.500 audio=yes words="he said "it just works""', ok(fourth)[1].splitlines()[1]

    def starts(n: int) -> str:
        return f"CAPTURE CLIP-{n} 1:10-1:25.5 from https://example.com/v?x=CLIP-{n}"
    assert desk.said_before == [[starts(1)], ["CLIP-FAIL CLIP-1: two | three | four | CLIP-INSERT-FAIL file=x", starts(2)],
                                [ok_2, starts(3)], [f"CLIP-FAIL CLIP-3: {PULLED.strip()}", starts(4)]]
    assert (rc, last) == (1, [f"CLIP-FAIL CLIP-4: {PULLED.strip()} | {ok_4}", "CLIPS done, 3 failed"])
    done = clip("CLIP-2", file=second, heard='he said "it just works"')
    assert [s["topics"][0]["tabs"][1] for s in desk.on_disk] == [clip("CLIP-2")] * 2 + [done] * 2
    text = json.dumps({"session": "demo", "order": [1], "topics": [topic(1, clip("CLIP-1"), done, clip("CLIP-3"), clip("CLIP-4"))]},
                      indent=2, ensure_ascii=False) + "\n"
    assert desk.topics.read_text(encoding="utf-8") == text
    assert sorted(f.name for f in desk.clips.iterdir() if f.suffix == ".html") == ["01-CLIP-2-the-founder-clip-2.html"]


def test_an_answer_without_words(desk: Desk) -> None:
    desk.answer = lambda out: ok(out, "")
    desk.write([1], topic(1, clip("CLIP-1", heard="from an earlier run")))
    assert desk.run()[0] == 0
    assert desk.saved()["topics"][0]["tabs"][0]["heard"] == ""


# ── the page it opens in ──────────────────────────────────────────────────────────────────────────────────────────────
PAGE = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>b>The founder: 100% & {sure}, é</title>
<style>html,body{margin:0;height:100%;background:#000}video{width:100%;height:100%;object-fit:contain;display:block;outline:none}</style>
</head><body><video src="01-CLIP-1-b-the-founder-100-sure.mp4" controls preload="auto"></video>
<script>
const v = document.querySelector('video');
v.focus();
addEventListener('keydown', e => {
  if (e.code === 'Space' && e.target !== v) { e.preventDefault(); v.paused ? v.play() : v.pause(); }
  if (e.key === 'r' || e.key === 'R') { v.currentTime = 0; v.pause(); }
});
</script></body></html>
"""


def test_the_player_page(desk: Desk) -> None:
    """Whole, with a label that has a `<` in it (left out), a `{` and an `&` (left as they are)."""
    desk.write([1], topic(1, clip("CLIP-1", label="<b>The founder: 100% & {sure}, é")))
    assert desk.run()[0] == 0
    assert (desk.clips / "01-CLIP-1-b-the-founder-100-sure.html").read_text(encoding="utf-8") == PAGE
