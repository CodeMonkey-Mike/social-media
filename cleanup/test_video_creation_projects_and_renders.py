"""What the video-creation cleanup target decides about the shorts folders and the clip files left outside them, the
Remotion repo's renders, and the media project folders of the four tracks.

Every test runs on a made-up repo (fake_cleanup_repo.py), with a made-up Remotion repo beside it: no real folder is
listed, and nothing moves.

Run: python -m pytest -q -p no:cacheprovider cleanup/test_video_creation_projects_and_renders.py
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fake_cleanup_repo import FakeRepo, hide_the_real_remotion  # noqa: E402
from targets import video_creation as T  # noqa: E402

SHORTS = "video-creation/shorts"
OUT = "../remotion/out"
OLD_OUT = "video-creation/remotion/out"           # where batches.json still says the renders are
PRES = "video-creation/longform-presentation/media"
LOOSE_CLIP = "clip artifact — outside any batch folder"
NOT_ACTIVE = "render folder — not an active batch"
LOOSE_OUTPUT = "loose render/QA output at remotion/ root (belongs in media/<project>/_previews)"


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


# ── shorts/ ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_a_shorts_folder_follows_the_batch_that_lists_it(repo: FakeRepo) -> None:
    """`directories` names it from the repo's root or in full, with either slash, in any case, with .. in it. Of two
    batches with one folder the last counts. The files in the folder are not listed, nor is a loose file or a link a batch
    names. An active batch's folder stays however old it is."""
    repo.batches({"batch": "live", "status": "active", "directories": [OLD_OUT + "/live", f"{SHORTS}/x/../a-live"]},
                 {"batch": "done", "status": "completed", "directories": [f"{SHORTS}/B-Done/".replace("/", "\\")]},
                 {"batch": "full", "status": "archived", "directories": [None, 7, repo.path(f"{SHORTS}/c-full")]},
                 {"batch": "first", "status": "active", "directories": [f"{SHORTS}/d-twice"]},
                 {"batch": "last", "status": "paused", "directories": [f"{SHORTS}/d-twice"]},
                 {"batch": "not a list", "status": "completed", "directories": f"{SHORTS}/e-text"},
                 {"batch": "gone", "status": "completed", "directories": [f"{SHORTS}/f-gone"]},
                 {"batch": "a file", "status": "completed", "directories": [f"{SHORTS}/g-list.txt"]},
                 {"batch": "over", "status": "completed", "directories": [f"{SHORTS}/h-again"]},
                 {"batch": "again", "status": "active", "directories": [f"{SHORTS}/h-again"]},
                 {"batch": "a link", "status": "completed", "directories": [f"{SHORTS}/linked"]})
    for name in ("a-live", "b-done", "C-full", "d-twice", "e-text", "h-again"):
        repo.write_all(f"{SHORTS}/{name}/index.html", f"{SHORTS}/{name}/1-clip/preview.mp4")
    repo.write(f"{SHORTS}/g-list.txt")
    repo.age_all(f"{SHORTS}/a-live", f"{SHORTS}/e-text", f"{SHORTS}/g-list.txt", f"{SHORTS}/h-again", days=900)
    repo.link(f"{SHORTS}/linked", f"{SHORTS}/a-live")
    assert recycled(repo) == [(f"{SHORTS}/b-done", "shorts project — completed batch (done)"),
                              (f"{SHORTS}/C-full", "shorts project — archived batch (full)"),
                              (f"{SHORTS}/d-twice", "shorts project — paused batch (last)"),
                              (f"{SHORTS}/e-text/1-clip/preview.mp4", LOOSE_CLIP)]
    assert kept(repo) == [(f"{SHORTS}/a-live", "shorts project — active batch (live)"),
                          (f"{SHORTS}/h-again", "shorts project — active batch (again)")]


def test_in_a_folder_of_no_batch_only_what_can_be_made_again_goes(repo: FakeRepo) -> None:
    """Three file names, in any case and at any depth, however new. Every other file stays, however old, and isn't listed;
    the folder itself isn't either. A folder that only starts like a batch's is not the batch's, and a batch that lists
    shorts/ itself or a folder around it covers nothing in it, finished or not."""
    repo.batches({"batch": "kaspa", "status": "active", "directories": [f"{SHORTS}/kaspa"]},
                 {"batch": "tao", "status": "completed", "directories": [f"{SHORTS}/tao"]},
                 *({"batch": "wide", "status": status, "directories": [SHORTS, "video-creation", "."]}
                   for status in ("active", "completed")))
    repo.write_all(*(f"{SHORTS}/{rel}" for rel in (
        "_tooling/captions.ts.draft", "_tooling/deep/er/WHISPER-words.json", "_tooling/preview.mp4",
        "_tooling/whisper-words.json", "kaspa-2/preview.mp4", "preview.mp4")))
    repo.write_all(*(f"{SHORTS}/{rel}" for rel in (
        "_tooling/captions.ts", "_tooling/captions-ts.draft", "_tooling/index.html", "_tooling/my-preview.mp4",
        "_tooling/preview.json", "_tooling/preview.mp4.bak", "_tooling/whisper.json", "kaspa/preview.mp4", "notes.md",
        "tao-2/index.html")), days=900)
    for name in ("_tooling", "kaspa", "tao-2"):
        repo.age(f"{SHORTS}/{name}", 900)
    assert recycled(repo) == [(f"{SHORTS}/{rel}", LOOSE_CLIP) for rel in (
        "kaspa-2/preview.mp4", "preview.mp4", "_tooling/captions.ts.draft", "_tooling/deep/er/WHISPER-words.json",
        "_tooling/preview.mp4", "_tooling/whisper-words.json")]
    assert kept(repo) == [(f"{SHORTS}/kaspa", "shorts project — active batch (kaspa)")]


def test_a_batch_that_lists_a_folder_deeper_down_covers_only_that(repo: FakeRepo) -> None:
    """The project folder is then of no batch, and only the files in the listed one are left out of the sweep, old ones too."""
    repo.batches({"batch": "deep", "status": "completed", "directories": [f"{SHORTS}/kaspa/render-assets"]})
    repo.write_all(f"{SHORTS}/kaspa/index.html", f"{SHORTS}/kaspa/render-assets/preview.mp4", days=900)
    repo.write(f"{SHORTS}/kaspa/1-clip/preview.mp4")
    repo.age_all(f"{SHORTS}/kaspa/render-assets", days=900)
    repo.age(f"{SHORTS}/kaspa", 900)
    assert recycled(repo) == [(f"{SHORTS}/kaspa/1-clip/preview.mp4", LOOSE_CLIP)]
    assert kept(repo) == []


# ── the Remotion repo ───────────────────────────────────────────────────────────────────────────────────────────────

def test_only_an_active_batch_keeps_its_renders(repo: FakeRepo) -> None:
    """The batch must list the folder itself, in its old place in this repo; every folder it lists counts. One it shares with
    a finished batch stays, whichever row comes first, and however old it is. A loose file goes whatever it is. Folders and
    files in the order they are listed."""
    repo.batches({"batch": "before", "status": "completed", "directories": [f"{OLD_OUT}/a-live"]},
                 {"batch": "live", "status": "active", "directories": [f"{SHORTS}/live", f"{OLD_OUT}/x/../A-live"]},
                 {"batch": "back", "status": "active", "directories": [f"{OLD_OUT}/b-back/".replace("/", "\\")]},
                 {"batch": "done", "status": "completed", "directories": [f"{OLD_OUT}/c-done"]},
                 {"batch": "waiting", "status": "paused", "directories": [f"{OLD_OUT}/c-paused"]},
                 {"batch": "deep", "status": "active", "directories": [f"{OLD_OUT}/d-deep/v2"]},
                 {"batch": "no list", "status": "active"},
                 {"batch": "after", "status": "archived", "directories": [f"{OLD_OUT}/b-back"]})
    for name in ("a-live", "B-back", "c-done", "c-paused", "d-deep/v2", "e-unknown"):
        repo.write(f"{OUT}/{name}/1-clip.mp4")
    repo.write_all(f"{OUT}/c-loose.mp4", f"{OUT}/notes.txt")
    repo.age_all(f"{OUT}/a-live", f"{OUT}/B-back", days=900)
    repo.link(f"{OUT}/linked", f"{OUT}/e-unknown")
    assert recycled(repo) == [(f"{OUT}/c-done", NOT_ACTIVE),
                              (f"{OUT}/c-loose.mp4", "loose legacy render (no active batch folder)"),
                              (f"{OUT}/c-paused", NOT_ACTIVE), (f"{OUT}/d-deep", NOT_ACTIVE), (f"{OUT}/e-unknown", NOT_ACTIVE),
                              (f"{OUT}/notes.txt", "loose legacy render (no active batch folder)")]
    assert kept(repo) == [(f"{OUT}/a-live", "active batch render folder"), (f"{OUT}/B-back", "active batch render folder")]


def test_loose_output_at_the_remotion_root_goes(repo: FakeRepo) -> None:
    """Top-level files with the ending of a picture, a video, a sound or a log, in any case. Source, configuration and
    every folder stay, however old, and none of them is listed."""
    output = ["a.png", "b.jpg", "c.JPEG", "d.gif", "e.webp", "f.mp4", "g.mov", "h.webm", "i.mkv", "j.mp3", "k.wav",
              "l.m4a", "m.log"]
    stays = ["package.json", "remotion.config.ts", "n.log.txt", "opng", "src/o.png", "folder.png/p.txt"]
    repo.write_all(*(f"../remotion/{name}" for name in output))
    repo.write_all(*(f"../remotion/{name}" for name in stays), days=900)
    repo.age_all("../remotion/folder.png", "../remotion/src", days=900)
    repo.link("../remotion/linked.png", "../remotion/src")
    assert recycled(repo) == [(f"../remotion/{name}", LOOSE_OUTPUT) for name in output]
    assert kept(repo) == []


# ── media/<project>/ ────────────────────────────────────────────────────────────────────────────────────────────────

TRACKS = [("longform-edited", "video-creation/longform-edited/media"),
          ("vertical-ai-persona", "video-creation/vertical-ai-persona/media"),
          ("yuli-y-ana", "video-creation/yuli-y-ana/media"),
          ("longform-presentation/Standard", f"{PRES}/Standard")]


@pytest.mark.parametrize(("track", "folder"), TRACKS)
def test_a_project_folder_follows_the_batch_whose_source_is_in_it(repo: FakeRepo, track: str, folder: str) -> None:
    """The four tracks have one rule. The first batch that names a project counts. An active batch's project stays and one no
    batch names is left alone, whatever their age; a finished batch's goes, however new. A loose file and a link beside the
    projects are not listed."""
    repo.batches({"batch": "a", "status": "active", "source_media": f"{folder}/a-live"},
                 {"batch": "b", "status": "completed", "source_media": f"{folder}/b-done/raw/b.mkv"},
                 {"batch": "c", "status": "archived", "source_media": f"{folder}/c-old/c.mkv".upper()},
                 {"batch": "d", "status": "paused", "source_media": f"{folder}/D-paused/d.mkv"},
                 {"batch": "e", "status": "completed", "source_media": f"{folder}/e-new-2/e.mkv"},
                 {"batch": "f", "status": "completed", "source_media": f"{folder}/loose.mkv"},
                 {"batch": "g", "status": "completed", "source_media": f"{folder}/linked/g.mkv"},
                 {"batch": "h", "status": "completed", "source_media": f"{folder}/a-live/raw/x.mkv"},
                 {"batch": "i", "status": "active", "source_media": f"{folder}/b-done/raw/x.mkv"})
    repo.write_all(*(f"{folder}/{name}/raw/x.mkv" for name in ("a-live", "b-done", "c-old", "d-paused", "e-new")))
    repo.age_all(f"{folder}/a-live", f"{folder}/e-new", days=900)
    repo.write(f"{folder}/loose.mkv", days=900)
    repo.link(f"{folder}/linked", f"{folder}/e-new")
    assert recycled(repo) == [(f"{folder}/b-done", f"{track} project — completed batch (b)"),
                              (f"{folder}/c-old", f"{track} project — archived batch (c)"),
                              (f"{folder}/d-paused", f"{track} project — paused batch (d)")]
    assert kept(repo) == [(f"{folder}/a-live", f"{track} project — active batch (a)"),
                          (f"{folder}/e-new", f"{track} project — not in batch registry (left alone)")]


def test_a_presentation_format_is_never_a_project(repo: FakeRepo) -> None:
    """The projects are one folder deeper, format after format. A batch whose source is the format folder itself moves
    nothing, and a project of one format is not that of another."""
    repo.batches({"batch": "format", "status": "completed", "source_media": f"{PRES}/standard"},
                 {"batch": "jct", "status": "completed", "source_media": f"{PRES}/standard/jct/jct.mkv"})
    repo.write_all(f"{PRES}/deck-lecture/jct/jct.mkv", f"{PRES}/standard/jct/jct.mkv", f"{PRES}/standard/binance/b.mkv")
    repo.age_all(f"{PRES}/deck-lecture", f"{PRES}/standard/binance", days=900)
    assert recycled(repo) == [(f"{PRES}/standard/jct", "longform-presentation/standard project — completed batch (jct)")]
    assert kept(repo) == [
        (f"{PRES}/deck-lecture/jct", "longform-presentation/deck-lecture project — not in batch registry (left alone)"),
        (f"{PRES}/standard/binance", "longform-presentation/standard project — not in batch registry (left alone)")]
