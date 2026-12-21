#!/usr/bin/env python
"""
generate_reply_images.py: generate the images for queued image replies.

Reads data/replies_to_post.json, finds the entries with an image_prompt but no image_path, builds a gen_batch
items list (reference image = the style's exemplar from example-images/library.json), runs the ONE ChatGPT
image engine (gen_batch.py --fresh, from the chatgpt-image plugin in claude-toolkit; never gpt_image_2 via
Higgsfield), then writes each
generated file's absolute path back into the queue entry as image_path.

Usage (from x-reply-guy/):
  python scripts/generate_reply_images.py            # generate + record image_path
  python scripts/generate_reply_images.py --dry-run  # show what would generate, touch nothing

After a run: QA EVERY generated image (open it, read every word) BEFORE python scripts/post_replies.py. A misspelled
image is worse than no image.

Only one ChatGPT automation may run at a time: the chatgpt-profile Chrome is single-user. If another session
is generating, this run fails loudly at launch ("existing browser session"); wait and run it again.

Python port of generate_reply_images.js (2026-12-05): the same items list, the same generator command and the
same queue write. Two things differ on purpose. An unknown flag stops the run (the JS ignored it, so a mistyped
--dry-run generated for real). And the queue is turned into bytes before the file is opened, so a value that
cannot be written never leaves an emptied queue behind.
"""
import argparse
import hashlib
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

from reply_types import GenItem

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
if isinstance(sys.stderr, io.TextIOWrapper):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent  # x-reply-guy/ (the scripts live in x-reply-guy/scripts/)
QUEUE = ROOT / "data" / "replies_to_post.json"
LIB = ROOT / "example-images" / "library.json"
EXEMPLARS = ROOT / "example-images"
OUTDIR = ROOT / "data" / "reply-images"
sys.path.append(str(ROOT.parent / "scripts"))  # the repo's scripts/ (sibling_repos)
from sibling_repos import chatgpt_image_dir  # noqa: E402  gen_batch.py: the chatgpt-image plugin (claude-toolkit)
PREFIX = "reply"

# re.ASCII keeps \b and the case folding the way the JS regexes had them.
KASPA_RE = re.compile(r"kaspa|\bkas\b", re.IGNORECASE | re.ASCII)
BACKWARDS_K_RE = re.compile(r"backwards[- ]?K|mirrored", re.IGNORECASE | re.ASCII)
LONE_SURROGATE_RE = re.compile("[\ud800-\udfff]")

KASPA_LOGO_NOTE = (" Any Kaspa logo shown must be the backwards-K (a mirrored capital K) in glowing "
                   "greenish-cyan teal.")
STYLE_ONLY_NOTE = (" IMPORTANT: the reference image is for artistic style only (medium, composition, texture). "
                   "Do not copy its logos, coin symbols, tickers, brand names or any of its text content. "
                   "No Kaspa branding, no K logos, no cryptocurrency names beyond what this prompt specifies.")


def awaiting(entry: dict[str, Any]) -> bool:
    """An image reply that still needs its image: image_prompt set, image_path empty."""
    return bool((entry.get("image_prompt") or "").strip()) and not (entry.get("image_path") or "").strip()


def slug_of(entry: dict[str, Any]) -> str:
    return entry.get("image_style") or "freestyle"


def id_for(url: str) -> str:
    return hashlib.md5(url.encode("utf-8")).hexdigest()[:8]


def out_path(entry: dict[str, Any]) -> Path:
    """Where gen_batch.py saves this entry's image: <outdir>/<prefix>-<image_id>-<slug>.png."""
    return OUTDIR / f"{PREFIX}-{id_for(entry['tweet_url'])}-{slug_of(entry)}.png"


def write_json(path: Path, obj: object, trailing_newline: bool) -> None:
    """Two-space JSON in UTF-8 with LF line ends and emoji left as they are (what the JS wrote). The text is
    encoded BEFORE the file is opened; half of a broken emoji is written as an escape, as JSON.stringify does."""
    text = json.dumps(obj, indent=2, ensure_ascii=False)
    text = LONE_SURROGATE_RE.sub(lambda m: "\\u%04x" % ord(m.group()), text)
    path.write_bytes((text + ("\n" if trailing_newline else "")).encode("utf-8"))


def build_items(todo: list[dict[str, Any]], by_slug: dict[str, dict[str, Any]]) -> list[GenItem]:
    items: list[GenItem] = []
    for e in todo:
        slug = slug_of(e)
        style = by_slug.get(slug)
        if e.get("image_style") and not style:
            print(f'WARN: unknown image_style "{e["image_style"]}" for {e.get("author")} '
                  "— generating without a reference image.")
        item: GenItem = {"image_id": id_for(e["tweet_url"]), "slug": slug, "prompt": e["image_prompt"]}
        if style:
            item["ref"] = os.path.normpath(os.path.join(EXEMPLARS, style["file"]))
            # The Kaspa logo K is a BACKWARDS (mirrored) K: describe it in words for scene images; never attach
            # the standalone logo file as a second ref (persona.json: the model can reproduce the coin
            # full-frame and discard the scene). Skip the note when the drafted prompt already covers it. Only
            # when the reply's take is actually about Kaspa: exemplars are STYLE references only, so their
            # Kaspa theming is never carried into an unrelated tweet's image (Mike, 2026-07-07).
            if (style.get("needs_logo_ref") and KASPA_RE.search(item["prompt"])
                    and not BACKWARDS_K_RE.search(item["prompt"])):
                item["prompt"] += KASPA_LOGO_NOTE
            # Anti-leak guard: many exemplars are Kaspa-branded, and the model copies their logos and text into
            # unrelated replies (caught 2026-07-07: a KASPA GREMLIN card for a Solana account, a Kaspa front
            # page for a Bitcoin-reserve tweet). Every non-Kaspa reply spells out that the ref is style-only.
            if not KASPA_RE.search(e["image_prompt"]):
                item["prompt"] += STYLE_ONLY_NOTE
        items.append(item)
    return items


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate the images for queued image replies.")
    ap.add_argument("--dry-run", action="store_true", help="show what would generate, touch nothing")
    args = ap.parse_args()

    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    lib = json.loads(LIB.read_text(encoding="utf-8"))
    by_slug = {s["slug"]: s for s in lib["styles"]}

    todo = [e for e in queue if awaiting(e)]
    if not todo:
        print("No queued image replies awaiting generation (image_prompt set, image_path empty).")
        return 0

    items = build_items(todo, by_slug)
    print(f"{len(items)} image repl{'y' if len(items) == 1 else 'ies'} to generate -> {OUTDIR}")
    for it in items:
        print(f"  {it['image_id']}  {it['slug']}\n    {it['prompt'][:110]}...")
    if args.dry_run:
        print("\n[DRY RUN] nothing generated, queue untouched.")
        return 0

    OUTDIR.mkdir(parents=True, exist_ok=True)
    list_path = OUTDIR / "_batch-items.json"
    write_json(list_path, items, trailing_newline=False)

    # --fresh = one brand-new chat for the whole list; gen_batch.py saves each image as
    # <outdir>/<prefix>-<image_id>-<slug>.png, the name out_path() reads back below.
    cmd = [sys.executable, "-u", str(chatgpt_image_dir() / "gen_batch.py"), "--list", str(list_path), "--prefix", PREFIX,
           "--outdir", str(OUTDIR), "--purpose", "reply-images", "--fresh"]
    sys.stdout.flush()
    try:
        code = subprocess.run(cmd, cwd=ROOT.parent).returncode
    except OSError as err:
        code = None
        print(f"\ncould not start python ({err}) — nothing generated.", file=sys.stderr)
    if code not in (None, 0):
        print(f"\ngen_batch.py exited with {code} — recording whatever finished.", file=sys.stderr)

    # Read the queue again (the run takes minutes) and record the generated files.
    fresh = json.loads(QUEUE.read_text(encoding="utf-8"))
    recorded, missing = 0, []
    for e in fresh:
        if not awaiting(e):
            continue
        out = out_path(e)
        if out.exists():
            e["image_path"] = str(out)
            recorded += 1
        else:
            missing.append(f"{e.get('author')} ({slug_of(e)})")
    write_json(QUEUE, fresh, trailing_newline=True)

    print(f"\n{recorded}/{len(todo)} image_path recorded in replies_to_post.json.")
    if missing:
        print(f"Still missing (re-run to retry): {', '.join(missing)}")
    print("\nNEXT: QA every image in data/reply-images/ (read every word), then:")
    print("  python scripts/post_replies.py --dry-run   # attaches + screenshots, does not post")
    print("  python scripts/post_replies.py             # posts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
