// StrangeBitcoinB1ArrowsMarks.tsx: THE 5 ARROWS on the candles of board B1 (V2, part B), drawn at second T, the bracket
// that joins the 2 heads of arrow 5, and the 3 plates of "from around 59 thousand to under 41 thousand in just three days".
//
// Each arrow drops onto its own candle on its word: a gold arrow whose tip stops just over the day's high, its number
// on a steel disc above it. The fifth has 2 heads, September 16 and December 9 (the Fed's 2 hikes); the second head
// stands right of the low of December 5, which came before it. They are ONE arrow: while he counts the 5 arrows, a
// bracket named RATE HIKES joins them. Each day is research/btc.json's (RESEARCH.md, "The 5 arrows").
// Where and when: StrangeBitcoinB1ArrowsCues.ts, ...Words.ts. Nothing here knows about the camera.
import React from 'react';
import { eIn, eOut, pop, prog, slam } from './board/ease';
import { ARROW, ARROWS, ArrowName, BRACKET, CHAIN, DAY } from './StrangeBitcoinB1ArrowsCues';
import { ArrowMark, P, Sign, gone } from './StrangeBitcoinB1ArrowsKit';
import { arrowState } from './StrangeBitcoinB1ArrowsLight';
import { PLATES } from './StrangeBitcoinB1ArrowsLines';
import { QA, QS } from './StrangeBitcoinB1ArrowsWords';
import { during } from './StrangeBitcoinB1Motion';
import { Eye, FlatRod, Rod } from './StrangeBitcoinB1PriceKit';
import { Pt, Wire, polyCut, polyLen } from './StrangeBitcoinVaultTheme';

/** The 6 heads: which arrow, the second it lands, and whose number it carries (0 = the first arrow). */
const HEADS: { name: ArrowName; at: number; k: number }[] = [
  { name: 'a1', at: QA.a1, k: 0 }, { name: 'a2', at: QA.a2, k: 1 }, { name: 'a3', at: QA.a3, k: 2 },
  { name: 'a4', at: QA.a4, k: 3 }, { name: 'a5', at: QA.a5, k: 4 }, { name: 'a5b', at: QA.a5b, k: 4 },
];
/** When the red light that runs down the fall ("That's why Bitcoin went down") passes a day. */
const passes = (day: number) => QS.down[0] + ((day - DAY.oct29) / (DAY.dec5 - DAY.oct29)) * (QS.down[1] - QS.down[0]);

/** The arrows that are on the wall at second `t`. Each jumps as "five arrows" counts it, as the red light passes it, and on its turn at the end. */
export const Arrows: React.FC<P> = ({ t }) => (
  <>
    {HEADS.map(({ name, at, k }) => {
      const a = ARROWS[name];
      const jump = pop(t, QS.five + 0.09 * k, 0.22, 0.3) * pop(t, QS.turn[k], 0.2, 0.34) * (a.day >= DAY.oct29 ? pop(t, passes(a.day), 0.2, 0.3) : 1);
      return (
        <ArrowMark
          key={name} n={a.n} x={a.x} tip={a.tip} disc={a.disc} d={ARROW.disc} w={ARROW.headW} head={ARROW.headH}
          size={slam(t, at, 0.16, 1.25)} drop={(1 - eOut(prog(t, at, 0.16))) * 70} state={arrowState(t, k)} jump={jump}
        />
      );
    })}
  </>
);

/** One half of the bracket: up out of an arrow's number (clear of its gold ring) and along the bar to one end of the plate. */
const half = (a: { x: number; disc: number }, end: number): Pt[] => [[a.x, a.disc - ARROW.disc / 2 - 12], [a.x, BRACKET.y], [end, BRACKET.y]];
const HALVES = [half(ARROWS.a5, BRACKET.plate - PLATES.l5.w / 2 + 10), half(ARROWS.a5b, BRACKET.plate + PLATES.l5.w / 2 - 10)];

/**
 * "So that's five arrows": arrow 5 has 2 heads, September 16 and December 9, and they are ONE arrow. While he counts,
 * a thin gold bracket grows out of both numbers, over everything between them, and closes on the plate RATE HIKES as
 * the count reaches 5. It is taken off when the small swans leave: the swan of arrow 5 leaves from that plate.
 */
export const RateHikes: React.FC<P> = ({ t }) => {
  if (t < QS.bracket[0] || t >= QS.bracketOff + 0.45) return null;
  const out = eOut(prog(t, QS.bracket[0], QS.bracket[1] - QS.bracket[0])) * (1 - eIn(prog(t, QS.bracketOff, 0.3)));      // it runs out of the 2 numbers, and is pulled back into them
  return (
    <>
      <svg className="lines">
        {HALVES.map((pts, k) => <Wire key={k} pts={polyCut(pts, polyLen(pts) * out)} role="gold" thick={0.6} glow={during(t, [QS.bracket[0], QS.bracketOff])} />)}
      </svg>
      <Sign id="l5" at={[BRACKET.plate, BRACKET.y - PLATES.l5.h / 2]} role="gold" t={t} from={QS.hikes} off={QS.bracketOff} hang="mid" />
    </>
  );
};

/**
 * December 2's close to December 5's low: a steel ring round each of the 2 days, and 3 plates on one chain left of
 * the fall: AROUND 59K (58,863), 3 DAYS, UNDER 41K (40,782). All of it lets go when he moves on to the rate hikes.
 */
export const ThreeDays: React.FC<P> = ({ t }) => {
  if (t < QA.around || t > QA.off4 + 0.5) return null;
  const off = QA.off4, left = 1 - gone(t, off);
  const [x1, y1] = CHAIN.from, [x2, y2] = CHAIN.to;
  const link = (top: number, at: number) => [-70, -170].map((dx) => (
    <i key={`${top}${dx}`} className="link" style={{ left: CHAIN.end + dx, top, height: 26 * prog(t, at, 0.12), opacity: left }} />
  ));
  return (
    <>
      <div className="abs" style={{ left: 0, top: 0, opacity: left }}>
        <Rod x={x1} y1={y1 + 27} y2={CHAIN.k59 + 4} grown={prog(t, QA.around + 0.06, 0.16)} />
        <FlatRod x1={CHAIN.end - 2} x2={x2 - 26} y={y2} grown={prog(t, QA.under + 0.06, 0.16)} />
        <Eye at={CHAIN.from} role="gold" scale={slam(t, QA.around, 0.16, 1.6)} />
        <Eye at={CHAIN.to} role="bear" scale={slam(t, QA.under, 0.16, 1.6)} />
      </div>
      {t >= QA.days && link(CHAIN.k59 + PLATES.k59.h - 2, QA.days)}
      {t >= QA.days && link(CHAIN.days3 + PLATES.days3.h - 2, QA.days + 0.04)}
      <Sign id="k59" at={[CHAIN.end, CHAIN.k59]} role="gold" t={t} from={QA.around} off={off} hang="end" lit={during(t, [QA.around, QA.under])} />
      <Sign id="k41" at={[CHAIN.end, CHAIN.k41]} role="bear" t={t} from={QA.under} off={off + 0.06} hang="end" lit={during(t, [QA.under, QA.days])} />
      <Sign id="days3" at={[CHAIN.end, CHAIN.days3]} role="bone" t={t} from={QA.days} off={off + 0.03} hang="end" lit={during(t, [QA.days, off])} />
    </>
  );
};
