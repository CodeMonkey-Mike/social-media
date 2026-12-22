// reference/SteelWall.tsx: the wall of the order-tickets look and the order of the layers (board-camera.md step 3). To read.
import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';

// World pixels, far larger than anything the camera shows: no move can reach an edge.
const WALL = { l: -1700, t: -700, w: 9400, h: 5100 };
const box: React.CSSProperties = { position: 'absolute', left: WALL.l, top: WALL.t, width: WALL.w, height: WALL.h };
// Pools of light where the work is: left, top, width, height, strength. Warm here; a cold look uses a cold white.
const LIGHTS = [[-1160, 420, 1300, 900, 0.12], [810, 900, 1300, 820, 0.15], [1790, 500, 1500, 1300, 0.10]];

/** Brushed metal, almost plain. The texture is a PICTURE, long horizontal white streaks on transparent, laid over the whole
 *  wall at a quarter strength: the first version drew it far too strong, and a fine pattern of CSS lines shimmers in a slow
 *  push. (The seams below are no pattern: one line every 1100 to 1300 px.) A script that makes one like it:
 *
 *    import numpy as np; from PIL import Image
 *    W, H, RUN = 2600, 1100, 420                                       # RUN = how long a streak is, in pixels
 *    n = np.random.default_rng(7).normal(size=(H // 3, W + RUN))
 *    c = np.cumsum(n, axis=1); s = c[:, RUN:] - c[:, :-RUN]            # each row smeared sideways on its own
 *    a = Image.fromarray(np.clip(28 + 25 * s / s.std(), 0, 255).astype("uint8")).resize((W, H), Image.BICUBIC)
 *    Image.merge("RGBA", [Image.new("L", (W, H), 255)] * 3 + [a]).save("<project>/assets/board/wall-brush.png")
 */
export const Wall: React.FC = () => (
  <>
    <div style={{ ...box, background: '#17191C' }} />
    <Img src={staticFile('board/wall-brush.png')} style={{ ...box, opacity: 0.25 }} />
    {/* the seams between the metal sheets, 1300 x 1100 px each: a dark line with a light one beside it */}
    <div style={{ ...box, background: 'repeating-linear-gradient(90deg,rgba(0,0,0,0) 0 1296px,rgba(0,0,0,.42) 1296px 1299px,rgba(255,255,255,.05) 1299px 1300px) 400px 0,'
      + 'repeating-linear-gradient(180deg,rgba(0,0,0,0) 0 1096px,rgba(0,0,0,.42) 1096px 1099px,rgba(255,255,255,.05) 1099px 1100px) 0 700px' }} />
    {LIGHTS.map(([l, t, w, h, a]) => (
      <div key={l} style={{ position: 'absolute', left: l, top: t, width: w, height: h, background: `radial-gradient(ellipse at 50% 50%,rgba(255,246,222,${a}) 0,rgba(255,246,222,${a / 3}) 42%,rgba(255,246,222,0) 70%)` }} />
    ))}
  </>
);

/** The order of the layers. `camera` = <BoardCamera keys={KEYS} t={t}> with <Wall /> first and the objects after it. */
export const Layers: React.FC<{ css: string; defs: React.ReactNode; camera: React.ReactNode; hud?: string }> = ({ css, defs, camera, hud }) => (
  <AbsoluteFill className="kw" style={{ background: '#17191C' }}>
    <style>{css}</style>
    {defs}{/* the look kit's glyphs and SVG filters (<KwDefs />): without them every glyph and stamp is empty */}
    {camera}
    <div className="vig" />{/* the vignette (and the grain, in a look that has it): fixed to the screen */}
    {hud && <div className="hud">{hud}</div>}
  </AbsoluteFill>
);
