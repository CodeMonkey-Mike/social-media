// StrangeBitcoinVaultTheme.tsx: THE LOOK KIT of "a vault at night", the look of the strange-bitcoin video's board:
// a dark steel wall with a warm lamp, plates with letters cut in and filled with glass that lights up, and Bitcoin's
// real price as a glowing gold wire. Mike approved it on 2026-12-27 (in the project: _previews/board/look-B1.md).
//
// Nothing of the look is retyped here. StrangeBitcoinVaultSystem.ts is the approved stylesheet and its drawn signs,
// copied out by a small script of that project. This file holds what a world needs around them, and nothing else:
// the stylesheet with its pictures found in the public folder, the fonts, the sprite, the palette, and the 2 drawing
// helpers every part shares (a wire, a plate). No object, no cue and no camera lives here.
import React from 'react';
import { continueRender, delayRender, staticFile } from 'remotion';
import { loadFont as loadSairaCondensed } from '@remotion/google-fonts/SairaCondensed';
import { loadFont as loadSaira } from '@remotion/google-fonts/Saira';
import { VAULT_LOOK_CSS, VAULT_SPRITE } from './StrangeBitcoinVaultSystem';

// The 2 families of the look sheet: names and numbers, and small print. Loaded here so a still waits for them.
loadSairaCondensed('normal', { weights: ['700', '800'], subsets: ['latin'] });
loadSaira('normal', { weights: ['600'], subsets: ['latin'] });

// ───────────────────────── the palette: one colour per role ─────────────────────────
export const VAULT = {
  wall: '#0c0c0e', ink: '#1b1916',
  gold: '#ffb52e',      // Bitcoin, and what he is naming
  bull: '#2bd982', bear: '#ff3b4a',
  cool: '#74baff',      // the 2 averages and average power law
  bone: '#e8dfcc',      // everything that takes no side
};
/** A colour role, as the stylesheet's class: it sets the glass, its bright middle, its unlit tone and its light. */
export type Role = 'gold' | 'bull' | 'bear' | 'cool' | 'bone';

// ───────────────────────── the stylesheet ─────────────────────────
/** The stylesheet writes its pictures as ../<file>. A world's pictures are in the public folder's board/. */
const inPublic = (text: string) => text.replace(/\.\.\/([\w-]+\.(?:png|jpg))/g, (_m, file: string) => staticFile(`board/${file}`));
/** Plain rules (no at-rules) with every selector put under the look's one class. */
const scoped = (css: string) => css
  .replace(/\/\*[\s\S]*?\*\//g, '')
  .replace(/([^{}]+)\{([^{}]*)\}/g, (_m, sel: string, body: string) => `${sel.split(',').map((s) => `.b1 ${s.trim()}`).join(',')}{${body}}`);

// What a world needs that a part page did not: the frame itself, and the review's time in the corner.
const WORLD_CSS = `
.b1.world{position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:hidden}
.b1 .abs{position:absolute}
.b1 .hud{position:absolute;left:28px;bottom:22px;z-index:60;font:600 22px/1 var(--f-small);letter-spacing:.04em;color:rgba(236,229,214,.62);text-shadow:0 1px 2px rgba(0,0,0,.8)}
`;

// A renderer waits for fonts, not for a picture a stylesheet paints with. So every picture the look names is fetched
// and decoded before the first frame is taken: no frame of a render can show bare colour where steel should be.
const PICTURES = Array.from(new Set((`${VAULT_LOOK_CSS}${VAULT_SPRITE}`.match(/\.\.\/[\w-]+\.(?:png|jpg)/g) ?? []).map((path) => path.slice(3))));
const held: HTMLImageElement[] = [];             // kept, so the decoded pictures stay in memory
if (typeof window !== 'undefined') {
  const wait = delayRender('the vault look: its pictures');
  Promise.all(PICTURES.map((file) => {
    const picture = new Image();
    picture.src = staticFile(`board/${file}`);
    held.push(picture);
    return picture.decode().catch(() => undefined);   // a missing picture must not hang the render: the still shows it missing
  })).then(() => continueRender(wait));
}

/** The look's stylesheet for one world: the approved rules, the world's, then the passage's `own` (written without .b1). */
export const vaultCss = (own = '') => `${inPublic(VAULT_LOOK_CSS)}\n${WORLD_CSS}\n${scoped(own)}`;

// ───────────────────────── the drawn signs ─────────────────────────
/** The sprite: the Bitcoin symbol, the bull, the bear, the arrows and the metal gradients. Mount it once per world. */
export const VaultDefs: React.FC = () => (
  <svg className="sprite" width={0} height={0} aria-hidden="true" style={{ position: 'absolute' }} dangerouslySetInnerHTML={{ __html: inPublic(VAULT_SPRITE) }} />
);
/** One sign of the sprite, coloured by the rule of where it sits. */
export const G: React.FC<{ n: string; className?: string }> = ({ n, className = 'g' }) => (
  <svg className={className}><use href={`#b1-${n}`} /></svg>
);

// ───────────────────────── a line, in wall pixels ─────────────────────────
export type Pt = [number, number];
const sat = (v: number) => Math.max(0, Math.min(1, v));
const mix = (a: number, b: number, p: number) => a + (b - a) * p;
const segLen = (a: Pt, b: Pt) => Math.hypot(b[0] - a[0], b[1] - a[1]);
export const polyLen = (pts: Pt[]) => pts.slice(1).reduce((sum, p, i) => sum + segLen(pts[i], p), 0);
/** The line cut `len` pixels from its start: how a wire draws itself. */
export const polyCut = (pts: Pt[], len: number): Pt[] => {
  if (len <= 0 || pts.length < 2) return [];
  const out: Pt[] = [pts[0]];
  let run = 0;
  for (let i = 1; i < pts.length; i++) {
    const a = pts[i - 1], b = pts[i], L = segLen(a, b);
    if (run + L >= len) {
      const f = L === 0 ? 0 : (len - run) / L;
      out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]);
      return out;
    }
    out.push(b);
    run += L;
  }
  return out;
};
const pathD = (pts: Pt[]) => `M${pts.map(([x, y]) => `${+x.toFixed(2)} ${+y.toFixed(2)}`).join('L')}`;

/**
 * A lit wire: its shadow on the wall, its light, the wire and its white-hot middle, all on ONE path, so a wire that is
 * cut short (drawing itself) never has its glow ahead of it. Goes inside <svg className="lines">.
 * `glow`: 1 = he is saying it (the sheet's `lit`), 0 = named and at rest (`rest`); between the two the light fades.
 * `thick`: 1 = 12 px. `dash`: one piece a week, "long gap".
 */
export const Wire: React.FC<{ pts: Pt[]; role: Role; glow?: number; thick?: number; dash?: string; shadowed?: boolean }> = ({
  pts, role, glow = 1, thick = 1, dash, shadowed = true,
}) => {
  const d = React.useMemo(() => (pts.length > 1 ? pathD(pts) : ''), [pts]);
  if (!d) return null;
  const g = sat(glow);
  const vars = { ['--w' as string]: thick, ...(dash ? { ['--dash' as string]: dash } : {}) } as React.CSSProperties;
  return (
    <g className={`wire ${role}${dash ? ' weekly' : ''}`} style={vars}>
      {shadowed && <g transform={`translate(0 ${15 * thick})`}><path className="drop" d={d} /></g>}
      {g > 0 && <path className="halo" d={d} style={{ opacity: 0.2 * g }} />}
      <path className="glow" d={d} style={{ opacity: mix(0.2, 0.58, g) }} />
      <path className="body" d={d} />
      <path className="light" d={d} />
      <path className="core" d={d} style={{ opacity: mix(0.35, 1, g) }} />
    </g>
  );
};

// ───────────────────────── a plate ─────────────────────────
// Where a plate grows from when it lands: its own middle. A plate hung by its middle or its right end is moved there
// by the stylesheet's transform, so its middle is not the middle of its box.
const MIDDLE = { left: '50% 50%', mid: '0 50%', end: '-50% 50%' };

/**
 * A steel plate with its name cut in. `x`, `y`: its left end and top; `hang` 'mid' = x is its middle, 'end' = its right
 * end. `rows` 'two' = `small` sits over the name. `lit`: 1 = light behind the letters, 0 = at rest; between the two the
 * lit plate fades over the resting one. `scale`: its size while it lands (0 = not on the wall yet); the stylesheet
 * keeps `transform` for hanging, so the landing uses the separate `scale` property. `cut`: for a plate whose small
 * word and name are said apart: the name's size while it is cut in (0 = the steel under the small word is still blank).
 */
export const Plate: React.FC<{
  text: string; x: number; y: number; role: Role; lit?: number; h?: number; glyph?: string; small?: string;
  hang?: 'mid' | 'end'; rows?: 'two'; scale?: number; cut?: number;
}> = ({ text, x, y, role, lit = 1, h = 168, glyph, small, hang, rows, scale = 1, cut }) => {
  if (scale <= 0) return null;
  const face = (state: 'lit' | 'rest', opacity?: number) => (
    <div
      className={`plate ${rows ?? ''} ${role} ${state} ${hang ?? ''}`}
      style={{ left: x, top: y, ['--h' as string]: `${h}px`, scale: String(scale), transformOrigin: MIDDLE[hang ?? 'left'], opacity } as React.CSSProperties}
    >
      <i className="screw a" /><i className="screw b" /><i className="screw c" /><i className="screw d" />
      {glyph && <G n={glyph} />}
      {small && <small>{small}</small>}
      <b style={cut === undefined ? undefined : { scale: String(cut || 1), opacity: cut > 0 ? 1 : 0 }}>{text}</b>
    </div>
  );
  const p = sat(lit);
  return <>{p < 1 && face('rest')}{p > 0 && face('lit', p < 1 ? p : undefined)}</>;
};
