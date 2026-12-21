// KitchenRule1Cues.ts: WHERE every object of the RULE 1 world sits (world pixels) and WHEN it arrives (spine seconds).
// Every cue is the start of a word in spine/ALL.f.enhanced.medium-words.json (quoted beside it), a few hundredths
// early so the thing is there as the word lands. Nothing here is drawn: KitchenRule1Parts.tsx draws.

// ───────────────────────── the world (world pixels) ─────────────────────────
// One line, left to right, on the centre line y = 468: the repo and its command, the tray of checks, the stopwatch,
// the switch. The GitHub lane runs under it. The whole station fits one frame at about 1x.
export const LINE_Y = 468;
export const R1 = {
  kicker: { l: 0, t: 0 },
  head: { l: 0, t: 78 },
  repo: { l: 0, t: 300, w: 450, h: 336 },
  term: { l: 40, t: 350, w: 370, h: 236 },
  tray: { l: 620, w: 436, h0: 176, h1: 236 },            // it grows from h0 to h1 when "30 CHECKS" lands
  watch: { cx: 1230 },
  pivot: { x: 1470 },
  pass: { l: 1560, t: 354, w: 178, h: 92 },
  fail: { l: 1560, t: 514, w: 178, h: 92 },
  lane: { l: 0, t: 760, w: 1738, h: 250 },
  twin: { l: 40, t: 815, w: 250, h: 140 },
  pr: { t: 817, w: 400, h: 136, l: [330, 800, 1270] },
  blocked: { l: 1790, t: 839, w: 412, h: 92 },             // MERGE BLOCKED, outside the lane, right of the third pull request
};

// ───────────────────────── the cues (spine seconds) ─────────────────────────
export const QB = {
  // "The first rule is that every repo has one command called a check."
  kicker: 189.44,                   // "The" 189.44: the badge jumps
  head: [                           // the headline lands word by word, on his words
    ['Every', 190.54], ['repo', 190.76], ['has', 191.08], ['one', 191.38], ['command,', 191.62], ['called', 192.18], ['check', 192.82],
  ] as [string, number][],
  repo: 190.72,                     // "repo" 190.78: the room drops in
  term: 191.34,                     // "one" 191.40: the terminal lands
  type: [192.50, 192.84] as [number, number],   // "a check" 192.58 to 192.84: the word types
  flash: 192.84,
  // "That one command runs every test and every other check in the repo and it either passes or fails."
  runs: 194.20,                     // "runs" 194.24: the arrow shoots, the tray unfolds
  slots: 194.34,
  tests: 194.90,                    // "test" 194.94
  others: 195.98,                   // "check" 196.02
  line: 197.28,                     // "it" 197.32: the line runs on to the switch
  pass1: 197.68,                    // "passes" 197.70
  fail1: 198.70,                    // "fails" 198.72
  // "Take the repo that runs my video pipeline, the one that makes my videos there."
  idle: 199.28,                     // "Take" 199.30: no verdict yet
  sub: [199.80, 201.40] as [number, number],    // "repo that runs my video pipeline" 199.82 to 201.02
  play: 202.68,                     // "videos" 202.70
  // "The check command runs 30 separate checks and around 106 seconds."
  enter: 204.50,                    // "runs" 204.54
  watch: 204.60,                    // the stopwatch drops onto the line and starts
  count: 204.84,                    // "30" 204.86
  ticks: [204.92, 206.26] as [number, number],
  stop: 206.50,                     // "106" 206.54
  pass2: 207.28,                    // after "seconds." 207.12
  // "GitHub runs that same check on every pull request."
  lane: 207.84,                     // "GitHub" 207.88
  tag: [                            // the lane's line prints on his words
    ['runs', 208.38], ['the', 208.64], ['same', 208.92], ['check', 209.14], ['on', 209.38], ['every', 209.56], ['pull', 209.80], ['request', 210.04],
  ] as [string, number][],
  twin: [208.62, 209.16] as [number, number],   // "same check" 208.94 to 209.16: a copy of the command drops into the lane
  prs: [209.54, 209.84, 210.14],    // "every" 209.58, "pull" 209.82, "request" 210.06
  prTick: [210.32, 210.58],         // the first two checks finish; the third is still running when R1 takes over
  // The glance back, 45 s later (spine 255.48 to 258.30, after the stop hook): "runs later before every pull request on GitHub."
  // R1, the real page, has shown the third check go red in between: here it is down, and the merge is blocked.
  red: 250.0,                       // any second after R1 and before the glance: nothing is seen arriving
  again: 256.66,                    // "every" 256.68: MERGE BLOCKED jumps
};
