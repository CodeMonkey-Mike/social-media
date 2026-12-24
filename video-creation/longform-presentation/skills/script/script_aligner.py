"""script_aligner.py: matches the script's words to the transcript's (a part of cue_script.py; script.md, step 6).

Mike reads the script, so the transcript is close. Every spoken line's words are aligned to the transcript words in ONE
monotonic pass (difflib over the two token streams: a line can never match earlier than the line before it).
../clip-insert/clip_insert.py uses it too, as `cue_script.align`.
"""
import difflib
import re

from presentation_script_types import AlignHit, ScriptLine, Word

CHANGED_MIN = 0.34    # the share of a line's words he must have said, under it the line counts as not said
TOK = re.compile(r"[a-z0-9']+")


def toks(text: str) -> list[str]:
    return TOK.findall(text.lower().replace("’", "'").replace("%", " percent ").replace("&", " and "))


def matched_tokens(s_toks: list[tuple[str, int]], t_toks: list[tuple[str, int]], n_lines: int) -> list[list[tuple[int, int]]]:
    """Per script line, its tokens found in the transcript: (index in the script, index in the transcript)."""
    sm = difflib.SequenceMatcher(None, [s[0] for s in s_toks], [t[0] for t in t_toks], autojunk=False)
    per: list[list[tuple[int, int]]] = [[] for _ in range(n_lines)]
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            per[s_toks[a + k][1]].append((a + k, b + k))
    return per


def best_cluster(pairs: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """The longest stretch of a line's matches, without the stray ones far away from it."""
    clusters: list[list[tuple[int, int]]] = []
    cur = [pairs[0]]
    for p, q in zip(pairs, pairs[1:]):
        if (q[1] - p[1]) > (q[0] - p[0]) * 3 + 8:        # a stray far-away match: a new cluster
            clusters.append(cur)
            cur = []
        cur.append(q)
    clusters.append(cur)
    return max(clusters, key=len)


def line_hit(pairs: list[tuple[int, int]], start: int, end: int) -> AlignHit | None:
    """The match of the line whose tokens are the script's `start` to `end` - 1. None = he did not say it."""
    n_tok = end - start
    if not pairs or not n_tok:
        return None
    best = best_cluster(pairs)
    score = len(best) / n_tok
    if score < CHANGED_MIN:
        return None
    return {"si_f": best[0][0], "ti_f": best[0][1], "si_l": best[-1][0], "ti_l": best[-1][1], "score": score,
            "k_head": best[0][0] - start, "k_tail": end - 1 - best[-1][0]}


def align(lines: list[ScriptLine], words: list[Word]) -> tuple[list[AlignHit | None], list[tuple[str, int]]]:
    """Monotonic token alignment. Returns per line: first / last transcript WORD index (or None), score, k_head, k_tail."""
    s_toks: list[tuple[str, int]] = []
    starts: list[int] = []
    for li, e in enumerate(lines):
        starts.append(len(s_toks))
        s_toks += [(t, li) for t in toks(e["text"])]
    starts.append(len(s_toks))
    t_toks: list[tuple[str, int]] = []
    for wi, w in enumerate(words):
        t_toks += [(t, wi) for t in toks(w["raw"])]
    per = matched_tokens(s_toks, t_toks, len(lines))
    return [line_hit(pairs, starts[li], starts[li + 1]) for li, pairs in enumerate(per)], t_toks
