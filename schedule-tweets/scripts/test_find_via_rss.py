"""post_yt_short_api.find_via_rss with no attempts gives a clear ValueError, and fetches nothing (order D1-8, ticket
T11, 2026-12-21).

The poster is never imported: its top level does more than imports and definitions (it reconfigures stdout and stderr
and edits sys.path). Only find_via_rss is lifted from its source with ast and run with stand-ins, and every name it
could reach out with (_fetch, time.sleep, norm, _hit) fails the test if it is ever called.

Run: python -m pytest -q -p no:cacheprovider schedule-tweets/scripts/test_find_via_rss.py
"""
import ast
import html
import re
from pathlib import Path

POSTER = Path(__file__).resolve().parent / "post_yt_short_api.py"


def never(*args: object, **kwargs: object) -> object:
    raise AssertionError(f"find_via_rss reached out with no attempts to make: {args} {kwargs}")


class NoSleep:
    sleep = staticmethod(never)


def find_via_rss() -> object:
    """The poster's find_via_rss, defined from its own source among stand-ins."""
    tree = ast.parse(POSTER.read_text(encoding="utf-8"), filename=str(POSTER))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "find_via_rss")
    namespace: dict[str, object] = {"__name__": "find_via_rss_test", "re": re, "_html": html, "Hit": dict,
                                    "_fetch": never, "norm": never, "_hit": never, "time": NoSleep()}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(POSTER), "exec"), namespace)
    return namespace["find_via_rss"]


def test_no_attempts_is_a_clear_value_error() -> None:
    fn = find_via_rss()
    assert callable(fn)
    for attempts in (0, -1):
        try:
            fn("UCdemo", "a made-up title", attempts=attempts)
        except ValueError as e:
            assert "find_via_rss" in str(e) and str(attempts) in str(e), str(e)
        else:
            raise AssertionError(f"find_via_rss(attempts={attempts}) raised nothing")
