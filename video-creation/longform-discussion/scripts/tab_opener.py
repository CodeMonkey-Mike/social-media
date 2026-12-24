"""tab_opener.py: opens a session's tabs for Mike to record over (cut out of discussion.py, order D3-1, ticket T25,
2026-12-24).

discussion.py's `tabs --open` calls open_tabs, on Mike's word only, once it has a target for every tab.
"""
import shutil
import subprocess
from pathlib import Path

from code_tab_lint import REPO
from discussion_types import Json


def find_chrome() -> str | None:
    for c in (Path("C:/Program Files/Google/Chrome/Application/chrome.exe"), Path("C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"), Path.home() / "AppData/Local/Google/Chrome/Application/chrome.exe"):
        if c.is_file():
            return str(c)
    return shutil.which("chrome")


def window_command(chrome: str, web: list[str]) -> list[str]:
    return [chrome, "--new-window"] + web


def file_command(editor: str, tab: Json) -> list[str]:
    return [editor, "--goto", f"{REPO / tab['path']}:{tab['line']}"]


def open_tabs(rows: list[tuple[int, Json, Json]], targets: list[str]) -> bool:
    """One new Chrome window with every web tab, then each code tab's file in VS Code -> True. When one of the two programs
    isn't there it says so, starts nothing and returns False."""
    chrome = find_chrome()
    if not chrome:
        print("FAIL Chrome not found")
        return False
    code_tabs = [tab for _, _, tab in rows if tab["kind"] == "code"]   # Code tabs open in VS Code at their line (Chrome would only ask what to do with a vscode:// link).
    editor = shutil.which("code") if code_tabs else None
    if code_tabs and not editor:
        print("FAIL not opening: VS Code's `code` command is not on PATH, and this session has code tabs")
        return False
    web = [target for (_, _, tab), target in zip(rows, targets) if tab["kind"] != "code"]
    subprocess.Popen(window_command(chrome, web))   # a NEW window in Mike's normal Chrome, so his logins apply. Never closes or restarts anything.
    for tab in code_tabs:
        assert editor   # code_tabs is not empty here, so `code` was found or this returned above
        subprocess.Popen(file_command(editor, tab))
    print(f"OPENED {len(web)} tabs in a new Chrome window" + (f" and {len(code_tabs)} files in VS Code" if code_tabs else ""))
    return True
