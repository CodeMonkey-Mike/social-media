"""Tests for the logs-and-temp cleanup target (cleanup/targets/logs_and_temp.py) and the engine's batch-status sync.

Every test builds a stand-in repo in a temporary folder; nothing here reads or moves a real log or temp file.

    python -m pytest -p no:cacheprovider cleanup/test_logs_and_temp.py
"""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import types
import unittest
from collections.abc import Callable
from pathlib import Path
from typing import Any, Protocol

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
import lib  # noqa: E402
from targets import cleanup_types, logs_and_temp as T  # noqa: E402

OLD = time.time() - 40 * 86400   # older than the 30 days
NEW = time.time() - 2 * 86400

LIVE = "video-creation/livestream-repurpose/graph/data"
LONG = "video-creation/longform-edited/graph/data"


class Engine(Protocol):
    """What these tests use of cleanup.py: it is loaded by path, so the checker cannot see its own types."""
    TARGETS: dict[str, object]
    sync_batch_status: Callable[[bool], None]
    run_comp_cleanup: Callable[[bool], bool]
    run_chat_cleanup: Callable[[bool], None]
    run_chat_open_lint: Callable[[], None]
    main: Callable[[list[str]], int]


def load_engine() -> Any:
    spec = importlib.util.spec_from_file_location("cleanup_engine", HERE / "cleanup.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class StandIn(unittest.TestCase):
    """A repo with finished, marked and running batches, finished and running projects, logs, and temp folders."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "repo"
        self.root.mkdir()
        os.environ["GIT_CEILING_DIRECTORIES"] = str(self.root.parent)   # git never looks above the stand-in
        rules = json.loads((REPO / ".claude" / "file-placement.json").read_text(encoding="utf-8"))
        self.write(".claude/file-placement.json", json.dumps(rules))     # the REAL rules: areas and temp folder names
        self.write("batches.json", json.dumps({"batches": [
            {"batch": "done-batch", "status": "completed"},
            {"batch": "live-batch", "status": "active"},
            {"batch": "marked-batch", "status": "active"},
        ]}))
        self.write("video-creation/skills/cache-cleanup/completed-batches.json",
                   json.dumps({"marked-batch": {"note": "Mike said it is complete"}}))
        self.write("video-creation/longform-edited/media/open-proj/PROJECT-LOG.md", "working")
        self.write("video-creation/longform-edited/media/done-proj/PROJECT-LOG.md", "done")
        self.write("video-creation/longform-edited/media/done-proj/PROJECT-COMPLETE.json", "{}")
        self.write("video-creation/longform-presentation/media/standard/open-pres/SCRIPT.md", "working")
        self.write("video-creation/ai-engineering/media/reset/SCRIPT.md", "working")
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def tearDown(self):
        os.environ.pop("GIT_CEILING_DIRECTORIES", None)
        self._tmp.cleanup()

    def write(self, rel: str, text: str = "x", when: float | None = None) -> Path:
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        if when:
            os.utime(p, (when, when))
        return p

    def track(self, rel: str) -> None:
        subprocess.run(["git", "-C", str(self.root), "add", "-f", rel], check=True)

    def plan(self) -> cleanup_types.Plan:
        return T.plan(str(self.root))

    def recycled(self, plan: cleanup_types.Plan | None = None) -> list[str]:
        plan = plan or self.plan()
        return sorted(Path(e["path"]).relative_to(self.root).as_posix() for e in plan["recycle"])


class TempFolders(StandIn):
    def test_old_temp_files_go_new_ones_stay(self):
        self.write("schedule-tweets/tmp/old.png", when=OLD)
        self.write("schedule-tweets/tmp/new.png", when=NEW)
        self.write("x-reply-guy/tmp/gif-debug/old.png", when=OLD)
        self.assertEqual(self.recycled(), ["schedule-tweets/tmp/old.png", "x-reply-guy/tmp/gif-debug/old.png"])

    def test_video_creation_cache_is_never_swept(self):
        self.write("video-creation/cache/music-sourcing/recon/session-cookies.json", when=OLD)
        self.write("video-creation/tmp/old.png", when=OLD)          # not its temp folder either: cache/ is
        self.assertEqual(self.recycled(), [])

    def test_temp_folders_come_from_the_real_rules(self):
        rules = json.loads((self.root / ".claude/file-placement.json").read_text(encoding="utf-8"))
        areas = list(rules["areas"]["list"])
        for a in areas:
            (self.root / a / "tmp").mkdir(parents=True, exist_ok=True)
        got = sorted(Path(p).relative_to(self.root).as_posix() for p in T.temp_folders(str(self.root)))
        self.assertEqual(got, sorted(f"{a}/tmp" for a in areas if a != "video-creation"))
        self.assertIn("schedule-tweets/tmp", got)
        self.assertIn("x-reply-guy/tmp", got)

    def test_a_tracked_temp_file_stays(self):
        self.write("schedule-tweets/tmp/kept.txt", when=OLD)
        self.track("schedule-tweets/tmp/kept.txt")
        self.assertEqual(self.recycled(), [])

    def test_an_emptied_subfolder_is_pruned_the_tmp_folder_is_not(self):
        self.write("schedule-tweets/tmp/fb-debug/step1.png", when=OLD)
        plan = self.plan()
        removed = {e["path"].lower() for e in plan["recycle"]}
        empties = lib.find_empty_dirs(plan["prune_roots"], removed=removed)
        self.assertEqual([Path(d).relative_to(self.root).as_posix() for d in empties], ["schedule-tweets/tmp/fb-debug"])


class RunLogs(StandIn):
    def test_finished_batch_logs_go_after_30_days(self):
        self.write(f"{LIVE}/agent-clip-strategist-done-batch.log", when=OLD)
        self.write(f"{LIVE}/agent-image-gen-done-batch-1.log", when=NEW)
        self.write(f"{LIVE}/batch-marked-batch.log", when=OLD)        # Mike's mark counts as complete
        self.assertEqual(self.recycled(), [f"{LIVE}/agent-clip-strategist-done-batch.log", f"{LIVE}/batch-marked-batch.log"])

    def test_a_batch_in_progress_keeps_every_log(self):
        self.write(f"{LIVE}/lane3-live-batch.log", when=OLD)
        self.write(f"{LIVE}/agent-image-gen-live-batch-3.log", when=OLD)
        plan = self.plan()
        self.assertEqual(self.recycled(plan), [])
        self.assertIn("run log of live-batch, still in progress", {e["reason"] for e in plan["skipped"]})

    def test_projects(self):
        self.write(f"{LONG}/agent-as_recorded-open-proj.log", when=OLD)          # in progress: kept
        self.write(f"{LONG}/longform-open-pres-spine2.log", when=OLD)            # nested format folder, in progress
        self.write(f"{LONG}/agent-as_recorded-done-proj.log", when=OLD)          # marked complete: goes
        self.write(f"{LONG}/agent-as_recorded-gone-proj.log", when=OLD)          # folder already gone: goes
        self.assertEqual(self.recycled(), [f"{LONG}/agent-as_recorded-done-proj.log", f"{LONG}/agent-as_recorded-gone-proj.log"])

    def test_names_match_as_whole_words_only(self):
        self.write(f"{LONG}/agent-assets-chart-builder-reset.log", when=OLD)     # "reset" is in progress
        self.write(f"{LONG}/agent-assets-chart-builder-preset.log", when=OLD)    # "preset" is another name
        self.write(f"{LONG}/agent-as_recorded-RESET.log", when=OLD)              # Windows names ignore case
        self.assertEqual(self.recycled(), [f"{LONG}/agent-assets-chart-builder-preset.log"])

    def test_the_files_beside_a_log_go_with_it(self):
        for suffix in (".log", ".log.err", ".log.exit", ".log.watcher", ".log.prompt.md", ".err.log"):
            self.write(f"{LONG}/assets-run-done-proj{suffix}", when=OLD)
        self.assertEqual(len(self.recycled()), 6)

    def test_a_log_with_no_batch_goes_after_30_days(self):
        self.write(f"{LIVE}/regen-carousel-v2.log", when=OLD)
        self.write(f"{LIVE}/dashboard-server.log", when=NEW)
        self.assertEqual(self.recycled(), [f"{LIVE}/regen-carousel-v2.log"])

    def test_a_new_pipelines_log_folder_is_covered_too(self):
        self.write("video-creation/whiteboard/graph/data/agent-scene-done-batch.log", when=OLD)
        self.write("video-creation/whiteboard/graph/data/agent-scene-live-batch.log", when=OLD)
        self.assertEqual(self.recycled(), ["video-creation/whiteboard/graph/data/agent-scene-done-batch.log"])

    def test_databases_history_heartbeats_and_pid_files_are_never_touched(self):
        for name in ("graph_checkpoints.sqlite", "graph_checkpoints.sqlite.bak-20261015", "lane_runs.json",
                     "lane_progress.json", "lane3-done-batch.pid", "lane_runs.json.43772.tmp", "notes.md"):
            self.write(f"{LIVE}/{name}", when=OLD)
        self.write(f"{LONG}/lane_progress/done-proj.json", when=OLD)
        self.assertEqual(self.recycled(), [])

    def test_a_tracked_log_stays(self):
        self.write(f"{LIVE}/agent-x-done-batch.log.prompt.md", when=OLD)
        self.track(f"{LIVE}/agent-x-done-batch.log.prompt.md")
        self.assertEqual(self.recycled(), [])


class FailClosed(StandIn):
    def test_unreadable_batches_keep_every_log_but_still_sweep_temp(self):
        self.write("batches.json", "{ not json")
        self.write(f"{LIVE}/agent-clip-strategist-done-batch.log", when=OLD)
        self.write("schedule-tweets/tmp/old.png", when=OLD)
        with contextlib.redirect_stderr(io.StringIO()) as err:
            got = self.recycled()
        self.assertEqual(got, ["schedule-tweets/tmp/old.png"])
        self.assertIn("no run log is recycled", err.getvalue())

    def test_no_git_recycles_nothing(self):
        shutil.rmtree(self.root / ".git")
        self.write(f"{LIVE}/agent-clip-strategist-done-batch.log", when=OLD)
        self.write("schedule-tweets/tmp/old.png", when=OLD)
        with contextlib.redirect_stderr(io.StringIO()) as err:
            got = self.recycled()
        self.assertEqual(got, [])
        self.assertIn("recycles nothing", err.getvalue())


class EngineSync(unittest.TestCase):
    """The batch-status sync runs for every target that reads batch status, and not for logs-and-temp alone."""

    def run_engine(self, target: str) -> list[bool]:
        engine: Engine = load_engine()
        calls = []
        engine.sync_batch_status = lambda dry_run: calls.append(dry_run)
        engine.run_comp_cleanup = lambda dry_run: True
        engine.run_chat_cleanup = lambda dry_run: None
        engine.run_chat_open_lint = lambda: None
        empty: dict[str, list[dict[str, str]]] = {"recycle": [], "skipped": []}

        def empty_plan(root: str, age: int) -> dict[str, list[dict[str, str]]]:
            return dict(empty)

        engine.TARGETS = {n: types.SimpleNamespace(NAME=n, NEEDS_BATCH_SYNC=getattr(m, "NEEDS_BATCH_SYNC", True),
                                                   plan=empty_plan)
                          for n, m in engine.TARGETS.items()}
        out = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        with contextlib.redirect_stdout(out):
            code = engine.main(["--target", target, "--dry-run"])
        self.assertEqual(code, 0)
        return calls

    def test_logs_and_temp_alone_skips_the_sync(self):
        self.assertEqual(self.run_engine("logs-and-temp"), [])

    def test_the_other_targets_and_all_still_sync(self):
        for target in ("schedule-tweets", "video-creation", "all"):
            self.assertEqual(self.run_engine(target), [True], target)


if __name__ == "__main__":
    unittest.main()
