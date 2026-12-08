"""SFX-masking batch (row 7a): 2 staggered word-aligned windows per cue x (encode-matched control, offline mix)."""
import json
W = {
    "c0whoosh":  [(0.00, 2.38), (0.00, 1.58)],
    "c1rev":     [(0.30, 2.38), (0.00, 1.30)],
    "c2cinwh":   [(3.60, 6.60), (2.30, 5.95)],
    "c3whoosh":  [(7.12, 10.18), (7.60, 9.44)],
    "c4ding":    [(10.50, 13.50), (11.20, 14.05)],
    "c5cartoon": [(13.10, 16.20), (13.70, 15.85)],
    "c6card":    [(15.80, 18.10), (16.30, 18.96)],
    "c7whoosh4": [(21.10, 23.40), (20.90, 22.95)],
    "c8ching":   [(24.40, 27.30), (25.00, 27.30)],
    "c9kick":    [(26.90, 29.40), (26.10, 28.40)],
}
jobs = []
for cue, wins in W.items():
    for k, (a, b) in enumerate(wins):
        for src in ("control", "mix"):
            jobs.append({"id": f"{cue}-w{k}-{src}", "audio": f"{src}.m4a", "model": "medium.en", "clip": f"{a:.2f},{b:.2f}", "language": "en"})
json.dump(jobs, open("jobs-sfx.json", "w"), indent=1)
print(len(jobs), "jobs")
