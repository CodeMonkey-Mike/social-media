"""effects_catalog.py: the EFFECTS library's one tool (video-creation/skills/effects-library/effects-library.md).

  python video-creation/skills/effects-library/scripts/effects_catalog.py check            # EFFECTS-CATALOG PASS|FAIL
  python video-creation/skills/effects-library/scripts/effects_catalog.py report [--theme kinetic-text-2023] [--grep text]
  python video-creation/skills/effects-library/scripts/effects_catalog.py engines          # which devices have a Remotion engine

`check` proves, from disk, that every device in assets/effects/library.json is USABLE:
  - every sound id it names (sound[].id, sound_by_meaning[].id, the text_swap / punch / variant sub-rows) exists in the
    SFX catalog index (assets/sfx/library.json -> index), so the edit plan can name it and the mixer can find the file;
  - every asset path it names (assets{}, the theme's textures{} / graphics{}) exists on disk;
  - every theme's `devices` list names real devices and every device belongs to exactly one theme;
  - every music id a theme names (`music.tracks[].id`, `music.options[].id`) exists in the music catalog
    (assets/music/library.json), so the browse dashboard can play it and a music plan can name it; an option's `like`
    is one of the theme's own beds, and a `file` a row names is a file of that track in the catalog;
  - every look a theme keeps (`looks[]`) has its look.md, its pictures and each picture's .html source (effects_looks.py);
  - a device that names an `engine` has that file under the Remotion repo's src/effects/ (a device without one is reported as
    "no engine yet", which is allowed: the comp-builder builds it to the row's numbers); a row marked
    `house_rule_conflict` is DOCUMENTATION ONLY (it records what a source did against a house rule) and must name no engine.
A row still marked PENDING (motion numbers not read from the source project yet) is listed, not failed.
"""
import argparse
import io
import json
import re
import sys
from pathlib import Path
from typing import Any

if isinstance(sys.stdout, io.TextIOWrapper):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
VC = REPO / "video-creation"
EFFECTS = VC / "assets" / "effects"
LIB = EFFECTS / "library.json"
SFX_INDEX = VC / "assets" / "sfx" / "library.json"
MUSIC_INDEX = VC / "assets" / "music" / "library.json"
sys.path.append(str(REPO / "scripts"))
sys.path.insert(0, str(HERE))
from sibling_repos import remotion_dir  # noqa: E402
from effects_looks import look_fails, looks_line  # noqa: E402
ENGINES = remotion_dir() / "src" / "effects"   # the Remotion repo, beside this one since 2026-12-09


def load(p: Path) -> dict[str, Any]:
    return json.loads(p.read_text(encoding="utf-8"))


def sound_ids(row: Any) -> set[str]:
    """Every `id` under a device row's sound fields, recursively (sound, sound_by_meaning, sub-variants)."""
    out: set[str] = set()

    def walk(x: Any) -> None:
        if isinstance(x, dict):
            if "id" in x and isinstance(x["id"], str) and ("when" in x or "meaning" in x):
                out.add(x["id"])
            for k, v in x.items():
                if k == "sound" and isinstance(v, str):
                    # "punch-1-2023 ON the first frame" style one-liners in sub-variants
                    out.add(v.split()[0])
                else:
                    walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(row)
    return out


def asset_paths(row: dict[str, Any]) -> list[str]:
    out: list[str] = []
    for v in (row.get("assets") or {}).values():
        if isinstance(v, str):
            out.append(v.split(" (")[0].strip())
    return out


def music_rows(theme: dict[str, Any], key: str) -> list[dict[str, Any]]:
    """A theme's music rows under `key`: "tracks" (the beds its source video used) or "options" (beds offered beside them)."""
    music = theme.get("music")
    rows = music.get(key) if isinstance(music, dict) else None
    return [t for t in rows or [] if isinstance(t, dict)]


def music_named(theme: dict[str, Any]) -> list[str]:
    """The music catalog ids a theme row names (`music.tracks[].id`, then `music.options[].id`), in its order."""
    return [str(t.get("id")) for key in ("tracks", "options") for t in music_rows(theme, key)]


def music_catalog() -> dict[str, dict[str, Any]]:
    """The music catalog's rows by id (empty when the catalog file is not there: then every named id fails)."""
    if not MUSIC_INDEX.is_file():
        return {}
    return {str(r["id"]): r for r in load(MUSIC_INDEX).get("tracks", []) if isinstance(r, dict) and r.get("id")}


def music_known() -> set[str]:
    """Every id of the music catalog."""
    return set(music_catalog())


def track_files(row: dict[str, Any]) -> set[str]:
    """Every file name the music catalog holds for one track: its first file and its section cuts."""
    sections = row.get("sections")
    if isinstance(sections, str):                      # some rows keep the list as JSON text
        sections = json.loads(sections) if sections.startswith("[") else []
    names = {str(s.get("file")) for s in sections or [] if isinstance(s, dict) and s.get("file")}
    return names | {str(row.get("primary_file"))}


def music_fails(themes: dict[str, Any], known: set[str]) -> list[str]:
    """One line for every music id a theme names that the music catalog does not hold."""
    return [f"theme {tid}: music id {mid!r} is not in the music catalog (assets/music/library.json)"
            for tid, t in themes.items() for mid in music_named(t) if mid not in known]


def option_fails(themes: dict[str, Any], catalog: dict[str, dict[str, Any]]) -> list[str]:
    """What is wrong with a theme's music rows beyond their ids: an option whose `like` is not one of the theme's own
    beds, and a `file` that is not a file of its track in the music catalog."""
    out: list[str] = []
    for tid, t in themes.items():
        beds = {str(b.get("id")) for b in music_rows(t, "tracks")}
        for row in music_rows(t, "tracks") + music_rows(t, "options"):
            mid, like, file = str(row.get("id")), row.get("like"), row.get("file")
            if like is not None and like not in beds:
                out.append(f"theme {tid}: option {mid!r} is `like` {like!r}, which is not one of the theme's own beds")
            if file and mid in catalog and file not in track_files(catalog[mid]):
                out.append(f"theme {tid}: music id {mid!r} names the file {file!r}, which the music catalog does not list for it")
    return out


def print_kept(theme: dict[str, Any]) -> None:
    """The report's lines for what a theme keeps beside its devices: its music, then its looks (nothing when it has none)."""
    print_music(theme)
    if looks_line(theme):
        print(looks_line(theme))


def print_music(theme: dict[str, Any]) -> None:
    """The report's music line for a theme (nothing when it names none)."""
    ids = music_named(theme)
    if ids:
        print(f"   music: {', '.join(ids)}")


def check(lib: dict[str, Any]) -> int:
    fails: list[str] = []
    warns: list[str] = []
    sfx = load(SFX_INDEX)
    known = {r["id"] for r in sfx.get("index", [])}
    devices = {k: v for k, v in lib["devices"].items() if not k.startswith("$")}
    themes = {k: v for k, v in lib["themes"].items() if not k.startswith("$")}
    owner: dict[str, list[str]] = {}
    for tid, t in themes.items():
        for did in t.get("devices", []):
            if did not in devices:
                fails.append(f"theme {tid} names unknown device {did}")
            owner.setdefault(did, []).append(tid)
        for role, rel in {**(t.get("textures") or {}), **(t.get("graphics") or {})}.items():
            p = EFFECTS / rel.split(" (")[0].strip()
            if not p.exists():
                fails.append(f"theme {tid} {role}: missing on disk {p.relative_to(REPO).as_posix()}")
    fails += music_fails(themes, music_known()) + option_fails(themes, music_catalog()) + look_fails(themes, EFFECTS)
    for did, row in devices.items():
        if did not in owner:
            fails.append(f"device {did} belongs to no theme")
        elif len(owner[did]) > 1:
            fails.append(f"device {did} belongs to {len(owner[did])} themes {owner[did]}")
        for sid in sorted(sound_ids(row)):
            if sid not in known:
                fails.append(f"device {did}: sound id {sid!r} is not in the SFX catalog index")
        for rel in asset_paths(row):
            p = EFFECTS / rel
            if not p.exists():
                fails.append(f"device {did}: asset missing on disk {p.relative_to(REPO).as_posix()}")
        eng = row.get("engine")
        if row.get("house_rule_conflict"):
            if eng:
                fails.append(f"device {did}: marked house_rule_conflict (documentation only) but names an engine {eng}")
            else:
                warns.append(f"device {did}: DOCUMENTATION ONLY (house_rule_conflict): no engine by design, never built")
        elif eng:
            if not (ENGINES / eng).is_file():
                fails.append(f"device {did}: engine {eng} missing under remotion/src/effects/")
        else:
            warns.append(f"device {did}: no engine yet (the comp-builder builds it to the row's numbers)")
        if "PENDING" in json.dumps(row):
            warns.append(f"device {did}: PENDING motion numbers (not read from the source project yet)")
    for w in warns:
        print("WARN", w)
    for f in fails:
        print("FAIL", f)
    print(f"EFFECTS-CATALOG {'FAIL' if fails else 'PASS'} devices={len(devices)} themes={len(themes)} fails={len(fails)} warns={len(warns)}")
    return 1 if fails else 0


def report(lib: dict[str, Any], theme: str | None, grep: str | None) -> None:
    devices = {k: v for k, v in lib["devices"].items() if not k.startswith("$")}
    themes = {k: v for k, v in lib["themes"].items() if not k.startswith("$")}
    for tid, t in themes.items():
        if theme and tid != theme:
            continue
        print(f"== THEME {tid}: {t.get('name', '')}")
        print(f"   rule: {t.get('rule', '')}")
        print_kept(t)
        for did in t.get("devices", []):
            row = devices.get(did, {})
            blob = json.dumps(row, ensure_ascii=False)
            if grep and not re.search(grep, blob, re.I):
                continue
            snds = ", ".join(sorted(sound_ids(row))) or "-"
            pend = " [PENDING numbers]" if "PENDING" in blob else ""
            eng = f" engine={row['engine']}" if row.get("engine") else (" [DOCUMENTATION ONLY: house rule conflict, never built]" if row.get("house_rule_conflict") else " (no engine yet)")
            print(f"-- {did}: {row.get('name', '')}{pend}{eng}")
            print(f"   trigger: {row.get('trigger', '')}")
            print(f"   sounds: {snds}")


def engines(lib: dict[str, Any]) -> None:
    for did, row in lib["devices"].items():
        if did.startswith("$"):
            continue
        eng = row.get("engine")
        state = "OK" if eng and (ENGINES / eng).is_file() else ("MISSING FILE" if eng else ("doc-only (house rule)" if row.get("house_rule_conflict") else "none"))
        print(f"{did:26s} {eng or '-':50s} {state}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    r = sub.add_parser("report")
    r.add_argument("--theme")
    r.add_argument("--grep")
    sub.add_parser("engines")
    a = ap.parse_args()
    lib = load(LIB)
    if a.cmd == "check":
        sys.exit(check(lib))
    if a.cmd == "report":
        report(lib, a.theme, a.grep)
    if a.cmd == "engines":
        engines(lib)


if __name__ == "__main__":
    main()
