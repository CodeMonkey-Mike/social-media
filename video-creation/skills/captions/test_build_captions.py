"""Tests for build_captions.py: what it prints, byte for byte, on small made-up word files (order D3-1, 2026-12-23).

The script runs by path from another folder, the way the graphs run it. The expected texts were taken from the script
as it was before its lists moved to data files, so they pin what it did then. Two tables pin one rule a case: what
cleanup() makes of a few words, and how the montserrat style groups and marks them. Nothing here transcribes. The last
tests are for correction_lists.py, the loader of those files: a bad row stops the script, and the rows keep their order.
Run: python -m pytest -q -p no:cacheprovider video-creation/skills/captions/test_build_captions.py"""
import json
import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest
from build_captions import cleanup, load_words
from captions_types import CapWord
from correction_lists import correction, load_list, phrase_correction, protected_double

SCRIPT = Path(__file__).resolve().parent / "build_captions.py"

# Each word is word@start-end. A single-word correction (Casper, sailor); phrase rows that merge to one word (nine
# hood), shorten (a caps kaspa), rewrite in place (rain hike) and feed each other (dag night area); the longer of two
# "explosion yet when" rows wins where it matches, because it stands first; a protected double (very, very).
PHRASE_WORDS = """
Casper@0.0-0.3 beat@0.32-0.52 the@0.54-0.74 sailor.@0.76-0.96 nine@0.98-1.18 hood,@1.2-1.4 is@1.42-1.62 a@1.64-1.84
caps@1.86-2.06 kaspa@2.08-2.28 token.@2.3-2.5 that@2.52-2.72 rain@2.74-2.94 hike@2.96-3.16 it@3.18-3.38
explosion@3.98-4.38 yet@4.4-4.6 when@4.62-4.82 it@4.84-5.04 does@5.06-5.26
explosion@5.28-5.68 yet@5.7-5.9 when@5.92-6.12 they@6.14-6.34 Dag@6.36-6.56 night@6.58-6.78 area.@6.8-7.0
you'll@7.02-7.22 be@7.24-7.44 very,@7.46-7.66 very@7.68-7.88 realistic@7.9-8.1
"""

# Fillers (um, Hmm), a stutter (not, not, not), the % / percent / x / k merges, a hyphen tail that the corrections see
# after the merge (post -having), a decimal tail (2 .7), the short "bit" syllable before bittensor next to a spoken
# "but" that stays, and pre + mine next to pre + mined.
CLEANUP_WORDS = """
um@0.0-0.2 not,@0.22-0.42 not,@0.44-0.64 not@0.66-0.86 gonna@0.88-1.08 front@1.1-1.3 -run@1.32-1.52 it@1.54-1.74
post@2.24-2.44 -having@2.46-2.66 down@2.68-2.88 50@2.9-3.1 %@3.12-3.32 or@3.34-3.54 30@3.56-3.76 percent@3.78-3.98
then@4.0-4.2 353@4.22-4.42 x@4.44-4.64 below@4.66-4.86 57@4.88-5.08 K.@5.1-5.3 it's@5.32-5.52 2@5.54-5.74 .7@5.76-5.96
cents@5.98-6.18 but@6.2-6.32 Tenzer@6.33-6.53 won@6.55-6.75 but@6.77-7.02 Tenzer@7.12-7.32 pre@7.34-7.54
mined@7.56-7.76 pre@7.78-7.98 mine@8.0-8.2 Hmm@8.22-8.42 Bitcoin@8.44-8.64 Bitcoin.@8.66-8.86
"""

PHRASE_MONTSERRAT = r"""export const CAPTIONS: { t: number; h: string }[] = [
  { t:   0.00, h: 'kaspa beat the' },
  { t:   0.76, h: 'saylor.' },
  { t:   0.98, h: 'ninehood, is a' },
  { t:   1.86, h: 'kaspa token.' },
  { t:   2.52, h: 'that rate hike it' },
  { t:   3.98, h: 'explosion yet.' },
  { t:   4.62, h: 'when it does.' },
  { t:   5.28, h: 'explosion yet.' },
  { t:   5.92, h: 'when they dagknight' },
  { t:   6.80, h: 'era.' },
  { t:   7.02, h: 'you\'ll be very' },
  { t:   7.68, h: 'very realistic' },
];
"""

CLEANUP_MONTSERRAT = r"""export const CAPTIONS: { t: number; h: string }[] = [
  { t:   0.22, h: 'not' },
  { t:   0.88, h: 'gonna front-run it' },
  { t:   2.24, h: 'post-halving down 50%' },
  { t:   3.34, h: 'or 30% then 353x' },
  { t:   4.66, h: 'below 57k.' },
  { t:   5.32, h: 'it\'s 2.7 cents' },
  { t:   6.20, h: 'bittensor won but' },
  { t:   7.12, h: 'bittensor pre mined' },
  { t:   7.78, h: 'premine bitcoin' },
];
"""

FLAGS = ["--var", "CAPTIONS_X", "--colorize", "g=kaspa,dagknight y=saylor|ninehood", "--max-words", "2",
         "--max-short", "4", "--max-secs", "0.7", "--quote", "2.5:5.3"]
PHRASE_MONTSERRAT_FLAGS = r"""export const CAPTIONS_X: { t: number; h: string }[] = [
  { t:   0.00, h: '<g>kaspa</g> beat' },
  { t:   0.54, h: 'the <y>saylor.</y>' },
  { t:   0.98, h: '<y>ninehood,</y> is' },
  { t:   1.64, h: 'a <g>kaspa</g>' },
  { t:   2.30, h: 'token.' },
  { t:   2.52, h: '"that rate hike' },
  { t:   3.18, h: 'it' },
  { t:   3.98, h: '"explosion yet.' },
  { t:   4.62, h: 'when it does."' },
  { t:   5.28, h: 'explosion yet.' },
  { t:   5.92, h: 'when they' },
  { t:   6.36, h: '<g>dagknight</g> era.' },
  { t:   7.02, h: 'you\'ll be' },
  { t:   7.46, h: 'very, very' },
  { t:   7.90, h: 'realistic' },
];
"""

# arial-black prints its groups as JSON, one value a line. Here they are packed; indented() spreads them again.
PHRASE_ARIAL_BLACK = """
[{"text": "KASPA BEAT THE SAYLOR", "start": 0.0, "end": 0.96, "words": [
  {"w": "KASPA", "start": 0.0, "end": 0.3}, {"w": "BEAT", "start": 0.32, "end": 0.52},
  {"w": "THE", "start": 0.54, "end": 0.74}, {"w": "SAYLOR", "start": 0.76, "end": 0.96}]},
 {"text": "NINEHOOD IS A KASPA", "start": 0.98, "end": 2.06, "words": [
  {"w": "NINEHOOD", "start": 0.98, "end": 1.4}, {"w": "IS", "start": 1.42, "end": 1.62},
  {"w": "A", "start": 1.64, "end": 1.84}, {"w": "KASPA", "start": 1.86, "end": 2.06}]},
 {"text": "TOKEN", "start": 2.3, "end": 2.5, "words": [
  {"w": "TOKEN", "start": 2.3, "end": 2.5}]},
 {"text": "THAT RATE HIKE IT", "start": 2.52, "end": 3.38, "words": [
  {"w": "THAT", "start": 2.52, "end": 2.72}, {"w": "RATE", "start": 2.74, "end": 2.94},
  {"w": "HIKE", "start": 2.96, "end": 3.16}, {"w": "IT", "start": 3.18, "end": 3.38}]},
 {"text": "EXPLOSION YET", "start": 3.98, "end": 4.6, "words": [
  {"w": "EXPLOSION", "start": 3.98, "end": 4.38}, {"w": "YET", "start": 4.4, "end": 4.6}]},
 {"text": "WHEN IT DOES", "start": 4.62, "end": 5.26, "words": [
  {"w": "WHEN", "start": 4.62, "end": 4.82}, {"w": "IT", "start": 4.84, "end": 5.04},
  {"w": "DOES", "start": 5.06, "end": 5.26}]},
 {"text": "EXPLOSION YET", "start": 5.28, "end": 5.9, "words": [
  {"w": "EXPLOSION", "start": 5.28, "end": 5.68}, {"w": "YET", "start": 5.7, "end": 5.9}]},
 {"text": "WHEN THEY DAGKNIGHT ERA", "start": 5.92, "end": 7.0, "words": [
  {"w": "WHEN", "start": 5.92, "end": 6.12}, {"w": "THEY", "start": 6.14, "end": 6.34},
  {"w": "DAGKNIGHT", "start": 6.36, "end": 6.78}, {"w": "ERA", "start": 6.8, "end": 7.0}]},
 {"text": "YOU'LL BE VERY VERY", "start": 7.02, "end": 7.88, "words": [
  {"w": "YOU'LL", "start": 7.02, "end": 7.22}, {"w": "BE", "start": 7.24, "end": 7.44},
  {"w": "VERY", "start": 7.46, "end": 7.66}, {"w": "VERY", "start": 7.68, "end": 7.88}]},
 {"text": "REALISTIC", "start": 7.9, "end": 8.1, "words": [
  {"w": "REALISTIC", "start": 7.9, "end": 8.1}]}]
"""

# "2.7" comes out as "27" in this style, because it strips every "." for display: pinned as it is, not as it should be.
CLEANUP_ARIAL_BLACK = """
[{"text": "NOT GONNA FRONT-RUN IT", "start": 0.22, "end": 1.74, "words": [
  {"w": "NOT", "start": 0.22, "end": 0.42}, {"w": "GONNA", "start": 0.88, "end": 1.08},
  {"w": "FRONT-RUN", "start": 1.1, "end": 1.52}, {"w": "IT", "start": 1.54, "end": 1.74}]},
 {"text": "POST-HALVING DOWN 50% OR", "start": 2.24, "end": 3.54, "words": [
  {"w": "POST-HALVING", "start": 2.24, "end": 2.66}, {"w": "DOWN", "start": 2.68, "end": 2.88},
  {"w": "50%", "start": 2.9, "end": 3.32}, {"w": "OR", "start": 3.34, "end": 3.54}]},
 {"text": "30% THEN 353X BELOW", "start": 3.56, "end": 4.86, "words": [
  {"w": "30%", "start": 3.56, "end": 3.98}, {"w": "THEN", "start": 4.0, "end": 4.2},
  {"w": "353X", "start": 4.22, "end": 4.64}, {"w": "BELOW", "start": 4.66, "end": 4.86}]},
 {"text": "57K", "start": 4.88, "end": 5.3, "words": [
  {"w": "57K", "start": 4.88, "end": 5.3}]},
 {"text": "IT'S 27 CENTS BITTENSOR", "start": 5.32, "end": 6.53, "words": [
  {"w": "IT'S", "start": 5.32, "end": 5.52}, {"w": "27", "start": 5.54, "end": 5.96},
  {"w": "CENTS", "start": 5.98, "end": 6.18}, {"w": "BITTENSOR", "start": 6.2, "end": 6.53}]},
 {"text": "WON BUT BITTENSOR PRE", "start": 6.55, "end": 7.54, "words": [
  {"w": "WON", "start": 6.55, "end": 6.75}, {"w": "BUT", "start": 6.77, "end": 7.02},
  {"w": "BITTENSOR", "start": 7.12, "end": 7.32}, {"w": "PRE", "start": 7.34, "end": 7.54}]},
 {"text": "MINED PREMINE BITCOIN", "start": 7.56, "end": 8.64, "words": [
  {"w": "MINED", "start": 7.56, "end": 7.76}, {"w": "PREMINE", "start": 7.78, "end": 8.2},
  {"w": "BITCOIN", "start": 8.44, "end": 8.64}]}]
"""


def indented(packed: str) -> str:
    return json.dumps(json.loads(packed), indent=2, ensure_ascii=False) + "\n"


def timed(spec: str) -> dict[str, str | float]:
    """'rain@2.74-2.94' as Whisper writes a word: its leading space, and its start and end in seconds."""
    word, _, times = spec.rpartition("@")
    start, end = times.split("-")
    return {"word": " " + word, "start": float(start), "end": float(end)}


def write_words(path: Path, specs: str) -> Path:
    """A Whisper file of two spoken segments, with a segment that has no words and an empty word between them."""
    words = [timed(spec) for spec in specs.split()]
    silence: list[dict[str, object]] = [{"text": ""}, {"words": [{"word": " ", "start": 0.0, "end": 0.0}]}]
    segments = [{"words": words[:9]}, *silence, {"words": words[9:]}]
    path.write_text(json.dumps({"segments": segments}), encoding="utf-8")
    return path


def run_script(words: Path, cwd: Path, *args: str) -> bytes:
    """What the script prints, run by its full path from `cwd`. Fails the test when the script fails."""
    ran = subprocess.run([sys.executable, str(SCRIPT), "--words", str(words), *args], cwd=cwd, capture_output=True)
    assert ran.returncode == 0, ran.stderr.decode("utf-8", "replace")
    return ran.stdout


@pytest.mark.parametrize(("specs", "args", "expected"), [
    pytest.param(PHRASE_WORDS, ["--style", "montserrat"], PHRASE_MONTSERRAT, id="phrases-montserrat"),
    pytest.param(PHRASE_WORDS, ["--style", "montserrat", *FLAGS], PHRASE_MONTSERRAT_FLAGS, id="phrases-flags"),
    pytest.param(PHRASE_WORDS, ["--style", "arial-black"], indented(PHRASE_ARIAL_BLACK), id="phrases-arial-black"),
    pytest.param(CLEANUP_WORDS, ["--style", "montserrat"], CLEANUP_MONTSERRAT, id="cleanup-montserrat"),
    pytest.param(CLEANUP_WORDS, ["--style", "arial-black"], indented(CLEANUP_ARIAL_BLACK), id="cleanup-arial-black"),
])
def test_the_script_prints_exactly_these_captions(tmp_path: Path, specs: str, args: list[str], expected: str) -> None:
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    out = run_script(write_words(tmp_path / "words.json", specs), elsewhere, *args)
    assert out == expected.replace("\n", os.linesep).encode("utf-8")


def respelled(words: list[CapWord]) -> str:
    """What cleanup() made of them, in the notation the word files are written in."""
    return " ".join(f"{w['w']}@{w['t']}-{w['end']}" for w in words)


# One rule of cleanup() a case, with the words it leaves alone: each rule's limits, and the order they are tried in.
# Three cases are pinned as they are, not as they should be: "in 2026 - we go", "up 2 .7 percent" and "$57 K".
@pytest.mark.parametrize(("specs", "expected"), [
    pytest.param("but@0.0-0.18 tenzer@0.19-0.4 bit@1.0-1.1 tenzer@1.11-1.3 bid@2.0-2.1 tenser.@2.11-2.3 the@3.0-3.1 "
                 "bittensor@3.11-3.3", "bittensor@0.0-0.4 bittensor@1.0-1.3 bittensor@2.0-2.3 bittensor@3.0-3.3",
                 id="each-bit-syllable-merges"),
    pytest.param("but@0.0-0.19 bittensor@0.19-0.5", "but@0.0-0.19 bittensor@0.19-0.5", id="bit-syllable-too-long"),
    pytest.param("but@0.0-0.1 bittensor@0.13-0.5", "but@0.0-0.1 bittensor@0.13-0.5", id="bit-syllable-after-a-gap"),
    pytest.param("but@0.0-0.1 kaspa@0.11-0.5", "but@0.0-0.1 kaspa@0.11-0.5", id="bit-syllable-before-another-word"),
    pytest.param("pre@0.0-0.2 mind@0.22-0.4 pre@0.5-0.7 mine.@0.72-0.9 pre@1.0-1.2 mint@1.22-1.4",
                 "premine@0.0-0.4 premine@0.5-0.9 pre@1.0-1.2 mint@1.22-1.4", id="pre-and-mind-or-mine"),
    pytest.param("50@0.0-0.2 %@0.22-0.4 60@0.5-0.7 %-plus@0.72-0.9 30@1.0-1.2 percent.@1.22-1.4",
                 "50%@0.0-0.4 60%@0.5-0.9 30%@1.0-1.4", id="number-and-percent"),
    pytest.param("353@0.0-0.2 X.@0.22-0.4 up@0.5-0.7 x@0.72-0.9", "353x@0.0-0.4 up@0.5-0.7 x@0.72-0.9",
                 id="number-and-x"),
    pytest.param("57@0.0-0.2 K.@0.22-0.4 40@0.5-0.7 k@0.72-0.9 20@1.0-1.2 k,@1.22-1.4 vitamin@1.5-1.7 K@1.72-1.9",
                 "57k.@0.0-0.4 40k@0.5-0.9 20k,@1.0-1.4 vitamin@1.5-1.7 k@1.72-1.9",
                 id="number-and-k-keep-the-punctuation"),
    pytest.param("$57@0.0-0.2 K@0.22-0.4", "57k@0.0-0.4", id="number-and-k-lose-the-dollar"),
    pytest.param("in@0.0-0.2 2026@0.22-0.4 -@0.42-0.5 we@0.52-0.7 go@0.72-0.9",
                 "in@0.0-0.2 2026%@0.22-0.5 we@0.52-0.7 go@0.72-0.9", id="number-and-a-lone-sign"),
    pytest.param("50@0.0-0.2 50@0.22-0.4 %@0.42-0.6", "50@0.0-0.2 50%@0.22-0.6", id="percent-before-stutter"),
    pytest.param("up@0.0-0.2 2@0.22-0.4 .7@0.42-0.6 percent@0.62-0.8", "up@0.0-0.2 2@0.22-0.4 7%@0.42-0.8",
                 id="percent-before-decimal-tail"),
    pytest.param("$1@0.0-0.2 .8@0.22-0.4 million@0.42-0.6 version@0.7-0.9 1@0.92-1.1 .2@1.12-1.3 .3,@1.32-1.5",
                 "$1.8@0.0-0.4 million@0.42-0.6 version@0.7-0.9 1.2.3,@0.92-1.5", id="decimal-tails-join-a-number"),
    pytest.param(".5@0.0-0.2 price@0.22-0.4 .7@0.42-0.6 cents@0.62-0.8",
                 ".5@0.0-0.2 price@0.22-0.4 .7@0.42-0.6 cents@0.62-0.8", id="decimal-tail-after-no-number"),
    pytest.param("post@0.0-0.2 -having@0.22-0.4 up@0.5-0.7 -to@0.72-0.8 -date.@0.82-1.0",
                 "post-halving@0.0-0.4 up-to-date.@0.5-1.0", id="hyphen-tails-join-and-are-corrected"),
    pytest.param("-run@0.0-0.2 we@0.22-0.4 -@0.42-0.5 -@0.52-0.6 go@0.62-0.8",
                 "-run@0.0-0.2 we@0.22-0.4 -@0.42-0.5 -@0.52-0.6 go@0.62-0.8", id="hyphens-that-stay-alone"),
    pytest.param("be@0.0-0.2 very,@0.22-0.4 very@0.42-0.6 realistic.@0.62-0.8 very,@1.0-1.2 very@1.22-1.4 "
                 "good@1.42-1.6",
                 "be@0.0-0.2 very,@0.22-0.4 very@0.42-0.6 realistic.@0.62-0.8 very,@1.0-1.2 good@1.42-1.6",
                 id="a-protected-double-stays-and-the-other-goes"),
    pytest.param("kaspa@0.0-0.2 um@0.22-0.4 kaspa@0.42-0.6 M.@0.62-0.8", "kaspa@0.0-0.2", id="filler-inside-a-stutter"),
    pytest.param("pre@0.12345-0.45678", "pre@0.123-0.457", id="pre-as-the-last-word"),
    pytest.param("but@0.0-0.1", "but@0.0-0.1", id="bit-syllable-as-the-last-word"),
    pytest.param("50@0.0-0.2", "50@0.0-0.2", id="number-as-the-last-word"),
])
def test_cleanup_makes_these_words_of_those(tmp_path: Path, specs: str, expected: str) -> None:
    assert respelled(cleanup(load_words(str(write_words(tmp_path / "words.json", specs))))) == expected


STRETCHED = "the@0.0-0.3 550X@0.3-2.28 on@2.28-2.5 NYX@2.5-3.2 on@3.2-3.4 ohhh@3.4-6.4"
QUOTED = "like@0.0-0.2 holy@0.2-0.4 kaspa@0.4-0.6 moon@1.2-1.4 now.@1.4-1.6 he@1.6-1.8 said@1.8-2.0"
MONEY = "buy@0.0-0.2 it@0.2-0.4 $1,500,@0.4-0.6 not@0.6-0.8 58x@0.8-1.0 saylor.@1.0-1.2"


# One rule of the montserrat style a case. The last is pinned as it is, not as it should be: "price .7" loses its space.
@pytest.mark.parametrize(("specs", "args", "lines"), [
    pytest.param("we@0.0-0.2 go@0.2-0.4 up@0.4-0.6 all@0.6-0.8 day,@0.8-1.0 now@1.0-1.2 so@1.2-1.4", [], r"""
  { t:   0.00, h: 'we go up all day' },
  { t:   1.00, h: 'now so' },""", id="five-small-words-fit"),
    pytest.param("we@0.0-0.2 go@0.2-0.4 up@0.4-0.6 higher@0.6-0.8 all@0.8-1.0 day@1.0-1.2 now@1.2-1.4", [], r"""
  { t:   0.00, h: 'we go up' },
  { t:   0.60, h: 'higher all day' },
  { t:   1.20, h: 'now' },""", id="one-longer-word-makes-it-three"),
    pytest.param("ok@0.0-0.2 so@0.64-0.8 don't@1.26-1.4 wait.@1.4-1.6 what?@1.6-1.8 no!@1.8-2.0 yes,@2.0-2.2 "
                 "you@2.2-2.4 win,@2.4-2.6", [], r"""
  { t:   0.00, h: 'ok so' },
  { t:   1.26, h: 'don\'t wait.' },
  { t:   1.60, h: 'what?' },
  { t:   1.80, h: 'no!' },
  { t:   2.00, h: 'yes, you win' },""", id="a-pause-or-a-sentence-end-breaks"),
    pytest.param(STRETCHED, [], r"""
  { t:   0.00, h: 'the 550x on nyx on' },
  { t:   3.40, h: 'ohhh' },""", id="a-stretched-run-stays-whole"),
    pytest.param(STRETCHED, ["--max-secs", "2.8"], r"""
  { t:   0.00, h: 'the 550x on' },
  { t:   2.50, h: 'nyx on' },
  { t:   3.40, h: 'ohhh' },""", id="max-secs-splits-it"),
    pytest.param(QUOTED, ["--quote", "0.2:1.6", "--colorize", "g=kaspa"], r"""
  { t:   0.00, h: 'like "holy <g>kaspa</g>' },
  { t:   1.20, h: '"moon now."' },
  { t:   1.60, h: 'he said' },""", id="quote-opens-again-after-a-pause"),
    pytest.param(QUOTED, ["--quote", "0.4:1.1", "--colorize", "g=kaspa"], r"""
  { t:   0.00, h: 'like holy "<g>kaspa</g>"' },
  { t:   1.20, h: 'moon now.' },
  { t:   1.60, h: 'he said' },""", id="quote-of-one-coloured-word"),
    pytest.param(MONEY, ["--colorize", "y=$1,500|58x g=SAYLOR,58x"], r"""
  { t:   0.00, h: 'buy it <y>$1,500,</y> not <y>58x</y>' },
  { t:   1.00, h: '<g>saylor.</g>' },""", id="colorize-first-tag-wins"),
    pytest.param(MONEY, ["--colorize", "y=$1,500"], r"""
  { t:   0.00, h: 'buy it $1,500, not 58x' },
  { t:   1.00, h: 'saylor.' },""", id="colorize-splits-at-the-comma"),
    pytest.param("price@0.0-0.2 .7@0.2-0.4 cents@0.4-0.6", [], r"""
  { t:   0.00, h: 'price.7 cents' },""", id="a-space-before-a-point-goes"),
])
def test_montserrat_groups_and_marks_the_words_like_this(
        tmp_path: Path, specs: str, args: list[str], lines: str) -> None:
    out = run_script(write_words(tmp_path / "words.json", specs), tmp_path, "--style", "montserrat", *args)
    expected = f"export const CAPTIONS: {{ t: number; h: string }}[] = [{lines}\n];\n"
    assert out == expected.replace("\n", os.linesep).encode("utf-8")


def test_a_quote_span_with_no_words_in_it_stops_the_script(tmp_path: Path) -> None:
    words = write_words(tmp_path / "words.json", QUOTED)
    ran = subprocess.run([sys.executable, str(SCRIPT), "--words", str(words), "--style", "montserrat",
                          "--quote", "50:60"], cwd=tmp_path, capture_output=True, text=True)
    assert (ran.returncode, ran.stdout) == (1, "")
    assert ran.stderr == "clean words: 7  end: 2.00s\n--quote 50:60: no words fall inside that span\n"


def write_rows(path: Path, *rows: object) -> Path:
    path.write_text(json.dumps({"about": "made up", "rows": rows}), encoding="utf-8")
    return path


def test_the_rows_keep_the_order_of_the_file(tmp_path: Path) -> None:
    path = write_rows(tmp_path / "rows.json",
                      {"match": ["b", "c", "d"], "replace": ["b", "c"], "why": "shortens"},
                      {"match": ["b", "c"], "replace": ["bc"], "why": ""},
                      {"match": ["a", "z"], "replace": ["a", "zed"], "why": ""})
    assert load_list(path, phrase_correction) == [(("b", "c", "d"), ["b", "c"]), (("b", "c"), ["bc"]),
                                                  (("a", "z"), ["a", "zed"])]


def test_the_other_two_lists_have_their_own_shapes(tmp_path: Path) -> None:
    corrections = write_rows(tmp_path / "c.json", {"pattern": r"\bcaspa\b", "replace": "kaspa", "why": ""})
    doubles = write_rows(tmp_path / "d.json", {"match": ["be", "very", "very"], "why": "he means it"})
    assert load_list(corrections, correction) == [(r"\bcaspa\b", "kaspa")]
    assert load_list(doubles, protected_double) == [("be", "very", "very")]


GOOD: dict[Callable[[object], object], object] = {
    correction: {"pattern": "a", "replace": "b", "why": ""},
    phrase_correction: {"match": ["a", "b"], "replace": ["c"], "why": ""},
    protected_double: {"match": ["a", "a"], "why": ""},
}


@pytest.mark.parametrize(("check", "bad", "problem"), [
    pytest.param(correction, ["a", "b"], "a row is an object with the keys ['pattern', 'replace', 'why']", id="no-object"),
    pytest.param(correction, {"pattern": "a", "replace": "b"}, "this one has ['pattern', 'replace']", id="no-why"),
    pytest.param(correction, {"pattern": "a", "replace": 5, "why": ""}, "`replace` is a text, not 5", id="number"),
    pytest.param(correction, {"pattern": "a", "replace": "b", "why": None}, "`why` is a text, not None", id="null-why"),
    pytest.param(phrase_correction, {"match": ["a", "b"], "why": ""}, "this one has ['match', 'why']", id="no-replace"),
    pytest.param(phrase_correction, {"match": "a b", "replace": ["c"], "why": ""},
                 "`match` is a list of one or more words, not 'a b'", id="match-is-a-text"),
    pytest.param(phrase_correction, {"match": [], "replace": [], "why": ""},
                 "`match` is a list of one or more words, not []", id="match-is-empty"),
    pytest.param(phrase_correction, {"match": ["a", 2], "replace": ["c"], "why": ""}, "`match` is a text, not 2",
                 id="number-in-match"),
    pytest.param(phrase_correction, {"match": ["a", "b"], "replace": ["c", "d", "e"], "why": ""},
                 "`replace` has 3 words for the 2 in `match`", id="replace-longer-than-match"),
    pytest.param(protected_double, {"match": ["a", "a"], "replace": ["a"], "why": ""},
                 "this one has ['match', 'replace', 'why']", id="unknown-key"),
])
def test_a_bad_row_stops_with_its_file_number_and_problem(
        tmp_path: Path, check: Callable[[object], object], bad: object, problem: str) -> None:
    path = write_rows(tmp_path / "rows.json", GOOD[check], bad, GOOD[check])
    with pytest.raises(SystemExit) as stop:
        load_list(path, check)
    assert str(stop.value).startswith(f"{path}: row 2: ")
    assert problem in str(stop.value)


@pytest.mark.parametrize(("content", "problem"), [
    pytest.param('{"rows": [', "not valid JSON", id="cut-off"),
    pytest.param('{"about": "no rows"}', "no list of `rows`", id="no-rows"),
])
def test_a_file_that_cannot_be_read_stops_too(tmp_path: Path, content: str, problem: str) -> None:
    path = tmp_path / "rows.json"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(SystemExit) as stop:
        load_list(path, correction)
    assert str(stop.value).startswith(f"{path}: {problem}")


def test_a_bad_row_beside_the_script_ends_it_with_exit_code_1(tmp_path: Path) -> None:
    """A copy of the script finds the data beside itself, and a bad row there ends the run before it prints anything."""
    copy = tmp_path / "copy"
    copy.mkdir()
    for name in ("build_captions.py", "captions_types.py", "correction_lists.py", "corrections.json",
                 "protected-doubles.json"):
        (copy / name).write_bytes((SCRIPT.parent / name).read_bytes())
    write_rows(copy / "phrase-corrections.json", {"match": ["a"], "replace": ["b", "c"], "why": ""})
    words = write_words(tmp_path / "words.json", PHRASE_WORDS)
    ran = subprocess.run([sys.executable, str(copy / SCRIPT.name), "--words", str(words), "--style", "montserrat"],
                         cwd=tmp_path, capture_output=True, text=True)
    assert (ran.returncode, ran.stdout) == (1, "")
    assert "phrase-corrections.json: row 1: `replace` has 2 words" in ran.stderr
