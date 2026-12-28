"""What test_logs_and_temp.py leaves open about the logs-and-temp cleanup target's plan: the order of its entries, every
reason's text, both sides of the 30 days, what comes before what, and the two warnings with the plan that follows each.

Every test runs on a made-up repo (fake_cleanup_repo.py), with git's answer made up too: no process starts, no real log
is listed, and nothing moves.

Run: python -m pytest -q -p no:cacheprovider cleanup/test_logs_and_temp_plan.py
"""
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fake_cleanup_repo import SECOND, FakeRepo  # noqa: E402
from targets import logs_and_temp as T  # noqa: E402

LIVE = "video-creation/livestream-repurpose/graph/data"
LONG = "video-creation/longform-edited/graph/data"
BOARD = "video-creation/Whiteboard/graph/data"
POSTS_TMP, REPLY_TMP = "schedule-tweets/tmp", "x-reply-guy/tmp"
TRACKED = "git tracks it"
OLD_TEMP, NEW_TEMP = "temp file, older than 30 days", "temp file, newer than 30 days"
OLD_LOG, NEW_LOG = "run log, older than 30 days, nothing in progress", "run log, newer than 30 days"
AREAS: dict[str, object] = {"list": {"x-reply-guy": [], "schedule-tweets": [], "video-creation": []}}
NO_GIT = "  WARNING: git could not list its tracked files, so logs-and-temp recycles nothing.\n"
NO_NAMES = ("  WARNING: the batches and projects in progress could not be read (batches.json, or a folder that holds the "
            "projects), so no run log is recycled.\n")


class FakeGit:
    """Stands in for subprocess.run: it takes only `git ls-files`, and answers with the files a test says git tracks."""

    def __init__(self) -> None:
        self.asked: list[list[str]] = []
        self.tracks: list[str] = []
        self.code = 0
        self.fails: Exception | None = None

    def run(self, cmd: Sequence[str], *, capture_output: bool, timeout: float) -> subprocess.CompletedProcess[bytes]:
        assert cmd[0] == "git" and capture_output and timeout == 120, cmd
        self.asked.append(list(cmd))
        if self.fails:
            raise self.fails
        return subprocess.CompletedProcess(list(cmd), self.code, "\0".join(self.tracks).encode(), b"")


@pytest.fixture(name="git")
def made_up_git(monkeypatch: pytest.MonkeyPatch) -> FakeGit:
    git = FakeGit()
    monkeypatch.setattr(subprocess, "run", git.run)
    return git


@pytest.fixture(name="repo")
def made_up_repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, git: FakeGit) -> FakeRepo:
    """One batch and one project in progress, and three areas with a temp folder."""
    repo = FakeRepo(tmp_path, monkeypatch)
    repo.json(".claude/file-placement.json", {
        "temp": {"folder": "tmp", "per_area": {"video-creation": "cache"}}, "areas": AREAS})
    repo.batches({"batch": "live", "status": "active"}, {"batch": "done", "status": "completed"})
    repo.write("video-creation/longform-edited/media/open-proj/PROJECT-LOG.md")
    return repo


def test_every_entry_in_its_order(repo: FakeRepo, git: FakeGit) -> None:
    """The temp folders by their area, then the log folders by their path (a capital first), each in the order the file
    system lists it. --age-days changes nothing."""
    for folder in (REPLY_TMP, POSTS_TMP):
        repo.write(f"{folder}/deep/a.png", days=40)
        repo.write_all(f"{folder}/b-new.png", f"{folder}/C-new.png")
    for folder in (LONG, LIVE, BOARD):
        repo.write_all(f"{folder}/agent-done.log", f"{folder}/batch-live.log", days=40)
        repo.write_all(f"{folder}/b-new.log", f"{folder}/C-new.log")
    git.tracks = [f"{POSTS_TMP}/b-new.png"]
    plan = T.plan(repo.root, 90)
    assert repo.shown(plan["recycle"]) == [
        (f"{POSTS_TMP}/deep/a.png", OLD_TEMP), (f"{REPLY_TMP}/deep/a.png", OLD_TEMP), (f"{BOARD}/agent-done.log", OLD_LOG),
        (f"{LIVE}/agent-done.log", OLD_LOG), (f"{LONG}/agent-done.log", OLD_LOG)]
    assert repo.shown(plan["skipped"]) == [
        (f"{POSTS_TMP}/b-new.png", TRACKED), (f"{POSTS_TMP}/C-new.png", NEW_TEMP), (f"{REPLY_TMP}/b-new.png", NEW_TEMP),
        (f"{REPLY_TMP}/C-new.png", NEW_TEMP),
        *((f"{folder}/{name}", reason) for folder in (BOARD, LIVE, LONG) for name, reason in (
            ("b-new.log", NEW_LOG), ("batch-live.log", "run log of live, still in progress"), ("C-new.log", NEW_LOG)))]
    assert plan["name"] == "logs-and-temp"
    assert plan["prune_roots"] == [repo.path(POSTS_TMP), repo.path(REPLY_TMP)]
    assert plan["prune_skip_dirs"] == []
    assert [cmd[:6] for cmd in git.asked] == [["git", "-C", repo.root, "ls-files", "-z", "--"]]
    assert [repo.shown_path(repo.path(rel)) for rel in git.asked[0][6:]] == [POSTS_TMP, REPLY_TMP, BOARD, LIVE, LONG]


def test_exactly_30_days_is_not_yet_too_old(repo: FakeRepo) -> None:
    for name in (f"{POSTS_TMP}/a.png", f"{LIVE}/a.log"):
        repo.write(name, days=30)
        repo.write(name.replace("/a.", "/b."), days=30 + SECOND)
    plan = T.plan(repo.root)
    assert repo.shown(plan["recycle"]) == [(f"{POSTS_TMP}/b.png", OLD_TEMP), (f"{LIVE}/b.log", OLD_LOG)]
    assert repo.shown(plan["skipped"]) == [(f"{POSTS_TMP}/a.png", NEW_TEMP), (f"{LIVE}/a.log", NEW_LOG)]


def test_what_comes_before_what(repo: FakeRepo, git: FakeGit) -> None:
    """Tracked, then in progress, then the age. Git's list is compared in any case, and it alone keeps an old log of
    nothing in progress."""
    git.tracks = [f"{LIVE}/Agent-LIVE.log", f"{LIVE}/Agent-DONE.log", f"{POSTS_TMP}/KEPT.txt"]
    repo.write_all(f"{POSTS_TMP}/kept.txt", f"{LIVE}/agent-done.log", f"{LIVE}/agent-live.log", f"{LIVE}/open-proj.log",
                   days=90)
    repo.write(f"{LIVE}/new-live.log")
    plan = T.plan(repo.root)
    assert plan["recycle"] == []
    assert repo.shown(plan["skipped"]) == [
        (f"{POSTS_TMP}/kept.txt", TRACKED), (f"{LIVE}/agent-done.log", TRACKED), (f"{LIVE}/agent-live.log", TRACKED),
        (f"{LIVE}/new-live.log", "run log of live, still in progress"),
        (f"{LIVE}/open-proj.log", "run log of open-proj, still in progress")]


def test_an_old_log_of_anything_in_progress_stays(repo: FakeRepo) -> None:
    """Its name holds the batch's or the project's as a whole word: at either end, or between any two of - _ . @ and a
    space, in any case. Any batch that isn't completed is in progress, one with no status too, a number counts as its text,
    and a sign in a name is only that sign."""
    repo.batches({"batch": "live", "status": "active"}, {"batch": 2049, "status": "archived"},
                 {"batch": "kas+tao", "status": "paused"}, {"batch": "done", "status": "completed"}, {"batch": "fresh"})
    owners = {"LIVE.log": "live", "a-live-b.log": "live", "a_live_b.log": "live", "a.live.b.log": "live",
              "a@live@b.log": "live", "a live b.log": "live", "a-2049.log.err": "2049", "a-kas+tao.log.exit": "kas+tao",
              "a-open-proj.log.watcher": "open-proj", "a-live.log.prompt.md": "live", "a-fresh.log": "fresh"}
    repo.write_all(*(f"{LIVE}/{name}" for name in owners), f"{LIVE}/a-done.log", f"{LIVE}/alive.log", days=90)
    plan = T.plan(repo.root)
    assert repo.shown(plan["recycle"]) == [(f"{LIVE}/a-done.log", OLD_LOG), (f"{LIVE}/alive.log", OLD_LOG)]
    assert dict(repo.shown(plan["skipped"])) == {
        f"{LIVE}/{name}": f"run log of {owner}, still in progress" for name, owner in owners.items()}


def test_a_project_that_cannot_be_read_counts_as_in_progress(repo: FakeRepo, monkeypatch: pytest.MonkeyPatch) -> None:
    def states(cfg: object) -> list[tuple[Path, str]]:
        return [(Path("shut"), "unreadable: access denied"), (Path("bare"), "empty"), (Path("ready"), "complete")]
    monkeypatch.setattr(T.cache_cleanup, "project_states", states)
    repo.write_all(*(f"{LIVE}/a-{name}.log" for name in ("bare", "ready", "shut")), days=90)
    plan = T.plan(repo.root)
    assert repo.shown(plan["recycle"]) == [(f"{LIVE}/a-bare.log", OLD_LOG), (f"{LIVE}/a-ready.log", OLD_LOG)]
    assert repo.shown(plan["skipped"]) == [(f"{LIVE}/a-shut.log", "run log of shut, still in progress")]


def test_only_the_temp_folder_the_rules_name_is_swept(repo: FakeRepo) -> None:
    """Not video-creation's cache/, nor a tmp/ in it; and no tmp/ of a folder that is no area, or deeper in one."""
    for folder in ("video-creation/cache", "video-creation/tmp", "elsewhere/tmp", "schedule-tweets/data/tmp", "tmp"):
        repo.write(f"{folder}/a.png", days=90)
    plan = T.plan(repo.root)
    assert (plan["recycle"], plan["skipped"], plan["prune_roots"]) == ([], [], [])


@pytest.mark.parametrize(("rules", "swept"), [
    ({"temp": {"folder": "tmp", "per_area": {"video-creation": "cache"}}}, [POSTS_TMP]), ({"temp": {"folder": ""}}, []),
    ({}, [])])
def test_rules_without_a_temp_folder_name_sweep_nothing(repo: FakeRepo, rules: dict[str, object], swept: list[str]) -> None:
    """With a name in the rules an area's own tmp/ is swept, and the deeper one beside it stays. With an empty name, or
    with none, nothing is swept: neither the areas themselves nor any tmp/."""
    repo.json(".claude/file-placement.json", {**rules, "areas": AREAS})
    for folder in ("video-creation/cache", "video-creation/tmp", "elsewhere/tmp", "schedule-tweets/data/tmp", "tmp",
                   POSTS_TMP):
        repo.write(f"{folder}/a.png", days=90)
    plan = T.plan(repo.root)
    assert repo.shown(plan["recycle"]) == [(f"{folder}/a.png", OLD_TEMP) for folder in swept]
    assert (plan["skipped"], plan["prune_roots"]) == ([], [repo.path(folder) for folder in swept])


def test_only_a_log_file_directly_in_a_log_folder_is_listed(repo: FakeRepo) -> None:
    """Every other file and folder stays, however old: also one whose name only looks like a log's."""
    repo.write_all(f"{LIVE}/lane_runs.json", f"{LIVE}/deep/a.log", f"{LIVE}/b.log/c.txt", f"{LIVE}/d.LOG.err",
                   f"{LIVE}/e.log.txt", f"{LIVE}/catalog", days=90)
    repo.age_all(f"{LIVE}/deep", f"{LIVE}/b.log", days=90)
    repo.link(f"{LIVE}/linked.log", f"{LIVE}/deep")
    plan = T.plan(repo.root)
    assert repo.shown(plan["recycle"]) == [(f"{LIVE}/d.LOG.err", OLD_LOG)]
    assert plan["skipped"] == []


@pytest.mark.parametrize(("code", "fails"), [(128, None), (0, FileNotFoundError("git")),
                                             (0, subprocess.TimeoutExpired("git", 120))])
def test_when_git_cannot_list_nothing_is_planned(repo: FakeRepo, git: FakeGit, capsys: pytest.CaptureFixture[str],
                                                 code: int, fails: Exception | None) -> None:
    """Nothing recycled, nothing listed as kept and no folder to prune. That is all it says: what is in progress isn't
    read any more."""
    git.code, git.fails = code, fails
    repo.write("batches.json", text="{ not json")
    repo.write_all(f"{POSTS_TMP}/a.png", f"{LIVE}/a.log", days=90)
    assert T.plan(repo.root) == {"name": "logs-and-temp", "recycle": [], "skipped": [], "prune_roots": [],
                                 "prune_skip_dirs": []}
    said = capsys.readouterr()
    assert (said.out, said.err) == ("", NO_GIT)


@pytest.mark.parametrize("text", ["{ not json", '{"batches": 7}', None, "the projects"])
def test_when_the_names_in_progress_cannot_be_read_only_temp_files_are_planned(
        repo: FakeRepo, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, text: str | None) -> None:
    """batches.json is broken, has another shape or isn't there, or a folder that holds the projects can't be listed. No
    log is listed, not even as kept, and the temp folders are still pruned."""
    def shut(cfg: object) -> list[tuple[Path, str]]:
        raise PermissionError("access denied")
    if text == "the projects":
        monkeypatch.setattr(T.cache_cleanup, "project_states", shut)
    elif text is None:
        Path(repo.path("batches.json")).unlink()
    else:
        repo.write("batches.json", text=text)
    repo.write_all(f"{POSTS_TMP}/a.png", f"{LIVE}/a.log", days=90)
    repo.write_all(f"{POSTS_TMP}/b.png", f"{LIVE}/b.log")
    plan = T.plan(repo.root)
    assert repo.shown(plan["recycle"]) == [(f"{POSTS_TMP}/a.png", OLD_TEMP)]
    assert repo.shown(plan["skipped"]) == [(f"{POSTS_TMP}/b.png", NEW_TEMP)]
    assert (plan["name"], plan["prune_roots"], plan["prune_skip_dirs"]) == ("logs-and-temp", [repo.path(POSTS_TMP)], [])
    said = capsys.readouterr()
    assert (said.out, said.err) == ("", NO_NAMES)


def test_with_no_folder_to_sweep_git_is_not_asked(repo: FakeRepo, git: FakeGit, capsys: pytest.CaptureFixture[str]) -> None:
    repo.write(".claude/file-placement.json", text="{ not json")
    assert T.plan(repo.root) == {"name": "logs-and-temp", "recycle": [], "skipped": [], "prune_roots": [],
                                 "prune_skip_dirs": []}
    assert git.asked == []
    assert capsys.readouterr().err == ""
