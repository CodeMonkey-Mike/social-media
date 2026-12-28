// StrangeBitcoinB1ArrowsKit.tsx: the few things the parts of THE 5 ARROWS of board B1 share (V2, part B): a plate
// whose words can be cut in one after another and which can let go, the black swan, the numbered gold arrow, and
// the small rules and drawn signs these new parts need on top of the approved look.
//
// The look itself is the approved one (StrangeBitcoinVaultTheme.tsx): every plate here is the approved plate's own
// markup, so the approved stylesheet paints it. What is added is written under the look's class (.b1) with its own
// prefix (ar-, and b1ar- on SVG ids), so it can meet no old part. No cue, no place and no camera lives here.
import React from 'react';
import { staticFile } from 'remotion';
import { eIn, prog, sat, slam } from './board/ease';
import { XY } from './StrangeBitcoinB1ArrowsCues';
import { PLATES } from './StrangeBitcoinB1ArrowsLines';
import { G, Role } from './StrangeBitcoinVaultTheme';

export type P = { t: number };
export type PlateName = keyof typeof PLATES;
/** Inline style with the stylesheet's own variables (--d, --h) and the separate scale / rotate / translate. */
export const sv = (o: Record<string, string | number | undefined>) => o as React.CSSProperties;

// ───────────────────────── what is added to the look ─────────────────────────
/** A picture of the look, in the public folder's board/ (the look's own stylesheet finds its pictures the same way). */
const pic = (file: string) => staticFile(`board/${file}`);
// .ar-num and .ar-months draw a disc's number and the months of the time scale larger than the approved sizes: both
// are read in the picture of the whole chart (0.46x), and are 24 px tall on screen there.
export const ARROWS_CSS = `
.b1 .ar-candles path{stroke-linecap:butt}
.b1 .ar-num b{--h:136px}
.b1 .rule.ar-months b{font-size:76px;top:4px}
.b1 .ar-row{position:relative;display:flex;align-items:baseline}
.b1 .lit.plate b.ar-dark{background-image:linear-gradient(180deg,rgba(0,0,0,.60) 16%,rgba(0,0,0,.10) 44%,rgba(0,0,0,0) 72%),linear-gradient(var(--off),var(--off));filter:drop-shadow(0 2px 0 rgba(255,240,215,.24)) brightness(.7)}
.b1 .ar-lamp{position:relative;width:calc(var(--h)*.36);height:calc(var(--h)*.36);border-radius:50%;background:radial-gradient(circle at 40% 32%,#ffe1de 0,#ff3b4a 46%,#8e1420 100%);box-shadow:0 0 0 3px rgba(0,0,0,.6),0 0 14px rgba(255,59,74,.95),0 0 40px rgba(255,59,74,.6)}
.b1 .ar-arrow{position:absolute;overflow:visible;filter:drop-shadow(0 8px 6px rgba(0,0,0,.6)) drop-shadow(0 18px 18px rgba(0,0,0,.5))}
.b1 .ar-arrow .face{fill:url(#b1-pump)} .b1 .ar-arrow .edge{fill:none;stroke:#3f2205;stroke-width:3;stroke-linejoin:round}
.b1 .ar-arrow .sheen{fill:none;stroke:rgba(255,251,232,.85);stroke-width:2.5;stroke-linecap:round;stroke-linejoin:round}
.b1 .ar-arrow.lit{filter:drop-shadow(0 0 5px rgba(255,190,70,.95)) drop-shadow(0 0 24px rgba(255,178,46,.7)) drop-shadow(0 12px 12px rgba(0,0,0,.55))}
.b1 .ar-arrow.dark{filter:brightness(.5) saturate(.7) drop-shadow(0 8px 6px rgba(0,0,0,.6))}
.b1 .ar-swan{position:absolute;overflow:visible;filter:drop-shadow(0 0 1.5px rgba(236,229,214,.8)) drop-shadow(0 0 16px rgba(236,229,214,.24)) drop-shadow(0 16px 16px rgba(0,0,0,.7))}
.b1 .ar-swan .body{fill:url(#b1ar-swan)} .b1 .ar-swan .rim{fill:none;stroke:url(#b1ar-rim);stroke-width:1.2;stroke-linejoin:round}
.b1 .ar-swan .wing{fill:none;stroke:rgba(196,210,230,.30);stroke-width:1.3;stroke-linecap:round} .b1 .ar-swan .bill{fill:url(#b1ar-bill)} .b1 .ar-swan .eye{fill:#f6ecd8}
.b1 .ar-swan.dark{filter:brightness(.6) drop-shadow(0 0 1.5px rgba(236,229,214,.5)) drop-shadow(0 16px 16px rgba(0,0,0,.7))}
.b1 .ar-glass{position:absolute;border-radius:50%;background:radial-gradient(circle at 33% 26%,rgba(255,255,255,.62) 0,rgba(255,255,255,.16) 8%,rgba(255,255,255,0) 21%),radial-gradient(circle at 50% 50%,rgba(255,255,255,0) 64.5%,rgba(255,248,230,.13) 68%,rgba(255,255,255,0) 70.2%),radial-gradient(circle at 50% 60%,rgba(255,178,46,calc(var(--glow)*.5)) 0,rgba(255,140,30,calc(var(--glow)*.2)) 40%,rgba(20,12,4,0) 70%),radial-gradient(circle at 50% 38%,#2b2622 0,#151211 56%,#060505 100%);
  box-shadow:inset 0 0 0 3px rgba(255,255,255,.2),inset 0 0 0 7px rgba(0,0,0,.45),inset 0 -34px 60px rgba(0,0,0,.62),inset 0 22px 44px rgba(255,240,215,.1),0 0 calc(var(--glow)*110px) rgba(255,178,46,calc(var(--glow)*.4)),0 34px 44px rgba(0,0,0,.62)}
.b1 .ar-words{position:absolute;left:0;right:0;text-align:center;white-space:nowrap}
.b1 .ar-spark{position:absolute;overflow:visible;fill:#fff2cc;filter:drop-shadow(0 0 6px rgba(255,190,70,.95)) drop-shadow(0 0 18px rgba(255,178,46,.7))}
.b1 .ar-steel{position:absolute;border-radius:14px;background:linear-gradient(180deg,rgba(255,240,215,.20) 0,rgba(255,240,215,.02) 36%,rgba(0,0,0,.44) 100%),url(${pic('steel-dark.jpg')});box-shadow:inset 0 3px 0 rgba(255,238,210,.5),inset 0 -3px 0 rgba(0,0,0,.72),0 12px 0 #070707,0 32px 36px rgba(0,0,0,.62)}
.b1 .ar-bright{position:absolute;background:linear-gradient(180deg,rgba(255,255,255,.62) 0,rgba(255,255,255,.12) 16%,rgba(0,0,0,.10) 48%,rgba(0,0,0,.58) 100%),url(${pic('steel-bright.jpg')});box-shadow:inset 0 2px 0 rgba(255,255,255,.75),inset 0 -2px 0 rgba(0,0,0,.6),0 8px 8px rgba(0,0,0,.5)}
.b1 .ar-paper{position:absolute;background:url(${pic('paper-a.jpg')}) 0 0/100% 100%;box-shadow:0 3px 0 -1px #c4b99f,0 4px 0 -1px #6f6858,0 10px 12px rgba(0,0,0,.5)}
.b1 .ar-prop{position:absolute;overflow:visible}
`;

/** The drawn signs of this part: the swan, and the light on it. Mount it once, beside the look's own sprite. */
export const ArrowsDefs: React.FC = () => (
  <svg className="sprite" width={0} height={0} aria-hidden="true" style={{ position: 'absolute' }}>
    <defs>
      <linearGradient id="b1ar-swan" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#3d4654" /><stop offset=".3" stopColor="#171a1f" /><stop offset="1" stopColor="#050506" />
      </linearGradient>
      <linearGradient id="b1ar-rim" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#f3ead7" stopOpacity=".95" /><stop offset=".55" stopColor="#c9d4e2" stopOpacity=".35" /><stop offset="1" stopColor="#c9d4e2" stopOpacity=".12" />
      </linearGradient>
      <linearGradient id="b1ar-bill" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#ff7a84" /><stop offset=".5" stopColor="#ff3b4a" /><stop offset="1" stopColor="#a8141f" />
      </linearGradient>
    </defs>
    <symbol id="b1ar-star" viewBox="-1 -1 2 2"><path d="M0 -1C.1 -.3 .3 -.1 1 0C.3 .1 .1 .3 0 1C-.1 .3 -.3 .1 -1 0C-.3 -.1 -.1 -.3 0 -1Z" /></symbol>
  </svg>
);

// ───────────────────────── when a thing lands, and when it lets go ─────────────────────────
/** A plate or a prop as it lands: from 1.25 times its size (0 = not on the wall yet). */
export const lands = (t: number, at: number) => slam(t, at, 0.16, 1.25);
/** How far a thing has let go, 0 to 1: it tips, drops off the wall and is gone in 0.4 s. */
export const gone = (t: number, off?: number) => (off === undefined ? 0 : prog(t, off, 0.4));
/** What letting go does to a thing: spread it into a style. `turn`: which way it tips. */
export const falls = (away: number, turn = 1): React.CSSProperties => (away <= 0 ? {} : {
  translate: `0 ${eIn(away) * 420}px`, rotate: `${eIn(away) * 14 * turn}deg`, opacity: 1 - sat((away - 0.45) / 0.55),
});

// ───────────────────────── a plate ─────────────────────────
// Where a plate grows from when it lands: its own middle (a plate hung by its middle or its right end is moved there
// by the stylesheet's transform, so its middle is not the middle of its box).
const MIDDLE = { left: '50% 50%', mid: '0 50%', end: '-50% 50%' };

/**
 * A plate of this part, by its name in PLATES (its words and its height come from there). `at`: its left end and top;
 * `hang` 'mid' = `at` is its middle, 'end' = its right end. `from`: the second it lands. `words`: its name cut into
 * pieces, each cut in on its own second (`cuts`, one for every piece after the first; a plate with a small word over
 * its name cuts the whole name in on `cuts[0]`). `off`: the second it lets go. `lit`: 1 = light behind the letters.
 * `jump`: a scale on top of its landing. `tint`: another colour role for one piece; `dark`: pieces that go dark.
 */
export const Sign: React.FC<{
  id: PlateName; at: XY; role: Role; t: number; from: number; lit?: number; hang?: 'mid' | 'end'; off?: number; jump?: number;
  words?: string[]; cuts?: number[]; glyph?: string; lamp?: number; tint?: (Role | undefined)[]; dark?: boolean[]; glue?: boolean;
}> = ({ id, at: [x, y], role, t, from, lit = 1, hang, off, jump = 1, words, cuts = [], glyph, lamp, tint = [], dark = [], glue = false }) => {
  const away = gone(t, off), size = lands(t, from) * jump;
  if (size <= 0 || away >= 1) return null;
  const { text, h, small } = PLATES[id] as { text: string; h: number; small?: string };
  const pieces = words ?? [text];
  // a name in pieces under a small word is cut in as ONE word: each piece growing by itself ran into its neighbour
  const asOne = Boolean(small) && glue && pieces.length > 1 && cuts[0] !== undefined;
  const whole = asOne ? slam(t, cuts[0], 0.16, 1.25) : 1;
  const piece = (word: string, k: number) => {
    const cue = asOne ? undefined : small ? cuts[0] : k === 0 ? undefined : cuts[k - 1];
    const cut = cue === undefined ? 1 : slam(t, cue, 0.16, 1.25);
    return (
      <b key={k} className={`${tint[k] ?? ''} ${dark[k] ? 'ar-dark' : ''}`} style={cue === undefined ? undefined : { scale: String(cut || 1), opacity: cut > 0 ? 1 : 0 }}>{word}</b>
    );
  };
  const face = (state: 'lit' | 'rest', opacity?: number) => (
    <div
      className={`plate ${small ? 'two' : ''} ${role} ${state} ${hang ?? ''}`}
      style={sv({ left: x, top: y, '--h': `${h}px`, scale: String(size), transformOrigin: MIDDLE[hang ?? 'left'], ...falls(away), ...(opacity === undefined ? {} : { opacity: opacity * (away > 0 ? 1 - sat((away - 0.45) / 0.55) : 1) }) })}
    >
      <i className="screw a" /><i className="screw b" /><i className="screw c" /><i className="screw d" />
      {glyph && <G n={glyph} />}
      {lamp !== undefined && <i className="ar-lamp" style={{ opacity: lamp }} />}
      {small && <small>{small}</small>}
      {pieces.length > 1 && glue
        ? <span className="ar-row" style={asOne ? { scale: String(whole || 1), opacity: whole > 0 ? 1 : 0 } : undefined}>{pieces.map(piece)}</span>
        : pieces.map(piece)}
    </div>
  );
  const p = sat(lit);
  return <>{p < 1 && face('rest')}{p > 0 && face('lit', p < 1 ? p : undefined)}</>;
};

// ───────────────────────── the black swan ─────────────────────────
// One outline, swimming to the right: the upturned tail, the folded wings, the long neck, the small head and its bill.
const SWAN = 'M2 51C7 47 14 43 21 41C25 35.500 31 32.500 37 33.500C43 29 52 28.500 58 33.500C62 36.500 65 41 66.500 47C65 39 65.500 30 69.500 22.500'
  + 'C72.500 17 77 13 82 12C87 11 91.500 13.500 92.500 17L104 21.500C104.800 22.600 104.400 23.800 103 24L92 24.500C89 26 85.500 25.500 83.500 24'
  + 'C78 27 74.500 33 74 41C74 48 78.500 52 83 58C88 65 87 76 78 83C68 90 40 91 22 87C13 85 8 77 7 67C6.500 60 5 55 2 51Z';
const BILL = 'M92.300 16.700L104 21.500C104.800 22.600 104.400 23.800 103 24L92 24.500C93.600 22.200 93.600 19.200 92.300 16.700Z';
const WINGS = ['M20 53C30 45 46 42 60 49', 'M26 62C36 55 50 53 63 58', 'M24 44C28 40 33 38 38 38'];

/**
 * A black swan in the box `at` (left, top) of `w` px: black glass with the lamp's light along its back, a red bill.
 * It is 120 x 100 units; `flip` turns it to swim left. `size`: its scale while it lands or jumps (0 = not there).
 */
export const Swan: React.FC<{ at: XY; w: number; size?: number; flip?: boolean; dark?: boolean; style?: React.CSSProperties }> = ({ at: [x, y], w, size = 1, flip, dark, style }) => (size <= 0 ? null : (
  <svg
    className={`ar-swan${dark ? ' dark' : ''}`} viewBox="0 0 108 94" width={w} height={(w * 94) / 108}
    style={{ left: x, top: y, scale: flip ? `${-size} ${size}` : String(size), transformOrigin: '50% 60%', ...style }}
  >
    <path className="body" d={SWAN} />
    {WINGS.map((d) => <path key={d} className="wing" d={d} />)}
    <path className="rim" d={SWAN} />
    <path className="bill" d={BILL} />
    <circle className="eye" cx="86.200" cy="17.400" r="1.150" />
  </svg>
));

// ───────────────────────── a numbered arrow ─────────────────────────
/** The gold arrow under a number: `w` wide, `h` long, its tip at the bottom middle of its box. */
const arrowPath = (w: number, h: number, head: number) => {
  const s = w * 0.15;
  return `M${-s} 0H${s}V${h - head}H${w / 2}L0 ${h}L${-w / 2} ${h - head}H${-s}Z`;
};
/**
 * An arrow on a candle: its number on the look's steel disc, and a gold arrow from the disc down to `tip`.
 * `x`: the candle's day. `disc`: the middle of the number. `size`: its scale while it lands (0 = not on the wall yet),
 * grown from its tip. `state`: lit = he is on it, rest = named, dark = he looks away. `jump`: the number's own jump.
 */
export const ArrowMark: React.FC<{ n: number; x: number; tip: number; disc: number; d: number; w: number; head: number; size: number; drop?: number; state: 'lit' | 'rest' | 'dark'; jump?: number }> = ({
  n, x, tip, disc, d, w, head, size, drop = 0, state, jump = 1,
}) => {
  if (size <= 0) return null;
  const top = disc + d / 2 - 6, h = tip - top, origin = `${x}px ${tip}px`;
  return (
    <div className="abs" style={{ left: 0, top: 0, scale: String(size), transformOrigin: origin, translate: `0 ${-drop}px` }}>
      <svg className={`ar-arrow ${state === 'rest' ? '' : state}`} style={{ left: x, top }} width={1} height={1}>
        <path className="face" d={arrowPath(w, h, head)} /><path className="edge" d={arrowPath(w, h, head)} />
        <path className="sheen" d={`M${-w * 0.15 + 3} 4V${h - head - 2}M${-w / 2 + 7} ${h - head + 3}H${-w * 0.15 - 1}`} />
      </svg>
      <div className={`disc gold ar-num ${state === 'lit' ? 'lit' : state === 'dark' ? 'quiet' : ''}`} style={{ left: x, top: disc, scale: String((d / 104) * jump) }}><b className="glass">{n}</b></div>
    </div>
  );
};
