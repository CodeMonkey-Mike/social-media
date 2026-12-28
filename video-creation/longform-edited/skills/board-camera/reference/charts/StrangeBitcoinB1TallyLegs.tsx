// StrangeBitcoinB1TallyLegs.tsx: THE BEAR AND BULL STRETCHES and THE 3 LOOPS of the new count, drawn at second T.
//
// Their rule is "a cycle is one bear market and one bull market". So as he counts, the old gold wire turns red where
// he says "bear market" (from a top down to the low) and green where the price climbs to the next top; then a loop is
// drawn round each pair. The stretches are pieces of the same wire (SINCE.line, research/btc.json): a second wire
// laid over the gold, cut at the 6 days he names. The loops and their numbers are the approved ones, drawn again.
// Where and when: StrangeBitcoinB1TallyCues.ts. Nothing here knows about the camera.
import React from 'react';
import { eIO, lerp, prog, sat, slam } from './board/ease';
import { DRAW } from './StrangeBitcoinB1HalvingCues';
import { drawn, during, through } from './StrangeBitcoinB1HalvingKit';
import { SINCE } from './StrangeBitcoinB1HalvingLines';
import { between } from './StrangeBitcoinB1Motion';
import { Lines } from './StrangeBitcoinB1PriceKit';
import { TQ } from './StrangeBitcoinB1TallyCues';
import { LOOP_PATHS, P } from './StrangeBitcoinB1TallyKit';
import { DAYS } from './StrangeBitcoinB1TallyLines';
import { Role, Wire } from './StrangeBitcoinVaultTheme';

type Span = [number, number];
const straight = (p: number) => p;

// ───────────────────────── the stretches ─────────────────────────
/** One stretch: where it runs (x of its first and last day), when it runs there, and when it is lit after that. */
type Leg = { role: Role; from: number; to: number; run: Span; lit: Span[]; ease?: (p: number) => number };
const START = SINCE.line[0][0];
const LEGS: Leg[] = [
  { role: 'bear', from: START, to: DAYS.low22[0], run: TQ.red22, lit: [[TQ.red22[0], TQ.green24[0]]] },
  // the long climb: at one speed, because the camera rides beside it at one speed
  { role: 'bull', from: DAYS.low22[0], to: DAYS.top24[0], run: TQ.green24, lit: [[TQ.green24[0], TQ.loop1 - 0.4]], ease: straight },
  // at one speed too: it then goes through the average just as the average's wire gets there
  { role: 'bear', from: DAYS.top24[0], to: DAYS.low25[0], run: TQ.red25, lit: [[TQ.red25[0], TQ.line - 0.6], [TQ.bear25, TQ.tariffOff + 0.6]], ease: straight },
  { role: 'bull', from: DAYS.low25[0], to: DAYS.top25[0], run: TQ.green25, lit: [[TQ.green25[0], TQ.top25 + 1.0]] },
  { role: 'bear', from: DAYS.top25[0], to: DAYS.low26[0], run: TQ.red26, lit: [[TQ.red26[0], TQ.green26[0]]] },
  { role: 'bull', from: DAYS.low26[0], to: DAYS.top26[0], run: TQ.green26, lit: [[TQ.green26[0], TQ.loop3 - 0.4]] },
];

/** A stretch of the wire in its colour, as far as it has run: lit while he is on it, then at rest in its colour. */
const Stretch: React.FC<P & { leg: Leg }> = ({ t, leg: { role, from, to, run, lit, ease = eIO } }) => {
  const tip = lerp(from, to, ease(through(t, run)));
  const pts = React.useMemo(() => between(SINCE.line, from, tip), [from, tip]);
  if (t < run[0] || pts.length < 2) return null;
  return (
    <Lines><Wire pts={pts} role={role} thick={0.85} glow={during(t, ...lit)} shadowed={false} /></Lines>
  );
};

/** The 6 stretches, in the order of the years. */
export const Legs: React.FC<P> = ({ t }) => <>{LEGS.map((leg) => <Stretch key={leg.from} t={t} leg={leg} />)}</>;

// ───────────────────────── the loops ─────────────────────────
const LOOP_AT = [TQ.loop1, TQ.loop2, TQ.loop3];

/**
 * The 3 loops, each drawn out of its number on its own word: "one cycle", "a second cycle", "the third one". The
 * third goes dark with its number when September 2026 does not count.
 */
export const Loops: React.FC<P> = ({ t }) => {
  const dark = (k: number) => (k === 2 ? prog(t, TQ.out, 0.35) : 0);
  const loop = (k: number, state: 'lit' | 'quiet', share: number) => {
    const p = prog(t, LOOP_AT[k], DRAW.loop);
    return (
      <svg key={`${k}${state}`} className="lines" style={{ opacity: share }}>
        <g className={`loop bone ${state}`}>
          <path d={LOOP_PATHS[k]} {...drawn(p)} style={{ fillOpacity: sat((p - 0.7) / 0.3) }} /><path className="inner" d={LOOP_PATHS[k]} {...drawn(p)} />
        </g>
      </svg>
    );
  };
  const number = (k: number, state: 'lit' | 'quiet', share: number) => (
    <div key={`n${k}${state}`} className={`disc bone ${state}`} style={{ left: SINCE.discs[k][0], top: SINCE.discs[k][1], opacity: share, scale: String(slam(t, LOOP_AT[k], 0.16, 1.4)) }}>
      <b className="glass">{k + 1}</b>
    </div>
  );
  const up = [0, 1, 2].filter((k) => t >= LOOP_AT[k]);
  return (
    <>
      {up.map((k) => [dark(k) < 1 && loop(k, 'lit', 1 - dark(k)), dark(k) > 0 && loop(k, 'quiet', dark(k))])}
      {up.map((k) => [dark(k) < 1 && number(k, 'lit', 1), dark(k) > 0 && number(k, 'quiet', dark(k))])}
    </>
  );
};
