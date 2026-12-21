"""The six short posters stop on a short with no caption text BEFORE they post or write the queue (order D1-8, ticket
T11, 2026-12-21).

Read from each poster's SOURCE with ast, never imported and never run: importing a poster can start Chrome, and no
test runs one. Each poster's `main` must call strip_hashtags.caption_or_stop (the clean stop, tested on its own in
lib/test_strip_hashtags.py) in place of build_caption, naming the short by its id and title, and that call must come
before the short is marked "posting", before the queue is written and before the browser starts.

Run: python -m pytest -q -p no:cacheprovider schedule-tweets/scripts/test_poster_caption_stop.py
"""
import ast
from pathlib import Path

HERE = Path(__file__).resolve().parent
POSTERS = ("post_rumble_short.py", "post_fb_short.py", "post_bitchute_short.py", "post_x_short.py",
           "post_ig_reel.py", "post_tiktok_short.py")
HELPER = "caption_or_stop"
BROWSER = {"sync_playwright", "start_chrome", "launch_persistent_context", "connect_over_cdp"}


def main_of(tree: ast.Module) -> ast.FunctionDef:
    return next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")


def calls_to(node: ast.AST, name: str) -> list[ast.Call]:
    return [c for c in ast.walk(node) if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == name]


def ends_in_exit(block: list[ast.stmt]) -> bool:
    last = block[-1] if block else None
    return (isinstance(last, ast.Expr) and isinstance(last.value, ast.Call)
            and isinstance(last.value.func, ast.Attribute) and last.value.func.attr == "exit")


def guarded(fn: ast.FunctionDef) -> set[int]:
    """Every node inside one of main's top-level `if` blocks that ends in sys.exit: a run that goes in stops there.
    BitChute's 1 MB check is one (it marks the short skip, saves and stops, before the caption, as on master)."""
    guards = [st for st in fn.body if isinstance(st, ast.If) and not st.orelse and ends_in_exit(st.body)]
    return {id(n) for g in guards for n in ast.walk(g)}


def is_queue_write(call: ast.Call) -> bool:
    f = call.func
    return ((isinstance(f, ast.Name) and f.id == "save")
            or (isinstance(f, ast.Attribute) and f.attr == "write_text"
                and isinstance(f.value, ast.Name) and f.value.id == "SHORTS_JSON"))


def posting_marks(fn: ast.FunctionDef) -> list[int]:
    return sorted(n.lineno for n in ast.walk(fn)
                  if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant) and n.value.value == "posting")


def queue_writes(fn: ast.FunctionDef) -> list[int]:
    inside = guarded(fn)
    return sorted(n.lineno for n in ast.walk(fn)
                  if isinstance(n, ast.Call) and id(n) not in inside and is_queue_write(n))


def browser_starts(fn: ast.FunctionDef) -> list[int]:
    return sorted(n.lineno for n in ast.walk(fn)
                  if (isinstance(n, ast.Name) and n.id in BROWSER) or (isinstance(n, ast.Attribute) and n.attr in BROWSER))


def first_lines(fn: ast.FunctionDef) -> dict[str, list[int]]:
    """Where main marks the short posting, writes the queue (outside the exit guards) and starts the browser."""
    return {"marks the short posting": posting_marks(fn), "writes the queue": queue_writes(fn),
            "starts the browser": browser_starts(fn)}


def wiring_problems(name: str) -> list[str]:
    tree = ast.parse((HERE / name).read_text(encoding="utf-8"), filename=name)
    fn = main_of(tree)
    problems = [f"{name}: a direct build_caption call is left at line {c.lineno}"
                for c in calls_to(tree, "build_caption")]
    stops = calls_to(fn, HELPER)
    if len(stops) != 1:
        return [*problems, f"{name}: main calls {HELPER} {len(stops)} times, not once"]
    stop = stops[0]
    args = [ast.unparse(a) for a in stop.args]
    if args[2:] != ["PLATFORM", "short.get('id')", "short.get('title')"]:
        problems.append(f"{name}: {HELPER} isn't given PLATFORM and the short's id and title: {args}")
    if "short['caption']" in ast.unparse(stop):
        problems.append(f"{name}: a short with no caption key fails with a KeyError before the stop")
    for what, lines in first_lines(fn).items():
        if not lines or lines[0] <= stop.lineno:
            problems.append(f"{name}: main {what} at line {lines[0] if lines else '?'}, "
                            f"not after the caption stop at line {stop.lineno}")
    return problems


def test_every_short_poster_stops_on_no_caption_text_before_it_posts() -> None:
    problems = [p for name in POSTERS for p in wiring_problems(name)]
    assert not problems, "\n".join(problems)
