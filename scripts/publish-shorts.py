#!/usr/bin/env python3
"""
publish-shorts.py — move a finalized shorts batch into the publishing queue.

Takes the rendered MP4s for a batch and (1) copies them into the schedule-tweets
queue folder, then (2) appends one STUB entry per clip to schedule-tweets/data/shorts.json
with every platform set to status="pending" (which is what the post_*.py scripts pick up).

Stub model: the mechanical fields are filled automatically (id, batch, slug, source, video_path,
width/height, duration, the platform blocks). `batch` is the registered batches.json id (the
<batch> arg) and is the join key used to compute when a batch is fully posted. `title` is pulled
from the batch progress JSON when available. `hook`, `caption`, and `tags` are left blank for you to fill in before posting.

--meta (Wave 5, 2026-08-07): the judgment fields can instead be AUTHORED BEFORE the run in
shorts/<batch>/publish-meta.json (auto-discovered; --meta to point elsewhere) — the same
handoff contract as longform-meta.json for the intake graph:

    {"batch": "<batch>", "clips": [{"slug": "...", "title": "optional override",
      "hook": "...", "caption": "...", "tags": [...], "related_longform_url": "optional"}]}

Meta fields are validated up front (no em/en dashes anywhere; captions stored HASHTAG-FREE;
hook/caption/tags non-empty per covered clip) and fail the run BEFORE anything is written.
Entries already present in shorts.json are NEVER touched by meta (idempotent re-runs must not
clobber Mike's hand-retitles — the 2026-08-07 eliza retitle precedent).

Usage:
    python scripts/publish-shorts.py <batch> [--date YYYY-MM-DD] [--id-prefix mc]
        [--meta publish-meta.json] [--dry-run]

Example:
    python scripts/publish-shorts.py meme-coins
    python scripts/publish-shorts.py meme-coins --date 2026-05-28 --dry-run

Idempotent: skips ids already in shorts.json and never overwrites an MP4 already copied. That
makes INCREMENTAL publishing safe: run it again as each short finishes and it stages only the new
ones, provided --date stays constant (ids are <prefix>-<date>-<slug>, so a changed date re-queues
everything under new ids). Pair it with --only-slugs so a render that is on disk but NOT cleared
for publish (blocked, superseded, mid-rebuild) can never be swept in.
"""
import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
from collections import OrderedDict
from pathlib import Path
from typing import Any

# scripts/ lives directly under the social-media repo root.
REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(Path(__file__).resolve().parent))   # scripts/: also when graph/run.py loads this file in-process
from sibling_repos import remotion_dir  # noqa: E402  the Remotion repo: livestream-short renders in its out/

PLATFORMS = ["yt_shorts", "ig_reels", "x", "tiktok", "facebook", "rumble", "bitchute"]
NUM_PREFIX = re.compile(r"^(\d+)-")  # leading "1-", "2-", ... on render filenames


def derive_prefix(batch: str) -> str:
    """meme-coins -> mc, market-update -> mu, toccata -> t."""
    return "".join(w[0] for w in batch.split("-") if w) or batch[:2]


def slug_from_filename(stem: str) -> str:
    return NUM_PREFIX.sub("", stem)


def sort_key(p: Path):
    m = NUM_PREFIX.match(p.stem)
    return (int(m.group(1)) if m else 9999, p.stem)


def ffprobe_dims_duration(mp4: Path) -> tuple[int | None, int | None, float | None]:
    """Return (width, height, duration_seconds) via ffprobe, or (None, None, None)."""
    if not shutil.which("ffprobe"):
        return None, None, None
    try:
        out = subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height:format=duration",
             "-of", "json", str(mp4)],
            stderr=subprocess.STDOUT,
        )
        info = json.loads(out)
        st = (info.get("streams") or [{}])[0]
        w = st.get("width")
        h = st.get("height")
        dur = info.get("format", {}).get("duration")
        dur = round(float(dur), 2) if dur is not None else None
        return w, h, dur
    except Exception:
        return None, None, None


def platform_block():
    return OrderedDict([
        ("status", "pending"),
        ("posted_at", None),
        ("url", None),
        ("views", None),
        ("views_captured_at", None),
        ("caption_override", None),
    ])


def build_entry(*, id_: str, batch: str, slug: str, source_livestream: str, video_path: str, duration: float | None, width: int | None, height: int | None,
                title: str, meta: dict[str, Any] | None = None) -> OrderedDict[str, object]:
    meta = meta or {}
    entry: OrderedDict[str, object] = OrderedDict([
        ("id", id_),
        ("batch", batch),
        ("slug", slug),
        ("source_livestream", source_livestream),
        ("source_clip", slug),
        ("video_path", video_path),
        ("thumbnail_path", None),
        ("duration_seconds", duration),
        ("width", width if width is not None else 1080),
        ("height", height if height is not None else 1920),
        ("title", meta.get("title") or title),
        ("hook", meta.get("hook", "")),
        ("caption", meta.get("caption", "")),
        ("tags", list(meta.get("tags", []))),
        ("platforms", OrderedDict([(p, platform_block()) for p in PLATFORMS])),
        ("created_at", dt.datetime.now().replace(microsecond=0).isoformat()),
    ])
    if meta.get("related_longform_url"):
        entry["related_longform_url"] = meta["related_longform_url"]
    return entry


def load_meta(meta_path: Path) -> dict[str, dict[str, Any]]:
    """slug -> judgment fields from publish-meta.json, validated HARD up front.
    Keyed on both raw and number-stripped slugs (same trap as load_titles)."""
    if not meta_path.is_file():
        return {}
    try:
        data = json.loads(meta_path.read_text(encoding="utf-8"))
    except Exception as e:
        raise SystemExit(f"ERROR: publish-meta.json is not valid JSON: {e}")
    out = {}
    for c in data.get("clips", []):
        slug = c.get("slug")
        if not slug:
            raise SystemExit("ERROR: publish-meta.json clip without a slug")
        blob = json.dumps(c, ensure_ascii=False)
        if "—" in blob or "–" in blob:
            raise SystemExit(f"ERROR: em/en dash in publish-meta.json entry {slug!r} "
                             "(persona hard rule) — fix the meta before publishing")
        if "#" in c.get("caption", ""):
            raise SystemExit(f"ERROR: hashtag in publish-meta.json caption for {slug!r} — "
                             "captions are stored HASHTAG-FREE; tags[] is the source of truth")
        if not c.get("hook") or not c.get("caption") or not c.get("tags"):
            raise SystemExit(f"ERROR: publish-meta.json entry {slug!r} missing "
                             "hook/caption/tags (meta entries must be complete)")
        out[slug] = c
        out.setdefault(NUM_PREFIX.sub("", slug), c)
    return out


def load_titles(progress_json: Path) -> dict[str, str]:
    """slug -> title from the batch progress JSON, if it exists.

    Keyed on the NUMBER-STRIPPED slug, and stored under both the raw and stripped forms.
    Why (2026-07-29): clip FOLDERS are conventionally zero-padded (`02-the-pain-stick-through`,
    so they sort correctly in the dashboard) while RENDER filenames are not (`2-the-pain-...`).
    slug_from_filename() strips the prefix off the render side only, so a progress.json written
    with the folder slugs never matched and every short published with a BLANK title. That failure
    was SILENT in a way the documented guard did not catch: the `titles :` line prints
    "progress JSON" whenever the dict is merely non-empty, so it read as a pass while every
    lookup missed. Normalising both sides makes the two conventions interoperate.
    """
    if not progress_json.is_file():
        return {}
    try:
        data = json.loads(progress_json.read_text(encoding="utf-8"))
        out = {}
        for c in data.get("clips", []):
            if "slug" not in c:
                continue
            title = c.get("title", "")
            out[c["slug"]] = title
            out.setdefault(NUM_PREFIX.sub("", c["slug"]), title)
        return out
    except Exception:
        return {}


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Move a finalized shorts batch into the publishing queue.")
    ap.add_argument("batch", help="batch name, e.g. meme-coins (matches <the Remotion repo>/out/<batch>/)")
    ap.add_argument("--date", default=dt.date.today().isoformat(), help="YYYY-MM-DD (default: today)")
    ap.add_argument("--id-prefix", default=None, help="id prefix (default: derived from batch, e.g. mc)")
    ap.add_argument("--out-root", default=str(remotion_dir() / "out"))
    ap.add_argument("--dest-root", default=str(REPO_ROOT / "schedule-tweets" / "shorts"))
    ap.add_argument("--shorts-json", default=str(REPO_ROOT / "schedule-tweets" / "data" / "shorts.json"))
    ap.add_argument("--progress-json", default=None,
                    help="default: video-creation/shorts/<batch>-progress.json")
    ap.add_argument("--meta", default=None,
                    help="publish-meta.json with hook/caption/tags per clip "
                         "(default: video-creation/shorts/<batch>/publish-meta.json if present)")
    ap.add_argument("--only-slugs", default=None,
                    help="comma-separated slugs to stage; everything else in the render folder is "
                         "IGNORED. This is how INCREMENTAL publishing stays safe: a finished mp4 "
                         "on disk is NOT a completion signal (a blocked or superseded render can "
                         "be sitting right next to a good one), so the caller passes the set that "
                         "is actually 7-built with a PASS gate. Omit to stage every mp4 present.")
    ap.add_argument("--dry-run", action="store_true", help="print what would happen; write nothing")
    return ap


def default_progress_json(batch: str) -> Path:
    """Where the batch's titles are when --progress-json names no file."""
    # Canonical location is shorts/<batch>/progress.json (video-creation/CLAUDE.md: "each batch lives
    # in its own folder shorts/<batch>/ and keeps its progress JSON at shorts/<batch>/progress.json").
    # The old flat shorts/<batch>-progress.json is still accepted for legacy batches. Getting this
    # wrong is SILENT: load_titles() returns {} and every short publishes with a BLANK title.
    nested = REPO_ROOT / "video-creation" / "shorts" / batch / "progress.json"
    flat = REPO_ROOT / "video-creation" / "shorts" / f"{batch}-progress.json"
    return nested if nested.is_file() else flat


def find_renders(src_dir: Path) -> list[Path]:
    """Every finished render in the folder, in the order they are staged, or a refusal when there is none."""
    if not src_dir.is_dir():
        raise SystemExit(f"ERROR: render folder not found: {src_dir}")
    # skip _* files: builders park draft proxies (_draft-*.mp4) in the render folder,
    # and a draft that reaches the queue is a publish hazard (2026-08-05 october-bottom)
    mp4s = sorted((p for p in src_dir.glob("*.mp4") if not p.name.startswith("_")),
                  key=sort_key)
    if not mp4s:
        raise SystemExit(f"ERROR: no .mp4 files in {src_dir}")
    return mp4s


def parse_slugs(only_slugs: str) -> set[str]:
    """What --only-slugs names."""
    return {x.strip() for x in only_slugs.split(",") if x.strip()}


def pick_requested(mp4s: list[Path], wanted: set[str]) -> list[Path]:
    """The renders of the wanted slugs, in the order they came."""
    return [p for p in mp4s if slug_from_filename(p.stem) in wanted]


def print_left_out(mp4s: list[Path], wanted: set[str]) -> None:
    """What --only-slugs leaves out: wanted slugs without a render, and renders nobody asked for. `mp4s`: every render."""
    held_back = [p.name for p in mp4s if slug_from_filename(p.stem) not in wanted]
    missing = sorted(wanted - {slug_from_filename(p.stem) for p in mp4s})
    if missing:
        print(f"  NOTE   : {len(missing)} requested slug(s) have no render yet: "
              f"{', '.join(missing)}")
    if held_back:
        print(f"  HELD   : {len(held_back)} render(s) present but NOT staged "
              f"(not in --only-slugs): {', '.join(held_back)}")


def print_header(*, batch: str, date: str, prefix: str, src_dir: Path, dest_dir: Path, shorts_json: Path,
                 has_titles: bool, meta_path: Path, has_meta: bool, found: int) -> None:
    print(f"Batch '{batch}'  date {date}  prefix '{prefix}'")
    print(f"  source : {src_dir}")
    print(f"  dest   : {dest_dir}")
    print(f"  queue  : {shorts_json}")
    print(f"  titles : {'progress JSON' if has_titles else 'none found — title will be blank'}")
    print(f"  meta   : {meta_path.name if has_meta else 'none — hook/caption/tags left blank'}")
    print(f"  found  : {found} mp4(s)\n")


def copy_render(mp4: Path, dest_file: Path, video_path: str, *, dry_run: bool) -> bool:
    """The MP4 into the queue folder, unless one is there. True when it was copied. `video_path`: the queue's name for it."""
    if dest_file.exists():
        print(f"  copy SKIP (exists): {mp4.name}")
    elif dry_run:
        print(f"  copy [dry-run]    : {mp4.name} -> {video_path}")
    else:
        shutil.copy2(mp4, dest_file)
        print(f"  copied            : {mp4.name} -> {video_path}")
        return True
    return False


def add_entry(entry: OrderedDict[str, Any], shorts: list[OrderedDict[str, Any]], existing_ids: set[str], *,
              dry_run: bool) -> None:
    """The entry into the queue's list and its id into the ids. A dry run only says what it would add."""
    id_, dur = entry["id"], entry["duration_seconds"]
    if dry_run:
        print(f"  entry [dry-run]   : {id_}  (title={entry['title']!r}, dur={dur})\n")
    else:
        shorts.append(entry)
        existing_ids.add(id_)
        print(f"  entry ADDED       : {id_}  (title={entry['title']!r}, dur={dur})\n")


def print_summary(*, added: int, skipped: int, copied: int, queued: int, has_meta: bool, dry_run: bool) -> None:
    """The closing lines: what was done, and what Mike does next when there are new entries."""
    verb = "would add" if dry_run else "added"
    print(f"Done. {verb} {added}, skipped {skipped} existing, copied {copied} file(s). "
          f"shorts.json has {queued} entries.")
    if added and not dry_run:
        if has_meta:
            print("\nNEXT: entries were filled from publish-meta.json; run "
                  "`python scripts/persona-lint.py` before posting.")
        else:
            print("\nNEXT: fill in hook / caption / tags for the new stub entries in shorts.json")
            print("  -> Write them in Mike's PERSONA VOICE: read persona/persona.json first")
            print("     (no em dashes, cashtags, hashtags on their own line, etc.).")
            print("  -> Then run `python scripts/persona-lint.py` to catch any AI-tells before posting.")


def main():
    args = build_parser().parse_args()

    batch = args.batch
    date = args.date
    date_compact = date.replace("-", "")
    prefix = args.id_prefix or derive_prefix(batch)
    source_livestream = f"{batch}-{date}"

    src_dir = Path(args.out_root) / batch
    dest_dir = Path(args.dest_root) / f"{batch}-{date}"
    shorts_json = Path(args.shorts_json)
    progress_json = Path(args.progress_json) if args.progress_json else default_progress_json(batch)

    mp4s = find_renders(src_dir)
    if args.only_slugs:
        wanted = parse_slugs(args.only_slugs)
        requested = pick_requested(mp4s, wanted)
        if not requested:
            raise SystemExit(
                f"ERROR: --only-slugs matched no render in {src_dir}; "
                f"wanted: {sorted(wanted)}")
        print_left_out(mp4s, wanted)
        mp4s = requested

    titles = load_titles(progress_json)
    meta_path = Path(args.meta) if args.meta else (
        REPO_ROOT / "video-creation" / "shorts" / batch / "publish-meta.json")
    meta = load_meta(meta_path)

    data = json.loads(shorts_json.read_text(encoding="utf-8"), object_pairs_hook=OrderedDict)
    existing_ids = {s["id"] for s in data["shorts"]}

    print_header(batch=batch, date=date, prefix=prefix, src_dir=src_dir, dest_dir=dest_dir, shorts_json=shorts_json,
                 has_titles=bool(titles), meta_path=meta_path, has_meta=bool(meta), found=len(mp4s))

    if not args.dry_run:
        dest_dir.mkdir(parents=True, exist_ok=True)

    added = 0
    skipped = 0
    copied = 0
    for mp4 in mp4s:
        slug = slug_from_filename(mp4.stem)
        id_ = f"{prefix}-{date_compact}-{slug}"
        video_path = f"shorts/{batch}-{date}/{mp4.name}"

        # 1. copy the MP4 into the queue folder
        copied += copy_render(mp4, dest_dir / mp4.name, video_path, dry_run=args.dry_run)

        # 2. append the stub entry
        if id_ in existing_ids:
            print(f"  entry SKIP (present): {id_}\n")
            skipped += 1
            continue
        w, h, dur = ffprobe_dims_duration(mp4)
        entry = build_entry(
            id_=id_, batch=batch, slug=slug, source_livestream=source_livestream,
            video_path=video_path, duration=dur, width=w, height=h,
            title=titles.get(slug, ""), meta=meta.get(slug),
        )
        add_entry(entry, data["shorts"], existing_ids, dry_run=args.dry_run)
        added += 1

    if not args.dry_run and added:
        shorts_json.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print_summary(added=added, skipped=skipped, copied=copied, queued=len(data["shorts"]), has_meta=bool(meta),
                  dry_run=args.dry_run)


if __name__ == "__main__":
    main()
