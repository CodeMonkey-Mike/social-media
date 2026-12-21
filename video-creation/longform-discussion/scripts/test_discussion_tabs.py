"""discussion.py cmd_tabs works each tab's target out ONCE (order D1-8, ticket T14, 2026-12-21).

tab_target looks at the disk (a clip tab's file) and writes the clip's player page each time it is called. cmd_tabs
used to call it up to three times per tab (the listing, the `missing` check, the tabs it opens), so a clip file deleted
between the calls passed the `missing` check and then gave None to the Chrome command. Now the listing, the `missing`
check and the tabs it opens read one answer per tab.

discussion.py is never imported: its top level does more than imports and definitions (it reconfigures stdout, edits
sys.path and imports topics_doc, which needs python-docx). cmd_tabs (and tab_targets, where the file has it) are lifted
from its source with ast and run among stand-ins: a made-up session, tab_target answering from a table, and find_chrome,
shutil.which, check_tabs and subprocess.Popen faked. Nothing opens Chrome or VS Code, nothing reads a session on disk.

Run: python -m pytest -q -p no:cacheprovider video-creation/longform-discussion/scripts/test_discussion_tabs.py
"""
import argparse
import ast
import contextlib
import io
from pathlib import Path

from discussion_types import all_set

DISCUSSION = Path(__file__).resolve().parent / "discussion.py"
LIFTED = ("cmd_tabs", "tab_targets")      # tab_targets is the helper the fix adds; master has cmd_tabs only
CHROME, CODE, REPO = "C:/made-up/chrome.exe", "C:/made-up/code.cmd", Path("C:/made-up-repo")
TOPICS = Path("made-up/media/demo/TOPICS.json")
NOT_READY = "(not ready: no local file yet)"

Tab = dict[str, object]
Row = tuple[int, dict[str, str], Tab]


def tab(kind: str, label: str, **more: object) -> Tab:
    return {"kind": kind, "label": label, **more}


WEB_URL, CHART_URL, PAGE = "https://example.com/a", "https://example.com/c", "file:///made-up/clip.html"
CODE_URL = "vscode://file/C:/made-up-repo/graph/run.py:12"
WEB = tab("article", "an article", url=WEB_URL)
CHART = tab("chart", "a chart", url=CHART_URL)
CLIP = tab("clip", "a clip", file="made-up/clip.mp4")
CODE_TAB = tab("code", "the graph", path="graph/run.py", line=12, url=CODE_URL)


def rows_of(*tabs: Tab) -> list[Row]:
    return [(n, {"title": f"Topic {n}: a made-up story"}, t) for n, t in enumerate(tabs, 1)]


class Targets:
    """tab_target's stand-in: each tab's answers in turn (its last answer repeats), and how often each tab was asked."""
    def __init__(self, answers: dict[str, list[str | None]]) -> None:
        self.answers, self.calls = answers, {label: 0 for label in answers}

    def __call__(self, t: Tab) -> str | None:
        label = str(t["label"])
        self.calls[label] += 1
        seq = self.answers[label]
        return seq[min(self.calls[label], len(seq)) - 1]


class Processes:
    """subprocess's stand-in: Popen records the command and starts nothing."""
    def __init__(self) -> None:
        self.commands: list[list[str]] = []

    def Popen(self, cmd: list[str]) -> None:
        self.commands.append([str(c) for c in cmd])


class Which:
    """shutil's stand-in: `code` is on PATH or not."""
    def __init__(self, code: bool) -> None:
        self.code = code

    def which(self, name: str) -> str | None:
        return CODE if name == "code" and self.code else None


class Session:
    """The session helpers' stand-ins: one made-up session past Mike's gate, numbered into `rows`, and Chrome found or not."""
    def __init__(self, rows: list[Row], chrome: bool, bad: int) -> None:
        self.rows, self.chrome, self.bad = rows, chrome, bad

    def load_session(self, name: str) -> tuple[Path, dict[str, str]]:
        return TOPICS, {"session": name}

    def require_gate(self, s: object, name: str) -> None:
        return None

    def number_tabs(self, s: object) -> list[Row]:
        return self.rows

    def check_tabs(self, rows: object, shots: Path) -> int:
        return self.bad

    def find_chrome(self) -> str | None:
        return CHROME if self.chrome else None


def run(rows: list[Row], targets: Targets, check: bool = False, open_: bool = True, chrome: bool = True, code: bool = True,
        bad: int = 0) -> tuple[list[str], list[list[str]], object]:
    """The lifted cmd_tabs on a made-up session -> (the lines it printed, the commands it started, its exit code)."""
    procs, printed, st = Processes(), io.StringIO(), Session(rows, chrome, bad)
    namespace: dict[str, object] = {
        "__name__": "discussion_tabs_test", "argparse": argparse, "Json": dict, "all_set": all_set, "REPO": REPO,
        "load_session": st.load_session, "require_gate": st.require_gate, "number_tabs": st.number_tabs,
        "tab_target": targets, "check_tabs": st.check_tabs, "find_chrome": st.find_chrome, "shutil": Which(code),
        "subprocess": procs}
    tree = ast.parse(DISCUSSION.read_text(encoding="utf-8"), filename=str(DISCUSSION))
    nodes: list[ast.stmt] = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in LIFTED]
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(DISCUSSION), "exec"), namespace)
    cmd_tabs = namespace["cmd_tabs"]
    assert callable(cmd_tabs)
    with contextlib.redirect_stdout(printed):
        rc = cmd_tabs(argparse.Namespace(session="demo", check=check, open=open_))
    return printed.getvalue().splitlines(), procs.commands, rc


def listing(rows: list[Row], shown: list[str]) -> list[str]:
    return [f"{n:>2}. [{t['kind']}] {topic['title'][:38]} :: {t['label']} :: {s}" for (n, topic, t), s in zip(rows, shown)]


def steady(*pairs: tuple[Tab, str | None]) -> Targets:
    return Targets({str(t["label"]): [answer] for t, answer in pairs})


def test_each_tab_target_is_worked_out_once() -> None:
    rows = rows_of(WEB, CLIP, CODE_TAB, CHART)
    targets = steady((WEB, WEB_URL), (CLIP, PAGE), (CODE_TAB, CODE_URL), (CHART, CHART_URL))
    run(rows, targets, check=True)
    assert targets.calls == {"an article": 1, "a clip": 1, "the graph": 1, "a chart": 1}, targets.calls


def deleted_mid_run(answers_before: int) -> None:
    """The clip's file is there for the first `answers_before` tab_target calls and gone after: the run must open what
    a run where nothing is deleted opens."""
    rows = rows_of(WEB, CLIP)
    want = run(rows, steady((WEB, WEB_URL), (CLIP, PAGE)))
    assert want == (listing(rows, [WEB_URL, PAGE]) + ["OPENED 2 tabs in a new Chrome window"],
                    [[CHROME, "--new-window", WEB_URL, PAGE]], 0), want
    deleted = Targets({"an article": [WEB_URL], "a clip": [PAGE] * answers_before + [None]})
    assert run(rows, deleted) == want


def test_a_clip_deleted_after_the_listing_opens_what_a_steady_run_opens() -> None:
    deleted_mid_run(1)


def test_a_clip_deleted_after_the_missing_check_opens_what_a_steady_run_opens() -> None:
    deleted_mid_run(2)


def test_what_it_prints_and_starts_is_unchanged() -> None:
    rows = rows_of(WEB, CLIP)
    not_ready = steady((WEB, WEB_URL), (CLIP, None))
    assert run(rows, not_ready) == (listing(rows, [WEB_URL, NOT_READY])
                                    + ["FAIL not opening, not ready: ['a clip']"], [], 1)
    assert run(rows, not_ready, open_=False) == (listing(rows, [WEB_URL, NOT_READY]), [], 0)
    ready = steady((WEB, WEB_URL), (CLIP, PAGE))
    assert run(rows, ready, chrome=False) == (listing(rows, [WEB_URL, PAGE]) + ["FAIL Chrome not found"], [], 1)
    shots = TOPICS.parent / "_tab-check"
    assert run(rows, ready, check=True, open_=False, bad=2) == (
        listing(rows, [WEB_URL, PAGE]) + [f"TABS-CHECK 2 problem(s) screenshots={shots}"], [], 1)
    assert run(rows, ready, check=True, bad=0) == (
        listing(rows, [WEB_URL, PAGE]) + [f"TABS-CHECK PASS screenshots={shots}", "OPENED 2 tabs in a new Chrome window"],
        [[CHROME, "--new-window", WEB_URL, PAGE]], 0)
    rows = rows_of(CODE_TAB, WEB, CHART)
    with_code = steady((CODE_TAB, CODE_URL), (WEB, WEB_URL), (CHART, CHART_URL))
    shown = [CODE_URL, WEB_URL, CHART_URL]
    assert run(rows, with_code) == (
        listing(rows, shown) + ["OPENED 2 tabs in a new Chrome window and 1 files in VS Code"],
        [[CHROME, "--new-window", WEB_URL, CHART_URL], [CODE, "--goto", f"{REPO / 'graph/run.py'}:12"]], 0)
    assert run(rows, with_code, code=False) == (
        listing(rows, shown) + ["FAIL not opening: VS Code's `code` command is not on PATH, and this session has code tabs"], [], 1)
