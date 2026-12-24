"""number_check.py: finds the numbers Mike said differently from the script (a part of cue_script.py; script.md, step 6).

Per line, the numbers and magnitudes (thousand / million / billion / percent) in the script against what he said.
"""
import re

from presentation_script_types import CueRow, Mismatch

MAG = {"hundred": 1e2, "k": 1e3, "thousand": 1e3, "m": 1e6, "million": 1e6, "b": 1e9, "bn": 1e9, "billion": 1e9, "trillion": 1e12}
MAG_WORDS = "hundred|thousand|million|billion|trillion"
SMALL = {"two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9",
         "ten": "10", "eleven": "11", "twelve": "12"}
SMALL_RE = re.compile(r"\b(" + "|".join(SMALL) + r")\b")
DOLLARS_CENTS = re.compile(r"\b(\d+)\s+dollars?\s+and\s+(\d{1,2})\s+cents?\b")
NUM = re.compile(r"(\d+(?:\.\d+)?)(?:(k|m|bn|b)\b|(?:st|nd|rd|th)\b|\s*(" + MAG_WORDS + r"|percent)\b)?")
ONE_MAG = re.compile(r"\b(?:one|a)\s+(" + MAG_WORDS + r")\b")
BARE_MAG = re.compile(r"(?<![\d.])(?<!\d\s)\b(" + MAG_WORDS + r")\b")


def numbers(text: str) -> list[tuple[float, bool, str]]:
    """[(absolute value, is_percent, as written)] for every number in a line, script side or heard side."""
    t = text.lower().replace("’", "'").replace("$", " ").replace("%", " percent ")
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)
    t = re.sub(r"(?<=\d)\s+(?=\.\d)", "", t)                 # Whisper sometimes splits "0 .02"
    t = DOLLARS_CENTS.sub(lambda m: f"{m.group(1)}.{int(m.group(2)):02d}", t)
    t = SMALL_RE.sub(lambda m: SMALL[m.group(1)], t)
    t = ONE_MAG.sub(lambda m: "1 " + m.group(1), t)          # "one billion", "a million"
    t = BARE_MAG.sub(lambda m: "1 " + m.group(1), t)         # "a few hundred dollars" against the script's "a few 100 dollars"
    out: list[tuple[float, bool, str]] = []
    for m in NUM.finditer(t):
        v = float(m.group(1))
        unit = m.group(2) or m.group(3) or ""
        pct = unit == "percent"
        if unit in MAG:
            v *= MAG[unit]
        out.append((v, pct, m.group(0).strip()))
    return out


def number_diff(script_text: str, heard_text: str) -> tuple[list[str], list[str]]:
    """(only in the script, only in what he said) as written; empty lists when the numbers agree."""
    a, b = numbers(script_text), numbers(heard_text)
    rest = list(b)
    only_a: list[str] = []
    for v, pct, w in a:
        hit = next((x for x in rest if x[1] == pct and abs(x[0] - v) <= 1e-9 * max(1.0, abs(v))), None)
        if hit:
            rest.remove(hit)
        else:
            only_a.append(w)
    only_b = [w for _, _, w in rest]
    # a bare 1 on one side is satisfied by the word "one" on the other ("1 paid install" read as "one paid install")
    for mine, other_text in ((only_a, heard_text), (only_b, script_text)):
        ones = len(re.findall(r"\bone\b", other_text.lower()))
        for w in [w for w in mine if w == "1"][:ones]:
            mine.remove(w)
    return only_a, only_b


def number_mismatches(live: list[CueRow]) -> list[Mismatch]:
    """The lines whose numbers don't agree, among the lines that have a window."""
    mism: list[Mismatch] = []
    for r in live:
        only_s, only_h = number_diff(r["text"], r["heard"])
        if only_s or only_h:
            mism.append({"n": r["n"], "kind": "different" if (only_s and only_h) else "left out" if only_s else "added",
                         "script_only": only_s, "heard_only": only_h, "text": r["text"], "heard": r["heard"],
                         "tIn": r["said_in"]})
    return mism
