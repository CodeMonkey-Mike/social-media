"""Tests for batch_graph.clip_images, the `images` node of the per-short build subgraph (roadmap S20, 2026-12-20).

A fix round re-reads the clip's image worklist (broll-images.json) after the image-gen agent has rewritten the failed
prompts. When that file is missing or broken, the node goes on with the last good list in the state, the way
clip_image_check does; before S20 it failed the clip with a TypeError. The generator (gen_batch.py) reads the worklist
FILE, so since D1-8-T12 a missing or broken one is put aside in `_qa/rejected/` and the last good list written back
before the generator runs: the stand-in generator records what the file held when it was called. An EMPTY worklist
in a fix round is a broken file too (option B, Mike 2026-12-22): only the plan step decides a clip needs no images, so
the round goes on with the last good list, and the file is put aside and the list written back. The other cases pin
what must not change: a good worklist on disk is the one used and never rewritten, and a first visit with no worklist,
or an empty one, has nothing to make.

The graph is never built or run: each test calls the node with a state made here, against a stand-in batch folder in
pytest's temp folder. The image-gen agent, the ChatGPT turn, the `chatgpt` stage lock, the generator (gen_batch.py) and
the dashboard heartbeat are stand-ins, so nothing live runs.

Run: python -m pytest -q -p no:cacheprovider video-creation/livestream-repurpose/graph/test_clip_images.py
"""
from __future__ import annotations

import json
from collections.abc import Generator
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

import batch_graph as bg
from livestream_types import ClipUpdate

SLUG = "clip-1"
FAILED = "broll-t1-b.png"   # the image round 1's check failed


@dataclass
class Calls:
    """What the stand-ins were asked to do."""
    agents: list[str] = field(default_factory=list)
    generated: list[int] = field(default_factory=list)   # the images missing at each generator run
    seen: list[object] = field(default_factory=list)     # the worklist FILE at each generator run (None: none to read)
    locks: list[str] = field(default_factory=list)


@contextmanager
def stand_ins(root: Path, agent_writes: tuple[Path, str] | None = None) -> Generator[Calls, None, None]:
    """The batch folders under `root`, and every outside effect a recorder; all of it put back afterwards.
    `agent_writes`: a file and the text the fix agent writes into it (None: it leaves the worklist as it is)."""
    calls = Calls()

    def spawn_agent(state: object, node: str, agent: str, prompt: str, log_name: str,
                    marker: Path | None = None) -> tuple[int, str]:
        calls.agents.append(agent)
        if agent_writes is not None:
            agent_writes[0].write_text(agent_writes[1], encoding="utf-8")
        return 0, "{}"

    def run_generator(state: bg.ClipBuildState, node: str, c: dict[str, object], n_missing: int,
                      marker: Path | None = None) -> int:
        calls.generated.append(n_missing)
        calls.seen.append(bg.read_json(bg.broll_list_path(state["batch"], str(c["slug"])), None))   # what gen_batch reads
        return 0

    def stage_lock(action: str, stage: str, owner: str) -> int:
        calls.locks.append(f"{action} {stage}")
        return 0

    def beat(state: object, node: str, event: str) -> None:
        return None

    swaps: dict[str, object] = {"SHORTS": root / "shorts", "DATA": root / "data", "spawn_agent": spawn_agent,
                                "_run_generator": run_generator, "_stage_lock": stage_lock, "_beat": beat,
                                "CHATGPT_TURNS": bg.ChatGPTTurns()}
    saved = {name: getattr(bg, name) for name in swaps}
    for name, value in swaps.items():
        setattr(bg, name, value)
    try:
        yield calls
    finally:
        for name, value in saved.items():
            setattr(bg, name, value)


def clip_on_disk(root: Path, batch: str, worklist: str | None) -> tuple[list[dict[str, object]], Path]:
    """One clip after round 1's check failed image b: both images on disk, the check's report naming b, and the
    worklist file holding `worklist` (None: no file). Returns the last good worklist and the clip's folder."""
    clip = root / "shorts" / batch / SLUG
    clip.mkdir(parents=True)
    assets = root / "shorts" / batch / "render-assets"
    assets.mkdir()
    items: list[dict[str, object]] = [{"file": str(assets / f"broll-t1-{x}.png"), "prompt": f"image {x}", "beat": i}
                                      for i, x in enumerate("ab", 1)]
    for it in items:
        Path(str(it["file"])).write_bytes(b"png")
    (clip / "broll-visual-qa.md").write_text(
        f"# {batch} clip 1 `{SLUG}`: b-roll visual QA, round 1 (2026-12-20T00:00:00)\n\n"
        f"PASS: broll-t1-a.png\nFAIL: {FAILED} | the cat has pink ears | say white ears\nVERDICT: FAIL\n",
        encoding="utf-8")
    if worklist is not None:
        (clip / "broll-images.json").write_text(worklist, encoding="utf-8")
    return items, clip


def fix_round(batch: str, items: list[dict[str, object]]) -> bg.ClipBuildState:
    """The state clip_image_check hands back for round 2: a remake after round 1 FAILED, with the last good list."""
    return {"batch": batch, "stub": "", "clip": {"n": 1, "slug": SLUG}, "round": 1, "remake": True,
            "verdict": "FAIL", "items": items}


def assert_remade(out: ClipUpdate, items: list[dict[str, object]], clip: Path, calls: Calls) -> None:
    """Round 2 ran on `items`: image b moved aside, image-gen asked to fix its prompt, b made again under the lock,
    from a worklist file that held `items`."""
    assert out.get("error") is None, out.get("error")
    assert out.get("items") == items
    assert (out.get("round"), out.get("remake"), out.get("verdict"), out.get("images_done")) == (2, True, "FAIL", False)
    assert calls.agents == ["image-gen"]
    assert calls.generated == [1]
    assert calls.seen == [items], f"the generator read {calls.seen}"
    assert calls.locks == ["acquire chatgpt", "release chatgpt"]
    assert (clip / "_qa" / "rejected" / "broll-t1-b.rejected-2.png").is_file()


def test_a_fix_round_with_no_worklist_goes_on_with_the_last_good_list(tmp_path: Path) -> None:
    items, clip = clip_on_disk(tmp_path, "s20-missing", None)
    with stand_ins(tmp_path) as calls:
        out = bg.clip_images(fix_round("s20-missing", items))
    assert_remade(out, items, clip, calls)


def test_a_fix_round_with_a_broken_worklist_goes_on_with_the_last_good_list(tmp_path: Path) -> None:
    items, clip = clip_on_disk(tmp_path, "s20-broken", '[{"file": "C:/cut/off')
    with stand_ins(tmp_path) as calls:
        out = bg.clip_images(fix_round("s20-broken", items))
    assert_remade(out, items, clip, calls)


def test_a_fix_round_with_a_worklist_item_that_is_not_valid_goes_on_with_the_last_good_list(tmp_path: Path) -> None:
    items, clip = clip_on_disk(tmp_path, "s20-item", json.dumps([{"file": "relative.png", "prompt": "x"}]))
    with stand_ins(tmp_path) as calls:
        out = bg.clip_images(fix_round("s20-item", items))
    assert_remade(out, items, clip, calls)


def test_a_fix_round_puts_a_broken_worklist_aside_and_writes_the_last_good_list_back(tmp_path: Path) -> None:
    broken = '[{"file": "C:/cut/off'
    items, clip = clip_on_disk(tmp_path, "t12-aside", broken)
    with stand_ins(tmp_path) as calls:
        out = bg.clip_images(fix_round("t12-aside", items))
    assert_remade(out, items, clip, calls)
    assert (clip / "_qa" / "rejected" / "broll-images.rejected-2.json").read_text(encoding="utf-8") == broken
    assert json.loads((clip / "broll-images.json").read_text(encoding="utf-8")) == items


def test_a_fix_round_never_rewrites_a_good_worklist_on_disk(tmp_path: Path) -> None:
    items, clip = clip_on_disk(tmp_path, "t12-good", None)
    on_disk = json.dumps([{**it, "prompt": f"{it['prompt']} (fixed: white ears)"} for it in items])   # no indent
    (clip / "broll-images.json").write_text(on_disk, encoding="utf-8")
    with stand_ins(tmp_path):
        bg.clip_images(fix_round("t12-good", items))
    assert (clip / "broll-images.json").read_text(encoding="utf-8") == on_disk
    assert not list((clip / "_qa" / "rejected").glob("broll-images*"))


def test_a_fix_round_uses_a_good_worklist_on_disk(tmp_path: Path) -> None:
    items, clip = clip_on_disk(tmp_path, "s20-good", None)
    on_disk = [{**it, "prompt": f"{it['prompt']} (fixed: white ears)"} for it in items]
    (clip / "broll-images.json").write_text(json.dumps(on_disk), encoding="utf-8")
    with stand_ins(tmp_path) as calls:
        out = bg.clip_images(fix_round("s20-good", items))
    assert_remade(out, on_disk, clip, calls)


def test_a_fix_round_puts_an_empty_worklist_aside_and_goes_on_with_the_last_good_list(tmp_path: Path) -> None:
    items, clip = clip_on_disk(tmp_path, "b-empty", "[]")
    with stand_ins(tmp_path) as calls:
        out = bg.clip_images(fix_round("b-empty", items))
    assert_remade(out, items, clip, calls)
    assert (clip / "_qa" / "rejected" / "broll-images.rejected-2.json").read_text(encoding="utf-8") == "[]"
    assert json.loads((clip / "broll-images.json").read_text(encoding="utf-8")) == items


def test_a_fix_agent_that_empties_the_worklist_gets_the_last_good_list_back(tmp_path: Path) -> None:
    items, clip = clip_on_disk(tmp_path, "b-agent", None)
    (clip / "broll-images.json").write_text(json.dumps(items), encoding="utf-8")
    with stand_ins(tmp_path, agent_writes=(clip / "broll-images.json", "[]")) as calls:
        out = bg.clip_images(fix_round("b-agent", items))
    assert_remade(out, items, clip, calls)
    assert (clip / "_qa" / "rejected" / "broll-images.rejected-2.json").read_text(encoding="utf-8") == "[]"
    assert json.loads((clip / "broll-images.json").read_text(encoding="utf-8")) == items


def test_a_first_visit_with_no_worklist_has_no_images_to_make(tmp_path: Path) -> None:
    for batch, worklist in (("s20-first", None), ("s20-first-empty", "[]")):
        clip = tmp_path / "shorts" / batch / SLUG
        clip.mkdir(parents=True)
        if worklist is not None:
            (clip / "broll-images.json").write_text(worklist, encoding="utf-8")
        with stand_ins(tmp_path) as calls:
            out = bg.clip_images({"batch": batch, "stub": "", "clip": {"n": 1, "slug": SLUG}})
        assert out == {"images_done": True, "notes": ""}
        assert (calls.agents, calls.generated, calls.locks) == ([], [], [])
