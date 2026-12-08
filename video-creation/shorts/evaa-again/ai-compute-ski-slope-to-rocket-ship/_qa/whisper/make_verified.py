"""whisper-words.json -> whisper-words-verified.json (token merges / same-count fixes only; nothing longer than it replaces).
  0.44-1.70  seven and a half times -> 7.5x   (token MERGE: the stat as a number, house style for NN x)
  11.58-12.28 coin's charge -> coins chart    (clip-plan stt_caption_fixes "EI coins chart" -> "AI coins chart", ~2051)
  10.26-11.00 mind boggling. -> mind-boggling. (token merge, hyphen; no em dash)
  optional DROP_WANT_TO: 23.98-24.18 "want to" removed (clip-plan: "It's no longer going to look like a ski slope")"""
import json, sys, copy
DROP_WANT_TO = len(sys.argv) > 1 and sys.argv[1] == "drop-want-to"
d = json.load(open("whisper-words.json", encoding="utf-8"))
out = copy.deepcopy(d)
for seg in out["segments"]:
    ws = seg.get("words", [])
    new = []
    i = 0
    while i < len(ws):
        w = ws[i]; tok = w["word"].strip()
        nxt = [x["word"].strip().lower().strip(".,") for x in ws[i:i+5]]
        if nxt == ["seven", "and", "a", "half", "times"] and abs(w["start"] - 0.44) < 0.05:
            new.append({**w, "word": " 7.5x", "end": ws[i+4]["end"]}); i += 5; continue
        if tok == "coin's" and abs(w["start"] - 11.58) < 0.05:
            new.append({**w, "word": " coins"}); i += 1; continue
        if tok == "charge" and abs(w["start"] - 12.10) < 0.05:
            new.append({**w, "word": " chart"}); i += 1; continue
        if tok == "mind" and i + 1 < len(ws) and ws[i+1]["word"].strip().startswith("boggling"):
            new.append({**w, "word": " mind-" + ws[i+1]["word"].strip(), "end": ws[i+1]["end"]}); i += 2; continue
        if DROP_WANT_TO and tok == "want" and abs(w["start"] - 23.98) < 0.05 and ws[i+1]["word"].strip() == "to":
            i += 2; continue
        new.append(w); i += 1
    seg["words"] = new
json.dump(out, open("whisper-words-verified.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote whisper-words-verified.json", "(want to DROPPED)" if DROP_WANT_TO else "(want to kept)")
