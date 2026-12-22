// reference/mount.tsx: how a video's composition MOUNTS a board world (board-camera.md step 6). The working part of the
// first board video's composition, cut down to what a world needs. Read it and write the same into <Project>.tsx with
// that video's own pauses, worlds and rows; nothing imports this file.
import React, { useContext } from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';

const FPS = 30;

// ───────────────────────── the two clocks ─────────────────────────
// A world runs on SPINE seconds (the clock of the word timings). The composition runs on the PAUSED timeline: the spine
// plus every title card and clip insert. INSERTS = every row of `pauses[]` in spine/<scope>.<letter>.paused.json.
const INSERTS = [{ at: 33.47, dur: 1.5 }, { at: 136.24, dur: 1.5 }];
const sh = (t: number) => t + INSERTS.filter((p) => p.at <= t).reduce((s, p) => s + p.dur, 0);
export const F = (t: number) => Math.round(sh(t) * FPS);
/** The spine second airing at frame `abs` of the paused timeline: the inverse of sh(). A pause holds the spine still, so the world holds too. */
export const spineAt = (abs: number) => {
  const x = abs / FPS;
  let shift = 0;
  for (const p of INSERTS) {
    if (x <= p.at + shift) break;
    if (x < p.at + shift + p.dur) return p.at;
    shift += p.dur;
  }
  return x - shift;
};

// Inside a <Sequence>, useCurrentFrame() starts again at 0. The root puts the composition's own frame in a context, and
// everything that has to know the real time reads it from there.
const AbsFrame = React.createContext(0);
const useAbs = () => useContext(AbsFrame);
/** The clock for what is inside, held between `lo` and `hi`: the side of a join that must not run past the cut. */
const Clamped: React.FC<{ lo?: number; hi?: number; children: React.ReactNode }> = ({ lo, hi, children }) => {
  const abs = useAbs();
  return <AbsFrame.Provider value={Math.min(hi ?? Infinity, Math.max(lo ?? -Infinity, abs))}>{children}</AbsFrame.Provider>;
};

// ───────────────────────── the worlds and the rows that show them ─────────────────────────
// In a video: import { <Project>B1World } from './<Project>B1World'; the world id is the passage's own name, small.
const PlaceholderWorld: React.FC<{ t: number }> = () => null;
const WORLDS = { b1: PlaceholderWorld, b2: PlaceholderWorld };
type WorldId = keyof typeof WORLDS;
type Cover = { tIn: number; tOut: number; kind: 'chart'; ref: string; world?: WorldId };
// One world, several rows: each row keeps its own chart id and its own times, and nothing is mounted between them.
export const COVERS: Cover[] = [
  { tIn: 43.83, tOut: 58.1, kind: 'chart', ref: 'C5', world: 'b1' },
  { tIn: 58.1, tOut: 71.8, kind: 'chart', ref: 'C6', world: 'b1' },
];

/** The world drawn at the spine second that is airing. */
const WorldAt: React.FC<{ id: WorldId }> = ({ id }) => {
  const World = WORLDS[id];
  return <AbsoluteFill><World t={spineAt(useAbs())} /></AbsoluteFill>;
};
/** What a chart row shows. `lo` / `hi` hold it on the frame at a cut, for a transition that shows this row on one side:
 *  outgoing side `hi={F(cut) - 1}`, incoming side `lo={F(cut)}`. lint_animated_charts.py wants one `c.ref === '<id>'`
 *  route per chart id, a board row's id included. */
export const ChartFor: React.FC<{ c: Cover; lo?: number; hi?: number }> = ({ c, lo, hi }) => {
  if (c.world && (c.ref === 'C5' || c.ref === 'C6')) return <Clamped lo={lo} hi={hi}><WorldAt id={c.world} /></Clamped>;
  throw new Error(`chart ${c.ref} has no live component`);
};

/** The root of the composition: the one place that reads the real frame. */
export const Root: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <AbsFrame.Provider value={useCurrentFrame()}>{children}</AbsFrame.Provider>
);
