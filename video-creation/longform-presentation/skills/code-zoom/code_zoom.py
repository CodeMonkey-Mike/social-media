"""Code zoom (v1, Mike reviewed 2026-12-01 on type-conversion; doc code-zoom.md): a magnifier bubble, a pill, over the line Mike is typing on in a
VS Code screen recording, and over the terminal output right after he runs the script. Everything else in the frame
(the explorer, the rest of the code, his webcam bottom right) stays exactly as recorded.

  python code_zoom.py analyze "<master>"     per-frame activity -> <project>/_zoom/signals.json  (~1.5 min / 4 min video)
  python code_zoom.py plan "<master>"        the bubble episodes -> <project>/_zoom/plan.json (readable, hand-editable)
  python code_zoom.py render "<master>" --out "<mp4>" [--from S --to S] [--audio <wav|mp4>]

How it finds the spots (no OCR, pixels only):
  * the editor's CURRENT-LINE box (the two faint grey rules VS Code draws above and below the cursor line) gives the
    cursor line on every frame;
  * TYPING = frame-to-frame changes ON that line (the 2 px cursor blink, the mouse I-beam elsewhere, the IntelliSense
    popups below the line and the faint inline-blame text are all filtered out);
  * a RUN = several terminal rows changing at once; the output rows are the rows between the command that ran (its row
    has the shell-integration dot at x~409, and its wrapped continuation rows reach the panel's right edge) and the new
    prompt (hollow dot). The mouse moving over the terminal afterwards keeps that bubble open (he is pointing at it).

The bubble: the source band (the cursor line + the line above, line numbers included) magnified ZOOM x, anchored at
its bottom-left corner so it grows UP and RIGHT out of the line it magnifies: the popups under the line stay visible,
the webcam is never covered. It opens 0.35 s before the first keystroke (offline, so it can lead), holds 1 s after the
last, glides when the line changes, and morphs straight into the terminal bubble when he runs the script.

Layout constants below are this recording's OBS scene (VS Code light theme, explorer left, terminal panel bottom,
webcam PiP bottom right at x>=1366, y>=395); every Learning Python episode uses the same scene.
"""
import argparse
import json
import subprocess
import sys
from collections import deque
from pathlib import Path
from typing import Any, Callable, Iterator

import cv2
import numpy as np  # Types: the checker's environment has no numpy or cv2, so a frame, mask or array is typed Any

W, H, FPS = 1920, 1080, 30

# ---- layout (this OBS scene) -------------------------------------------------------------------------------------
EDITOR = (460, 118, 1800, 805)       # code text area x0 y0 x1 y1 (minimap at x>1800 excluded)
GUTTER_X = 418                       # a bubble's source starts here (line numbers included)
CAM_X, CAM_Y = 1366, 395             # webcam PiP occupies x >= CAM_X and y >= CAM_Y: never read, never covered
TERM = (400, 858, 1365, 1078)        # terminal text area, left of the webcam
TERM_TEXT_X = 415                    # terminal text starts here (the decoration dots sit at x 403-414)
TERM_ROW0, TERM_ROW_H = 872.0, 19.53 # centre of the terminal's first text row, row pitch
HL_PROBE = (1000, 1360)              # columns used to find the current-line rules (rarely any text this far right)
LINE_H = 21.4                        # editor line pitch
TOP_LIMIT = 40                       # a bubble never rises above the title bar
LEFT_LIMIT = 60                      # ...nor left of the activity bar
RIGHT_FREE = 1880                    # right limit above the webcam
RIGHT_CAM = CAM_X - 10               # right limit when the bubble reaches the webcam's rows

# ---- look --------------------------------------------------------------------------------------------------------
ZOOM = 2.5                           # editor magnification (Mike 2026-12-01: 2.0 "a little bit bigger")
ZOOM_TERM = 2.5                      # terminal magnification (reduced automatically for wide/tall output)
ZOOM_MIN = 1.5
LINES_ABOVE = 1                      # editor band = the cursor line + this many lines above it
PAD_X = 40                           # source padding right of the text
MIN_SRC_W = 380
RADIUS_MAX = 64                      # pill = radius h/2, capped
SHAPE_PAD = 10                       # display px of padding between the magnified text and the pill's edge
BORDER_PX = 3.0
ACCENT_BGR = (212, 120, 0)           # VS Code blue #0078D4
SHADOW_SIGMA, SHADOW_DY, SHADOW_OP = 14.0, 10, 0.30

# ---- timing (seconds) --------------------------------------------------------------------------------------------
LEAD = 0.35                          # open this long before the first keystroke
HOLD = 1.0                           # stay open this long after the last keystroke
EP_GAP = 1.3                         # keystrokes closer than this are one episode
TERM_HOLD = 3.5                      # terminal bubble stays this long after the output lands...
TERM_PTR_HOLD = 1.0                  # ...or this long after the mouse last moved over the terminal
TERM_MAX = 10.0
TERM_MAX_MERGED = 15.0              # ...unless he keeps selecting / pointing at the same output
TERM_PROTECT = 2.5                   # an editor episode of < 4 keys inside a terminal bubble's first 2.5 s is ignored
BRIDGE = 0.45                        # a gap shorter than this between two episodes morphs instead of close+open
OPEN_S, CLOSE_S = 0.30, 0.25
GLIDE_SIGMA = 4.0                    # frames: smoothing of the bubble's geometry inside an open run


def project_dir(master: Path) -> Path:
    return master.parent.parent if master.parent.name == "raw" else master.parent


def decode(master: Path, start: float | None = None, dur: float | None = None, fmt: str = "gray", frames: int | None = None) -> Iterator[Any]:
    cmd = ["ffmpeg", "-v", "error"]
    if start is not None:
        cmd += ["-ss", f"{start:.3f}"]
    if dur is not None:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-i", str(master)] + (["-frames:v", str(frames)] if frames else []) + ["-f", "rawvideo", "-pix_fmt", fmt, "-"]
    ch = 1 if fmt == "gray" else 3
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=W * H * ch * 2)
    assert p.stdout is not None
    n = W * H * ch
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        yield np.frombuffer(buf, np.uint8).reshape((H, W) if ch == 1 else (H, W, 3))
    p.wait()


def grab(master: Path, t: float, fmt: str = "gray") -> Any:
    for f in decode(master, start=t, fmt=fmt, frames=1):
        return f
    raise RuntimeError(f"no frame at {t}")


# ================================================== analyze ======================================================
K3 = np.ones((3, 3), np.uint8)


def components(mask: Any, ox: int, oy: int) -> list[tuple[int, int, int, int, int]]:
    n, _, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(mask, K3), 8)
    return [(int(x + ox), int(y + oy), int(w), int(h), int(a)) for x, y, w, h, a in st[1:n]]


def find_hl(g: Any) -> tuple[int, int] | None:
    """The current-line box: two faint grey rules ~20 px apart spanning the probe columns."""
    band = g[EDITOR[1]:EDITOR[3], HL_PROBE[0]:HL_PROBE[1]]
    frac = ((band >= 224) & (band <= 248)).mean(axis=1)
    ys = np.where(frac > 0.85)[0] + EDITOR[1]
    if len(ys) == 0:
        return None
    rules, cur = [], [ys[0]]
    for y in ys[1:]:
        if y - cur[-1] <= 2:
            cur.append(y)
        else:
            rules.append(cur)
            cur = [y]
    rules.append(cur)
    for a, b in zip(rules, rules[1:]):
        if 14 <= b[0] - a[-1] <= 24:
            return int(a[0]), int(b[-1])
    return None


def ink_right(g: Any, y0: float, y1: float, x0: int, x1: int, thr: int = 170) -> int | None:
    y0, y1 = max(0, int(y0)), min(H, int(y1))
    if y1 <= y0:
        return None
    cols = np.where((g[y0:y1, x0:x1] < thr).any(axis=0))[0]
    return int(cols[-1] + x0) if len(cols) else None


def cmd_analyze(master: Path):
    out = project_dir(master) / "_zoom" / "signals.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    rows, prev, hl_prev = [], None, None
    blinks = deque()            # recent small terminal components (frame, x, y, w): a repeat in place = cursor blink
    ex0, ey0, ex1, ey1 = EDITOR
    tx0, ty0, tx1, ty1 = TERM
    for i, g in enumerate(decode(master)):
        hl = find_hl(g)
        r: dict[str, tuple[int, int] | int | list[int] | None] = {"hl": hl}
        if prev is not None:
            # ---- typing: changes on the cursor line --------------------------------------------------------------
            d = (cv2.absdiff(g[ey0:ey1, ex0:ex1], prev[ey0:ey1, ex0:ex1]) > 80).astype(np.uint8)
            d[CAM_Y - ey0:, CAM_X - ex0:] = 0
            band = hl or hl_prev
            ta, xs = 0, []
            if band and d.any():
                for x, y, w, h, a in components(d, ex0, ey0):
                    cy = y + h / 2
                    if w >= 7 and h <= 30 and band[0] - 2 <= cy <= band[1] + 2:
                        ta += a
                        xs += [x, x + w]
            r["ta"] = ta
            if xs:
                r["tx"] = [min(xs), max(xs)]
            # ---- terminal: runs + the pointer --------------------------------------------------------------------
            d = (cv2.absdiff(g[ty0:ty1, tx0:tx1], prev[ty0:ty1, tx0:tx1]) > 80).astype(np.uint8)
            if d.any():
                cs = components(d, tx0, ty0)
                big = [c for c in cs if c[4] >= 40]
                r["te"] = sum(c[4] for c in big)
                r["tr"] = len({int((c[1] + c[3] / 2 - ty0) // 19.5) for c in big})
                while blinks and blinks[0][0] < i - 45:
                    blinks.popleft()
                ptr = 0
                for x, y, w, h, a in cs:
                    if a < 450 and w <= 32 and h <= 28 and a >= 40:
                        if not any(abs(x - bx) <= 3 and abs(y - by) <= 3 and abs(w - bw) <= 3 for _, bx, by, bw in blinks):
                            ptr += 1
                        blinks.append((i, x, y, w))
                if ptr and len(cs) <= 4:
                    r["tp"] = 1
        # ---- the text extent of the cursor line and the line above (sets the bubble width) ------------------------
        if hl:
            xr = RIGHT_FREE if hl[1] < CAM_Y else CAM_X - 1
            r["ir"] = ink_right(g, hl[0] - LINES_ABOVE * LINE_H, hl[1], ex0, min(xr, ex1))
        rows.append(r)
        prev, hl_prev = g, (hl or hl_prev)
        if i % 900 == 0:
            print(f"  {i / FPS:6.1f} s", flush=True)
    json.dump({"master": str(master), "fps": FPS, "frames": rows}, out.open("w"), separators=(",", ":"))
    print(f"signals: {len(rows)} frames -> {out}")


# ==================================================== plan =======================================================
def group(idx: list[int], gap: int) -> list[list[int]]:
    eps = []
    for i in idx:
        if eps and i - eps[-1][-1] <= gap:
            eps[-1].append(i)
        else:
            eps.append([i])
    return eps


def term_rows(g: Any) -> list[tuple[int, int, str | None, int]]:
    """Text rows of the terminal on its fixed row grid (xterm scrolls by whole rows): (top, bottom, dot, ink_right) top
    to bottom, empty rows dropped. dot = 'cmd' (filled shell-integration dot), 'prompt' (hollow) or None. ink_right
    stops at the first gap of 60+ px, so the mouse I-beam parked to the right of a short line does not widen it."""
    out = []
    y = TERM_ROW0
    while y + TERM_ROW_H / 2 <= TERM[3]:
        top, bot = int(round(y - TERM_ROW_H / 2 + 0.5)), int(round(y + TERM_ROW_H / 2 - 0.5))
        cols = np.where((g[top:bot, TERM_TEXT_X:TERM[2]] < 150).sum(axis=0) >= 2)[0]
        if len(cols):
            right = cols[0]
            for c in cols[1:]:
                if c - right > 60:
                    break
                right = c
            dmin = int(g[top:bot, 403:415].min())
            dot = "cmd" if dmin < 150 else ("prompt" if dmin < 215 else None)
            out.append((top, bot, dot, int(right + TERM_TEXT_X)))
        y += TERM_ROW_H
    return out


def output_rows(rows: list[tuple[int, int, str | None, int]]) -> list[tuple[int, int, str | None, int]]:
    """The rows printed by the last command: after the last 'cmd' row (and its wrapped continuation rows) and before
    the final prompt."""
    cmds = [k for k, r in enumerate(rows) if r[2] == "cmd"]
    if not cmds:
        return []
    k = cmds[-1]
    end = next((j for j in range(k + 1, len(rows)) if rows[j][2] in ("cmd", "prompt")), len(rows))
    j = k
    while j + 1 < end and (rows[j][3] or 0) >= TERM[2] - 12:     # wrapped: the row above reaches the right edge
        j += 1
    return rows[j + 1:end]


def fit(src: tuple[float, float, float, float], anchor: tuple[float, float], zoom: float, right_limit: float) -> tuple[float, tuple[float, float]]:
    """Zoom + the shift that keeps the magnified rect inside the allowed area. Returns zoom, (dx, dy)."""
    x0, y0, x1, _ = src
    ax, ay = anchor
    z = zoom
    avail = right_limit - LEFT_LIMIT
    if (x1 - x0) * z > avail:
        z = max(ZOOM_MIN, avail / (x1 - x0))
    dx0, dy0 = ax + z * (x0 - ax), ay + z * (y0 - ay)
    dx1 = ax + z * (x1 - ax)
    dx = min(0.0, right_limit - dx1)
    dx = max(dx, LEFT_LIMIT - dx0)
    dy = max(0.0, TOP_LIMIT - dy0)
    return z, (dx, dy)


def cmd_plan(master: Path):
    pdir = project_dir(master)
    sig = json.loads((pdir / "_zoom" / "signals.json").read_text())
    fr = sig["frames"]
    n = len(fr)
    f: Callable[[float], int] = lambda s: int(round(s * FPS))

    # ---- editor episodes -----------------------------------------------------------------------------------------
    act = [i for i, r in enumerate(fr) if r.get("ta", 0) >= 25]
    episodes: list[dict[str, Any]] = []
    for ep in group(act, f(EP_GAP)):
        if len(ep) < 2:
            continue
        a, b = max(0, ep[0] - f(LEAD)), min(n - 1, ep[-1] + f(HOLD))
        hl0 = fr[ep[0]]["hl"]
        if not hl0:
            continue
        irs = [fr[i].get("ir") or 0 for i in range(ep[0], ep[-1] + 1)] + [r.get("tx", [0, 0])[1] for r in fr[ep[0]:ep[-1] + 1]]
        x1 = max(GUTTER_X + MIN_SRC_W, max(irs) + PAD_X)
        episodes.append({"kind": "editor", "start": a, "end": b, "first_key": ep[0], "last_key": ep[-1],
                         "keys": len(ep), "src_x1": int(x1)})

    # ---- terminal episodes ---------------------------------------------------------------------------------------
    # a terminal "event" = several rows changing at once: a run, a clear, or a mouse selection over the output.
    runs = [i for i, r in enumerate(fr) if r.get("te", 0) >= 1200 and r.get("tr", 0) >= 2]
    ptr = [i for i, r in enumerate(fr) if r.get("tp")]
    evs = group(runs, f(1.5))
    for k, ev in enumerate(evs):
        nxt = evs[k + 1][0] if k + 1 < len(evs) else n
        a = max(0, ev[0] - f(0.1))
        b = ev[-1] + f(TERM_HOLD)
        for i in ptr:
            if ev[-1] < i <= b and i <= ev[0] + f(TERM_MAX):
                b = max(b, i + f(TERM_PTR_HOLD))
        b = min(b, ev[0] + f(TERM_MAX), nxt - 1, n - 1)       # a later run / clear ends this bubble
        g = grab(master, min(ev[0] + f(0.7), nxt - 1) / FPS)    # the output, settled, before anything else changes
        outs = output_rows(term_rows(g))
        if not outs:
            print(f"  terminal change at {ev[0] / FPS:.1f}s: no output rows (a clear), no bubble")
            continue
        sig_out = [o[0] for o in outs]
        src_x1 = max(TERM_TEXT_X + 260, max(o[3] or 0 for o in outs) + PAD_X)
        last = next((e for e in reversed(episodes) if e["kind"] == "terminal"), None)
        if last and last["sig"] == sig_out and a - last["end"] <= f(2.0):
            last["end"] = max(last["end"], min(b, last["start"] + f(TERM_MAX_MERGED)))   # same output: he is
            last["src"][2] = max(last["src"][2], src_x1)                                  # selecting / pointing at it
            continue
        episodes.append({"kind": "terminal", "start": a, "end": b, "run": ev[0], "sig": sig_out, "src": [TERM_TEXT_X - 6, outs[0][0] - 1, src_x1, outs[-1][1] + 1], "rows": len(outs)})

    # ---- resolve overlaps: the later-starting episode wins from its start, except that a couple of stray "keys"
    # (focus moving to the terminal repaints the cursor line) never cut a fresh terminal bubble short ----------------
    terms = [e for e in episodes if e["kind"] == "terminal"]
    episodes = [e for e in episodes if not (e["kind"] == "editor" and e["keys"] < 4 and any(
        t["start"] <= e["start"] < t["start"] + f(TERM_PROTECT) for t in terms))]
    episodes.sort(key=lambda e: e["start"])
    for e, nxt in zip(episodes, episodes[1:]):
        if e["end"] >= nxt["start"]:
            e["end"] = nxt["start"] - 1
    episodes = [e for e in episodes if e["end"] - e["start"] >= f(0.5)]
    for e in episodes:
        e["t"] = [round(e["start"] / FPS, 2), round(e["end"] / FPS, 2)]
    plan = {"master": str(master), "fps": FPS, "frames": n, "episodes": episodes}
    out = pdir / "_zoom" / "plan.json"
    out.write_text(json.dumps(plan, indent=1))
    ed = sum(1 for e in episodes if e["kind"] == "editor")
    shown = sum(e["end"] - e["start"] + 1 for e in episodes) / FPS
    print(f"plan: {ed} editor + {len(episodes) - ed} terminal bubbles, open {shown:.0f} s of {n / FPS:.0f} s -> {out}")
    for e in episodes:
        extra = f"keys={e['keys']}" if e["kind"] == "editor" else f"rows={e['rows']}"
        print(f"  {e['kind']:8s} {e['t'][0]:7.2f} -> {e['t'][1]:7.2f}  {extra}")


# =================================================== render ======================================================
def per_frame_targets(plan: dict[str, Any], sig: dict[str, Any]) -> list[tuple[float, ...] | None]:
    """frame -> (src x0 y0 x1 y1, anchor ax ay, zoom, shift dx dy) or None, before smoothing."""
    fr = sig["frames"]
    n = plan["frames"]
    tgt: list[tuple[float, ...] | None] = [None] * n
    for e in plan["episodes"]:
        if e["kind"] == "editor":
            hl = fr[e["first_key"]]["hl"]
            for i in range(e["start"], e["end"] + 1):
                if i >= e["first_key"] and fr[i]["hl"]:
                    hl = fr[i]["hl"]
                y0 = hl[0] - LINES_ABOVE * LINE_H + 1   # whole lines only: the cursor line's box + the line(s) above
                y1 = hl[1]                              # (the popups start right under the lower rule)
                src = (GUTTER_X, y0, e["src_x1"], y1)
                anchor = (GUTTER_X, y1)
                rl = RIGHT_FREE if y1 < CAM_Y else RIGHT_CAM
                z, sh = fit(src, anchor, ZOOM, rl)
                tgt[i] = (*src, *anchor, z, *sh)
        else:
            x0, y0, x1, y1 = e["src"]
            src = (x0, y0, x1, y1)
            anchor = (x0, y1)
            h = y1 - y0
            z = min(ZOOM_TERM, max(ZOOM_MIN, (y1 - 300) / h))
            z, sh = fit(src, anchor, z, RIGHT_CAM)
            for i in range(e["start"], e["end"] + 1):
                tgt[i] = (*src, *anchor, z, *sh)
    # bridge short gaps so consecutive bubbles morph instead of close + open
    gap = int(round(BRIDGE * FPS))
    i = 0
    while i < n:
        if tgt[i] is None and i > 0 and tgt[i - 1] is not None:
            j = i
            while j < n and tgt[j] is None:
                j += 1
            if j < n and j - i <= gap:
                for k in range(i, j):
                    tgt[k] = tgt[i - 1]
            i = j
        else:
            i += 1
    return tgt


def smooth_runs(tgt: list[tuple[float, ...] | None]) -> tuple[list[Any | None], Any]:
    """Gaussian-smooth the geometry inside each open run; presence p per frame (open/close ramps)."""
    n = len(tgt)
    geo: list[Any | None] = [None] * n
    pres = np.zeros(n)
    i = 0
    o, c = int(round(OPEN_S * FPS)), int(round(CLOSE_S * FPS))
    while i < n:
        if tgt[i] is None:
            i += 1
            continue
        j = i
        while j < n and tgt[j] is not None:
            j += 1
        arr = np.array(tgt[i:j], dtype=np.float64)
        pad = int(GLIDE_SIGMA * 3)
        ext = np.concatenate([np.repeat(arr[:1], pad, 0), arr, np.repeat(arr[-1:], pad, 0)])
        k = np.exp(-0.5 * (np.arange(-pad, pad + 1) / GLIDE_SIGMA) ** 2)
        k /= k.sum()
        sm = np.stack([np.convolve(ext[:, m], k, mode="same")[pad:-pad] for m in range(arr.shape[1])], 1)
        for k2 in range(j - i):
            geo[i + k2] = sm[k2]
            t_in = min(1.0, (k2 + 1) / o)
            t_out = min(1.0, (j - i - k2) / c)
            pres[i + k2] = min(1 - (1 - t_in) ** 3, 1 - (1 - t_out) ** 2)
        i = j
    return geo, pres


def sd_round_rect(xx: Any, yy: Any, x0: float, y0: float, x1: float, y1: float, r: float) -> Any:
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    bx, by = (x1 - x0) / 2 - r, (y1 - y0) / 2 - r
    qx, qy = np.abs(xx - cx) - bx, np.abs(yy - cy) - by
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def draw_bubble(frame: Any, g: Any, p: float) -> None:
    x0, y0, x1, y1, ax, ay, z, dx, dy = g
    s = 1 + (z - 1) * p
    pad = SHAPE_PAD * p
    sx, sy = dx * p, dy * p - pad              # lift so the pill's padded bottom edge sits on the source's bottom
    d0x, d0y = ax + s * (x0 - ax) + sx, ay + s * (y0 - ay) + sy
    d1x, d1y = ax + s * (x1 - ax) + sx, ay + s * (y1 - ay) + sy
    c0x, c0y = d0x, d0y                        # where the source's top-left lands
    d0x, d0y, d1x, d1y = d0x - pad, d0y - pad, d1x + pad, d1y + pad
    m = int(SHADOW_SIGMA * 3 + SHADOW_DY + 4)
    rx0, ry0 = max(0, int(np.floor(d0x)) - m), max(0, int(np.floor(d0y)) - m)
    rx1, ry1 = min(W, int(np.ceil(d1x)) + m), min(H, int(np.ceil(d1y)) + m)
    rw, rh = rx1 - rx0, ry1 - ry0
    # content = EXACTLY the source rect, the pill's padding filled with the editor background: whatever sits just
    # outside the band (an IntelliSense popup, the next prompt, half a line above) never leaks into the pill
    cx0, cy0 = max(0, int(round(x0))), max(0, int(round(y0)))
    cx1, cy1 = min(W, int(round(x1))), min(H, int(round(y1)))
    crop = frame[cy0:cy1, cx0:cx1]
    bg = [float(v) for v in np.median(crop.reshape(-1, 3), axis=0)]
    tx = c0x - s * (x0 - cx0) - rx0             # dst = s * (crop coords) + t   (ROI coordinates)
    ty = c0y - s * (y0 - cy0) - ry0
    M = np.float32([[s, 0, tx], [0, s, ty]])
    content = cv2.warpAffine(crop, M, (rw, rh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT,
                             borderValue=bg).astype(np.float32)
    yy, xx = np.mgrid[ry0:ry1, rx0:rx1].astype(np.float32) + 0.5
    r = min(RADIUS_MAX, (d1y - d0y) / 2)
    sd = sd_round_rect(xx, yy, d0x, d0y, d1x, d1y, r)
    a = np.clip(0.5 - sd, 0, 1)
    shadow_mask = np.zeros((rh, rw), np.float32)
    shadow_mask[SHADOW_DY:, :] = a[:rh - SHADOW_DY, :]
    sh = cv2.GaussianBlur(shadow_mask, (0, 0), SHADOW_SIGMA) * SHADOW_OP * p
    roi = frame[ry0:ry1, rx0:rx1].astype(np.float32)
    roi *= (1 - sh)[..., None]
    roi = roi * (1 - a)[..., None] + content * a[..., None]
    ring = np.clip(BORDER_PX / 2 + 0.5 - np.abs(sd + BORDER_PX / 2), 0, 1) * min(1.0, p * 1.5)
    roi = roi * (1 - ring)[..., None] + np.array(ACCENT_BGR, np.float32) * ring[..., None]
    frame[ry0:ry1, rx0:rx1] = np.clip(roi + 0.5, 0, 255).astype(np.uint8)


def cmd_render(master: Path, out: Path, t_from: float | None = None, t_to: float | None = None, audio: str | None = None, crf: int = 18, preset: str = "medium") -> None:
    pdir = project_dir(master)
    sig = json.loads((pdir / "_zoom" / "signals.json").read_text())
    plan = json.loads((pdir / "_zoom" / "plan.json").read_text())
    geo, pres = smooth_runs(per_frame_targets(plan, sig))
    start = int(round((t_from or 0) * FPS))
    end = plan["frames"] if t_to is None else min(plan["frames"], int(round(t_to * FPS)))
    dur = (end - start) / FPS
    out.parent.mkdir(parents=True, exist_ok=True)
    enc = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    enc += ["-ss", f"{start / FPS:.3f}", "-t", f"{dur:.3f}", "-i", str(audio or master)]
    enc += ["-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", str(crf), "-preset", preset, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", str(out)]
    pe = subprocess.Popen(enc, stdin=subprocess.PIPE)
    assert pe.stdin is not None
    k = start
    for frame in decode(master, start=start / FPS if start else None, dur=dur, fmt="bgr24"):
        if k >= end:
            break
        if pres[k] > 0.002 and geo[k] is not None:
            frame = frame.copy()
            draw_bubble(frame, geo[k], float(pres[k]))
        pe.stdin.write(frame.tobytes())
        k += 1
        if (k - start) % 900 == 0:
            print(f"  {k / FPS:6.1f} s", flush=True)
    pe.stdin.close()
    pe.wait()
    print(f"rendered {k - start} frames ({start / FPS:.2f}-{k / FPS:.2f} s) -> {out}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["analyze", "plan", "render"])
    ap.add_argument("master")
    ap.add_argument("--out")
    ap.add_argument("--from", dest="t_from", type=float)
    ap.add_argument("--to", dest="t_to", type=float)
    ap.add_argument("--audio")
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--preset", default="medium")
    a = ap.parse_args()
    master = Path(a.master).resolve()
    if a.step == "analyze":
        cmd_analyze(master)
    elif a.step == "plan":
        cmd_plan(master)
    else:
        if not a.out:
            sys.exit("--out is required for render")
        cmd_render(master, Path(a.out).resolve(), a.t_from, a.t_to, a.audio, a.crf, a.preset)


if __name__ == "__main__":
    main()
