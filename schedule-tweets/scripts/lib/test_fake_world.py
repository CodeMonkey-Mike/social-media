"""Nothing reaches out while the stand-in's guard is in force, and what replaces the outside keeps its promises
(fake_world.py; order D3-2, 2026-12-28). The posters post for real, so what is refused here is tried for real, on made-up
files and made-up queues in pytest's own folder, never on the real ones.

Run: python -m pytest -q -p no:cacheprovider schedule-tweets/scripts/lib/test_fake_world.py
"""
from __future__ import annotations

import importlib
import multiprocessing
import os
import random
import shutil
import socket
import sqlite3
import subprocess
import sys
import time
from collections.abc import Callable, Generator
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Any

import pytest

from fake_browser import SCRIPTS, FakeBrowser, fake_browser
from fake_world import CHANGES, COPIES, REACHES_OUT
from test_fake_browser import refusal

POPEN: type[subprocess.Popen[bytes]] = subprocess.Popen     # the real one, under a name no guard can change
REMOVE = os.remove
NO_PROGRAM = [sys.executable, "-c", ""]
LOCAL = ("127.0.0.1", 9)
FILES = ("outside.txt", "made-up/schedule-tweets/data/shorts.json", "made-up/x-reply-guy/data/replies_to_post.json")
QUEUES = FILES[1:]
DELETES: int = getattr(os, "O_TEMPORARY", os.O_RDWR)        # Windows only: the file is gone when it is closed


@pytest.fixture(name="outside")
def files_outside_the_tests_folder(tmp_path: Path) -> Path:
    for name in FILES:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_bytes(b"as it was")
    (tmp_path / "empty").mkdir()
    return tmp_path


@pytest.fixture(name="folder")
def the_tests_own_folder(outside: Path) -> Path:
    (outside / "test").mkdir()
    (outside / "test/in.txt").write_bytes(b"in")
    return outside / "test"


@pytest.fixture(name="browser")
def stand_in(folder: Path) -> Generator[FakeBrowser]:
    with fake_browser(folder) as browser:
        yield browser


def everything_in(folder: Path) -> dict[Path, object]:
    """Every file with its text, its time and its rights, and every folder; without the test's own."""
    return {path: path.is_file() and (path.read_bytes(), path.stat().st_mtime_ns, path.stat().st_mode)
            for path in folder.rglob("*") if path.parent != folder / "test"}


# ── the guard's tables: the names are written out here once more, so one that is dropped shows ──────────────────────
NAMES_OF_REACHING_OUT = {
    "socket.connect", "socket.bind", "socket.sendto", "socket.sendmsg", "socket.getaddrinfo", "socket.gethostbyname",
    "socket.gethostbyaddr", "socket.getnameinfo", "webbrowser.open", "subprocess.Popen", "os.system", "os.startfile",
    "os.exec", "os.spawn", "os.posix_spawn", "os.fork", "os.forkpty", "_winapi.CreateProcess"}
NAMES_OF_CHANGES = {
    "os.mkdir", "os.remove", "os.rename", "os.rmdir", "os.link", "os.symlink", "os.truncate", "os.chmod", "os.chown",
    "os.utime", "shutil.rmtree", "shutil.move", "sqlite3.connect", "_winapi.CreateFile", "_winapi.CreateJunction"}


def test_the_guards_tables_hold_these_names_and_no_others() -> None:
    assert (REACHES_OUT, CHANGES, COPIES) == (NAMES_OF_REACHING_OUT, NAMES_OF_CHANGES, {"_winapi.CopyFile2"})


@pytest.mark.parametrize("event", sorted(NAMES_OF_REACHING_OUT))
def test_each_way_to_reach_out_is_refused(browser: FakeBrowser, event: str) -> None:
    with refusal(browser, event, "to whom"):
        sys.audit(event, "to whom")


@pytest.mark.parametrize("event", sorted(NAMES_OF_CHANGES))
def test_each_way_to_change_a_file_is_refused_outside(browser: FakeBrowser, outside: Path, event: str) -> None:
    inside = str(browser.folder / "in.txt")
    for paths in ([str(outside / "a")], [str(outside / "a"), inside], [inside, str(outside / "a")]):
        with refusal(browser, f"outside the test's folder: {event}(", repr(str(outside / "a"))):
            sys.audit(event, *paths, -1)
    sys.audit(event, inside, inside, -1)


def test_a_copy_is_refused_outside_and_only_there(browser: FakeBrowser, outside: Path) -> None:
    inside, out = str(browser.folder / "in.txt"), str(outside / "a")
    with refusal(browser, "outside the test's folder: _winapi.CopyFile2(", repr(out)):
        sys.audit("_winapi.CopyFile2", inside, out, -1)
    sys.audit("_winapi.CopyFile2", out, inside, -1)


@pytest.mark.parametrize("flag", [os.O_WRONLY, os.O_RDWR, os.O_CREAT, os.O_TRUNC, DELETES])
def test_each_way_to_open_a_file_for_a_change_is_refused_outside(browser: FakeBrowser, outside: Path, flag: int) -> None:
    sys.audit("open", str(outside / "a"), None, os.O_RDONLY)
    sys.audit("open", str(browser.folder / "a"), None, flag)
    with refusal(browser, "outside the test's folder: open("):
        sys.audit("open", str(outside / "a"), None, flag)


# ── the guard, for real ─────────────────────────────────────────────────────────────────────────────────────────────
def a_process_of_its_own() -> None:
    process = multiprocessing.Process(target=int)
    process.start()
    process.join()


REACH_OUT: dict[str, Callable[[], object]] = {
    "connect": lambda: socket.socket().connect(LOCAL), "connect_ex": lambda: socket.socket().connect_ex(LOCAL),
    "create_connection": lambda: socket.create_connection(LOCAL, timeout=0.6),
    "listen": lambda: socket.socket().bind(("127.0.0.1", 0)),
    "sendto": lambda: socket.socket(type=socket.SOCK_DGRAM).sendto(b"", LOCAL),
    "getaddrinfo": lambda: socket.getaddrinfo(*LOCAL), "gethostbyname": lambda: socket.gethostbyname(LOCAL[0]),
    "gethostbyaddr": lambda: socket.gethostbyaddr(LOCAL[0]), "getnameinfo": lambda: socket.getnameinfo(LOCAL, 0),
    "run": lambda: subprocess.run(NO_PROGRAM, check=False), "Popen": lambda: subprocess.Popen(NO_PROGRAM),
    "Popen by another name": lambda: POPEN(NO_PROGRAM), "check_call": lambda: subprocess.check_call(NO_PROGRAM),
    "multiprocessing": a_process_of_its_own, "a pool": lambda: ProcessPoolExecutor(1).submit(int)}


@pytest.mark.parametrize("reach_out", REACH_OUT.values(), ids=REACH_OUT)
def test_no_connection_and_no_process(browser: FakeBrowser, reach_out: Callable[[], object]) -> None:
    with refusal(browser):
        reach_out()


# What a script can do to a file outside (the first path), alone or together with one in the test's folder (the second).
CHANGE: dict[str, Callable[[Path, Path], object]] = {
    "write_text": lambda out, _: out.write_text("x", encoding="utf-8"), "write_bytes": lambda out, _: out.write_bytes(b""),
    "open w": lambda out, _: open(out, "w").close(), "open a": lambda out, _: open(out, "a").close(),
    "open r+": lambda out, _: open(out, "r+").close(), "a bytes path": lambda out, _: open(os.fsencode(out), "w").close(),
    "an upper-case path": lambda out, _: open(str(out).upper(), "w").close(),
    "a new file": lambda out, _: os.close(os.open(out.with_name("new"), os.O_CREAT)),
    "deleted when it is closed": lambda out, _: os.close(os.open(out, DELETES)),
    "a new folder": lambda out, _: out.with_name("new").mkdir(), "remove": lambda out, _: REMOVE(out),
    "unlink": lambda out, _: out.unlink(), "truncate": lambda out, _: os.truncate(out, 0),
    "chmod": lambda out, _: os.chmod(out, 0o400), "utime": lambda out, _: os.utime(out, (1, 1)),
    "rmtree": lambda out, _: shutil.rmtree(out.parent), "sqlite3": lambda out, _: sqlite3.connect(out).close(),
    "a new database": lambda out, _: sqlite3.connect(out.with_name("new")).execute("create table t(a)"),
    "rename out": lambda out, inside: inside.rename(out.with_name("new")),
    "rename in": lambda out, inside: out.rename(inside.with_name("new")),
    "replace": lambda out, inside: os.replace(inside, out), "move out": lambda out, inside: shutil.move(inside, out),
    "move in": lambda out, inside: shutil.move(out, inside.with_name("new")),
    "copy": lambda out, inside: shutil.copy(inside, out), "copy2": lambda out, inside: shutil.copy2(inside, out),
    "a hard link to it": lambda out, inside: os.link(out, inside.with_name("new")),
    "a hard link out": lambda out, inside: os.link(inside, out.with_name("new"))}


@pytest.mark.parametrize("name", FILES)
@pytest.mark.parametrize("change", CHANGE.values(), ids=CHANGE)
def test_no_file_is_changed_outside_the_tests_folder(folder: Path, outside: Path, name: str,
                                                     change: Callable[[Path, Path], object]) -> None:
    before = everything_in(outside)
    with fake_browser(folder) as browser, refusal(browser):
        change(outside / name, folder / "in.txt")
    assert everything_in(outside) == before


def test_an_empty_folder_outside_stays(browser: FakeBrowser, outside: Path) -> None:
    with refusal(browser, "outside the test's folder: os.rmdir("):
        (outside / "empty").rmdir()
    assert (outside / "empty").is_dir()


@pytest.mark.parametrize("change", CHANGE.values(), ids=CHANGE)
def test_in_its_folder_a_script_changes_what_it_likes(browser: FakeBrowser, change: Callable[[Path, Path], object]) -> None:
    other = browser.folder / "sub/other.txt"
    other.parent.mkdir()
    other.write_bytes(b"")
    change(other, browser.folder / "in.txt")
    assert browser.refused == []


# ── the queues ──────────────────────────────────────────────────────────────────────────────────────────────────────
def another_name_for(folder: Path) -> Path:
    """A second way to it, made before the guard is in force: a junction (a link that needs no rights on Windows)."""
    alias = folder.with_name("alias")
    if sys.platform == "win32":
        importlib.import_module("_winapi").CreateJunction(str(folder), str(alias))
    else:
        os.symlink(folder, alias)
    return alias


READ: dict[str, Callable[[Path, Path], object]] = {
    "open": lambda queue, _: open(queue), "r+": lambda queue, _: open(queue, "r+"), "w": lambda queue, _: open(queue, "w"),
    "read_text": lambda queue, _: queue.read_text(encoding="utf-8"), "os.open": lambda queue, _: os.open(queue, os.O_RDONLY),
    "a bytes path": lambda queue, _: open(os.fsencode(queue)), "an upper-case path": lambda queue, _: open(str(queue).upper()),
    "one that isn't there": lambda queue, _: open(str(queue.with_name("gone")).upper().replace("MADE-UP", "NOWHERE")),
    "copy": lambda queue, inside: shutil.copy(queue, inside), "copy2": lambda queue, inside: shutil.copy2(queue, inside)}


@pytest.mark.parametrize("name", QUEUES)
@pytest.mark.parametrize("read", READ.values(), ids=READ)
def test_a_real_queue_is_not_even_read(browser: FakeBrowser, outside: Path, name: str,
                                       read: Callable[[Path, Path], object]) -> None:
    with refusal(browser, "a real queue"):
        read(outside / name, browser.folder / "in.txt")


@pytest.mark.parametrize("name", QUEUES)
def test_a_link_to_the_folder_of_the_queues_is_no_way_in(outside: Path, name: str) -> None:
    alias = another_name_for((outside / name).parent)
    with fake_browser(outside / "empty") as browser, refusal(browser, "a real queue", Path(name).name):
        open(alias / Path(name).name)


def test_the_tests_folder_may_be_reached_through_a_link(folder: Path) -> None:
    alias = another_name_for(folder)
    with fake_browser(alias) as browser:
        (alias / "in.txt").write_text("changed", encoding="utf-8")
        assert browser.journal == ["write in.txt (utf-8)"]
    assert (folder / "in.txt").read_bytes() == b"changed"


@pytest.mark.parametrize("folder", ["schedule-tweets/data", "x-reply-guy/data"])
def test_these_are_the_folders_of_the_real_queues(browser: FakeBrowser, folder: str) -> None:
    real = SCRIPTS.parents[1] / folder
    assert real.is_dir()
    with refusal(browser, "a real queue"):
        sys.audit("open", str(real / "queue.json"), "r", os.O_RDONLY)       # what an open says first; nothing is opened


def test_a_file_outside_that_is_no_queue_can_be_read_and_copied(browser: FakeBrowser, outside: Path) -> None:
    for copy in (shutil.copy, shutil.copy2):
        copy(outside / FILES[0], browser.folder / "copy.txt")
        assert (browser.folder / "copy.txt").read_bytes() == b"as it was"


# ── what the journal says of files ──────────────────────────────────────────────────────────────────────────────────
CHANGES_ITS_FILES = """import os, shutil, sys
def text(path): return path.write_text("a ✓\\n", encoding="utf-8")
def bytes_(path): return path.write_bytes("b ✓\\n".encode())
def unlink(path, **options): return path.unlink(**options)
def other_ways(folder):
    with open(folder / "queue.json", "w", encoding="utf-8") as file:
        file.write("x")
    shutil.copyfile(folder / "queue.json", folder / "backup.json")
    os.remove(folder / "queue.json")
    sys.stdout.write("\\r  uploaded 1 MB")
"""          # only what the poster does has a line, so this is a file of its own


@pytest.fixture(name="changer")
def a_poster_that_changes_its_files(folder: Path) -> Generator[tuple[FakeBrowser, Any]]:
    (folder / "made_up_poster.py").write_bytes(CHANGES_ITS_FILES.encode())
    with fake_browser(folder, scripts=folder) as browser:
        yield browser, browser.load("made_up_poster")


def test_a_write_and_a_delete_of_a_path_have_a_line(changer: tuple[FakeBrowser, Any]) -> None:
    browser, poster = changer
    queue = browser.folder / "data/queue.json"
    queue.parent.mkdir()
    assert (poster.text(queue), poster.bytes_(queue), poster.unlink(queue)) == (4, 6, None)
    assert not queue.exists()
    lines = ["write data/queue.json (utf-8)", "write data/queue.json (bytes)", "unlink data/queue.json"]
    assert browser.journal == lines
    assert browser.written == {"data/queue.json": ["a ✓\n", "b ✓\n".encode()]}


def test_one_that_fails_has_none(changer: tuple[FakeBrowser, Any]) -> None:
    browser, poster = changer
    gone = browser.folder / "no-such-folder/queue.json"
    for change in (poster.text, poster.bytes_, poster.unlink):
        with pytest.raises(FileNotFoundError):
            change(gone)
    assert (browser.journal, browser.written) == ([], {})
    poster.unlink(gone, missing_ok=True)
    assert browser.journal == ["unlink no-such-folder/queue.json"]


def test_a_test_lays_its_files_without_a_line(browser: FakeBrowser) -> None:
    queue = browser.folder / "queue.json"
    queue.write_bytes(b"[]")
    queue.unlink()
    assert (browser.journal, browser.written) == ([], {})
    queue.write_text("[]", encoding="utf-8")            # this one has its line whoever calls it
    assert (browser.journal, browser.written) == (["write queue.json (utf-8)"], {"queue.json": ["[]"]})


def test_a_file_has_its_line_however_its_path_is_written(changer: tuple[FakeBrowser, Any],
                                                        monkeypatch: pytest.MonkeyPatch) -> None:
    browser, poster = changer
    queue = browser.folder / "data/Queue.json"
    queue.parent.mkdir()
    monkeypatch.chdir(browser.folder)
    ways = [queue, Path("data/Queue.json"), Path("../test/data/Queue.json"), another_name_for(queue.parent) / "Queue.json",
            Path(os.path.normcase(queue))]          # on Windows that is the same file, in lower case
    for path in ways:
        queue.write_bytes(b"")
        poster.text(path)
        poster.bytes_(path)
        poster.unlink(path)
        assert not queue.exists()
    lines = ["write data/Queue.json (utf-8)", "write data/Queue.json (bytes)", "unlink data/Queue.json"]
    assert browser.journal == lines * len(ways)
    assert browser.written == {"data/Queue.json": ["a ✓\n", "b ✓\n".encode()] * len(ways)}


def other_ways(folder: Path) -> None:
    """What the made-up poster does under this name, from a test file."""
    with open(folder / "queue.json", "w", encoding="utf-8") as file:
        file.write("x")
    shutil.copyfile(folder / "queue.json", folder / "backup.json")
    os.remove(folder / "queue.json")
    sys.stdout.write("\r  uploaded 1 MB")


def test_the_ways_without_a_line_the_how_to_names(changer: tuple[FakeBrowser, Any],
                                                  capsys: pytest.CaptureFixture[str]) -> None:
    browser, poster = changer
    for change in (poster.other_ways, other_ways):
        change(browser.folder)
        assert (browser.journal, browser.written) == ([], {})
        assert (browser.folder / "backup.json").read_bytes() == b"x"
        assert capsys.readouterr().out == "\r  uploaded 1 MB"
        (browser.folder / "backup.json").unlink()


def test_a_program_that_is_run_has_its_line_and_its_answer(browser: FakeBrowser) -> None:
    browser.answer("subprocess.run(['ffprobe', 'a.mp4'])", subprocess.CompletedProcess(["ffprobe"], 0, "12.5"))
    assert subprocess.run(["ffprobe", "a.mp4"], check=False, text=True).stdout == "12.5"
    assert browser.journal == ["subprocess.run(['ffprobe', 'a.mp4'], check=False, text=True)"]


# ── the clock ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_waiting_takes_no_time_and_moves_the_clock(browser: FakeBrowser) -> None:
    started, real = time.monotonic(), time.perf_counter()
    time.sleep(3600)
    browser.page.wait_for_timeout(250)
    assert time.monotonic() - started == 3600.25
    assert time.perf_counter() - real < 60
    assert browser.journal == ["time.sleep(3600)", "page.wait_for_timeout(250)"]


def test_the_wall_clock_stands_still_in_a_time_zone_of_its_own(browser: FakeBrowser) -> None:
    time.sleep(3600)
    clock: type[datetime] = importlib.import_module("datetime").datetime
    utc = importlib.import_module("datetime").timezone.utc
    assert browser.now == time.monotonic()
    assert clock.now(utc).isoformat() == "2026-01-02T03:04:05.678000+00:00"
    assert clock.now().isoformat() == "2026-01-02T10:04:05.678000"
    assert time.time() == clock.now(utc).timestamp()
    assert clock.fromtimestamp(time.time(), utc) == clock.now(utc)
    assert clock.fromtimestamp(time.time(), tz=utc).isoformat() == "2026-01-02T03:04:05.678000+00:00"
    assert clock.fromtimestamp(time.time()) == clock.now() == clock.today()
    assert clock.fromtimestamp(0).isoformat() == "1970-01-01T07:00:00"
    assert {type(moment) for moment in (clock.now(), clock.fromtimestamp(0), clock.fromtimestamp(0, utc))} == {clock}


# ── before and after ────────────────────────────────────────────────────────────────────────────────────────────────
def test_the_world_is_put_back_afterwards(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def world() -> list[object]:
        io: Any = importlib.import_module("io")
        return [subprocess.run, subprocess.Popen, socket.create_connection, vars(socket.socket).get("connect"),
                time.sleep, time.time, time.monotonic, random.randint, os.mkdir, Path.write_text, Path.write_bytes,
                Path.unlink, print, io.TextIOWrapper, list(sys.path), sys.dont_write_bytecode,
                importlib.import_module("datetime").datetime, set(sys.modules)]
    monkeypatch.setattr(sys, "dont_write_bytecode", False)      # `python -B` sets it for the whole run
    before = world()
    (tmp_path / "test").mkdir()
    with fake_browser(tmp_path / "test") as browser:
        browser.load("strip_hashtags")
        assert [now for now, then in zip(world(), before, strict=True) if now == then] == []
    assert world() == before
    (tmp_path / "outside.txt").write_text("and the guard is off", encoding="utf-8")
    assert POPEN(NO_PROGRAM).wait() == 0
