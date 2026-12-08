"""whisper-words.json -> whisper-words-verified.json (token merges / same-count fixes only; nothing longer than it replaces).
Run from the clip folder.
  7.68-8.10   "Ava."      -> "evaa."  (STT garble; the token is EVAA, BROLL-PLAN transcript notes)
  18.16-18.96 "2" ".9"    -> "2.9"    (token MERGE)
  26.34-26.94 "20" "X"    -> "20x"    (token MERGE, house style for NN x)
RETIMES (same token, onset only), from the encode-matched control's RMS + a whole-file medium.en word decode:
  "and" 2.38 -> 2.98   (a 2.33-2.98 pause under the intro music was folded into the word; medium.en: 3.00)
  "140" 11.72 -> 11.42 ("network." ends 11.32, real pause 11.32-11.39, speech from 11.42; medium.en collapses "140")"""
import json, copy
d = json.load(open("whisper-words.json", encoding="utf-8"))
out = copy.deepcopy(d)
for seg in out["segments"]:
    ws = seg.get("words", [])
    new, i = [], 0
    while i < len(ws):
        w = ws[i]; tok = w["word"].strip()
        if tok == "and" and abs(w["start"] - 2.38) < 0.05:
            new.append({**w, "start": 2.98}); i += 1; continue
        if tok == "140" and abs(w["start"] - 11.72) < 0.05:
            new.append({**w, "start": 11.42}); i += 1; continue
        if tok == "Ava." and abs(w["start"] - 7.68) < 0.05:
            new.append({**w, "word": " evaa."}); i += 1; continue
        if tok == "2" and i + 1 < len(ws) and ws[i+1]["word"].strip() == ".9" and abs(w["start"] - 18.16) < 0.05:
            new.append({**w, "word": " 2.9", "end": ws[i+1]["end"]}); i += 2; continue
        if tok == "20" and i + 1 < len(ws) and ws[i+1]["word"].strip().lower() == "x" and abs(w["start"] - 26.34) < 0.05:
            new.append({**w, "word": " 20x", "end": ws[i+1]["end"]}); i += 2; continue
        new.append(w); i += 1
    seg["words"] = new
json.dump(out, open("whisper-words-verified.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote whisper-words-verified.json")
