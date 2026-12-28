"""How the schedule-tweets cleanup target reads the post queues and the reply queues: which picture or video a queue still
needs, which one is posted, and what a queue file it can't read changes.

Every test runs on a made-up repo with made-up queues (fake_cleanup_repo.py): Mike's queues are never read, and nothing
moves.

Run: python -m pytest -q -p no:cacheprovider cleanup/test_schedule_tweets_queues.py
"""
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fake_cleanup_repo import FakeRepo  # noqa: E402
from targets import schedule_tweets as T  # noqa: E402

DATA = "schedule-tweets/data"
IMAGES = "schedule-tweets/images"
REPLIES = "x-reply-guy/data"
NEEDED = "still needed (non-posted item links it)"
POSTED = "posted, no active link"
ORPHAN = "orphan (no queue ref, <14d — may be unqueued)"
REPLY_NEEDED = "reply image (pending reply links it)"
REPLY_POSTED = "reply image (posted, no pending link)"
REPLY_ORPHAN = "reply image orphan (no queue ref, <14d — may be ungenerated/unqueued)"

Item = dict[str, object]


@pytest.fixture(name="repo")
def made_up_repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> FakeRepo:
    return FakeRepo(tmp_path, monkeypatch)


def recycled(repo: FakeRepo) -> list[tuple[str, str]]:
    return repo.shown(T.plan(repo.root)["recycle"])


def kept(repo: FakeRepo) -> list[tuple[str, str]]:
    return repo.shown(T.plan(repo.root)["skipped"])


# ── the queues whose items have one status ──────────────────────────────────────────────────────────────────────────

def one_picture(status: str, *paths: str) -> list[Item]:
    return [{"status": status, "image_path": path} for path in paths]


def pictures_in(field: str) -> Callable[..., list[Item]]:
    def items(status: str, *paths: str) -> list[Item]:
        return [{"status": status, "image_path": f"{IMAGES}/unread.png",
                 field: [{"image_path": path} for path in paths] + ["no object"]}, {"status": status, field: 7}]
    return items


QUEUES = [("x-tweets.json", "tweets", one_picture), ("x-threads.json", "threads", pictures_in("tweets")),
          ("x-polls.json", "polls", one_picture), ("ig-single-image.json", "posts", one_picture),
          ("ig-carousel.json", "posts", pictures_in("slides")), ("yt-posts.json", "posts", pictures_in("images")),
          ("ai-yt-posts.json", "posts", pictures_in("images")), ("yt-text-polls.json", "polls", one_picture)]


@pytest.mark.parametrize(("name", "key", "items"), QUEUES, ids=[name for name, _, _ in QUEUES])
def test_each_queue_names_its_pictures_in_its_own_way(repo: FakeRepo, name: str, key: str,
                                                      items: Callable[..., list[Item]]) -> None:
    repo.write_all(f"{IMAGES}/both.png", f"{IMAGES}/pending.png", days=90)
    repo.write_all(*(f"{IMAGES}/{image}.png" for image in ("posted-1", "posted-2", "unread")))
    repo.json(f"{DATA}/{name}", {
        key: ["no object", *items("posted", f"{IMAGES}/posted-1.png", f"{IMAGES}/posted-2.png", f"{IMAGES}/both.png"),
              *items("pending", f"{IMAGES}/both.png", f"{IMAGES}/pending.png")],
        "another": items("posted", f"{IMAGES}/unread.png")})
    assert recycled(repo) == [(f"{IMAGES}/posted-1.png", POSTED), (f"{IMAGES}/posted-2.png", POSTED)]
    assert kept(repo) == [(f"{IMAGES}/both.png", NEEDED), (f"{IMAGES}/pending.png", NEEDED), (f"{IMAGES}/unread.png", ORPHAN)]


def test_only_the_word_posted_is_posted(repo: FakeRepo) -> None:
    statuses: list[object] = ["posted", "Posted", "posting", "posted_unverified", "skipped", "failed", None, True, ["posted"]]
    rows: list[Item] = [{"status": status, "image_path": f"{IMAGES}/{n}.png"} for n, status in enumerate(statuses)]
    rows.append({"image_path": f"{IMAGES}/{len(rows)}.png"})
    repo.json(f"{DATA}/x-tweets.json", {"tweets": rows})
    repo.write(f"{IMAGES}/0.png")
    repo.write_all(*(f"{IMAGES}/{n}.png" for n in range(1, len(rows))), days=90)
    assert recycled(repo) == [(f"{IMAGES}/0.png", POSTED)]
    assert kept(repo) == [(f"{IMAGES}/{n}.png", NEEDED) for n in range(1, len(rows))]


def test_a_picture_is_kept_when_another_queue_still_needs_it(repo: FakeRepo) -> None:
    """However old it is, and whichever of the two queues is read first."""
    repo.write(f"{IMAGES}/b.png")
    repo.write_all(f"{IMAGES}/a.png", f"{IMAGES}/c.png", days=90)
    repo.json(f"{DATA}/x-tweets.json", {"tweets": [*one_picture("posted", f"{IMAGES}/a.png", f"{IMAGES}/b.png"),
                                                   *one_picture("pending", f"{IMAGES}/c.png")]})
    repo.json(f"{DATA}/yt-text-polls.json", {"polls": [*one_picture("pending", f"{IMAGES}/a.png"),
                                                       *one_picture("posted", f"{IMAGES}/c.png")]})
    assert recycled(repo) == [(f"{IMAGES}/b.png", POSTED)]
    assert kept(repo) == [(f"{IMAGES}/a.png", NEEDED), (f"{IMAGES}/c.png", NEEDED)]


@pytest.mark.parametrize(("status", "days"), [("posted", 0), ("pending", 90)])
def test_how_a_queue_may_write_a_path(repo: FakeRepo, status: str, days: float) -> None:
    """From the repo's root or from schedule-tweets/, in any case, with .. in it: the picture goes when it is posted and
    stays while it is pending. One with backslashes from the repo's root, a number and an empty text name no picture."""
    names = ["a", "b", "c", "d"]
    repo.write_all(*(f"{IMAGES}/x/{name}.png" for name in names), days=days)
    repo.write(f"{IMAGES}/x/e.png")
    paths = [f"{IMAGES}/x/a.png", "images/x/b.png", f"{IMAGES}/X/C.PNG", f"{IMAGES}/y/../x/d.png",
             f"{IMAGES}/x/e.png".replace("/", "\\"), 7, "", None]
    repo.json(f"{DATA}/x-tweets.json", {"tweets": [{"status": status, "image_path": path} for path in paths]})
    named, orphan = [f"{IMAGES}/x/{name}.png" for name in names], (f"{IMAGES}/x/e.png", ORPHAN)
    posted = status == "posted"
    assert recycled(repo) == ([(path, POSTED) for path in named] if posted else [])
    assert kept(repo) == ([orphan] if posted else [*((path, NEEDED) for path in named), orphan])


# ── the staged videos, with a status per platform ───────────────────────────────────────────────────────────────────

@pytest.mark.parametrize(("name", "key"), [("shorts.json", "shorts"), ("longs.json", "longs")])
def test_a_staged_video_is_posted_when_every_platform_is_done(repo: FakeRepo, name: str, key: str) -> None:
    """A platform that failed, is still uploading or has an empty slot is not done: the video and its thumbnail stay for
    the next try, however old they are."""
    done: list[object] = [{"x": {"status": status}} for status in ("posted", "posted_unverified", "skip", "skipped")]
    done.append({"x": {"status": "posted"}, "fb": {"status": "skip"}})
    not_done: list[object] = [
        {"x": {"status": "posted"}, "fb": {"status": "pending"}}, {"x": {"status": "posted"}, "fb": {"status": "failed"}},
        {"x": {"status": "posted"}, "fb": {"status": "posting"}}, {"x": {"status": "posted"}, "fb": {}},
        {"x": {"status": "posted"}, "fb": None},
        {"x": {"status": "failed"}}, {"x": {"status": "Posted"}}, {"x": {}},
        {"x": {"status": ["posted"]}}, {"x": {"status": None}}, {"x": {"status": "posted"}, "fb": "posted"}, {},
        ["posted"], "posted", None]
    rows: list[Item] = [{"platforms": platforms, "video_path": f"schedule-tweets/shorts/new/{n:02}.mp4",
                         "thumbnail_path": f"{IMAGES}/{n:02}.jpg"} for n, platforms in enumerate(done + not_done)]
    for n in range(len(rows)):
        repo.write_all(f"schedule-tweets/shorts/new/{n:02}.mp4", f"{IMAGES}/{n:02}.jpg", days=0 if n < len(done) else 90)
    repo.json(f"{DATA}/{name}", {key: rows, "another": []})
    first, last = range(len(done)), range(len(done), len(rows))
    assert recycled(repo) == [(f"{IMAGES}/{n:02}.jpg", POSTED) for n in first] + [
        (f"schedule-tweets/shorts/new/{n:02}.mp4", "shorts — posted, no active link") for n in first]
    assert kept(repo) == [(f"{IMAGES}/{n:02}.jpg", NEEDED) for n in last] + [
        (f"schedule-tweets/shorts/new/{n:02}.mp4", "shorts — still needed (pending post links it)") for n in last]


# ── the reply queues ────────────────────────────────────────────────────────────────────────────────────────────────

def test_a_reply_picture_is_known_by_its_file_name(repo: FakeRepo) -> None:
    """The reply queues write whole Windows paths, so only the last part counts, in any case and at any depth; a number
    counts as its text. A pending reply wins over a posted one, whatever its status says. A reply filed with no result, or
    with one that isn't text, didn't go out."""
    pictures = f"{REPLIES}/reply-images"
    repo.write_all(*(f"{pictures}/{name}" for name in ("7", "both.png", "Pending.png")), days=90)
    repo.write_all(*(f"{pictures}/{name}" for name in (
        "failed.png", "nobody.png", "sent.png", "set/deep.png", "unsaid.png", "unsure.png")))
    repo.json(f"{REPLIES}/replies_to_post.json", [
        {"image_path": "D:\\elsewhere\\PENDING.png", "status": "failed"}, {"image_path": "both.png"}, {"image_path": None},
        {"text": "no picture"}, "no object", {"image_path": "/"}, {"image_path": 7}])
    repo.json(f"{REPLIES}/posted_replies.json", [
        {"image_path": "C:\\x\\both.png", "result": "posted_image"}, {"image_path": "C:\\x\\SENT.png", "result": "posted_image"},
        {"image_path": "c:/x/unsure.png/", "result": "uncertain_image"}, {"image_path": "deep.png", "result": "posted_image"},
        {"image_path": "C:\\x\\failed.png", "result": "failed"}, {"image_path": "nobody.png", "result": ["posted_image"]},
        {"image_path": "unsaid.png"}, {"image_path": None, "result": "posted_image"}, "no object"])
    assert recycled(repo) == [(f"{pictures}/sent.png", REPLY_POSTED), (f"{pictures}/set/deep.png", REPLY_POSTED),
                              (f"{pictures}/unsure.png", REPLY_POSTED)]
    assert kept(repo) == [(f"{pictures}/7", REPLY_NEEDED), (f"{pictures}/both.png", REPLY_NEEDED),
                          (f"{pictures}/failed.png", REPLY_ORPHAN),
                          (f"{pictures}/nobody.png", REPLY_ORPHAN), (f"{pictures}/Pending.png", REPLY_NEEDED),
                          (f"{pictures}/unsaid.png", REPLY_ORPHAN)]


# ── a queue file that is missing or broken ──────────────────────────────────────────────────────────────────────────

ALL_QUEUES = [*(f"{DATA}/{name}" for name, _, _ in QUEUES), f"{DATA}/shorts.json", f"{DATA}/longs.json",
              f"{REPLIES}/replies_to_post.json", f"{REPLIES}/posted_replies.json"]
PENDING_REPLY = 10          # replies_to_post.json's place in ALL_QUEUES


def fill_every_queue(repo: FakeRepo) -> list[str]:
    """Each queue names one picture of its own. All are posted except the pending reply's. The pictures, one per queue, in
    the order of ALL_QUEUES."""
    for n, (name, key, items) in enumerate(QUEUES):
        repo.json(f"{DATA}/{name}", {key: items("posted", f"{IMAGES}/{n:02}.png")})
    done = {"x": {"status": "posted"}}
    repo.json(f"{DATA}/shorts.json", {"shorts": [{"platforms": done, "video_path": f"{IMAGES}/08.png"}]})
    repo.json(f"{DATA}/longs.json", {"longs": [{"platforms": done, "video_path": f"{IMAGES}/09.png"}]})
    repo.json(f"{REPLIES}/replies_to_post.json", [{"image_path": "10.png"}])
    repo.json(f"{REPLIES}/posted_replies.json", [{"image_path": "11.png", "result": "posted_image"}])
    pictures = [*(f"{IMAGES}/{n:02}.png" for n in range(10)), *(f"{REPLIES}/reply-images/{n}.png" for n in (10, 11))]
    repo.write_all(*pictures)
    return pictures


@pytest.mark.parametrize("broken", [
    None, "{ not json", "7", '{"tweets": {}, "threads": 1, "polls": 7, "posts": null, "shorts": 1, "longs": {}}', '["x", null]'])
@pytest.mark.parametrize("n", range(12), ids=ALL_QUEUES)
def test_a_queue_that_cannot_be_read_names_nothing_and_changes_nothing_else(repo: FakeRepo, n: int, broken: str | None) -> None:
    """Missing, no JSON, or JSON of another shape: its picture is an orphan, and every other queue still counts."""
    pictures = fill_every_queue(repo)
    posted = [*((path, POSTED) for path in pictures[:10]), (pictures[11], REPLY_POSTED)]
    pending = (pictures[PENDING_REPLY], REPLY_NEEDED)
    assert (recycled(repo), kept(repo)) == (posted, [pending])
    if broken is None:
        Path(repo.path(ALL_QUEUES[n])).unlink()
    else:
        repo.write(ALL_QUEUES[n], text=broken)
    orphan = (pictures[n], ORPHAN if n < 10 else REPLY_ORPHAN)
    assert recycled(repo) == [entry for entry in posted if entry[0] != pictures[n]]
    assert kept(repo) == ([orphan] if n == PENDING_REPLY else sorted([orphan, pending]))
