"""Tests for run_queue.write_rc: a run's exit code file is never seen empty.

Why: the launcher (run_queue.detach) reads `<run>.rc` the moment it exists and counts an empty read as exit 1. The guard
wrote it with a plain write_text, which creates the file and fills it a moment later, so a run that succeeded could look
failed. test_detach.py caught it once under load on 2026-12-11 ("the run did not exit 0", while the file held 0). A
reader polling as hard as it can saw an empty file in 41 and 51 of 400 plain writes, and in 0 of 400 with write_rc.
Run: python -m pytest -q -p no:cacheprovider video-creation/skills/run-queue/test_write_rc.py
"""
import importlib.util
import threading
from pathlib import Path
from types import ModuleType

import pytest

HERE = Path(__file__).resolve().parent


@pytest.fixture
def rq(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    monkeypatch.setenv("RUN_QUEUE_STATE_DIR", str(tmp_path / "state"))  # never the real queue
    monkeypatch.setenv("RUN_QUEUE_NO_TOAST", "1")
    monkeypatch.syspath_prepend(str(HERE))
    spec = importlib.util.spec_from_file_location("run_queue_under_test", HERE / "run_queue.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_writes_the_code_and_leaves_no_temp_file(rq: ModuleType, tmp_path: Path) -> None:
    f = tmp_path / "20261211-000000-test.rc"
    rq.write_rc(f, 0)
    assert f.read_text() == "0"
    rq.write_rc(f, 3)  # a second write replaces the first
    assert f.read_text() == "3"
    assert sorted(p.name for p in tmp_path.iterdir() if p.is_file()) == [f.name]


def test_a_reader_never_sees_the_file_empty(rq: ModuleType, tmp_path: Path) -> None:
    """A reader polls each new file as hard as it can while write_rc writes it; every read must be the code."""
    empty = 0
    for i in range(300):
        f = tmp_path / f"run{i}.rc"
        seen: list[str] = []
        stop = threading.Event()

        def reader() -> None:
            while not stop.is_set():
                if f.is_file():
                    try:
                        seen.append(f.read_text())
                    except OSError:  # Windows: the rename can land while the reader opens the file
                        continue
                    return

        t = threading.Thread(target=reader)
        t.start()
        rq.write_rc(f, 0)
        stop.set()
        t.join()
        if seen and seen[0].strip() == "":
            empty += 1
    assert empty == 0, f"{empty} of 300 reads saw the exit-code file empty"
    assert not [p for p in tmp_path.iterdir() if p.name.endswith(".tmp")]
