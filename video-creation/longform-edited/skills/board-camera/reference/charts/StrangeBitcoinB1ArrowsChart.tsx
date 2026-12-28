// StrangeBitcoinB1ArrowsChart.tsx: THE CANDLE CHART of the 5 arrows of board B1 (V2, part B), drawn at second T: every
// day from August 15 to December 27, 2026 as a small lit glass bar with its wick (green up, red down; real open,
// high, low and close: StrangeBitcoinB1ArrowsLines.ts), the approved time scale under them, the green tube under the
// bull market with its plate, LIVE at the chart's end, and the row of the 5 arrows' names under the scale.
//
// A candle is the look's own wire, cut short: the same dark edge, colour, white-hot middle and light round it, so the
// row reads as Bitcoin's price in this look. Where and when: StrangeBitcoinB1ArrowsCues.ts, ...Words.ts. Nothing
// here knows about the camera.
import React from 'react';
import { eOut, pop, prog, sat, slam } from './board/ease';
import { ARROW, BULL, CANDLE, DAY, LEGEND, LIVE, RULE, RUNS, TUBE, dayX } from './StrangeBitcoinB1ArrowsCues';
import { arrowState } from './StrangeBitcoinB1ArrowsLight';
import { P, PlateName, Sign, sv } from './StrangeBitcoinB1ArrowsKit';
import { CANDLES } from './StrangeBitcoinB1ArrowsLines';
import { QA, QB, QS } from './StrangeBitcoinB1ArrowsWords';
import { along, during } from './StrangeBitcoinB1Motion';
import { Collar, Lines, swell } from './StrangeBitcoinB1PriceKit';
import { Role } from './StrangeBitcoinVaultTheme';

// ───────────────────────── the candles ─────────────────────────
const DAYS = CANDLES.days;
/** A day closed up when its close is not under its open (y grows downward). */
const UP = DAYS.map(([open, , , close]) => close <= open);
/** A body is never thinner than this, so a day that went nowhere is still a bar. */
const THIN = 4;
const body = (n: number) => {
  const [open, , , close] = DAYS[n], top = Math.min(open, close), foot = Math.max(open, close);
  const [a, b] = foot - top < THIN ? [(top + foot - THIN) / 2, (top + foot + THIN) / 2] : [top, foot];
  return `M${dayX(n)} ${a.toFixed(2)}V${b.toFixed(2)}`;
};
const wick = (n: number) => `M${dayX(n)} ${DAYS[n][1]}V${DAYS[n][2]}`;
const BODY = DAYS.map((_, n) => body(n)), WICK = DAYS.map((_, n) => wick(n));
const paths = (days: number[]) => ({ bodies: days.map((n) => BODY[n]).join(''), wicks: days.map((n) => WICK[n]).join('') });

/** How many days are on the wall at second `t`: they come in 3 runs, each on its sentence. */
export const daysUp = (t: number) => Math.floor(along(
  t, [QB.data[0], QB.data[1], QB.look[0], QB.look[1], QB.fall[0], QB.fall[1]],
  [RUNS[0][0], RUNS[0][1] + 1, RUNS[1][0], RUNS[1][1] + 1, RUNS[2][0], RUNS[2][1] + 1],
));

/**
 * Some days of one colour, as the look's wire draws itself: shadow, light, dark edge, colour, white-hot middle.
 * `glow`: 0 = named and at rest, 1 = he is on them. `flare`: these days drawn again, brighter, with a wide light.
 */
const Days: React.FC<{ days: number[]; role: Role; glow: number; flare?: number }> = ({ days, role, glow, flare = 0 }) => {
  const { bodies, wicks } = React.useMemo(() => paths(days), [days]);
  if (!days.length) return null;
  const g = sat(glow);
  return (
    <>
      <g className={`wire ${role} ar-candles`} style={sv({ '--w': CANDLE.wick })}>
        <path className="body" d={wicks} /><path className="light" d={wicks} />
      </g>
      <g className={`wire ${role} ar-candles`} style={sv({ '--w': CANDLE.body })}>
        {flare <= 0 && <g transform="translate(0 12)"><path className="drop" d={bodies} /></g>}
        {flare > 0 && <path className="halo" d={bodies} style={{ opacity: 0.55 * flare }} />}
        <path className="glow" d={bodies} style={{ opacity: flare > 0 ? 0.9 * flare : 0.22 + 0.36 * g }} />
        <path className="body" d={bodies} /><path className="light" d={bodies} />
        <path className="core" d={bodies} style={{ opacity: flare > 0 ? 1 : 0.4 + 0.6 * g }} />
      </g>
    </>
  );
};

/** The days that flare at second `t`, each with how bright (0 to 1). One rule a line of his. */
const flares = (t: number, up: number): [number, number][] => {
  const out: [number, number][] = [];
  const add = (n: number, s: number) => { if (s > 0.02 && n < up) out.push([n, s]); };
  const day = (n: number, ...windows: [number, number][]) => add(n, during(t, ...windows));
  // "the ups and downs": the green days, then the red ones
  for (let n = RUNS[0][0]; n <= RUNS[0][1]; n++) add(n, UP[n] ? during(t, [QB.ups, QB.ups + 0.32]) : during(t, [QB.downs, QB.downs + 0.4]));
  // each arrow's day as its arrow lands, and again when the arrows light in turn. The second hike's head stands on
  // December 9, a day that closed 6.7% UP: green light under it read as "the hike sent the price up". What flares for
  // it is the day after, December 10, 7% down
  const hits: [number, number, number][] = [[DAY.oct29, QA.a1, 0], [DAY.nov5, QA.a2, 1], [DAY.nov12, QA.a3, 2], [DAY.dec2, QA.a4, 3], [DAY.sep16, QA.a5, 4], [DAY.dec10, QA.a5b, 4]];
  hits.forEach(([n, at, k]) => day(n, [at, at + 0.5], [QS.turn[k], QS.turn[k] + 0.9]));
  day(DAY.nov5, [QA.dropped, QA.off2]);                                            // "dropped more than 5% that day"
  [DAY.nov12, DAY.nov13, DAY.nov14].forEach((n, k) => day(n, [QA.went[k], QA.off3]));                // "Bitcoin went down with them"
  [DAY.dec3, DAY.dec4, DAY.dec5].forEach((n, k) => day(n, [QA.panicked[k], QA.under - 0.3], [QA.days, QA.off4]));   // "and panicked"; "in just three days"
  // "That's why Bitcoin went down": a light runs down the fall, October 29 to the low
  const head = along(t, QS.down, [DAY.oct29, DAY.dec5 + 4]);
  if (t >= QS.down[0] && t < QS.down[1] + 0.5) for (let n = DAY.oct29; n <= DAY.dec5; n++) add(n, sat(1 - Math.abs(head - 3 - n) / 5));
  return out;
};

/** The row of candles at second `t`. */
const Candles: React.FC<P> = ({ t }) => {
  const up = daysUp(t);
  const [green, red] = React.useMemo(() => {
    const all = Array.from({ length: up }, (_, n) => n);
    return [all.filter((n) => UP[n]), all.filter((n) => !UP[n])];
  }, [up]);
  if (up <= 0) return null;
  const glow = during(t, [QB.data[0], QB.fall[1] + 1.2], [QB.live, QA.a1]);
  const lit = flares(t, up);
  return (
    <Lines>
      <Days days={red} role="bear" glow={glow} /><Days days={green} role="bull" glow={glow} />
      {lit.map(([n, s]) => <Days key={n} days={[n]} role={UP[n] ? 'bull' : 'bear'} glow={1} flare={s} />)}
    </Lines>
  );
};

// ───────────────────────── what holds them ─────────────────────────
/**
 * The year on the rule while it jumps (`hot` 0 to 1): the approved jump of the price line's time scale. It grows from
 * near its top, downward: the month over it is drawn larger here, and a jump from its middle ran into it.
 */
const jump = (hot: number): React.CSSProperties => (hot <= 0.01 ? {} : sv({
  scale: String(1 + 0.42 * hot), transformOrigin: '18px 25%', color: '#fff2cc', filter: `drop-shadow(0 0 ${12 * hot}px rgba(255,178,46,${0.9 * hot}))`,
}));
/** The steel rule under the candles, a tick and a name at each month (the names larger than approved: read at 0.46x). It drops in with the first candles; 2026 jumps on "in 2026". */
const TimeScale: React.FC<P> = ({ t }) => {
  const fall = eOut(prog(t, QB.data[0], 0.24));
  return (
    <div className="rule ar-months" style={{ left: RULE.x, top: RULE.y, width: RULE.w, translate: `0 ${(fall - 1) * 70}px`, opacity: sat(prog(t, QB.data[0], 0.08)) }}>
      <i className="screw a" /><i className="screw b" />
      {CANDLES.months.map(({ name, year, x }, k) => (
        <React.Fragment key={name}>
          <i className={`tick${k ? '' : ' big'}`} style={{ left: x - RULE.x }} />
          <b style={{ left: x - RULE.x }}>{name}</b>
          {!k && <em style={{ left: x - RULE.x, ...jump(swell(t, QB.year)) }}>{year}</em>}
        </React.Fragment>
      ))}
    </div>
  );
};

/** The bull market: a lit green tube under its days, August 19 to November 11, and its name on 2 links. A steel collar closes it on "ended". */
const BullMarket: React.FC<P> = ({ t }) => {
  if (t < QB.bull) return null;
  const tip = Math.min(TUBE.to, dayX(daysUp(t) - 1) + 8);
  const width = (tip - TUBE.from) * eOut(prog(t, QB.bull, 0.3));
  const on = during(t, [QB.bull, QB.fall[0] + 0.4], [QS.turn[0], QS.not]);
  return (
    <>
      {width >= 1 && <i className="beamline bull" style={{ left: TUBE.from, top: TUBE.y - 4.5, width, opacity: 0.55 + 0.45 * on }} />}
      {BULL.links.map((x) => <i key={x} className="link" style={{ left: x, top: TUBE.y + 4, height: (BULL.y - TUBE.y - 2) * sat(prog(t, QB.bull + 0.06, 0.14)) }} />)}
      <Sign id="bull" at={[BULL.mid, BULL.y]} role="bull" t={t} from={QB.bull} hang="mid" glyph="bull" lit={on} />
      <Lines><Collar at={[TUBE.to, TUBE.y]} scale={slam(t, QB.ended, 0.16, 1.6)} /></Lines>
    </>
  );
};

/** LIVE, at the chart's live end: "in my live streams". Its red lamp blinks for as long as it is on the wall. */
const Live: React.FC<P> = ({ t }) => (
  <Sign id="live" at={[LIVE.x, LIVE.y]} role="bone" t={t} from={QB.live} lit={during(t, [QB.live, QA.a1])} lamp={0.35 + 0.65 * (0.5 + 0.5 * Math.sin((2 * Math.PI * (t - QB.live)) / 1.2 + Math.PI / 2))} />
);

/** The names of the 5 arrows, one row under the time scale: a number and a plate each. They light with their arrows. */
const Names: React.FC<P> = ({ t }) => (
  <>
    {(['l1', 'l2', 'l3', 'l4', 'l5'] as PlateName[]).map((id, k) => {
      const from = QA.named[k], size = slam(t, from, 0.16, 1.25) * pop(t, QS.five + 0.09 * k, 0.16, 0.3) * pop(t, QS.turn[k], 0.14, 0.34);
      const state = arrowState(t, k);
      return size > 0 && (
        <React.Fragment key={id}>
          <div className={`disc gold ar-num ${state === 'lit' ? 'lit' : ''}`} style={{ left: LEGEND.x[k] + ARROW.disc / 2, top: LEGEND.y + LEGEND.h / 2, scale: String((ARROW.disc / 104) * size) }}>
            <b className="glass">{k + 1}</b>
          </div>
          <Sign id={id} at={[LEGEND.x[k] + LEGEND.disc, LEGEND.y]} role="gold" t={t} from={from} lit={state === 'lit' ? 1 : 0} jump={pop(t, QS.turn[k], 0.06, 0.34)} />
        </React.Fragment>
      );
    })}
  </>
);

/** The chart with everything that is part of it at this second (the arrows and their stories: StrangeBitcoinB1ArrowsMarks.tsx). */
export const Chart: React.FC<P> = ({ t }) => {
  if (t < QB.data[0]) return null;
  return (
    <>
      <TimeScale t={t} />
      <BullMarket t={t} />
      <Candles t={t} />
      <Live t={t} />
      <Names t={t} />
    </>
  );
};
