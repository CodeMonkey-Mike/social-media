"""Tests for recapture_rumble_url.py's write-back into shorts.json, now shorts_queue.record_rumble_url (order D1-8,
ticket T11, 2026-12-21), on a made-up shorts.json in a temp folder.

The script is never imported and its main never called (importing it reads sys.argv; running it opens Chrome). Its
write-back STEP, the statements after the liveness loop in main's try block, is lifted from its source with ast and
run with stand-ins: the temp shorts.json, a made-up id, URL and liveness, and no browser name in its namespace. So the
same test runs master's block on master and the fixed step after the fix.

Run: python -m pytest -q -p no:cacheprovider schedule-tweets/scripts/lib/test_shorts_queue.py
"""
import ast
import io
import json
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any

SCRIPT = Path(__file__).resolve().parent.parent / "recapture_rumble_url.py"
SHORT_ID = "p-20261221-demo"
URL = "https://rumble.com/shorts/vDEMO1"
NO_BROWSER = {"browser", "page", "p", "sync_playwright"}
ROWS: list[dict[str, Any]] = [   # the short's rumble row before the write-back: parsed queue JSON, any shape
    {"status": "posted_unverified", "posted_at": "2026-12-20T10:00:00.000Z", "url": None, "views": None,
     "error": "Upload submitted but short not found on /account/content within retry window"},
    {"status": "posted_unverified", "url": "https://rumble.com/shorts/vOLD", "caption_override": None},
]


def made_up_queue(folder: Path, rumble: dict[str, Any] | None) -> Path:
    """A shorts.json with another short, and ours when `rumble` is given (None = ours was removed)."""
    shorts: list[dict[str, Any]] = [{"id": "p-other", "title": "Other", "platforms": {
        "rumble": {"status": "posted", "url": "https://rumble.com/shorts/vOTHER"}}}]
    if rumble is not None:
        shorts.insert(0, {"id": SHORT_ID, "title": "Demo — ünïcode 🚀", "caption": "Words $KAS",
                          "platforms": {"x": {"status": "posted"}, "rumble": dict(rumble)}})
    path = folder / "shorts.json"
    path.write_text(json.dumps({"shorts": shorts}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def is_helper(node: ast.stmt) -> bool:
    """A module-level def other than main, or the PLATFORM constant: what the step may use from the script."""
    if isinstance(node, ast.FunctionDef):
        return node.name != "main"
    return isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "PLATFORM"


def lib_imports(main: ast.FunctionDef) -> list[ast.stmt]:
    return [n for n in main.body if isinstance(n, ast.ImportFrom) and not (n.module or "").startswith("playwright")]


def after_liveness(main: ast.FunctionDef) -> list[ast.stmt]:
    """The statements after the last loop of main's try block (the liveness check): the write-back step."""
    with_block = next(n for n in main.body if isinstance(n, ast.With))
    try_block = next(n for n in with_block.body if isinstance(n, ast.Try))
    after = max(i for i, st in enumerate(try_block.body) if isinstance(st, ast.For)) + 1
    return try_block.body[after:]


def write_back_step() -> ast.Module:
    """The script's module-level helpers, main's lib imports, and its write-back step, ready to run."""
    tree = ast.parse(SCRIPT.read_text(encoding="utf-8"), filename=str(SCRIPT))
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    step = after_liveness(main)
    used = {n.id for st in step for n in ast.walk(st) if isinstance(n, ast.Name)}
    assert not used & NO_BROWSER, f"the write-back step uses the browser: {used & NO_BROWSER}"
    return ast.Module(body=[*(n for n in tree.body if is_helper(n)), *lib_imports(main), *step], type_ignores=[])


def run_step(shorts_json: Path, live: bool) -> tuple[str | int | None, str, str]:
    """(exit code, or None when it didn't exit; stdout; stderr) of the script's write-back step."""
    namespace: dict[str, object] = {"__name__": "write_back_step", "json": json, "sys": sys,
                                    "SHORTS_JSON": shorts_json, "short_id": SHORT_ID, "short_url": URL, "live": live}
    out, err = io.StringIO(), io.StringIO()
    code: str | int | None = None
    with redirect_stdout(out), redirect_stderr(err):
        try:
            exec(compile(write_back_step(), str(SCRIPT), "exec"), namespace)
        except SystemExit as stop:
            code = stop.code
    return code, out.getvalue(), err.getvalue()


def masters_write_back(shorts_json: Path, live: bool) -> str:
    """master's block (recapture_rumble_url.py:149-164 on 21199db4), the names aside; returns what it printed."""
    out = io.StringIO()
    with redirect_stdout(out):
        data2 = json.loads(shorts_json.read_text(encoding="utf-8"))
        shorts_list2 = data2.get("shorts") or data2
        short2 = next((s for s in shorts_list2 if s.get("id") == SHORT_ID), None)
        assert short2 is not None
        short2["platforms"]["rumble"]["url"] = URL
        short2["platforms"]["rumble"]["status"] = "posted" if live else "posted_unverified"
        if live:
            short2["platforms"]["rumble"].pop("error", None)
        else:
            short2["platforms"]["rumble"]["error"] = (
                "URL captured from /account/content but public page not confirmed live "
                "in window: re-check the URL manually.")
        shorts_json.write_text(json.dumps(data2, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        status = short2["platforms"]["rumble"]["status"]
        print(f"Updated shorts.json: {SHORT_ID} -> {URL} ({status})")
        print(f"POST OK platform=rumble url={URL} status={status}", flush=True)
    return out.getvalue()


def test_a_short_gone_from_shorts_json_is_said_plainly_and_nothing_is_written(tmp_path: Path) -> None:
    path = made_up_queue(tmp_path, None)
    before = path.read_bytes()
    code, out, err = run_step(path, live=True)
    assert path.read_bytes() == before
    assert code == 2
    assert SHORT_ID in err and URL in err, err
    assert out.strip().splitlines()[-1].startswith("POST FAIL platform=rumble reason="), out


def test_a_short_still_there_is_written_as_masters_block_wrote_it(tmp_path: Path) -> None:
    for i, row in enumerate(ROWS):
        for live in (True, False):
            ours, masters = tmp_path / f"ours-{i}-{live}", tmp_path / f"masters-{i}-{live}"
            ours.mkdir()
            masters.mkdir()
            code, out, err = run_step(made_up_queue(ours, row), live)
            printed = masters_write_back(made_up_queue(masters, row), live)
            assert (code, err) == (None, "")
            assert out == printed
            assert (ours / "shorts.json").read_bytes() == (masters / "shorts.json").read_bytes(), (row, live)


def test_record_rumble_url_returns_the_status_it_wrote(tmp_path: Path) -> None:
    from shorts_queue import record_rumble_url
    for live, status in ((True, "posted"), (False, "posted_unverified")):
        path = made_up_queue(tmp_path, ROWS[0])
        with redirect_stdout(io.StringIO()):
            assert record_rumble_url(path, SHORT_ID, URL, live) == status
        rumble = json.loads(path.read_text(encoding="utf-8"))["shorts"][0]["platforms"]["rumble"]
        assert (rumble["url"], rumble["status"], "error" in rumble) == (URL, status, not live)


def test_record_rumble_url_writes_nothing_for_a_short_gone(tmp_path: Path) -> None:
    from shorts_queue import record_rumble_url
    path = made_up_queue(tmp_path, None)
    before = path.read_bytes()
    err = io.StringIO()
    with redirect_stderr(err), redirect_stdout(io.StringIO()):
        assert record_rumble_url(path, SHORT_ID, URL, False) is None
    assert path.read_bytes() == before
    assert SHORT_ID in err.getvalue() and URL in err.getvalue()
