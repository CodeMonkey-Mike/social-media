// KitchenRule1World.tsx: RULE 1, "one check command", as ONE WORLD and a TRAVELLING CAMERA (spine 189.34 to 210.75).
//
// Why (Mike, 2026-12-20): after the CH2 minute was rebuilt as a board he asked for the same on more of the video
// ("I would like to do the updates to B, C, and D"). This replaces the two rows of chart C10, a full-screen rule page
// whose parts lit up on their words. The look of every part is the approved night kitchen; the staging and the
// motion are new: a line that runs left to right (the repo's command, the tray of checks, the stopwatch, the switch)
// and the GitHub lane under it.
//
// This file is the CAMERA PLAN and the assembly.
//   the camera engine ....... ./board/camera.tsx
//   where and when .......... ./KitchenRule1Cues.ts
//   the objects ............. ./KitchenRule1Parts.tsx
//   the look ................ ./KitchenNightTheme.tsx (+ chart C10's own rules)
// Clock: `t` is SPINE seconds. The plan in words: assets/effects/themes/board-camera-2026/CUE-SHEET.md, section B. The world also carries the
// 2.8 s glance back at rule 1 (spine 255.48 to 258.30), 45 s after it leaves.
import React from 'react';
import { BoardCamera, CamKey, View, checkKeys } from './board/camera';
import { NK_OWN_CSS } from './KitchenNightSystem';
import { NkDefs, NkGrain, lit, nkCss } from './KitchenNightTheme';
import { Arrow, Blocked, Lane, Lights, PullRequest, Repo, Result, Switch, Term, Title, Tray, Twin, Watch } from './KitchenRule1Parts';
import { boardReview, reviewFrames } from './KitchenBoardReview';

// CH3's lit colour is flame; these are the accent rules the approved chart applied on top of its own.
const ACCENT = `
.headline b{color:var(--lit);text-shadow:0 0 24px rgba(var(--lit-rgb),.50)}
.term .cmd i{color:#FFB27A}
.term .cmd u{background:var(--lit);box-shadow:0 0 14px rgba(var(--lit-rgb),.8)}
.sub em.gold{color:var(--lit);text-shadow:0 0 12px rgba(var(--lit-rgb),.35)}
`;
const CSS = nkCss('b1', NK_OWN_CSS.C10 + ACCENT);

// ───────────────────────── the views the camera rests on (centre x, centre y, visible width; world px) ─────────────
const V: Record<string, View> = {
  open: [330, 150, 1750],            // the dark wall, the badge small
  kicker: [200, 60, 900],            // RULE 1 OF 6
  head: [470, 330, 1560],            // the headline landing, the repo dropping in under it
  term: [225, 468, 780],             // the terminal inside the repo
  check: [225, 466, 500],            // "$ check"
  line: [640, 468, 1500],            // the arrow out of the repo, the tray unfolding
  tray: [838, 468, 720],             // the tray
  fork: [1560, 440, 760],            // the switch: PASS
  fail: [1580, 520, 680],            // FAIL
  repo: [240, 470, 740],             // back at the repo: "the repo that runs my video pipeline"
  sub: [225, 520, 640],              // that line, the play mark
  tray2: [800, 468, 760],            // 30 CHECKS ticking
  watch: [1250, 486, 380],           // the stopwatch
  pass: [1640, 480, 560],            // PASS
  all: [870, 520, 1990],             // the whole line and the GitHub lane under it
  twin: [330, 880, 900],             // the copy of the command landing in the lane
  prs: [1190, 885, 960],             // the pull requests
  blocked: [1760, 905, 1040],        // the glance back: the third pull request, red, and MERGE BLOCKED
};

// ───────────────────────── the camera plan: one key per move, landing on the word ─────────────────────────
export const KEYS: CamKey[] = [
  { land: 188.90, dur: 0.01, view: V.open, drift: 0.02 },
  { land: 189.76, dur: 0.42, view: V.kicker, drift: 0.01 },                       // "The first rule": in on the badge
  { land: 190.86, dur: 0.62, view: V.head, roll: 0.4, drift: 0.008 },             // "every repo": back and down, the repo drops in
  { land: 191.66, dur: 0.46, view: V.term, roll: -0.4 },                          // "has one command": in on the terminal
  { land: 192.88, dur: 0.40, view: V.check, drift: 0.012 },                       // "called a check": closer
  { land: 194.42, dur: 0.72, view: V.line, roll: 0.5, drift: 0.008 },             // "That one command runs": back and right, the tray unfolds
  { land: 195.02, dur: 0.46, view: V.tray, drift: 0.014 },                        // "every test": in on the tray
  { land: 197.74, dur: 0.62, view: V.fork, roll: -0.5, rho: 1.0 },                // "it either passes": fast travel to the switch
  { land: 198.76, dur: 0.40, view: V.fail },                                      // "or fails": down to FAIL
  { land: 200.02, dur: 0.92, view: V.repo, roll: 0.6, rho: 0.9, drift: 0.018 },   // "Take the repo": all the way back to the repo
  { land: 202.34, dur: 0.50, view: V.sub, drift: 0.022 },                         // "the one that makes my videos": in on its line
  { land: 205.00, dur: 0.44, view: V.tray2, roll: -0.6, rho: 1.1, drift: 0.012 }, // "30 separate checks": fast travel to the tray
  { land: 206.52, dur: 0.52, view: V.watch, roll: 0.4 },                          // "around 106 seconds": on to the stopwatch
  { land: 207.42, dur: 0.40, view: V.pass },                                      // PASS
  { land: 208.34, dur: 0.84, view: V.all, roll: -0.4, drift: 0.006 },             // "GitHub": back and down, the lane draws
  { land: 209.22, dur: 0.52, view: V.twin, roll: 0.5 },                           // "that same check": in on the copy landing
  { land: 210.22, dur: 0.72, view: V.prs, drift: 0.008, pan: [50, 0] },           // "on every pull request": along the lane
  // the glance back (spine 255.48 to 258.30): the camera is already there when the picture returns, pushing slowly
  { land: 250.00, dur: 0.50, view: V.blocked, drift: 0.014 },
];
checkKeys(KEYS, 'KitchenRule1World');

/** The world at spine second `t`, through the camera. */
export const KitchenRule1World: React.FC<{ t: number; hud?: string }> = ({ t, hud }) => (
  <div className="nk b1" style={lit('#FF7A1A', '255,122,26')}>
    <style>{CSS}</style>
    <NkDefs />
    <BoardCamera keys={KEYS} t={t}>
      <Lights t={t} />
      <Title t={t} />
      <Repo t={t} />
      <Arrow t={t} />
      <Switch t={t} />
      <Term t={t} />
      <Tray t={t} />
      <Watch t={t} />
      <Result t={t} kind="pass" />
      <Result t={t} kind="fail" />
      <Lane t={t} />
      {[0, 1, 2].map((i) => <PullRequest key={i} i={i} t={t} />)}
      <Blocked t={t} />
      <Twin t={t} />
    </BoardCamera>
    <NkGrain />
    {hud && <div className="hud">{hud}</div>}
  </div>
);

// ───────────────────────── the review render for Mike (his voice only) ─────────────────────────
export const RULE1_T0 = 189.2, RULE1_T1 = 210.9;
export const RULE1_DUR = reviewFrames(RULE1_T0, RULE1_T1);
/** Draft 3:12.2 to 3:33.9. */
export const KitchenRule1Review = boardReview(KitchenRule1World, RULE1_T0, 'vo-rule1.wav', 'RULE 1', 3.0);
