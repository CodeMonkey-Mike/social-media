// KitchenNightTheme.tsx: THE LOOK of the kitchen video's NIGHT KITCHEN board passages (rule 1, hands and eyes, the
// correction), and the few drawing helpers every one of them uses. No camera plan and no cue lives here.
//
// The look is the one Mike approved on 2026-12-19 and it is not retyped: KitchenNightSystem.ts is generated from the
// approved chart HTML (by a small generator script kept in that video's own folder). This file scopes those rules under .nk so
// nothing leaks into another part of a composition, and adds what a WORLD needs that a full-screen page did not:
// routes drawn in world pixels, a route that draws itself, the grain fixed to the screen.
import React from 'react';
import { loadFont as loadPoppins } from '@remotion/google-fonts/Poppins';
import { loadFont as loadJetBrains } from '@remotion/google-fonts/JetBrainsMono';
import { NK_SPRITE, NK_SYSTEM_CSS } from './KitchenNightSystem';

loadPoppins('normal', { weights: ['500', '600', '700', '800'], subsets: ['latin'] });
loadJetBrains('normal', { weights: ['500', '600', '700', '800'], subsets: ['latin'] });

// ───────────────────────── colours of the approved system ─────────────────────────
export const NK = {
  amber: '#FFB020', gold: '#FFE08A', flame: '#FF7A1A', mint: '#2EE6A6', red: '#FF4D4D', violet: '#A78BFA',
  sand: '#D9CFC3', paper: '#F4ECE2', stone: '#8C8177',
};
/** The chapter's lit colour, as the two custom properties the approved rules read. */
export const lit = (hex: string, rgb: string) => ({ ['--lit' as string]: hex, ['--lit-rgb' as string]: rgb }) as React.CSSProperties;
/** Inline style with CSS custom properties (--s, --c). */
export const sv = (o: Record<string, string | number>) => o as React.CSSProperties;

// ───────────────────────── the stylesheet ─────────────────────────
/** Prefix every selector of plain CSS (no at-rules) with `root`. */
export const scopeCss = (css: string, root: string) => css
  .replace(/\/\*[\s\S]*?\*\//g, '')
  .replace(/([^{}]+)\{([^{}]*)\}/g, (_m, sel: string, body: string) => `${sel.split(',').map((s) => `${root} ${s.trim()}`).join(',')}{${body}}`);

const WORLD_CSS = `
.abs{position:absolute}
svg.wsvg{position:absolute;left:0;top:0;width:1px;height:1px;overflow:visible;pointer-events:none}
.spot{background:radial-gradient(closest-side,rgba(var(--lit-rgb),.22) 0%,rgba(var(--lit-rgb),.09) 45%,rgba(var(--lit-rgb),0) 100%)}
.spot.core{background:radial-gradient(closest-side,rgba(var(--lit-rgb),.28) 0%,rgba(var(--lit-rgb),.09) 55%,rgba(var(--lit-rgb),0) 100%)}
.spot.warm{background:radial-gradient(closest-side,rgba(255,150,40,.16) 0%,rgba(255,128,24,.07) 45%,rgba(255,120,20,0) 100%)}
.kicker.c-gold{--c:var(--lit-rgb)}
.room{background:linear-gradient(180deg,rgba(255,236,214,.04),rgba(255,236,214,.012))}
.hud{position:absolute;left:28px;bottom:22px;z-index:60;font:600 22px/1 'JetBrains Mono',monospace;color:rgba(244,236,226,.62);letter-spacing:.04em}
`;

/** The stylesheet of one passage: the approved system, the world rules, then the passage's own rules, all under .nk.<cls>. */
export const nkCss = (cls: string, own: string) => `
.nk{position:absolute;left:0;top:0;width:1920px;height:1080px;overflow:hidden;background:#050505;font-family:'Poppins',sans-serif;color:#fff;
  -webkit-font-smoothing:antialiased;text-rendering:geometricPrecision}
${scopeCss(NK_SYSTEM_CSS, '.nk')}
${scopeCss(WORLD_CSS, '.nk')}
${scopeCss(own, `.nk.${cls}`)}`;

/** The glyph sprite (every symbol of the approved charts). Mount it once per passage. */
export const NkDefs: React.FC = () => (
  <svg className="sprite" aria-hidden="true" dangerouslySetInnerHTML={{ __html: `<defs>${NK_SPRITE}</defs>` }} />
);

/** One glyph of the sprite, coloured by `currentColor`. */
export const G: React.FC<{ n: string; style?: React.CSSProperties }> = ({ n, style }) => (
  <svg viewBox="0 0 48 48" style={style}><use href={`#g-${n}`} /></svg>
);

/** Film grain against banding. Fixed to the screen: it never scales with the camera. */
export const NkGrain: React.FC = () => (
  <svg className="grain" viewBox="0 0 1920 1080">
    <filter id="nk-grain" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="11" />
      <feColorMatrix values=".33 .33 .33 0 0  .33 .33 .33 0 0  .33 .33 .33 0 0  0 0 0 0 1" />
      <feComponentTransfer>
        <feFuncR type="linear" slope="2.4" intercept="-.7" /><feFuncG type="linear" slope="2.4" intercept="-.7" /><feFuncB type="linear" slope="2.4" intercept="-.7" />
      </feComponentTransfer>
    </filter>
    <rect width="1920" height="1080" filter="url(#nk-grain)" />
  </svg>
);

// ───────────────────────── routes, in world pixels ─────────────────────────
export type Pt = [number, number];
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const segLen = (a: Pt, b: Pt) => Math.hypot(b[0] - a[0], b[1] - a[1]);
export const polyLen = (pts: Pt[]) => pts.slice(1).reduce((sum, p, i) => sum + segLen(pts[i], p), 0);

/** The polyline cut at `len` pixels from its start, with the point and the heading (degrees) there. */
export const polyCut = (pts: Pt[], len: number): { pts: Pt[]; at: Pt; deg: number } => {
  let run = 0;
  const out: Pt[] = [pts[0]];
  for (let i = 1; i < pts.length; i++) {
    const a = pts[i - 1], b = pts[i], L = segLen(a, b);
    const deg = (Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI;
    if (run + L >= len || i === pts.length - 1) {
      const f = L === 0 ? 0 : clamp01((len - run) / L);
      const at: Pt = [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f];
      out.push(at);
      return { pts: out, at, deg };
    }
    out.push(b);
    run += L;
  }
  return { pts: out, at: pts[pts.length - 1], deg: 0 };
};
const polyD = (pts: Pt[]) => pts.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join('');

/** A rounded corner: the points of a turn from `a` towards `b` round corner `c`, radius `r`. Use between two straight runs. */
export const turn = (a: Pt, c: Pt, b: Pt, r = 40, steps = 7): Pt[] => {
  const la = segLen(a, c), lb = segLen(c, b), rr = Math.min(r, la / 2, lb / 2);
  const p0: Pt = [c[0] + ((a[0] - c[0]) * rr) / la, c[1] + ((a[1] - c[1]) * rr) / la];
  const p1: Pt = [c[0] + ((b[0] - c[0]) * rr) / lb, c[1] + ((b[1] - c[1]) * rr) / lb];
  const out: Pt[] = [];
  for (let i = 0; i <= steps; i++) {
    const u = i / steps, q = 1 - u;
    out.push([q * q * p0[0] + 2 * q * u * c[0] + u * u * p1[0], q * q * p0[1] + 2 * q * u * c[1] + u * u * p1[1]]);
  }
  return out;
};

const HEAD = 15;      // the arrowhead's length: the line stops this far short of the tip

/** A route of the approved system: a blurred copy under a crisp copy. `p` (0 to 1) is how much of it is drawn. */
export const Route: React.FC<{
  pts: Pt[]; color: string; p?: number; width?: number; dash?: string; head?: boolean; small?: boolean; opacity?: number;
}> = ({ pts, color, p = 1, width = 4, dash, head, small, opacity = 1 }) => {
  if (p <= 0 || opacity <= 0) return null;
  const total = polyLen(pts), drawn = total * clamp01(p);
  const tip = polyCut(pts, drawn);
  const line = head ? polyCut(pts, Math.max(0, drawn - (small ? HEAD - 4 : HEAD))) : tip;
  const body = (
    <>
      <path d={polyD(line.pts)} fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={dash} />
      {head && drawn > HEAD && (
        <use href={small ? '#arrow-s' : '#arrow'} transform={`translate(${tip.at[0].toFixed(1)} ${tip.at[1].toFixed(1)}) rotate(${tip.deg.toFixed(1)})`} fill={color} stroke={color} />
      )}
    </>
  );
  return (
    <svg className="wsvg" style={{ opacity }}>
      <g style={{ filter: 'blur(7px)' }}>{body}</g>
      {body}
    </svg>
  );
};

/** The travelling dots of a LIVE route: they grow towards the thing they follow. `phase` moves them along. */
export const Dots: React.FC<{ pts: Pt[]; color: string; phase: number; n?: number; opacity?: number }> = ({ pts, color, phase, n = 4, opacity = 1 }) => {
  if (opacity <= 0) return null;
  const total = polyLen(pts);
  return (
    <svg className="wsvg" style={{ opacity }}>
      {Array.from({ length: n }, (_, k) => {
        const f = (((phase + k / n) % 1) + 1) % 1;
        const { at } = polyCut(pts, total * f);
        return <circle key={k} cx={at[0]} cy={at[1]} r={3.4 + 3.8 * f} fill={color} fillOpacity={0.4 + 0.55 * f} />;
      })}
    </svg>
  );
};

/** Text that types on: the part not typed yet keeps its room, so nothing reflows. `caret` sits after the last typed letter. */
export const Typed: React.FC<{ text: string; p: number; caret?: React.ReactNode }> = ({ text, p, caret }) => {
  const n = Math.round(text.length * clamp01(p));
  return <><span>{text.slice(0, n)}</span>{caret}<span style={{ opacity: 0 }}>{text.slice(n)}</span></>;
};
