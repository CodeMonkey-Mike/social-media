"""build_captions.py — CANONICAL caption builder for ALL formats. Read captions/captions.md first.

ONE method (Whisper word-timings -> brand correction -> cleanup -> group -> emit); the visual styles are
font-named PRESETS chosen with --style. Consolidates the old per-format builders
(shorts/_tooling/_build_captions.py, vertical-ai-persona/scripts/build_captions.py, gen_captions_generic.py).

  python build_captions.py --words whisper-words.json --style montserrat [--var CAPTIONS_X] [--colorize ...]
  python build_captions.py --words whisper-words.json --style arial-black --out _captions/captions.json
  python build_captions.py --transcribe clip.mp4      --style arial-black --out _captions/captions.json

Presets:
  montserrat  = shorts / Yuli: lowercase, 2-3 word CHUNKS, bounce-pop -> TS array `{t,h}` (optional <g><y> tags)
  arial-black = wise-man / crypto-promo: UPPERCASE, 3-4 word KARAOKE (per-word timings) -> captions.json
"""
import argparse, json, os, re, subprocess, sys, tempfile
from pathlib import Path
from captions_types import CapWord, RawWord
from correction_lists import correction, load_list, phrase_correction, protected_double

WHISPER = r"C:/Users/mnede/AppData/Local/Programs/Python/Python312/Scripts/whisper.exe"

# The three correction lists are data files beside this script. Each row has a `why`, and the rows change THERE only:
# captions.md, "Adding a correction". What each list does, and why it exists, is its file's `about`.
LISTS = Path(__file__).resolve().parent
CORRECTIONS = load_list(LISTS / "corrections.json", correction)                        # one word, every row in order
PHRASE_CORRECTIONS = load_list(LISTS / "phrase-corrections.json", phrase_correction)   # word runs, first match wins
PROTECTED_DOUBLES = load_list(LISTS / "protected-doubles.json", protected_double)      # doublings cleanup() keeps


def apply_phrases(words: list[CapWord], _passes: int = 4) -> list[CapWord]:
    """Rewrite multi-word mishears on the token sequence. Runs AFTER cleanup().

    Runs to a FIXPOINT (bounded): one correction can CREATE the input of another
    ("dag night area" -> "dagknight area" -> "dagknight era"), and a single pass never
    re-scans a token it just emitted. Existing non-cascading rules are unaffected (a second
    pass over already-corrected text is a no-op), so this cannot change past output.
    """
    for _ in range(_passes):
        nxt = _apply_phrases_once(words)
        if [ (w["t"], w["w"]) for w in nxt ] == [ (w["t"], w["w"]) for w in words ]:
            return nxt
        words = nxt
    return words


def _apply_phrases_once(words: list[CapWord]) -> list[CapWord]:
    out, i = [], 0
    while i < len(words):
        hit = None
        for key, rep in PHRASE_CORRECTIONS:
            n = len(key)
            if i + n <= len(words) and tuple(core(w["w"]) for w in words[i:i + n]) == key:
                hit = (n, rep)
                break
        if not hit:
            out.append(words[i])
            i += 1
            continue
        n, rep = hit
        span = words[i:i + n]
        # Carry the LAST matched token's trailing punctuation onto the replacement: grouping
        # breaks on [.?!], so dropping it silently welds two sentences into one caption
        # ("Dag Night. It's" -> "dagknight it's", kaspa 30bps 2026-07-25).
        tail = re.search(r"[.,?!]+$", span[-1]["w"].strip())
        tail = tail.group(0) if tail else ""
        rep = list(rep)
        if tail and not re.search(r"[.,?!]+$", rep[-1]):
            rep[-1] = rep[-1] + tail
        if len(rep) == 1:
            out.append({"t": span[0]["t"], "end": span[-1]["end"], "w": rep[0]})
        else:
            for w, r in zip(span, rep):
                out.append({"t": w["t"], "end": w["end"], "w": r})
        i += n
    return out
# Leading syllable Whisper mishears as a word when it splits "Bittensor" in two. Merged into the
# following "bittensor" token ONLY when it is a sub-0.18s blip butted straight against it (a real
# spoken "but"/"the" is longer and has a gap) — same class of fix as pre + mine -> premine.
BIT_SYLLABLE = {"bit", "but", "bid", "the"}
# "m" added 2026-07-25: Whisper emits a bare " M." for a closed-mouth hum at a clip head (real case:
# ton-gram-rename frame 0, which would have rendered the first caption as "m. i just"). A standalone
# single-letter "m" token is always that hum, never a word — same class as "mm"/"hmm".
FILLER = {"uh", "um", "uhh", "umm", "mm", "hmm", "m"}


def _protected_idx(norm: list[CapWord]) -> set[int]:
    """Indices of `norm` that sit inside a PROTECTED_DOUBLES run (exempt from stutter collapse)."""
    prot, cores = set(), [core(w["w"]) for w in norm]
    for key in PROTECTED_DOUBLES:
        n = len(key)
        for i in range(len(cores) - n + 1):
            if tuple(cores[i:i + n]) == key:
                prot.update(range(i, i + n))
    return prot


def clean_token(w: str) -> str:
    t = w.strip().lower()
    for pat, rep in CORRECTIONS:
        t = re.sub(pat, rep, t)
    return t


def core(w: str) -> str:
    return re.sub(r"[^a-z0-9]", "", w.lower())


def load_words(path: str) -> list[RawWord]:
    data = json.load(open(path, encoding="utf-8"))
    out = []
    for seg in data["segments"]:
        for w in seg.get("words", []):
            tok = w["word"].strip()
            if tok:
                out.append({"w": tok, "start": w["start"], "end": w["end"]})
    return out


def transcribe(video: str) -> list[RawWord]:
    with tempfile.TemporaryDirectory() as td:
        wav = os.path.join(td, "a.wav")
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", video,
                        "-vn", "-ar", "16000", "-ac", "1", wav], check=True)
        subprocess.run([WHISPER, wav, "--model", "small", "--language", "en", "--output_format", "json",
                        "--word_timestamps", "True", "--output_dir", td, "--fp16", "False"],
                       capture_output=True, text=True)
        return load_words(os.path.join(td, "a.json"))


def cleanup(raw: list[RawWord]) -> list[CapWord]:
    """Shared cleanup: corrections, drop fillers, merge premine / NN% / NNx, collapse stutters."""
    words, i = [], 0
    norm: list[CapWord] = [{"t": round(w["start"], 3), "end": round(w["end"], 3), "w": clean_token(w["w"])} for w in raw]
    prot = _protected_idx(norm)
    while i < len(norm):
        cur = norm[i]; c = core(cur["w"])
        if c in FILLER:
            i += 1; continue
        if c == "pre" and i + 1 < len(norm) and core(norm[i+1]["w"]) in {"mind", "mine"}:
            words.append({"t": cur["t"], "end": norm[i+1]["end"], "w": "premine"}); i += 2; continue
        # "bit-" syllable + bittensor -> bittensor. Whisper splits "Bittensor" and renders the "bit-"
        # as a word ("But Tenzer", "the Tenser"). Merge ONLY a sub-0.18s blip butted straight against
        # the following bittensor token: a genuinely spoken "but"/"the" is longer AND has a gap, so a
        # real "but bittensor is going to be big" survives intact.
        if (c in BIT_SYLLABLE and i + 1 < len(norm) and core(norm[i+1]["w"]) == "bittensor"
                and (cur["end"] - cur["t"]) <= 0.18 and (norm[i+1]["t"] - cur["end"]) <= 0.02):
            words.append({"t": cur["t"], "end": norm[i+1]["end"], "w": "bittensor"}); i += 2; continue
        if re.fullmatch(r"\d+", c) and i + 1 < len(norm):
            nxt = core(norm[i+1]["w"])
            if nxt in {"", "percent"} or norm[i+1]["w"].strip().startswith("%"):
                words.append({"t": cur["t"], "end": norm[i+1]["end"], "w": c + "%"}); i += 2; continue
            if nxt == "x":
                words.append({"t": cur["t"], "end": norm[i+1]["end"], "w": c + "x"}); i += 2; continue
            # bare number + "k" (a price level: "below 57 K.") -> "57k", same shape as the x/% merges
            # so the level never splits across two captions or reads as a bare "k". Trailing
            # punctuation of the "k" token is kept ("K." -> "57k."). (perpspad clip 2, 2026-09-14.)
            if nxt == "k":
                tail = re.sub(r"^[^.,!?]*", "", norm[i+1]["w"].strip())
                words.append({"t": cur["t"], "end": norm[i+1]["end"], "w": c + "k" + tail}); i += 2; continue
        # Decimal continuation: Whisper splits a decimal number into TWO tokens, "2" + ".7"
        # (same failure class as the hyphen continuation below). Grouping can then open a caption
        # with a bare ".7 cents", and the price the whole short is about reads as two fragments.
        # Merge the tail into the previous numeric token and keep the whole span.
        # (new-bottom / kaspa-dagknight-100x, 2026-07-25: "it's at 2 .7 cents".)
        if (re.fullmatch(r"\.\d+[.,!?]*", cur["w"].strip()) and words
                and re.fullmatch(r"\d+", core(words[-1]["w"]))):
            words[-1]["w"] = words[-1]["w"].rstrip() + cur["w"].strip()
            words[-1]["end"] = cur["end"]
            i += 1; continue
        # Hyphen continuation: Whisper emits compound words as TWO tokens, "front" + " -run",
        # "four" + " -year". Grouping can then land the tail in its OWN caption, which renders on
        # screen as a bare "-run." (5 such captions shipped in October-pumps clip 2 before this was
        # caught, 2026-07-23). Merge the tail back into the previous word and keep the whole span.
        # The merge happens AFTER clean_token(), so it can CREATE a token no correction has seen
        # ("post" + "-having" -> "post-having", which shipped uncorrected). Re-run the corrections
        # on the merged token.
        if cur["w"].strip().startswith("-") and len(cur["w"].strip()) > 1 and words:
            words[-1]["w"] = clean_token(words[-1]["w"].rstrip() + cur["w"].strip())
            words[-1]["end"] = cur["end"]
            i += 1; continue
        if words and core(words[-1]["w"]) == c and c and i not in prot:
            i += 1; continue
        words.append({"t": cur["t"], "end": cur["end"], "w": cur["w"]}); i += 1
    return words


def _quote_marks(words: list[CapWord], quote: str) -> tuple[set[int], int]:
    """Resolve --quote 'A:B' into (set_of_open_indices, close_index) over the CLEANED word list.

    ⛔ WHY THIS EXISTS (2026-08-10, tutorial clip 8 `freaking-early-not-degen-impact`): some clips
    contain QUOTED IMAGINED SPEECH, and captioning it flat turns a hypothetical into a claim. That
    clip's whole payload is "I'm going to be like, holy crap, I was so freaking early, like this
    particular token is like 700 million and I got in at like 1.8 million." — a future scene Mike is
    PICTURING. Its clip-plan and tighten-plan both carry a hard caption guard ("never caption or title
    it as a realised trade"), the token is deliberately unnamed, AND the base screen-share happens to
    be a live token page whose market cap is a similar order of magnitude to the figure he says, so a
    flat caption reads as a receipt for a position he does not claim to hold.

    Quotation marks are the correct fix and they are the ONLY one available in the caption domain:
    a colour highlight would EMPHASISE the figures (the opposite of what the guard wants), and a
    PHRASE_CORRECTION cannot be used because that clip shares its audio with its already-shipped
    full-cut twin (clip 4), so any token-keyed rule would silently rewrite the twin's captions too.
    A per-invocation flag cannot: it is scoped to the one command line that passes it.

    Behaviour: an opening `"` on the first word of the span, a closing `"` on its last word, and a
    RE-OPENING `"` on the first word after any pause longer than the group-break threshold (0.45 s)
    inside the span. Re-opening after a break is the standard convention for continued quotation, and
    it is what makes the frame unmissable rather than only visible at the two ends: the caption groups
    a viewer re-engages on after a deliberate beat each carry the mark.

    The marks are PRESENTATIONAL — injected at emit time, never into the token text — so grouping,
    the 0.45 s gap break, the [.?!] sentence break, the word caps and --max-secs are all provably
    untouched. Default "" = off, so every past build re-renders byte-identically.
    """
    if not quote:
        return set(), -1
    a_s, b_s = quote.split(":")
    a, b = float(a_s), float(b_s)
    inside = [i for i, w in enumerate(words) if w["t"] >= a - 1e-6 and w["end"] <= b + 1e-6]
    if not inside:
        raise SystemExit(f"--quote {quote}: no words fall inside that span")
    first, last = inside[0], inside[-1]
    opens = {first}
    for i in range(first + 1, last + 1):
        if words[i]["t"] - words[i - 1]["end"] > 0.45:
            opens.add(i)
    return opens, last


def build_montserrat(words: list[CapWord], var: str, colorize: dict[str, set[str]], max_words: int = 3, max_short: int = 5, max_secs: float = 0.0, quote: str = "") -> str:
    # word caps: max_words normally, up to max_short if every word in the group is very small (<=4 chars).
    # Defaults 3/5 = shorts. LONGFORM-EDITED uses 2/4 (Mike, 2026-06-17) -> --max-words 2 --max-short 4.
    #
    # max_secs = OPTIONAL duration cap on a caption group (0 = OFF, the historical behaviour, so every
    # past build re-renders byte-identically). The word caps + the 0.45 s gap break assume normal
    # delivery; when Mike STRETCHES words for effect they stop bounding anything, because a stretched
    # run has no gaps in it. Real case (tutorial/94x-euphoria-impact, 2026-08-09): "the 550X on NYX on
    # BNB" is five <=4-char words with zero gaps and a 1.98 s "550X", so the 3/5 caps put ONE caption
    # on screen for 4.86 s of continuous speech - roughly double the worst caption ever shipped, and
    # far outside the style guide's ~0.4-0.8 s per group. This is the same guard the sibling
    # arial-black preset has always had (its MAX_SECS = 1.6); montserrat just never got one.
    # Set it ABOVE any deliberately-held vowel in the clip (that clip's protected 2.74 s "ohhh man"
    # forced 2.80), so a genuine sustain still gets ONE caption.
    def is_short(x: CapWord) -> bool: return len(re.sub(r"[^a-z0-9]", "", x["w"].lower())) <= 4
    chunks, cur = [], []
    for j, w in enumerate(words):
        # decide the cap from the group INCLUDING w, then flush BEFORE adding if it would overflow
        tentative = cur + [w]
        cap = max_short if all(is_short(x) for x in tentative) else max_words
        too_long = bool(max_secs) and bool(cur) and (w["end"] - cur[0]["t"]) > max_secs
        if cur and (len(tentative) > cap or too_long):
            chunks.append(cur); cur = [w]
        else:
            cur = tentative
        gap_next = (words[j+1]["t"] - w["end"]) if j+1 < len(words) else 99
        if gap_next > 0.45 or re.search(r"[.?!]$", w["w"]):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)

    def colour(tok: str) -> str:
        clean = tok.lower().strip(".,!?'\"")
        for tag, words_ in colorize.items():
            if clean in words_:
                return f"<{tag}>{tok}</{tag}>"
        return tok

    # Quoted-imagined-speech marks (see _quote_marks). PRESENTATIONAL ONLY: resolved against the
    # already-built `chunks`, injected into the emitted text, never into a token, so nothing above
    # this line can be affected by them.
    q_open, q_close = _quote_marks(words, quote)
    q_idx = {id(w): i for i, w in enumerate(words)}

    def deco(x: CapWord) -> str:
        i = q_idx[id(x)]
        s = colour(x["w"])
        if i in q_open:
            s = '"' + s
        if i == q_close:
            s = s + '"'
        return s

    lines = [f"export const {var}: {{ t: number; h: string }}[] = ["]
    for c in chunks:
        text = " ".join(deco(x) for x in c)
        text = re.sub(r"\s+([.,?!%])", r"\1", text)
        text = re.sub(r"[,]+$", "", text).strip().replace("'", "\\'")
        lines.append(f"  {{ t: {c[0]['t']:6.2f}, h: '{text}' }},")
    lines.append("];")
    return "\n".join(lines)


def build_arial_black(words: list[CapWord]) -> str:
    MAX_WORDS, MAX_SECS = 4, 1.6
    groups, cur = [], []

    def flush():
        if cur:
            groups.append({
                "text": re.sub(r"[.,!?]", "", " ".join(x["w"] for x in cur).upper()),
                "start": cur[0]["t"], "end": cur[-1]["end"],
                "words": [{"w": re.sub(r"[.,!?]", "", x["w"].upper()), "start": x["t"], "end": x["end"]} for x in cur],
            })
    for w in words:
        if cur and (len(cur) >= MAX_WORDS or (w["end"] - cur[0]["t"]) > MAX_SECS):
            flush(); cur = []
        cur.append(w)
        if re.search(r"[.!?]$", w["w"]):
            flush(); cur = []
    flush()
    return json.dumps(groups, indent=2, ensure_ascii=False)


def main():
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--words", help="whisper word-timestamps JSON")
    src.add_argument("--transcribe", help="video/audio file to transcribe with local whisper")
    ap.add_argument("--style", required=True, choices=["montserrat", "arial-black"])
    ap.add_argument("--var", default="CAPTIONS", help="TS const name (montserrat)")
    ap.add_argument("--colorize", default="", help="montserrat tags, e.g. 'g=kaspa,tao y=353x,58x'")
    ap.add_argument("--max-words", type=int, default=3, help="montserrat: max words/line (longform=2)")
    ap.add_argument("--max-short", type=int, default=5, help="montserrat: max if all words small (longform=4)")
    ap.add_argument("--max-secs", type=float, default=0.0,
                    help="montserrat: OPTIONAL max seconds per caption group (0 = off, historical default). "
                         "Use on clips with STRETCHED words, where the word caps and the 0.45s gap break "
                         "stop bounding anything; set it above any deliberately-held vowel.")
    ap.add_argument("--quote", default="",
                    help="montserrat: 'A:B' seconds — wrap the words in that span in quotation marks "
                         "as QUOTED IMAGINED/REPORTED SPEECH (opening mark on the first word, closing "
                         "on the last, re-opened after every pause > 0.45 s). Presentational only, "
                         "grouping is untouched; '' = off. Use when a clip voices a future "
                         "hypothetical that a flat caption would read as a claim.")
    ap.add_argument("--out", help="output file (default stdout)")
    args = ap.parse_args()

    raw = transcribe(args.transcribe) if args.transcribe else load_words(args.words)
    words = apply_phrases(cleanup(raw))
    print(f"clean words: {len(words)}  end: {words[-1]['end']:.2f}s", file=sys.stderr)
    if args.style == "montserrat":
        colorize = {}
        for part in args.colorize.split():
            if "=" in part:
                tag, ws = part.split("=", 1)
                # Separator: "," normally, or "|" when the LIST ITSELF contains a comma. A money
                # figure is emitted by cleanup()/PHRASE_CORRECTIONS as ONE token with a thousands
                # comma in it ("$1,500"), which a comma-split can never express - it would silently
                # register the two halves "$1" and "500" and colour nothing (my-new-100x clip 5,
                # 2026-08-28). If the value contains a "|", split on that instead. Fully backward
                # compatible: no existing --colorize value contains a pipe, so every past build
                # re-renders byte-identically.
                sep = "|" if "|" in ws else ","
                colorize[tag] = set(w.lower() for w in ws.split(sep) if w)
        out = build_montserrat(words, args.var, colorize, args.max_words, args.max_short,
                               args.max_secs, args.quote)
    else:
        out = build_arial_black(words)

    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        open(args.out, "w", encoding="utf-8").write(out + "\n")
        print(f"wrote {args.out}", file=sys.stderr)
    else:
        print(out)


if __name__ == "__main__":
    main()
