"""What the video-creation cleanup target plans, taken as a whole: every tier's entries in their order with their
reasons, the folders the engine prunes, and what it plans when a folder isn't there. The rules of each tier have tests
of their own in test_video_creation_shared_and_livestream.py and test_video_creation_projects_and_renders.py.

Every test runs on a made-up repo (fake_cleanup_repo.py): no real folder is listed, and nothing moves.

Run: python -m pytest -q -p no:cacheprovider cleanup/test_video_creation_plan.py
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fake_cleanup_repo import SECOND, FakeRepo, hide_the_real_remotion  # noqa: E402
from targets import video_creation as T  # noqa: E402
import sibling_repos  # noqa: E402

EARLY_LOOK_UP = sibling_repos.remotion_dir          # taken before any test puts its stand-in there

LSR = "video-creation/livestream-repurpose"
SHORTS = "video-creation/shorts"
PRES = "video-creation/longform-presentation/media"
EDITED = "video-creation/longform-edited/media"
PERSONA = "video-creation/vertical-ai-persona/media"
YULI = "video-creation/yuli-y-ana/media"
OUT = "../remotion/out"
SHARED = "static shared asset (assets/ is protected)"


@pytest.fixture(autouse=True)
def no_real_remotion(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    hide_the_real_remotion(monkeypatch, tmp_path)


@pytest.fixture(name="repo")
def made_up_repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> FakeRepo:
    return FakeRepo(tmp_path, monkeypatch)


def livestream(batch: str, status: str) -> dict[str, object]:
    """A livestream batch as register_batch.py writes one."""
    return {"batch": batch, "status": status, "livestream_title": f"{batch} LOW BPS",
            "source_media": f"{LSR}/media/{batch}/{batch} LOW BPS.mp4",
            "transcripts_dir": f"{LSR}/transcripts/{batch} LOW BPS",
            "directories": [f"video-creation/remotion/out/{batch}", f"{SHORTS}/{batch}"]}


def project(batch: str, status: str, folder: str) -> dict[str, object]:
    return {"batch": batch, "status": status, "source_media": f"{folder}/{batch}.mkv"}


def write_the_shared_side(repo: FakeRepo) -> None:
    repo.write_all("video-creation/assets/STYLE-GUIDE.md", "video-creation/assets/_bad-takes/one.mp4",
                   "video-creation/assets/projects/done/chart.png", "video-creation/assets/projects/live/chart.png",
                   "video-creation/assets/sfx/pop.wav")
    for batch in ("done", "live"):
        repo.write_all(f"{LSR}/media/{batch}/{batch} LOW BPS.mp4", f"{LSR}/transcripts/{batch} LOW BPS/plain.txt",
                       f"{SHORTS}/{batch}/1-halving/preview.mp4", f"{OUT}/{batch}/1-halving.mp4")
    repo.write(f"{SHORTS}/a-new/preview.mp4")
    repo.write_all("../remotion/_q_12.png", "../remotion/package.json")


def write_the_projects(repo: FakeRepo) -> None:
    repo.write_all(f"{PRES}/deck-lecture/lecture/lecture.mkv", f"{PRES}/standard/pres/pres.mkv",
                   f"{EDITED}/edit-done/edit-done.mkv", f"{EDITED}/edit-live/edit-live.mkv",
                   f"{PERSONA}/face-done/face-done.mkv", f"{PERSONA}/face-new/face-new.mkv", f"{YULI}/kitchen/one.mp4")


def test_every_tier_in_its_order(repo: FakeRepo) -> None:
    """The clip files left in a shorts folder of no batch come after every shorts folder of a batch, wherever that
    folder is listed. The active batch is the registry's first row, and counts like any other."""
    repo.batches(livestream("live", "active"), livestream("done", "completed"),
                 project("lecture", "active", f"{PRES}/deck-lecture/lecture"),
                 project("pres", "archived", f"{PRES}/standard/pres"),
                 project("edit-done", "completed", f"{EDITED}/edit-done"),
                 project("edit-live", "active", f"{EDITED}/edit-live"),
                 project("face-done", "completed", f"{PERSONA}/face-done"))
    write_the_shared_side(repo)
    write_the_projects(repo)
    plan = T.plan(repo.root)
    assert repo.shown(plan["recycle"]) == [
        ("video-creation/assets/_bad-takes", "reject folder (_bad-*)"),
        ("video-creation/assets/projects/done/chart.png", "project asset — completed batch (done)"),
        (f"{LSR}/media/done", "livestream media — completed batch (done)"),
        (f"{LSR}/transcripts/done LOW BPS", "transcript folder — completed batch (done)"),
        (f"{SHORTS}/done", "shorts project — completed batch (done)"),
        (f"{SHORTS}/a-new/preview.mp4", "clip artifact — outside any batch folder"),
        (f"{OUT}/done", "render folder — not an active batch"),
        ("../remotion/_q_12.png",
         "loose render/QA output at remotion/ root (belongs in media/<project>/_previews)"),
        (f"{PRES}/standard/pres", "longform-presentation/standard project — archived batch (pres)"),
        (f"{EDITED}/edit-done", "longform-edited project — completed batch (edit-done)"),
        (f"{PERSONA}/face-done", "vertical-ai-persona project — completed batch (face-done)")]
    assert repo.shown(plan["skipped"]) == [
        ("video-creation/assets/projects/live/chart.png", "project asset — active batch (live)"),
        ("video-creation/assets/STYLE-GUIDE.md", SHARED),
        (f"{LSR}/media/live", "livestream media — active batch (live)"),
        (f"{LSR}/transcripts/live LOW BPS", "transcript folder — active batch (live)"),
        (f"{SHORTS}/live", "shorts project — active batch (live)"),
        (f"{OUT}/live", "active batch render folder"),
        (f"{PRES}/deck-lecture/lecture", "longform-presentation/deck-lecture project — active batch (lecture)"),
        (f"{EDITED}/edit-live", "longform-edited project — active batch (edit-live)"),
        (f"{PERSONA}/face-new", "vertical-ai-persona project — not in batch registry (left alone)"),
        (f"{YULI}/kitchen", "yuli-y-ana project — not in batch registry (left alone)")]


def test_the_folders_the_engine_prunes_and_those_it_never_enters(repo: FakeRepo) -> None:
    """Each longform-presentation format is a root of its own, in the order the folders are listed. A loose file beside them
    is not listed."""
    for name in ("standard", "Deck-lecture", "vscode-coding"):
        repo.folder(f"{PRES}/{name}")
    repo.write(f"{PRES}/notes.md", days=900)
    plan = T.plan(repo.root)
    assert plan["name"] == "video-creation"
    assert plan["prune_roots"] == [repo.path(rel) for rel in (
        SHORTS, OUT, f"{LSR}/media", f"{LSR}/transcripts", f"{PRES}/Deck-lecture", f"{PRES}/standard",
        f"{PRES}/vscode-coding", EDITED, PERSONA, YULI)]
    assert plan["prune_skip_dirs"] == [repo.path(f"video-creation/assets/{name}").lower()
                                       for name in ("sfx", "music", "fonts", "transitions")]
    assert plan["recycle"] == plan["skipped"] == []


def test_nothing_there_plans_nothing(repo: FakeRepo) -> None:
    """No batches.json, no video-creation and no Remotion repo: no tier raises."""
    assert T.plan(repo.root) == {
        "name": "video-creation", "recycle": [], "skipped": [],
        "prune_roots": [repo.path(rel) for rel in (SHORTS, OUT, f"{LSR}/media", f"{LSR}/transcripts", EDITED, PERSONA,
                                                   YULI)],
        "prune_skip_dirs": [repo.path(f"video-creation/assets/{name}").lower()
                            for name in ("sfx", "music", "fonts", "transitions")]}


@pytest.mark.parametrize("text", ["{ not json", '["a list"]', '{"batches": 7}', '{"batches": {"done": 1}}',
                                  '{"batches": ["done", null]}'])
def test_a_registry_that_cannot_be_read_names_no_batch(repo: FakeRepo, text: str) -> None:
    """The project assets, the transcripts and the projects then all stay, however old they are."""
    write_the_shared_side(repo)
    write_the_projects(repo)
    repo.age_all("video-creation", days=900)
    repo.write("batches.json", text=text)
    plan = T.plan(repo.root)
    assert not [e for e in plan["recycle"] + plan["skipped"] if " batch (" in e["reason"]]
    assert (f"{OUT}/live", "render folder — not an active batch") in repo.shown(plan["recycle"])
    projects = [("longform-presentation/deck-lecture", f"{PRES}/deck-lecture/lecture"),
                ("longform-presentation/standard", f"{PRES}/standard/pres"), ("longform-edited", f"{EDITED}/edit-done"),
                ("longform-edited", f"{EDITED}/edit-live"), ("vertical-ai-persona", f"{PERSONA}/face-done"),
                ("vertical-ai-persona", f"{PERSONA}/face-new"), ("yuli-y-ana", f"{YULI}/kitchen")]
    assert repo.shown(plan["skipped"]) == [
        ("video-creation/assets/projects/done/chart.png", 'project asset — batch "done" not in registry'),
        ("video-creation/assets/projects/live/chart.png", 'project asset — batch "live" not in registry'),
        ("video-creation/assets/STYLE-GUIDE.md", SHARED),
        (f"{LSR}/transcripts/done LOW BPS", "transcript folder — not in batch registry"),
        (f"{LSR}/transcripts/live LOW BPS", "transcript folder — not in batch registry"),
        *((path, f"{track} project — not in batch registry (left alone)") for track, path in projects)]


def test_the_age_is_30_days_unless_the_engine_says_another(repo: FakeRepo) -> None:
    repo.write(f"{LSR}/media/a.mp4", days=30)
    repo.write(f"{LSR}/media/b.mp4", days=30 - SECOND)
    repo.write(f"{LSR}/media/c.mp4", days=7)
    label = "loose livestream media — not in batch registry"
    plan = T.plan(repo.root)
    assert repo.shown(plan["recycle"]) == [(f"{LSR}/media/a.mp4", f"{label} (>30d old)")]
    assert repo.shown(plan["skipped"]) == [(f"{LSR}/media/b.mp4", f"{label} but too recent (<30d)"),
                                           (f"{LSR}/media/c.mp4", f"{label} but too recent (<30d)")]
    plan = T.plan(repo.root, 7)
    assert repo.shown(plan["recycle"]) == [(f"{LSR}/media/{name}.mp4", f"{label} (>7d old)") for name in "abc"]
    assert plan["skipped"] == []


def test_a_test_that_names_no_remotion_folder_fails(tmp_path: Path) -> None:
    """The stand-in's own guard: without a FakeRepo the plan stops before it lists anything of Remotion's."""
    with pytest.raises(AssertionError, match="names no Remotion folder"):
        T.plan(str(tmp_path))


def test_a_look_up_taken_before_the_guard_finds_no_remotion_folder(tmp_path: Path) -> None:
    """The stand-in's second guard, for code that holds the real function: Mike's Remotion repo is never the answer."""
    assert EARLY_LOOK_UP().parent == tmp_path.resolve()
    assert not EARLY_LOOK_UP().exists()
