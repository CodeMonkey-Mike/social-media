"""asset_qa_prompt.py: writes the prompt visual-qa judges a video's assets by.

It is made of values: paths, the look of the containers, what each file has to be. Nothing is read or judged here.
"""
from collections.abc import Iterable
from pathlib import Path

from asset_expectations import Expectation


def file_line(shown: Path, e: Expectation) -> str:
    """One file for visual-qa to open, with what it has to be."""
    return f"- `{shown}`  [{e['kind']} {e['id']}] spec: {e['spec']}"


def asset_qa_prompt(proj: Path, look: str, lines: Iterable[str], dest: Path) -> str:
    """`look` is container_look.py's clause, and `dest` is where visual-qa saves its verdict."""
    return (f"Visual QA for the longform-edited project `{proj.name}` (folder `{proj}`): open EVERY asset below and judge it "
            "against its spec and the house style per your checklist (containers/diagrams -> container-reference + "
            "container-canonical.css; charts -> charts.md; receipts -> the intended content, no blank/bot-wall/cookie banner; "
            "b-roll frames -> no watermark/text, dark grade; ChatGPT images -> the named asset with the real mark and colors, "
            "house style, no text). A `.mid.png` is the middle frame of the video slot it is named after. Check ONLY the "
            "files listed here (the others already carry a verdict); do not re-open the rest of the folder.\n"
            + look
            + "\n".join(lines)
            + f"\nReturn your JSON verdict AND save it to EXACTLY `{dest}` with Bash (a quoted heredoc). "
              "Every asset listed must appear in `assets` with PASS or FAIL.")
