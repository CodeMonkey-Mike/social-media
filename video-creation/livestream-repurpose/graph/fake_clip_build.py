"""fake_clip_build.py: a made-up short, and stand-ins for everything its build step starts or waits for. For the
tests of batch_graph.py's per-short build subgraph only (test_clip_build_*.py, order D3-1): nothing else imports it.

fake_short() swaps the names on batch_graph for the length of a `with`: the shorts folder is in pytest's temp folder,
and the headless agents, the image generator (gen_batch.py), the `chatgpt` stage lock, the turn order for the ChatGPT
browser and the dashboard heartbeat are stand-ins. Each stand-in prints one <line>, so what a node prints and what it
sets off come out as one text, in the order it happened.
"""
from __future__ import annotations

import itertools
import json
from collections.abc import Callable, Generator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast

import pytest

import batch_graph as bg

NOTE = (" NOTE FROM THE GRAPH: after {rounds} image round(s) the image check ended {verdict}. "
        "Read the image check first and remap those beats.")
BATCH_NUMBERS = itertools.count(1)


@dataclass
class Asked:
    """One call of the stand-in for spawn_agent."""
    state: Mapping[str, object]
    node: str
    agent: str
    prompt: str
    log_name: str
    marker: Path | None


@dataclass
class FakeShort:
    """Clip 1, `clip-1`, of a made-up batch, and what the stand-ins answer. The batch's name is a new one each time: the
    limits on shorts are kept per batch for as long as the process runs."""
    root: Path
    batch: str = field(default_factory=lambda: f"fake-{next(BATCH_NUMBERS)}")
    n: int = 1
    slug: str = "clip-1"
    agent: Callable[[], tuple[int, str]] = lambda: (0, "")   # what the next agents do and answer
    generator: Callable[[], int] | None = None               # None: it makes every missing image of the worklist
    lock_answer: int = 0                                     # the exit code of taking the stage lock
    asked: list[Asked] = field(default_factory=list[Asked])

    def __post_init__(self) -> None:
        self.project = self.root / "shorts" / self.batch
        self.assets = self.project / "render-assets"
        self.folder = self.project / self.slug
        self.plan = self.folder / "BROLL-PLAN.md"
        self.worklist = self.folder / "broll-images.json"
        self.report = self.folder / "broll-visual-qa.md"
        self.rejected = self.folder / "_qa" / "rejected"
        self.marker = self.folder / ".building.pid"
        self.folder.mkdir(parents=True)
        self.assets.mkdir(exist_ok=True)

    # ── what is on disk ──
    def image(self, letter: str) -> Path:
        return self.assets / f"broll-{letter}.png"

    def items(self, letters: str = "ab", prompt: str = "image") -> list[dict[str, Any]]:
        return [{"file": str(self.image(x)), "prompt": f"{prompt} {x}", "beat": i} for i, x in enumerate(letters, 1)]

    def put(self, worklist: object = None, images: str = "", report: str | None = None) -> None:
        """The worklist file (a str as it is, anything else as JSON, None: no file), the images there are, and the text
        of the image check's report."""
        if worklist is not None:
            self.worklist.write_text(worklist if isinstance(worklist, str) else json.dumps(worklist), encoding="utf-8")
        for letter in images:
            self.image(letter).write_bytes(f"png {letter}".encode())
        if report is not None:
            self.report.write_text(report, encoding="utf-8")

    def seen(self) -> str:
        """The images and the worklist rows on disk right now, by letter."""
        images = "".join(sorted(p.stem[-1] for p in self.assets.glob("*.png")))
        rows = bg.read_json(self.worklist, None)
        listed = "".join(Path(r["file"]).stem[-1] for r in rows) if isinstance(rows, list) else "broken"
        return f"images [{images}] worklist [{listed}]"

    # ── what the nodes are given and give back ──
    def state(self, **extras: object) -> bg.ClipBuildState:
        """`stub` changes nothing in the nodes, and makes the real spawn_agent start nothing: a safety net, should a
        thread of a failed test go on after the stand-ins are gone."""
        return cast(bg.ClipBuildState,
                    {"batch": self.batch, "stub": "ok", "clip": {"n": self.n, "slug": self.slug}, **extras})

    def failed(self, error: str) -> dict[str, object]:
        """What a node returns when the short fails: its error, and its row for the batch graph."""
        return {"error": error, "clip_results": [{"n": self.n, "slug": self.slug, "error": error}]}

    def said(self, capsys: pytest.CaptureFixture[str]) -> list[str]:
        """The lines printed since the last call, with B for the batch's name."""
        return capsys.readouterr().out.replace(self.batch, "B").splitlines()

    # ── the stand-ins ──
    def spawn_agent(self, state: Mapping[str, object], node: str, agent: str, prompt: str, log_name: str,
                    marker: Path | None = None) -> tuple[int, str]:
        self.asked.append(Asked(state, node, agent, prompt, log_name, marker))
        print(f"<{node} agent {agent}, log {log_name}, marker {marker and marker.name}: {self.seen()}>")
        return self.agent()

    def run_generator(self, state: Mapping[str, object], node: str, c: dict[str, Any], n_missing: int,
                      marker: Path | None = None) -> int:
        print(f"<{node} generator, clip {c['n']}, {n_missing} missing, marker {marker and marker.name}: {self.seen()}>")
        if self.generator is not None:
            return self.generator()
        for row in json.loads(self.worklist.read_text(encoding="utf-8")):
            if not Path(row["file"]).exists():
                Path(row["file"]).write_bytes(b"png, made again")
        return 0

    def stage_lock(self, action: str, stage: str, owner: str) -> int:
        print(f"<lock {action} {stage} {owner}>")
        return self.lock_answer if action == "acquire" else 0

    def beat(self, state: Mapping[str, object], node: str, event: str) -> None:
        print(f"<beat {node}: {event}>")

    @contextmanager
    def turn(self, remake: bool) -> Generator[None]:
        print(f"<turn, remake {remake}>")
        try:
            yield
        finally:
            print("<turn over>")


@contextmanager
def fake_short(root: Path) -> Generator[FakeShort]:
    """A made-up short under `root`, with every outside effect of the build step on batch_graph a stand-in of its."""
    short = FakeShort(root)
    swaps: dict[str, object] = {"SHORTS": root / "shorts", "DATA": root / "data", "spawn_agent": short.spawn_agent,
                                "_run_generator": short.run_generator, "_stage_lock": short.stage_lock,
                                "_beat": short.beat, "CHATGPT_TURNS": short}
    with pytest.MonkeyPatch.context() as patch:
        for name, value in swaps.items():
            patch.setattr(bg, name, value)
        yield short


def report_text(verdict: str | None, heading: str = "B clip 1 `clip-1`: b-roll visual QA, round 1",
                bad: str = "b") -> str:
    """The image check's report on images a and b: `bad` failed, unless the verdict is PASS."""
    lines = [f"FAIL: broll-{x}.png | the cat has pink ears | say white ears" if x in bad and verdict != "PASS"
             else f"PASS: broll-{x}.png" for x in "ab"]
    return "\n".join([f"# {heading} (2026-12-20T00:00:00)", "", *lines, *([f"VERDICT: {verdict}"] if verdict else [])])
