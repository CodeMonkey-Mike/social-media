"""
register_batch.py — upsert a video-creation batch into the repo-root batches.json registry.

WHY THIS EXISTS: cleanup/targets/video_creation.py protects ONLY the `directories` of
`status:"active"` batches in batches.json and recycles everything else. A batch that is
created (shorts/<batch>/ + progress.json) but never registered here is UNPROTECTED and can
be deleted. So every cut_topics_<batch>.py should call register_batch() right after it writes
the dashboard + progress.json. See video-creation/SKILL.md Phase 4b.

Use as a library:
    from register_batch import register_batch
    register_batch(batch="353x", date="2026-06-03",
                   livestream_title="My new 353x LOW BPS VERTICAL",
                   source_media=".../X VERTICAL.mp4", transcripts_dir=".../X VERTICAL",
                   dashboard="video-creation/shorts/353x/dashboard.html")

Or from the CLI:
    python scripts/register_batch.py --batch 353x --date 2026-06-03 \
        --title "My new 353x LOW BPS VERTICAL" --dashboard video-creation/shorts/353x/dashboard.html

Idempotent: upserts by `batch` name (replaces an existing entry, never duplicates).
"""
import json, os, argparse
from typing import NotRequired, Required, TypedDict, Unpack


class BatchEntry(TypedDict):
    """A batches.json entry as make_entry builds it; upsert merges it into the registry."""
    batch: str
    status: str
    date: str
    livestream_title: str
    shorts_source: str | None
    source_media: str | None
    transcript_plain: str | None
    transcripts_dir: str | None
    dashboard: str | None
    directories: list[str]
    pipelines: dict[str, str]     # lane -> its status: shorts always, repurpose when the caller owns it
    note: NotRequired[str]


class EntryArgs(TypedDict, total=False):
    """make_entry's arguments, which register_batch passes on."""
    batch: Required[str]
    date: Required[str]
    livestream_title: Required[str]
    source_media: str | None
    transcript_plain: str | None
    transcripts_dir: str | None
    dashboard: str | None
    status: str
    shorts: str
    repurpose: str | None
    shorts_source: str | None
    note: str | None
    directories: list[str] | None


def repo_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # scripts/ -> repo root


def make_entry(batch: str, date: str, livestream_title: str, *, source_media: str | None = None, transcript_plain: str | None = None,
               transcripts_dir: str | None = None, dashboard: str | None = None, status: str = "active", shorts: str = "active",
               repurpose: str | None = None, shorts_source: str | None = None, note: str | None = None, directories: list[str] | None = None) -> BatchEntry:
    # default transcript_plain from the transcripts_dir (the standard naming)
    if transcript_plain is None and transcripts_dir:
        leaf = os.path.basename(transcripts_dir.rstrip("/"))
        transcript_plain = f"{transcripts_dir}/{leaf}_plain.txt"
    if directories is None:
        # "video-creation/remotion/out/<batch>" is where the renders WERE until 2026-12-09. It is kept as the stored
        # name on purpose (Mike: translate, never rewrite): cleanup maps it into the Remotion repo beside this one
        # (scripts/sibling_repos.py repo_path), the same as the 67 entries written before the move.
        directories = [f"video-creation/remotion/out/{batch}", f"video-creation/shorts/{batch}"]
    # A caller only knows its OWN lane. `repurpose` defaults to None = "I am not the
    # authority on that lane, leave it alone" (upsert fills "pending" on a brand-new
    # entry). Passing repurpose="pending" explicitly is a real instruction to reset it.
    pipelines = {"shorts": shorts}
    if repurpose is not None:
        pipelines["repurpose"] = repurpose
    entry: BatchEntry = {
        "batch": batch, "status": status, "date": date,
        "livestream_title": livestream_title, "shorts_source": shorts_source,
        "source_media": source_media, "transcript_plain": transcript_plain,
        "transcripts_dir": transcripts_dir, "dashboard": dashboard,
        "directories": directories,
        "pipelines": pipelines,
    }
    if note:
        entry["note"] = note
    return entry


def upsert(entry: BatchEntry, root: str | None = None):
    root = root or repo_root()
    p = os.path.join(root, "batches.json")
    d = json.load(open(p, encoding="utf-8"))
    batches = d.setdefault("batches", [])
    name = entry["batch"]
    for i, b in enumerate(batches):
        if b.get("batch") == name:
            # MERGE, never clobber: the lanes register independently and whichever runs
            # LAST used to win the whole entry. On 2026-08-13 (batch wen-moon) Lane 3
            # finished first and set pipelines.repurpose="done", then the Lane 2 cut
            # graph registered and reset it to "pending" — the batch looked un-repurposed
            # and would have been re-drafted. Shallow-merge the old entry under the new
            # one (so keys another lane added, e.g. track/title/pipelines.longform,
            # survive) and merge pipelines key by key.
            merged = {**b, **entry}
            merged["pipelines"] = {**(b.get("pipelines") or {}),
                                   **(entry.get("pipelines") or {})}
            batches[i] = merged         # replace in place (preserve ordering)
            action = "updated"
            break
    else:
        entry.setdefault("pipelines", {}).setdefault("repurpose", "pending")
        batches.insert(0, entry)        # newest first
        action = "inserted"
    # ensure_ascii=False: the default escapes every non-ASCII character, which rewrote the
    # whole registry as \uXXXX noise on each run (391 escapes on the wen-moon run) and is
    # the same emoji-mangling class of bug the repo bans PowerShell JSON round-trips for.
    json.dump(d, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"batches.json: {action} '{name}'  (status={entry['status']})")
    return p


def register_batch(**kwargs: Unpack[EntryArgs]):
    """Convenience: build + upsert in one call. Same kwargs as make_entry."""
    return upsert(make_entry(**kwargs))


def _cli():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", required=True)
    ap.add_argument("--date", required=True)
    ap.add_argument("--title", dest="livestream_title", required=True)
    ap.add_argument("--source-media", dest="source_media")
    ap.add_argument("--transcripts-dir", dest="transcripts_dir")
    ap.add_argument("--dashboard")
    ap.add_argument("--status", default="active")
    ap.add_argument("--shorts", default="active")
    ap.add_argument("--repurpose", default=None,
                    help="only pass this if you ARE the Lane 3 authority; unset leaves "
                         "an existing entry's repurpose flag untouched")
    ap.add_argument("--shorts-source", dest="shorts_source")
    ap.add_argument("--note")
    a = ap.parse_args()
    register_batch(**{k: v for k, v in vars(a).items() if v is not None})


if __name__ == "__main__":
    _cli()
