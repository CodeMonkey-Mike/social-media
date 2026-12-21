"""Tests for the claude-sessions cleanup target (cleanup/targets/claude_sessions.py) and cleanup.py's guard of the memory
notes. Every test builds a stand-in Claude Code folder in a temporary folder (CLAUDE_CONFIG_DIR points at it); nothing
here reads or moves a real session.

    python -m pytest -p no:cacheprovider cleanup/test_claude_sessions.py
"""
import contextlib
import importlib.util
import io
import os
import sys
import tempfile
import time
import types
import unittest
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lib  # noqa: E402
from targets import claude_sessions as T  # noqa: E402
from targets.cleanup_types import Engine, Entry, Plan  # noqa: E402

DAY = 86400
NOW = time.time()
S1 = "11111111-1111-4111-8111-111111111111"   # not used for 20 days
S2 = "22222222-2222-4222-8222-222222222222"   # started 20 days ago, used yesterday
S3 = "33333333-3333-4333-8333-333333333333"   # its transcript is old, but a helper agent wrote 2 days ago
S4 = "44444444-4444-4444-8444-444444444444"   # the only session of a second project, not used for 30 days


def load_engine() -> Any:
    spec = importlib.util.spec_from_file_location("cleanup_engine", HERE / "cleanup.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class StandIn(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "claude"
        self._env = os.environ.get("CLAUDE_CONFIG_DIR")
        os.environ["CLAUDE_CONFIG_DIR"] = str(self.root)
        a = "projects/C--Users-me-proj-a"
        self.put(f"{a}/{S1}.jsonl", 20)
        self.put(f"{a}/{S1}/subagents/agent-x.jsonl", 20)
        self.put(f"{a}/{S1}/tool-results/r1.txt", 21)
        self.put(f"file-history/{S1}/snapshot-1", 20)
        self.put(f"{a}/{S2}.jsonl", 1, first_line='{"timestamp": "20 days ago"}')
        self.put(f"{a}/{S3}.jsonl", 20)
        self.put(f"{a}/{S3}/subagents/agent-y.jsonl", 2)
        for d in (f"{a}/{S3}/subagents", f"{a}/{S3}"):              # appending to a file leaves its folders' times old
            os.utime(self.root / d, (NOW - 20 * DAY, NOW - 20 * DAY))
        self.put(f"{a}/memory/MEMORY.md", 40)
        self.put(f"{a}/memory/project-notes.md", 40)
        self.put(f"{a}/notes.txt", 40)                             # not a session: never listed
        self.put(f"projects/C--Users-me-proj-b/{S4}.jsonl", 30)
        self.put(".git/HEAD", 40)
        self.put("settings.json", 40)
        self.put("history.jsonl", 40)

    def tearDown(self):
        if self._env is None:
            os.environ.pop("CLAUDE_CONFIG_DIR", None)
        else:
            os.environ["CLAUDE_CONFIG_DIR"] = self._env
        self._tmp.cleanup()

    def put(self, rel: str, days_ago: float, first_line: str = "{}") -> Path:
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(first_line + "\n", encoding="utf-8")
        when = NOW - days_ago * DAY
        os.utime(p, (when, when))
        for parent in p.parents:                                   # a folder's own time must not make it look used
            if parent == self.root.parent:
                break
            os.utime(parent, (when, when)) if os.path.getmtime(parent) > when else None
        return p

    def recycled(self, plan: Plan | None = None) -> list[str]:
        plan = plan or T.plan("unused")
        return sorted(Path(e["path"]).relative_to(self.root).as_posix() for e in plan["recycle"])


class Sessions(StandIn):
    def test_a_session_not_used_for_14_days_goes_whole(self):
        got = self.recycled()
        a = "projects/C--Users-me-proj-a"
        for p in (f"{a}/{S1}.jsonl", f"{a}/{S1}", f"file-history/{S1}"):
            self.assertIn(p, got)

    def test_a_session_started_long_ago_but_used_yesterday_stays(self):
        self.assertFalse([p for p in self.recycled() if S2 in p])

    def test_a_recent_write_by_a_helper_agent_keeps_its_session(self):
        self.assertFalse([p for p in self.recycled() if S3 in p])

    def test_memory_notes_git_and_other_files_are_never_listed(self):
        got = self.recycled()
        for bad in ("memory", ".git", "settings.json", "history.jsonl", "notes.txt"):
            self.assertFalse([p for p in got if bad in p], bad)

    def test_the_14_days_are_the_limit(self):
        a = "projects/C--Users-me-proj-a"
        young = "55555555-5555-4555-8555-555555555555"
        old = "66666666-6666-4666-8666-666666666666"
        self.put(f"{a}/{young}.jsonl", 13)
        self.put(f"{a}/{old}.jsonl", 15)
        got = self.recycled()
        self.assertIn(f"{a}/{old}.jsonl", got)
        self.assertNotIn(f"{a}/{young}.jsonl", got)

    def test_an_emptied_project_folder_goes_but_one_with_notes_or_an_empty_memory_folder_stays(self):
        c = "projects/C--Users-me-proj-c"
        self.put(f"{c}/77777777-7777-4777-8777-777777777777.jsonl", 30)
        (self.root / c / "memory").mkdir()                          # Claude Code makes one, sometimes left empty
        plan = T.plan("unused")
        removed = {e["path"].lower() for e in plan["recycle"]}
        skip = {d.lower() for d in plan["prune_skip_dirs"]}
        empties = [Path(d).relative_to(self.root).as_posix()
                   for d in lib.find_empty_dirs(plan["prune_roots"], skip_dirs=skip, removed=removed)]
        self.assertEqual(empties, ["projects/C--Users-me-proj-b"])

    def test_no_claude_folder_plans_nothing(self):
        os.environ["CLAUDE_CONFIG_DIR"] = str(self.root.parent / "missing")
        self.assertEqual(T.plan("unused")["recycle"], [])


class EngineGuard(StandIn):
    def test_the_memory_notes_and_their_git_repo_are_protected(self):
        engine: Engine = load_engine()
        a = self.root / "projects" / "C--Users-me-proj-a"
        for p in (a / "memory" / "MEMORY.md", a, self.root / ".git" / "HEAD", self.root / "projects"):
            self.assertTrue(engine.is_protected(str(p)), p)
        self.assertFalse(engine.is_protected(str(a / f"{S1}.jsonl")))

    def test_claude_sessions_alone_skips_the_batch_sync(self):
        engine: Engine = load_engine()
        calls: list[bool] = []
        engine.sync_batch_status = lambda dry_run: calls.append(dry_run)
        engine.run_comp_cleanup = lambda dry_run: True
        engine.run_chat_cleanup = lambda dry_run: None
        engine.run_chat_open_lint = lambda: None

        def empty_plan(root: str, age: int) -> dict[str, list[Entry]]:
            return {"recycle": [], "skipped": []}

        engine.TARGETS = {n: types.SimpleNamespace(NAME=n, NEEDS_BATCH_SYNC=getattr(m, "NEEDS_BATCH_SYNC", True),
                                                   plan=empty_plan)
                          for n, m in engine.TARGETS.items()}
        self.assertIn("claude-sessions", engine.TARGETS)
        out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        with contextlib.redirect_stdout(out):
            self.assertEqual(engine.main(["--target", "claude-sessions", "--dry-run"]), 0)
        self.assertEqual(calls, [])


if __name__ == "__main__":
    unittest.main()
