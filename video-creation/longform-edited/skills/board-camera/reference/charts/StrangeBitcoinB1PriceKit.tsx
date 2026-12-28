// StrangeBitcoinB1PriceKit.tsx: the small things the parts of the PRICE LINE of board B1 share: how long a light is
// on, a piece of a line between 2 days, and the approved parts that are not in the look kit yet (a calendar page, a
// rod, a steel eye, a crossing ring, a collar, the light under a stretch of wire). Each is the same markup its part
// page has (in the project: its approved part pages), so the approved stylesheet paints it. No cue and no camera.
import React from 'react';
import { eIn, eOut, prog, sat } from './board/ease';
import { Pt, Role, Wire } from './StrangeBitcoinVaultTheme';

export type P = { t: number };
/** Inline style with the stylesheet's own variables (--d, --h) and the separate scale / rotate / translate. */
export const sv = (o: Record<string, string | number | undefined>) => o as React.CSSProperties;
export const span = (t: number, [from, to]: [number, number]) => prog(t, from, to - from);

// ───────────────────────── light ─────────────────────────
/** 1 while he is on a thing: up at `on`, down again at `off`. */
export const during = (t: number, on: number, off: number, rise = 0.12, fall = 0.3) => Math.min(prog(t, on, rise), 1 - prog(t, off, fall));
/** A light that flashes on a word and is gone `hold` seconds later. */
export const flash = (t: number, at: number, hold = 0.7) => during(t, at, at + hold, 0.08, 0.4);
/** How bright a label is while it jumps: a short swell, for the months on the time scale. */
export const swell = (t: number, at: number, dur = 0.5) => Math.sin(Math.PI * prog(t, at, dur));

// ───────────────────────── lines ─────────────────────────
/** The y of a line at x. Every line here has one value a day or a week, so x only grows along it. */
export const yAt = (pts: Pt[], x: number): number => {
  if (x <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) {
    const a = pts[i - 1], b = pts[i];
    if (x <= b[0]) return a[1] + ((b[1] - a[1]) * (x - a[0])) / (b[0] - a[0] || 1);
  }
  return pts[pts.length - 1][1];
};
/** The piece of a line between 2 x: how a wire draws itself, and how a colour runs along it. */
export const cutX = (pts: Pt[], from: number, to: number): Pt[] => {
  const x0 = Math.max(from, pts[0][0]), x1 = Math.min(to, pts[pts.length - 1][0]);
  if (x1 - x0 < 0.5) return [];
  const inside = pts.filter(([x]) => x > x0 && x < x1);
  return [[x0, yAt(pts, x0)], ...inside, [x1, yAt(pts, x1)]];
};
const d = (pts: Pt[]) => `M${pts.map(([x, y]) => `${+x.toFixed(2)} ${+y.toFixed(2)}`).join('L')}`;

export const Lines: React.FC<{ children: React.ReactNode; className?: string }> = ({ children, className = '' }) => (
  <svg className={`lines ${className}`}>{children}</svg>
);
/** The light a lit stretch of wire throws on the wall under it, down to the time scale. Goes inside <Lines>. */
export const Fall: React.FC<{ pts: Pt[]; role: Role; floor: number; lit: number }> = ({ pts, role, floor, lit }) => {
  if (pts.length < 2 || lit <= 0.01) return null;
  return <path className="fall" fill={`url(#b1-fall-${role})`} d={`${d(pts)}L${pts[pts.length - 1][0]} ${floor}L${pts[0][0]} ${floor}Z`} style={{ opacity: 0.85 * sat(lit) }} />;
};
/** Only a wire's shadow, for wires that run close together: every shadow first, then the wires without one. */
export const Shadow: React.FC<{ pts: Pt[] }> = ({ pts }) => (pts.length < 2 ? null : <g className="wire"><g transform="translate(0 15)"><path className="drop" d={d(pts)} /></g></g>);
/** A short run of white light on a wire: the piece of it `len` px behind x. */
export const Pulse: React.FC<{ pts: Pt[]; x: number; len?: number; glow?: number }> = ({ pts, x, len = 260, glow = 1 }) => {
  const piece = cutX(pts, x - len, x);
  return piece.length < 2 || glow <= 0.01 ? null : <g style={{ opacity: sat(glow) }}><Wire pts={piece} role="bone" glow={1} thick={1.1} shadowed={false} /></g>;
};

// ───────────────────────── marks on the line ─────────────────────────
/** The steel collar where the wire changes colour. `scale`: its size while it lands (0 = not on the wall yet). */
export const Collar: React.FC<{ at: Pt; scale: number; r?: number }> = ({ at: [x, y], scale, r = 17 }) => (scale <= 0 ? null : (
  <g className="clamp" transform={`translate(${x} ${y}) scale(${scale})`}><circle className="seat" r={r + 4} /><circle r={r} fill="url(#b1-steel-ball)" /></g>
));
/** The mark on a crossing: green where the price goes above an average, red where it falls below. It draws itself
 *  round (`drawn` 0 to 1, from the top), its 4 ticks come last; `scale` makes it jump. Goes inside <Lines>. */
export const Ring: React.FC<{ at: Pt; role: Role; r?: number; drawn: number; scale?: number; fade?: number }> = ({ at: [x, y], role, r = 48, drawn, scale = 1, fade = 1 }) => {
  if (drawn <= 0 || fade <= 0) return null;
  const round = 2 * Math.PI * r, dash = `${round * sat(drawn)} ${round}`;
  const tick = (a: number) => { const c = Math.cos((a * Math.PI) / 180), s = Math.sin((a * Math.PI) / 180); return `M${(c * (r + 13)).toFixed(1)} ${(s * (r + 13)).toFixed(1)}L${(c * (r + 32)).toFixed(1)} ${(s * (r + 32)).toFixed(1)}`; };
  return (
    <g className={`ring ${role}`} transform={`translate(${x} ${y}) scale(${scale})`} style={{ opacity: fade }}>
      <g transform="rotate(-90)"><circle r={r} strokeDasharray={dash} /><circle className="inner" r={r} strokeDasharray={dash} /></g>
      {drawn >= 1 && <path d={[45, 135, 225, 315].map(tick).join('')} />}
    </g>
  );
};
/** The steel eye a rod ends in: it goes round one day on the line. */
export const Eye: React.FC<{ at: Pt; role: Role; scale: number }> = ({ at: [x, y], role, scale }) => (scale <= 0 ? null : <i className={`eye ${role}`} style={sv({ left: x, top: y, scale: String(scale) })} />);
/** A rod between a date and its day, from y1 down to y2. `grown`: how much of it is out (0 to 1), from `from`. */
export const Rod: React.FC<{ x: number; y1: number; y2: number; grown?: number; from?: 'top' | 'foot' }> = ({ x, y1, y2, grown = 1, from = 'top' }) => {
  const h = (y2 - y1) * sat(grown);
  return h < 1 ? null : <i className="rod" style={{ left: x, top: from === 'top' ? y1 : y2 - h, height: h }} />;
};
export const FlatRod: React.FC<{ x1: number; x2: number; y: number; grown?: number }> = ({ x1, x2, y, grown = 1 }) => {
  const w = (x2 - x1) * sat(grown);
  return w < 1 ? null : <i className="rod flat" style={{ left: x1, top: y, width: w }} />;
};

// ───────────────────────── a calendar page ─────────────────────────
const MONTHS = ['JANUARY', 'FEBRUARY', 'MARCH', 'APRIL', 'MAY', 'JUNE', 'JULY', 'AUGUST', 'SEPTEMBER', 'OCTOBER', 'NOVEMBER', 'DECEMBER'];
/** One small square for each day of a month, in its own weekday column, Sunday first. */
const Days: React.FC<{ month: string; year: number }> = ({ month, year }) => {
  const m = MONTHS.indexOf(month);
  const empty = new Date(Date.UTC(year, m, 1)).getUTCDay(), days = new Date(Date.UTC(year, m + 1, 0)).getUTCDate();
  return (
    <div className="days">
      {Array.from({ length: empty }, (_, i) => <i key={`no${i}`} className="no" />)}
      {Array.from({ length: days }, (_, i) => <i key={i} />)}
    </div>
  );
};
/**
 * A calendar page: a day (AUG / 19 / 2026) or, with no `day`, a whole month (NOVEMBER / 2026 / its days).
 * `scale`: its size while it lands or jumps (0 = not on the wall yet). `away`: 0 to 1 as it lets go and drops off the wall.
 */
export const Page: React.FC<{ x: number; y: number; month: string; year: number; day?: number; scale: number; settle?: number; away?: number }> = ({
  x, y, month, year, day, scale, settle = 1, away = 0,
}) => {
  if (scale <= 0 || away >= 1) return null;
  const fall = eIn(sat(away));
  return (
    <div
      className={`page ${day ? 'day' : 'month'}`}
      style={sv({
        left: x, top: y, transformOrigin: '50% 0', scale: String(scale), rotate: `${(eOut(sat(settle)) - 1) * 5 + fall * 16}deg`,
        translate: `0 ${fall * 420}px`, opacity: away > 0 ? 1 - sat((away - 0.45) / 0.55) : undefined,
      })}
    >
      <div className="sheet">
        <div className="band">{month}</div>
        <b>{day ?? year}</b>
        {day ? <em>{year}</em> : <Days month={month} year={year} />}
      </div>
      <div className="grip"><i className="screw a" /><i className="screw b" /></div>
    </div>
  );
};
