// StrangeBitcoinB1PriceLine.tsx: THE PRICE LINE of board B1, drawn at spine second `t`: the time scale, the small
// Bitcoin, the gold wire that runs out of it through the whole year, the 3 stretches that take their colour on their
// word (bear 1, bull, bear 2) with the steel collars between them, and the 3 name plates.
// The approved parts: in the project, its approved part pages (gold_line, coloured_line, time_scale, bear_1,
// bull, bear_2). Where and when: StrangeBitcoinB1PriceCues.ts. Nothing here knows about the camera.
import React from 'react';
import { eIO, lerp, pop, prog, slam } from './board/ease';
import { PRICE } from './StrangeBitcoinB1PriceLines';
import { G, Plate, Pt, Role, Wire } from './StrangeBitcoinVaultTheme';
import { BEAR_1, BEAR_2, BULL, FLOOR, LINE_END, LOST_1, LOST_2, Q, SCALE, START_COIN, WON } from './StrangeBitcoinB1PriceCues';
import { Collar, Fall, Lines, P, Pulse, Rod, cutX, during, flash, span, sv, swell, yAt } from './StrangeBitcoinB1PriceKit';

const WHOLE: Pt[] = [...PRICE.before, ...PRICE.bear1.slice(1), ...PRICE.bull.slice(1), ...PRICE.bear2.slice(1)];
const X1 = LOST_1[0], X2 = WON[0], X3 = LOST_2[0];

// ───────────────────────── who is lit, and when ─────────────────────────
// One thing is lit: the stretch he is on, with its name plate. The 2 bear markets are lit together where he names
// them together (rows 11 and 60). `all` lights everything: the last shot may ask for it.
export const bear1Light = (t: number) => Math.max(
  during(t, Q.red1[0], Q.bull - 0.1), during(t, Q.bear1, Q.bearsRest), during(t, Q.bear1Jump, Q.namesRest), during(t, Q.first, Q.firstRest),
  during(t, Q.oneBear, Q.twoRest), flash(t, Q.likeThis[0], 0.4),
);
export const bullLight = (t: number) => Math.max(
  during(t, Q.bull, Q.bullRest), during(t, Q.bullJump, Q.bear1Jump - 0.1), during(t, Q.left, Q.leftRest), during(t, Q.bull2, Q.bull2Rest), flash(t, Q.askBull, 1.0),
  flash(t, Q.likeThis[1], 0.4),
);
export const bear2Light = (t: number) => Math.max(
  during(t, Q.red2[0], Q.red2Rest), during(t, Q.bear2, Q.bearsRest), during(t, Q.second, Q.second2Rest), during(t, Q.twoBears, Q.twoRest),
  flash(t, Q.askBear, 1.0), flash(t, Q.likeThis[2], 0.5),
);

// ───────────────────────── the time scale ─────────────────────────
/** A month or a year on the rule. `hot`: 0 to 1 while it jumps on its word. */
const jump = (hot: number): React.CSSProperties => (hot <= 0.01 ? {} : sv({
  scale: String(1 + 0.42 * hot), transformOrigin: '18px 60%', color: '#fff2cc', filter: `drop-shadow(0 0 ${12 * hot}px rgba(255,178,46,${0.9 * hot}))`,
}));
/** The steel rule under the line. AUG jumps on "In August", 2026 on "calendar year", "In 2026" and "one year". */
export const TimeScale: React.FC<P> = ({ t }) => {
  let year = 0;
  return (
    <div className="rule" style={{ left: SCALE.x, top: SCALE.y, width: SCALE.w }}>
      <i className="screw a" /><i className="screw b" />
      {PRICE.months.map((m) => {
        const starts = m.year !== year, left = m.x - SCALE.x;
        year = m.year;
        const month = m.name === 'AUG' ? swell(t, Q.aug) : 0;
        const y2026 = m.year === 2026 ? Math.max(swell(t, Q.year), swell(t, Q.year2), swell(t, Q.oneYear)) : 0;
        return (
          <React.Fragment key={m.x}>
            <i className={`tick${starts ? ' big' : ''}`} style={{ left }} />
            <b style={{ left, ...jump(month) }}>{m.name}</b>
            {starts && <em style={{ left, ...jump(y2026) }}>{m.year}</em>}
          </React.Fragment>
        );
      })}
    </div>
  );
};

/** The small Bitcoin the line comes out of. */
export const StartCoin: React.FC = () => (
  <div className="coin" style={sv({ left: START_COIN.x, top: START_COIN.y, '--d': `${START_COIN.d}px` })}><G n="btc" className="" /></div>
);

// ───────────────────────── the wire ─────────────────────────
/** How often a run of light goes down a lit stretch, in seconds: the wall is never quite still while the camera rests. */
const BEAT = 2.6;
/** One stretch at second `t`: gold up to `from`, its own colour after it (a colour runs along the wire), drawn as far as `tip`. */
const Stretch: React.FC<P & { pts: Pt[]; role: Role; from: number; to: number; tip: number; gold: number; light: number; fallTo?: number }> = ({
  t, pts, role, from, to, tip, gold, light, fallTo = to,
}) => {
  const lo = Math.min(from, to), hi = Math.min(Math.max(from, to), tip);
  const coloured = cutX(pts, lo, hi);
  const before = cutX(pts, -1e9, Math.min(lo, tip)), after = cutX(pts, Math.max(from, to), tip);
  const whole = before.length < 2 && after.length < 2;        // its colour has run all the way
  return (
    <>
      <Fall pts={cutX(pts, lo, Math.min(hi, Math.max(lo, fallTo)))} role={role} floor={FLOOR} lit={light} />
      {before.length > 1 && <Wire pts={before} role="gold" glow={gold} />}
      {after.length > 1 && <Wire pts={after} role="gold" glow={gold} />}
      {coloured.length > 1 && <Wire pts={coloured} role={role} glow={light} />}
      {whole && light > 0.5 && <Pulse pts={coloured} x={lo - 80 + ((t % BEAT) / BEAT) * (hi - lo + 460)} len={170} glow={0.4 * light} />}
    </>
  );
};

/** The whole line: the gold wire runs out of the coin, then each stretch takes its colour on its word. */
export const PriceWire: React.FC<P & { all?: number }> = ({ t, all = 0 }) => {
  const tip = lerp(0, LINE_END, span(t, Q.run));
  const gold = Math.max(1 - prog(t, Q.gold, 0.3), flash(t, Q.top, 1.3), all);
  // how far each colour has run: red back from August to November, green on to November, red on to the last day
  const red1 = lerp(X2, X1, eIO(span(t, Q.red1)));
  const green = lerp(X2, X3, eIO(span(t, Q.green)));
  const red2 = lerp(X3, LINE_END, eIO(span(t, Q.red2)));
  // "It stayed there for a couple of months": the light under the green stretch travels to its end with the camera
  const greenLight = lerp(X2, X3, eIO(span(t, Q.greenLight)));
  const sweep = lerp(PRICE.day.top[0], LINE_END + 40, eIO(span(t, Q.sweep)));
  const running = t < Q.run[1] + 0.25;
  return (
    <>
      <Lines>
        <Wire pts={cutX(PRICE.before, -1e9, tip)} role="gold" glow={gold} />
        <Stretch t={t} pts={PRICE.bear1} role="bear" from={red1} to={X2} tip={tip} gold={gold} light={Math.max(bear1Light(t), all)} />
        <Stretch t={t} pts={PRICE.bull} role="bull" from={X2} to={green} tip={tip} gold={gold} light={Math.max(bullLight(t), all)} fallTo={greenLight} />
        <Stretch t={t} pts={PRICE.bear2} role="bear" from={X3} to={red2} tip={tip} gold={gold} light={Math.max(bear2Light(t), all)} />
        {t >= Q.sweep[0] && <Pulse pts={WHOLE} x={sweep} glow={1 - prog(t, Q.sweep[1], 0.35)} />}
        <Collar at={LOST_1} scale={slam(t, Q.red1[1] - 0.06, 0.16, 1.6)} />
        <Collar at={WON} scale={slam(t, Q.collarAug, 0.16, 1.6)} />
        <Collar at={LOST_2} scale={slam(t, Q.collarNov, 0.16, 1.6)} />
      </Lines>
      {/* the head of the wire while it runs: a bead of gold light */}
      {running && tip > 1 && <i className="stud" style={sv({ left: tip, top: yAt(WHOLE, tip), '--d': '26px', scale: String(1 - prog(t, Q.run[1], 0.25)) })} />}
      <StartCoin />
    </>
  );
};

// ───────────────────────── the 3 names ─────────────────────────
/** BEAR 1 and BULL, each under its own stretch. */
export const Names: React.FC<P & { all?: number }> = ({ t, all = 0 }) => (
  <>
    <Plate
      text="BEAR 1" x={BEAR_1.x} y={BEAR_1.y} role="bear" h={BEAR_1.h} glyph="bear" lit={Math.max(bear1Light(t), all)}
      scale={slam(t, Q.bear1, 0.16, 1.25) * pop(t, Q.bear1Jump, 0.1, 0.34) * pop(t, Q.first, 0.1, 0.34) * pop(t, Q.oneBearJump, 0.08, 0.34)}
    />
    <Plate
      text="BULL" x={BULL.x} y={BULL.y} role="bull" h={BULL.h} glyph="bull" hang="mid" lit={Math.max(bullLight(t), all)}
      scale={slam(t, Q.bull, 0.16, 1.25) * pop(t, Q.bullJump, 0.1, 0.34) * pop(t, Q.askBull, 0.1, 0.34)}
    />
  </>
);
/** BEAR 2, on a rod from its stretch's lowest day. Drawn after the December 5 parts, or their shadow falls on it. */
export const Bear2: React.FC<P & { all?: number }> = ({ t, all = 0 }) => {
  if (t < Q.bear2) return null;
  const [x, y] = PRICE.day.lowest;
  return (
    <>
      {/* once that day has its steel ring on, the rod starts under the ring */}
      <Rod x={x} y1={y + (t >= Q.lowest ? 26 : 10)} y2={BEAR_2.rodTo} grown={prog(t, Q.bear2, 0.12)} from="foot" />
      <Plate
        text="BEAR 2" x={BEAR_2.x} y={BEAR_2.y} role="bear" h={BEAR_2.h} glyph="bear" lit={Math.max(bear2Light(t), all)}
        scale={slam(t, Q.bear2, 0.16, 1.25) * pop(t, Q.second, 0.1, 0.34) * pop(t, Q.askBear, 0.1, 0.34)}
      />
    </>
  );
};
