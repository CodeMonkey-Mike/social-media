"""transition_library.py: says which transitions our library has, by their ids."""
import json

import common as C

TRANSITION_LIB = C.REPO_ROOT / "video-creation" / "assets" / "transitions" / "library.json"


def library_ids() -> set[str]:
    """The ids as the library writes them, without the `lib:` a plan puts before one."""
    raw = json.loads(TRANSITION_LIB.read_text(encoding="utf-8"))
    rows = raw if isinstance(raw, list) else (raw.get("rows") or raw.get("transitions") or next(iter(raw.values())))
    return {r["id"] for r in rows if isinstance(r, dict) and r.get("id")}
