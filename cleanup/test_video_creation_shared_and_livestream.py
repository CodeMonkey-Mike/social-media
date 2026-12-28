"""What the video-creation cleanup target decides about the shared assets, the livestream recordings and their
transcripts: which file or folder goes, which stays, and why.

Every test runs on a made-up repo (fake_cleanup_repo.py): no real folder is listed, and nothing moves.

Run: python -m pytest -q -p no:cacheprovider cleanup/test_video_creation_shared_and_livestream.py
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fake_cleanup_repo import SECOND, FakeRepo, hide_the_real_remotion  # noqa: E402
from targets import video_creation as T  # noqa: E402

ASSETS = "video-creation/assets"
MEDIA = "video-creation/livestream-repurpose/media"
TRANSCRIPTS = "video-creation/livestream-repurpose/transcripts"
SHARED = "static shared asset (assets/ is protected)"
REJECTS = "reject folder (_bad-*)"


@pytest.fixture(autouse=True)
def no_real_remotion(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    hide_the_real_remotion(monkeypatch, tmp_path)


@pytest.fixture(name="repo")
def made_up_repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> FakeRepo:
    return FakeRepo(tmp_path, monkeypatch)


def recycled(repo: FakeRepo) -> list[tuple[str, str]]:
    return repo.shown(T.plan(repo.root)["recycle"])


def kept(repo: FakeRepo) -> list[tuple[str, str]]:
    return repo.shown(T.plan(repo.root)["skipped"])


# ── assets/ ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_the_shared_library_stays_whatever_its_age(repo: FakeRepo) -> None:
    repo.write_all(f"{ASSETS}/broll/clip.mp4", f"{ASSETS}/vo/cta.mp3", f"{ASSETS}/TODO.md", days=900)
    assert kept(repo) == [(f"{ASSETS}/broll/clip.mp4", SHARED), (f"{ASSETS}/TODO.md", SHARED),
                          (f"{ASSETS}/vo/cta.mp3", SHARED)]
    assert recycled(repo) == []


def test_four_folders_are_not_even_entered(repo: FakeRepo) -> None:
    """Not their files, and not a reject folder in them. The same name deeper down is a folder like any other."""
    for name in ("sfx", "music", "Fonts", "transitions"):
        repo.write_all(f"{ASSETS}/{name}/one.wav", f"{ASSETS}/{name}/_bad-takes/two.wav")
    repo.write(f"{ASSETS}/broll/sfx/three.wav")
    repo.age_all(ASSETS, days=900)
    assert kept(repo) == [(f"{ASSETS}/broll/sfx/three.wav", SHARED)]
    assert recycled(repo) == []


def test_a_reject_folder_goes_whole(repo: FakeRepo) -> None:
    """Its name starts with _bad, in any case. What is in it isn't listed, a reject folder in it included; every reject
    folder comes before every file. A FILE with such a name is a shared asset."""
    repo.batches({"batch": "done", "status": "completed"}, {"batch": "live", "status": "active"})
    repo.write_all(f"{ASSETS}/_bad-takes/logo-x.png", f"{ASSETS}/_bad-takes/_bad-more/one.png",
                   f"{ASSETS}/broll/_BADLY/one.mp4", f"{ASSETS}/projects/live/_bad/chart.png",
                   f"{ASSETS}/projects/done/a.png")
    repo.write_all(f"{ASSETS}/broll/not_bad/one.mp4", f"{ASSETS}/_bad-list.txt", days=900)
    repo.age(f"{ASSETS}/broll/not_bad", 900)
    assert recycled(repo) == [
        (f"{ASSETS}/broll/_BADLY", REJECTS), (f"{ASSETS}/projects/live/_bad", REJECTS), (f"{ASSETS}/_bad-takes", REJECTS),
        (f"{ASSETS}/projects/done/a.png", "project asset — completed batch (done)")]
    assert kept(repo) == [(f"{ASSETS}/broll/not_bad/one.mp4", SHARED), (f"{ASSETS}/_bad-list.txt", SHARED)]


def test_a_logo_is_protected_before_any_other_rule(repo: FakeRepo) -> None:
    """In a finished batch's folder too, and however old it is."""
    repo.batches({"batch": "done", "status": "completed"})
    folder = f"{ASSETS}/projects/done"
    repo.write_all(f"{folder}/LOGO-kaspa.PNG", f"{folder}/logo-a.jpeg", f"{folder}/logo-b.jpg", f"{ASSETS}/logo-e.png",
                   days=900)
    repo.write_all(f"{folder}/logo-c.svg", f"{folder}/logo-d.png.txt", f"{folder}/logo.png", f"{folder}/my-logo-f.png")
    assert kept(repo) == [(f"{ASSETS}/logo-e.png", "protected logo"), (f"{folder}/logo-a.jpeg", "protected logo"),
                          (f"{folder}/logo-b.jpg", "protected logo"), (f"{folder}/LOGO-kaspa.PNG", "protected logo")]
    assert [path for path, _ in recycled(repo)] == [f"{folder}/logo-c.svg", f"{folder}/logo-d.png.txt",
                                                    f"{folder}/logo.png", f"{folder}/my-logo-f.png"]


def test_a_project_asset_follows_its_batch(repo: FakeRepo) -> None:
    """The folder under assets/projects/ is the batch's name, both in any case. Only a completed or an archived batch lets go,
    and any other keeps its files however old they are, one with no status or with one in another case too; of two rows with
    one name the last counts. A file directly in projects/ is taken for a batch of that name."""
    repo.batches({"batch": "Live", "status": "active"}, {"batch": "done", "status": "completed"},
                 {"batch": "old", "status": "archived"}, {"batch": "waiting", "status": "paused"},
                 {"batch": 2049, "status": "completed"}, {"status": "completed"},
                 {"batch": "twice", "status": "completed"}, {"batch": "twice", "status": "active"},
                 {"batch": "no status"}, {"batch": "capital", "status": "Completed"})
    projects = f"{ASSETS}/Projects"
    repo.write_all(*(f"{projects}/{name}/deep/a.png" for name in ("2049", "DONE", "old")))
    repo.write_all(*(f"{projects}/{name}/deep/a.png" for name in (
        "capital", "live", "no status", "None", "twice", "unknown", "waiting")), f"{projects}/readme.md",
                   f"{ASSETS}/projects-old/done/a.png", days=900)
    assert recycled(repo) == [(f"{projects}/2049/deep/a.png", "project asset — completed batch (2049)"),
                              (f"{projects}/DONE/deep/a.png", "project asset — completed batch (done)"),
                              (f"{projects}/old/deep/a.png", "project asset — archived batch (old)")]
    assert kept(repo) == [
        (f"{projects}/capital/deep/a.png", 'project asset — batch "capital" not in registry'),
        (f"{projects}/live/deep/a.png", "project asset — active batch (live)"),
        (f"{projects}/no status/deep/a.png", 'project asset — batch "no status" not in registry'),
        (f"{projects}/None/deep/a.png", 'project asset — batch "none" not in registry'),
        (f"{projects}/readme.md", 'project asset — batch "readme.md" not in registry'),
        (f"{projects}/twice/deep/a.png", "project asset — active batch (twice)"),
        (f"{projects}/unknown/deep/a.png", 'project asset — batch "unknown" not in registry'),
        (f"{projects}/waiting/deep/a.png", 'project asset — batch "waiting" not in registry'),
        (f"{ASSETS}/projects-old/done/a.png", SHARED)]


# ── livestream-repurpose/media/ ─────────────────────────────────────────────────────────────────────────────────────

def test_a_recording_follows_the_batch_whose_source_it_is(repo: FakeRepo) -> None:
    """source_media names the folder, a file in it or a loose file, with either slash and in any case. A name that only
    starts the same is another recording. The first batch that names it counts, whatever a later one's status is. An active
    batch's stays however old it is."""
    repo.batches({"batch": "whole", "status": "active", "source_media": f"{MEDIA}/a-folder"},
                 {"batch": "inside", "status": "archived", "source_media": f"{MEDIA}/B-file/raw/B.mkv"},
                 {"batch": "loose", "status": "completed", "source_media": f"{MEDIA}/c.mkv".replace("/", "\\")},
                 {"batch": "slash", "status": "completed", "source_media": f"{MEDIA.upper()}/d-folder/"},
                 {"batch": "second", "status": "completed", "source_media": f"{MEDIA}/a-folder/a.mkv"},
                 {"batch": "third", "status": "active", "source_media": f"{MEDIA}/d-folder/d.mkv"},
                 {"batch": "longer", "status": "completed", "source_media": f"{MEDIA}/e-2/e.mkv"},
                 {"batch": "a file", "status": "active", "source_media": f"{MEDIA}/F.mkv"},
                 {"batch": "no text", "status": "completed", "source_media": ["e"]})
    repo.write_all(f"{MEDIA}/a-folder/a.mkv", f"{MEDIA}/b-FILE/raw/B.mkv", f"{MEDIA}/c.mkv", f"{MEDIA}/d-folder/d.mkv",
                   f"{MEDIA}/e/e.mkv", f"{MEDIA}/f.mkv")
    repo.age_all(f"{MEDIA}/a-folder", f"{MEDIA}/f.mkv", days=90)
    assert recycled(repo) == [(f"{MEDIA}/b-FILE", "livestream media — archived batch (inside)"),
                              (f"{MEDIA}/c.mkv", "loose livestream media — completed batch (loose)"),
                              (f"{MEDIA}/d-folder", "livestream media — completed batch (slash)")]
    assert kept(repo) == [(f"{MEDIA}/a-folder", "livestream media — active batch (whole)"),
                          (f"{MEDIA}/e", "livestream media — not in batch registry but too recent (<30d)"),
                          (f"{MEDIA}/f.mkv", "loose livestream media — active batch (a file)")]


def test_only_an_active_batch_keeps_its_recording(repo: FakeRepo) -> None:
    """Any other status lets go, and the reason prints what the registry has: a field that isn't there is undefined."""
    names = ["a", "b", "c", "d", "e", "f"]
    rows: list[dict[str, object]] = [{"batch": "one", "status": "Active"}, {"batch": "two", "status": "paused"},
                                     {"batch": None, "status": None}, {}, {"status": "active"},
                                     {"batch": None, "status": "active"}]
    repo.batches(*({**row, "source_media": f"{MEDIA}/{name}"} for name, row in zip(names, rows)))
    repo.write_all(*(f"{MEDIA}/{name}/raw.mkv" for name in names))
    repo.age_all(f"{MEDIA}/e", f"{MEDIA}/f", days=90)
    assert recycled(repo) == [(f"{MEDIA}/a", "livestream media — Active batch (one)"),
                              (f"{MEDIA}/b", "livestream media — paused batch (two)"),
                              (f"{MEDIA}/c", "livestream media — null batch (null)"),
                              (f"{MEDIA}/d", "livestream media — undefined batch (undefined)")]
    assert kept(repo) == [(f"{MEDIA}/e", "livestream media — active batch (undefined)"),
                          (f"{MEDIA}/f", "livestream media — active batch (null)")]


def test_a_recording_no_batch_names_goes_by_its_own_age(repo: FakeRepo) -> None:
    """A folder's age is the folder's, not that of what is in it. A finished batch whose title the name starts with doesn't
    name it."""
    repo.batches({"batch": "done", "status": "completed", "livestream_title": "new"})
    repo.write(f"{MEDIA}/old/raw.mkv", days=0)
    repo.write(f"{MEDIA}/new/raw.mkv", days=90)
    repo.write(f"{MEDIA}/old.png", days=30)
    repo.write(f"{MEDIA}/new.png", days=30 - SECOND)
    repo.age(f"{MEDIA}/old", 30)
    repo.age(f"{MEDIA}/new", 30 - SECOND)
    assert recycled(repo) == [(f"{MEDIA}/old", "livestream media — not in batch registry (>30d old)"),
                              (f"{MEDIA}/old.png", "loose livestream media — not in batch registry (>30d old)")]
    assert kept(repo) == [(f"{MEDIA}/new", "livestream media — not in batch registry but too recent (<30d)"),
                          (f"{MEDIA}/new.png", "loose livestream media — not in batch registry but too recent (<30d)")]


# ── livestream-repurpose/transcripts/ ───────────────────────────────────────────────────────────────────────────────

def test_a_transcript_follows_the_batch_that_points_at_it(repo: FakeRepo) -> None:
    """transcripts_dir names the folder or something in it, in either slash, in any case, with slashes after it. It comes
    before every title, also the title of an earlier row. The first batch that points at it counts. A folder an active
    batch points at stays however old it is, and one that no batch names does too. A batch that points at the folder around
    them all points at none of them."""
    repo.batches({"batch": "around", "status": "completed", "transcripts_dir": TRANSCRIPTS},
                 {"batch": "titled", "status": "active", "livestream_title": "Kaspa LOW BPS"},
                 {"batch": "dir", "status": "completed", "transcripts_dir": f"{TRANSCRIPTS}/kaspa low bps//"},
                 {"batch": "back", "status": "archived", "transcripts_dir": f"{TRANSCRIPTS}\\ROBINHOOD"},
                 {"batch": "inside", "status": "completed", "transcripts_dir": f"{TRANSCRIPTS}/solana/v2"},
                 {"batch": "second", "status": "active", "transcripts_dir": f"{TRANSCRIPTS}/solana"},
                 {"batch": "longer", "status": "completed", "transcripts_dir": f"{TRANSCRIPTS}/tao-2"},
                 {"batch": "done title", "status": "completed", "livestream_title": "xrp"},
                 {"batch": "live", "status": "active", "transcripts_dir": f"{TRANSCRIPTS}\\XRP/"},
                 {"batch": "late", "status": "completed", "transcripts_dir": f"{TRANSCRIPTS}/xrp/v2"})
    repo.write_all(f"{TRANSCRIPTS}/Kaspa LOW BPS/plain.txt", f"{TRANSCRIPTS}/robinhood/plain.txt",
                   f"{TRANSCRIPTS}/solana/v2/plain.txt", f"{TRANSCRIPTS}/tao/plain.txt", f"{TRANSCRIPTS}/xrp/v2/plain.txt")
    repo.age_all(f"{TRANSCRIPTS}/tao", f"{TRANSCRIPTS}/xrp", days=900)
    assert recycled(repo) == [(f"{TRANSCRIPTS}/Kaspa LOW BPS", "transcript folder — completed batch (dir)"),
                              (f"{TRANSCRIPTS}/robinhood", "transcript folder — archived batch (back)"),
                              (f"{TRANSCRIPTS}/solana", "transcript folder — completed batch (inside)")]
    assert kept(repo) == [(f"{TRANSCRIPTS}/tao", "transcript folder — not in batch registry"),
                          (f"{TRANSCRIPTS}/xrp", "transcript folder — active batch (live)")]


def test_else_a_transcript_follows_the_longest_title_its_name_starts_with(repo: FakeRepo) -> None:
    """In the title's own case, whichever row comes first; of two titles just as long the first row's. An active batch's stays
    however old it is, also when a finished batch has a shorter title or the same one, and so does one no title fits."""
    repo.batches({"batch": "short", "status": "active", "livestream_title": "Kaspa"},
                 {"batch": "long", "status": "completed", "livestream_title": "Kaspa and TAO"},
                 {"batch": "middle", "status": "active", "livestream_title": "Kaspa and"},
                 {"batch": "again", "status": "active", "livestream_title": "Kaspa and TAO"},
                 {"batch": "no title", "status": "completed", "livestream_title": ""},
                 {"batch": "a number", "status": "completed", "livestream_title": 7},
                 {"batch": "shorter", "status": "completed", "livestream_title": "Solana"},
                 {"batch": "whole", "status": "active", "livestream_title": "Solana hour"},
                 {"batch": "the same", "status": "completed", "livestream_title": "Solana hour"})
    repo.write(f"{TRANSCRIPTS}/Kaspa and TAO LOW BPS.txt")
    repo.write_all(f"{TRANSCRIPTS}/kaspa and tao, lower case.txt", f"{TRANSCRIPTS}/Kaspa today/plain.txt",
                   f"{TRANSCRIPTS}/Solana hour 2.txt", f"{TRANSCRIPTS}/The Kaspa and TAO hour/plain.txt", days=900)
    repo.age_all(f"{TRANSCRIPTS}/Kaspa today", f"{TRANSCRIPTS}/The Kaspa and TAO hour", days=900)
    assert recycled(repo) == [(f"{TRANSCRIPTS}/Kaspa and TAO LOW BPS.txt", "transcript file — completed batch (long)")]
    assert kept(repo) == [(f"{TRANSCRIPTS}/kaspa and tao, lower case.txt", "transcript file — not in batch registry"),
                          (f"{TRANSCRIPTS}/Kaspa today", "transcript folder — active batch (short)"),
                          (f"{TRANSCRIPTS}/Solana hour 2.txt", "transcript file — active batch (whole)"),
                          (f"{TRANSCRIPTS}/The Kaspa and TAO hour", "transcript folder — not in batch registry")]


def test_a_folder_link_is_a_loose_entry_here(repo: FakeRepo) -> None:
    """lib.entry_kind calls a link neither a folder nor a file, and these two tiers take what isn't a folder for a loose
    file. Under assets/ a link is never listed."""
    repo.write("elsewhere/raw.mkv")
    repo.batches({"batch": "done", "status": "completed", "source_media": f"{MEDIA}/linked",
                  "transcripts_dir": f"{TRANSCRIPTS}/linked"})
    for folder in (MEDIA, TRANSCRIPTS, ASSETS):
        repo.link(f"{folder}/linked", "elsewhere")
    assert recycled(repo) == [(f"{MEDIA}/linked", "loose livestream media — completed batch (done)"),
                              (f"{TRANSCRIPTS}/linked", "transcript file — completed batch (done)")]
    assert kept(repo) == []
