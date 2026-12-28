"""What the schedule-tweets cleanup target plans: the order of its entries, the orphans by age, the staged video folders
by their batch, the logs and screenshots at the top, and the folders the engine prunes. How the queues are read has
tests of its own in test_schedule_tweets_queues.py.

Every test runs on a made-up repo with made-up queues (fake_cleanup_repo.py): Mike's queues are never read, and nothing
moves.

Run: python -m pytest -q -p no:cacheprovider cleanup/test_schedule_tweets_plan.py
"""
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fake_cleanup_repo import SECOND, FakeRepo  # noqa: E402
from targets import schedule_tweets as T  # noqa: E402

BASE = "schedule-tweets"
IMAGES = f"{BASE}/images"
REPLY_IMAGES = "x-reply-guy/data/reply-images"


@pytest.fixture(name="repo")
def made_up_repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> FakeRepo:
    return FakeRepo(tmp_path, monkeypatch)


def recycled(repo: FakeRepo) -> list[tuple[str, str]]:
    return repo.shown(T.plan(repo.root)["recycle"])


def kept(repo: FakeRepo) -> list[tuple[str, str]]:
    return repo.shown(T.plan(repo.root)["skipped"])


def test_every_part_in_its_order(repo: FakeRepo) -> None:
    """The post pictures, longform/, shorts/, the reply pictures, then the top of schedule-tweets/, each in the order the
    file system lists it: the files of a folder in progress (busy) before a whole folder that is listed after it."""
    repo.batches({"batch": "done", "status": "completed"}, {"batch": "busy", "status": "active"})
    for folder in (IMAGES, f"{BASE}/longform/busy", f"{BASE}/shorts/busy", REPLY_IMAGES):
        repo.write(f"{folder}/b-old.png", days=20)
        repo.write(f"{folder}/C-new.png")
    repo.write_all(f"{BASE}/longform/done/video.mp4", f"{BASE}/shorts/done/video.mp4", f"{BASE}/longform/metadata.json")
    repo.write_all(f"{BASE}/a-debug.png", f"{BASE}/B-run.log", days=2)
    repo.write_all(f"{BASE}/a-now.png", f"{BASE}/B-now.log")
    plan = T.plan(repo.root)
    assert repo.shown(plan["recycle"]) == [
        (f"{IMAGES}/b-old.png", "orphan (no queue ref, >=14d old)"),
        (f"{BASE}/longform/busy/b-old.png", "longform orphan (no queue ref, >=14d old)"),
        (f"{BASE}/longform/done", "longform project — completed batch (done)"),
        (f"{BASE}/shorts/busy/b-old.png", "shorts orphan (no queue ref, >=14d old)"),
        (f"{BASE}/shorts/done", "shorts project — completed batch (done)"),
        (f"{REPLY_IMAGES}/b-old.png", "reply image orphan (no queue ref, >=14d old)"),
        (f"{BASE}/a-debug.png", "debug screenshot (>=24h old)"),
        (f"{BASE}/B-run.log", "run log (>=24h old)")]
    assert repo.shown(plan["skipped"]) == [
        (f"{IMAGES}/C-new.png", "orphan (no queue ref, <14d — may be unqueued)"),
        (f"{BASE}/longform/busy/C-new.png", "longform orphan (<14d — may be unstaged)"),
        (f"{BASE}/longform/metadata.json", "longform staging manifest"),
        (f"{BASE}/shorts/busy/C-new.png", "shorts orphan (<14d — may be unstaged)"),
        (f"{REPLY_IMAGES}/C-new.png", "reply image orphan (no queue ref, <14d — may be ungenerated/unqueued)"),
        (f"{BASE}/a-now.png", "debug screenshot (<24h, current session)"),
        (f"{BASE}/B-now.log", "run log (<24h, current session)")]


@pytest.mark.parametrize("there", [True, False])
def test_the_rest_of_the_plan(repo: FakeRepo, there: bool) -> None:
    """The two staging folders are pruned, there or not. With no folder and no queue at all nothing is planned, and no
    part raises."""
    if there:
        repo.folder(f"{BASE}/longform/emptied")
        repo.folder(f"{BASE}/shorts")
    assert T.plan(repo.root) == {"name": "schedule-tweets", "recycle": [], "skipped": [],
                                 "prune_roots": [repo.path(f"{BASE}/longform"), repo.path(f"{BASE}/shorts")],
                                 "prune_skip_dirs": []}


# ── a file no queue names ───────────────────────────────────────────────────────────────────────────────────────────

ORPHANS = [(IMAGES, "orphan (no queue ref, >=14d old)", "orphan (no queue ref, <14d — may be unqueued)"),
           (f"{BASE}/longform/new", "longform orphan (no queue ref, >=14d old)", "longform orphan (<14d — may be unstaged)"),
           (f"{BASE}/shorts/new", "shorts orphan (no queue ref, >=14d old)", "shorts orphan (<14d — may be unstaged)"),
           (REPLY_IMAGES, "reply image orphan (no queue ref, >=14d old)",
            "reply image orphan (no queue ref, <14d — may be ungenerated/unqueued)")]


@pytest.mark.parametrize(("folder", "old", "new"), ORPHANS)
@pytest.mark.parametrize("age_days_max", [None, 1])
def test_an_orphan_goes_at_14_days(repo: FakeRepo, folder: str, old: str, new: str, age_days_max: int | None) -> None:
    """From exactly 14 days on, whatever --age-days says."""
    repo.write(f"{folder}/set/a.png", days=14)
    repo.write(f"{folder}/b.png", days=14 - SECOND)
    plan = T.plan(repo.root) if age_days_max is None else T.plan(repo.root, age_days_max)
    assert repo.shown(plan["recycle"]) == [(f"{folder}/set/a.png", old)]
    assert repo.shown(plan["skipped"]) == [(f"{folder}/b.png", new)]


def test_the_reference_pictures_are_not_walked(repo: FakeRepo) -> None:
    """images/reference/, in any case. A folder of that name deeper down is one like any other."""
    repo.write_all(f"{IMAGES}/Reference/one.png", f"{IMAGES}/set/reference/two.png", days=90)
    assert recycled(repo) == [(f"{IMAGES}/set/reference/two.png", "orphan (no queue ref, >=14d old)")]
    assert kept(repo) == []


# ── longform/ and shorts/ ───────────────────────────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("sub", ["longform", "shorts"])
def test_a_finished_batchs_folder_goes_whole(repo: FakeRepo, sub: str) -> None:
    """Completed or archived, whatever is in it and however new, a file that a pending row still names too. The folder's
    name is the batch's, in any case, with or without a date after it; a batch with the date in its own name comes first,
    and of two rows with one name the last counts. Any other folder is judged file by file, however old the folder is:
    also that of a batch with no status, or with one written in another case."""
    repo.batches({"batch": "Done", "status": "completed"}, {"batch": "old", "status": "archived"},
                 {"batch": "twin", "status": "completed"}, {"batch": "twin-2026-06-17", "status": "active"},
                 {"batch": 2049, "status": "completed"}, {"status": "completed"},
                 {"batch": "again", "status": "active"}, {"batch": "again", "status": "completed"},
                 {"batch": "twice", "status": "completed"}, {"batch": "twice", "status": "active"},
                 {"batch": "no-status"}, {"batch": "null", "status": None}, {"batch": "capital", "status": "Completed"})
    folder = f"{BASE}/{sub}"
    stays = ["capital", "no-status", "none", "null", "old-2026-06-17-v2", "old-2026-6-17", "twice", "twin-2026-06-17"]
    repo.write_all(*(f"{folder}/{name}/thumb.jpg" for name in (
        "2049", "again", "done", "DONE-2026-06-17", "old-2026-06-17", "twin", *stays)), f"{folder}/done/metadata.json", days=1)
    repo.json(f"{BASE}/data/shorts.json", {"shorts": [
        {"platforms": {"x": {"status": "pending"}}, "video_path": f"{folder}/done/thumb.jpg"}]})
    for name in stays:
        repo.age(f"{folder}/{name}", 90)
    assert recycled(repo) == [(f"{folder}/2049", f"{sub} project — completed batch (2049)"),
                              (f"{folder}/again", f"{sub} project — completed batch (again)"),
                              (f"{folder}/done", f"{sub} project — completed batch (done)"),
                              (f"{folder}/DONE-2026-06-17", f"{sub} project — completed batch (done)"),
                              (f"{folder}/old-2026-06-17", f"{sub} project — archived batch (old)"),
                              (f"{folder}/twin", f"{sub} project — completed batch (twin)")]
    assert kept(repo) == [(f"{folder}/{name}/thumb.jpg", f"{sub} orphan (<14d — may be unstaged)") for name in stays]


@pytest.mark.parametrize("sub", ["longform", "shorts"])
def test_any_other_folder_is_judged_file_by_file(repo: FakeRepo, sub: str) -> None:
    """An active batch's, one of a batch with another status, and one of no batch: a file still needed or posted by its
    queue, an orphan by its age, and metadata.json always kept, at any depth, in any case and posted too. A file that one
    row posted and another still has to post is needed, and a posted file's name in another folder is another file."""
    names = ["live", "none", "waiting"]
    repo.batches({"batch": "live", "status": "active"}, {"batch": "waiting", "status": "paused"},
                 {"batch": "odd", "status": ["completed"]})
    folder = f"{BASE}/{sub}"
    for name in names:
        repo.write_all(f"{folder}/{name}/deep/MetaData.json", f"{folder}/{name}/needed.mp4", f"{folder}/{name}/old.jpg",
                       days=90)
        repo.write_all(f"{folder}/{name}/posted.mp4", f"{folder}/{name}/recent.jpg")
        repo.age(f"{folder}/{name}", 90)
    repo.write_all(f"{folder}/odd/new.jpg", f"{folder}/odd/posted.mp4")
    repo.json(f"{BASE}/data/shorts.json", {"shorts": [
        {"platforms": {"x": {"status": status}}, "video_path": f"{folder}/{name}/{file}"} for name in names
        for status, file in (("posted", "needed.mp4"), ("pending", "needed.mp4"), ("posted", "needed.mp4"),
                             ("posted", "posted.mp4"), ("posted", "deep/MetaData.json"))]})
    assert recycled(repo) == [entry for name in names for entry in (
        (f"{folder}/{name}/old.jpg", f"{sub} orphan (no queue ref, >=14d old)"),
        (f"{folder}/{name}/posted.mp4", f"{sub} — posted, no active link"))]
    new = f"{sub} orphan (<14d — may be unstaged)"
    live, none, waiting = ([(f"{folder}/{name}/deep/MetaData.json", f"{sub} staging manifest"),
                            (f"{folder}/{name}/needed.mp4", f"{sub} — still needed (pending post links it)"),
                            (f"{folder}/{name}/recent.jpg", new)] for name in names)
    assert kept(repo) == [*live, *none, (f"{folder}/odd/new.jpg", new), (f"{folder}/odd/posted.mp4", new), *waiting]


@pytest.mark.parametrize("sub", ["longform", "shorts"])
def test_a_loose_entry_beside_the_folders_is_judged_as_a_file(repo: FakeRepo, sub: str) -> None:
    """A link too: lib.entry_kind calls it neither a folder nor a file, so its name finds no batch."""
    repo.batches({"batch": "done", "status": "completed"})
    folder = f"{BASE}/{sub}"
    repo.write_all(f"{folder}/a.mp4", f"{folder}/METADATA.json", days=90)
    repo.write(f"{folder}/b.mp4")
    repo.folder("elsewhere")
    repo.age("elsewhere", 90)
    repo.link(f"{folder}/done", "elsewhere")
    assert recycled(repo) == [(f"{folder}/a.mp4", f"{sub} orphan (no queue ref, >=14d old)"),
                              (f"{folder}/done", f"{sub} orphan (no queue ref, >=14d old)")]
    assert kept(repo) == [(f"{folder}/b.mp4", f"{sub} orphan (<14d — may be unstaged)"),
                          (f"{folder}/METADATA.json", f"{sub} staging manifest")]


# ── the top of schedule-tweets/ ─────────────────────────────────────────────────────────────────────────────────────

def test_a_log_or_screenshot_at_the_top_goes_after_a_day(repo: FakeRepo) -> None:
    """From exactly one day on. Files only, by their ending in any case; other files, folders and what is in them, and a
    link whose target is gone are not listed."""
    for name in ("a.LOG", "b.png", "c.JPG", "d.jpeg"):
        repo.write(f"{BASE}/{name}", days=1)
        repo.write(f"{BASE}/new-{name}", days=1 - SECOND)
    repo.write_all(f"{BASE}/dashboard.html", f"{BASE}/e.log.txt", f"{BASE}/f.gif", f"{BASE}/g.log/inside.log",
                   f"{BASE}/scripts/h.log", f"{BASE}/ipng", f"{BASE}/catalog", f"{BASE}/j.png.txt", f"{BASE}/k.jpg.json",
                   days=90)
    repo.age_all(f"{BASE}/g.log", f"{BASE}/scripts", days=90)
    repo.folder("elsewhere")
    repo.link(f"{BASE}/gone.log", "elsewhere")
    os.rmdir(repo.path("elsewhere"))
    assert recycled(repo) == [(f"{BASE}/a.LOG", "run log (>=24h old)"), (f"{BASE}/b.png", "debug screenshot (>=24h old)"),
                              (f"{BASE}/c.JPG", "debug screenshot (>=24h old)"),
                              (f"{BASE}/d.jpeg", "debug screenshot (>=24h old)")]
    assert kept(repo) == [(f"{BASE}/new-a.LOG", "run log (<24h, current session)"),
                          (f"{BASE}/new-b.png", "debug screenshot (<24h, current session)"),
                          (f"{BASE}/new-c.JPG", "debug screenshot (<24h, current session)"),
                          (f"{BASE}/new-d.jpeg", "debug screenshot (<24h, current session)")]
