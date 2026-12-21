// KitchenRule1Parts.tsx: THE OBJECTS of the RULE 1 world, each drawn at spine second `t`.
// Where each sits and when it arrives: KitchenRule1Cues.ts. How it looks: the approved night-kitchen rules
// (KitchenNightTheme.tsx + the own rules of chart C10). Nothing here knows about the camera.
import React from 'react';
import { bez, eBack, eIO, eOut, lerp, pop, prog, sat, slam } from './KitchenWorldCues';
import { Dots, G, NK, Pt, Route, Typed, sv } from './KitchenNightTheme';
import { LINE_Y, QB, R1 } from './KitchenRule1Cues';

type P = { t: number };
/** 0, up to 1, back to 0: one pulse starting at `at`. */
const wave = (t: number, at: number, dur = 0.4) => Math.sin(Math.PI * prog(t, at, dur));

// ───────────────────────── the light ─────────────────────────
export const Lights: React.FC<P> = ({ t }) => (
  <>
    <div className="spot abs" style={{ left: -460, top: -200, width: 2100, height: 1250 }} />
    <div className="spot core abs" style={{ left: -160, top: 230, width: 780, height: 480, opacity: 0.85 * sat(prog(t, QB.term, 0.4)) }} />
    <div className="abs" style={{
      left: 150, top: 590, width: 1500, height: 620, borderRadius: '50%', opacity: sat(prog(t, QB.lane, 0.6)),
      background: 'radial-gradient(closest-side,rgba(167,139,250,.15) 0%,rgba(167,139,250,.05) 50%,rgba(167,139,250,0) 100%)',
    }} />
  </>
);

// ───────────────────────── the badge and the headline ─────────────────────────
export const Title: React.FC<P> = ({ t }) => (
  <>
    <span className="pill kicker c-gold" style={{ left: R1.kicker.l, top: R1.kicker.t, transformOrigin: '0 50%', transform: `scale(${pop(t, QB.kicker, 0.16, 0.4)})` }}>RULE 1 OF 6</span>
    <div className="headline" style={{ left: R1.head.l, top: R1.head.t }}>
      {QB.head.map(([word, at]) => {
        const p = eOut(prog(t, at, 0.22));
        return (
          <React.Fragment key={word}>
            {word === 'called' && <br />}
            <span style={{ display: 'inline-block', opacity: p, transform: `translateY(${(1 - p) * 22}px)` }}>{word === 'check' ? <><b>check</b>.</> : word}</span>{' '}
          </React.Fragment>
        );
      })}
    </div>
  </>
);

// ───────────────────────── the repo and its one command ─────────────────────────
export const Repo: React.FC<P> = ({ t }) => {
  const o = sat(prog(t, QB.repo, 0.12));
  if (o <= 0) return null;
  const p = eBack(prog(t, QB.repo, 0.36));
  const { l, t: top, w, h } = R1.repo;
  return (
    <div className="abs" style={{ left: l, top, width: w, height: h, opacity: o, transform: `translateY(${(1 - p) * -80}px)` }}>
      <div className="region room c-stone" style={{ left: 0, top: 0, width: w, height: h }} />
      <div className="tag c-stone" style={{ left: 18, top: -25 }}>
        <span className="chip flat c-sand" style={sv({ '--s': '36px' })}><G n="branch" /></span>
        <span className="lbl" style={{ fontSize: 36 }}>A REPO</span>
      </div>
    </div>
  );
};

export const Term: React.FC<P> = ({ t }) => {
  if (t < QB.term) return null;
  const hot = Math.max(wave(t, QB.flash, 0.45), wave(t, QB.enter, 0.5));
  const typed = Math.round(5 * prog(t, QB.type[0], QB.type[1] - QB.type[0]));
  const caret = t < QB.type[1] + 0.25 || Math.floor(t * 2.4) % 2 === 0;
  const { l, t: top, w, h } = R1.term;
  const box = { left: l, top, width: w, height: h, transform: `scale(${slam(t, QB.term, 0.18, 1.4) * (1 + 0.035 * hot)})` };
  return (
    <>
      <div className="bloom far" style={{ ...box, background: `rgba(var(--lit-rgb),${0.3 + 0.3 * hot})` }} />
      <div className="bloom" style={{ ...box, background: `rgba(var(--lit-rgb),${0.46 + 0.3 * hot})` }} />
      <div className="tile hero term" style={sv({ ...box, '--c': 'var(--lit-rgb)', filter: `brightness(${1 + 0.5 * hot})` })}>
        <div className="who" style={{ gap: 20 }}>
          <span className="chip" style={sv({ '--s': '76px' })}><G n="term" /></span>
          <div className="cmd"><i>$</i> {'check'.slice(0, typed)}{caret && <u />}</div>
        </div>
        <div className="sub">
          <Typed text="the repo that runs" p={prog(t, QB.sub[0], 0.75)} /><br />
          <Typed text="my video pipeline" p={prog(t, QB.sub[0] + 0.8, QB.sub[1] - QB.sub[0] - 0.8)} />
        </div>
        {t >= QB.play && (
          <span className="chip flat c-sand" style={sv({ '--s': '46px', position: 'absolute', left: 298, top: 162, transform: `scale(${slam(t, QB.play, 0.2, 1.7)})` })}>
            <svg viewBox="0 0 48 48"><path d="M17 10.5l22 13.5-22 13.5z" fill="currentColor" stroke="currentColor" strokeWidth="3" strokeLinejoin="round" /></svg>
          </span>
        )}
      </div>
    </>
  );
};

/** The command runs the checks: the arrow out of the repo, live while the example runs. */
export const Arrow: React.FC<P> = ({ t }) => (
  <>
    <Route pts={[[462, LINE_Y], [606, LINE_Y]]} color={NK.flame} p={eOut(prog(t, QB.runs, 0.2))} head />
    <Dots pts={[[468, LINE_Y], [586, LINE_Y]]} color="#FFD9B0" phase={t * 1.7} n={3} opacity={t >= QB.enter && t < QB.ticks[1] + 0.1 ? 1 : 0} />
  </>
);

// ───────────────────────── the tray of checks ─────────────────────────
const MARKS = ['shield', 'meters', 'gate', 'tree', 'hatch'];
const TICKED: React.CSSProperties = { color: NK.mint, border: '2px solid rgba(46,230,166,.70)', background: 'rgba(46,230,166,.14)', boxShadow: '0 0 8px rgba(46,230,166,.28)' };
const SLOT: React.CSSProperties = { color: 'rgba(217,207,195,.8)', border: '2px solid rgba(217,207,195,.30)', background: 'rgba(217,207,195,.05)' };

const Cell: React.FC<{ i: number; t: number }> = ({ i, t }) => {
  const slotAt = QB.slots + i * 0.016;
  if (t < slotAt) return null;
  const markAt = i < 20 ? QB.tests + i * 0.02 : QB.others + (i - 20) * 0.035;
  const tickAt = lerp(QB.ticks[0], QB.ticks[1], i / 29);
  const ticked = t >= tickAt, marked = t >= markAt;
  const s = ticked ? slam(t, tickAt, 0.14, 1.7) : slam(t, slotAt, 0.12, 1.5) * (marked ? pop(t, markAt, 0.28, 0.24) : 1);
  return (
    <span style={{ position: 'absolute', left: (i % 10) * 39, top: Math.floor(i / 10) * 39, width: 32, height: 32, borderRadius: 9, display: 'grid', placeItems: 'center', transform: `scale(${s})`, ...(ticked ? TICKED : SLOT) }}>
      {ticked && <G n="check" style={{ width: 22, height: 22, display: 'block', overflow: 'visible' }} />}
      {!ticked && marked && <G n={i < 20 ? 'flask' : MARKS[(i - 20) % MARKS.length]} style={{ width: 20, height: 20, display: 'block' }} />}
    </span>
  );
};

export const Tray: React.FC<P> = ({ t }) => {
  const from = QB.runs + 0.06;
  if (t < from) return null;
  const open = eOut(prog(t, from, 0.3)), grow = eOut(prog(t, QB.count, 0.26));
  const h = lerp(R1.tray.h0, R1.tray.h1, grow);
  return (
    <div className="tile c-mint" style={{ left: R1.tray.l, top: LINE_Y - h / 2, width: R1.tray.w, height: h, opacity: sat(open * 2), transform: `scaleX(${lerp(0.25, 1, open)})`, transformOrigin: '0 50%' }}>
      {t >= QB.count && (
        <div className="lbl tone c-mint abs" style={{ left: 0, right: 0, top: 30, textAlign: 'center', fontSize: 36, transform: `scale(${slam(t, QB.count, 0.18, 1.6)})` }}>30 CHECKS</div>
      )}
      <div className="abs" style={{ left: 23.5, top: lerp(31, 90, grow), width: 383, height: 110 }}>
        {Array.from({ length: 30 }, (_, i) => <Cell key={i} i={i} t={t} />)}
      </div>
    </div>
  );
};

// ───────────────────────── the stopwatch ─────────────────────────
export const Watch: React.FC<P> = ({ t }) => {
  if (t < QB.watch) return null;
  const run = prog(t, QB.watch, QB.stop - QB.watch), stopped = t >= QB.stop;
  const s = slam(t, QB.watch, 0.16, 1.7) * (stopped ? pop(t, QB.stop, 0.24, 0.36) : 1);
  return (
    <div className="timer" style={{ left: R1.watch.cx - 120, top: LINE_Y - 36, width: 240 }}>
      <span className="chip flat c-sand" style={sv({ '--s': '72px', transform: `scale(${s})` })}>
        <svg viewBox="0 0 48 48">
          <g fill="none" stroke="currentColor" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="24" cy="27.5" r="14.2" strokeWidth="4.6" />
            <path d="M24 27.5l6-6" strokeWidth="4.6" transform={`rotate(${run * 1080} 24 27.5)`} />
            <path d="M24 6.5v6.5M19 6.5h10" strokeWidth="4.6" /><path d="M37.5 12.5l2.6 2.6" strokeWidth="4.2" />
          </g>
          <circle cx="24" cy="27.5" r="3.4" fill="currentColor" />
        </svg>
      </span>
      {stopped
        ? <div className="lbl" style={{ transform: `scale(${slam(t, QB.stop, 0.16, 1.4)})` }}>AROUND<br />106 SECONDS</div>
        : <div className="lbl mono" style={{ color: NK.sand, textShadow: 'none' }}>{Math.round(106 * run)} s</div>}
    </div>
  );
};

// ───────────────────────── passes or fails: the switch at the end of the line ─────────────────────────
const UP: Pt[] = [[R1.pivot.x, LINE_Y], [R1.pivot.x + 44, 400], [R1.pass.l - 2, 400]];
const DOWN: Pt[] = [[R1.pivot.x, LINE_Y], [R1.pivot.x + 44, 560], [R1.fail.l - 2, 560]];
/** Which way the switch points: 1 = PASS, -1 = FAIL, 0 = no verdict yet. */
const verdict = (t: number) => (t >= QB.pass2 ? 1 : t >= QB.idle ? 0 : t >= QB.fail1 ? -1 : t >= QB.pass1 ? 1 : 0);

export const Switch: React.FC<P> = ({ t }) => {
  if (t < QB.line) return null;
  const v = verdict(t), stubs = 0.5 * sat(prog(t, QB.line + 0.25, 0.15));
  const flip = eOut(prog(t, v === -1 ? QB.fail1 : t >= QB.pass2 ? QB.pass2 : QB.pass1, 0.14));
  return (
    <>
      <Route pts={[[1068, LINE_Y], [R1.pivot.x - 14, LINE_Y]]} color={NK.mint} p={eOut(prog(t, QB.line, 0.3))} />
      <Route pts={UP} color={NK.mint} dash="14 12" opacity={stubs} />
      <Route pts={DOWN} color={NK.red} dash="14 12" opacity={stubs} />
      {v === 1 && <Route pts={UP} color={NK.mint} p={flip} head />}
      {v === -1 && <Route pts={DOWN} color={NK.red} p={flip} head />}
      <span className="disc c-sand abs" style={sv({ '--s': '30px', left: R1.pivot.x - 15, top: LINE_Y - 15, transform: `scale(${slam(t, QB.line + 0.26, 0.14, 1.8)})` })} />
    </>
  );
};

export const Result: React.FC<{ t: number; kind: 'pass' | 'fail' }> = ({ t, kind }) => {
  const first = kind === 'pass' ? QB.pass1 : QB.fail1;
  if (t < first) return null;
  const on = verdict(t) === (kind === 'pass' ? 1 : -1);
  const onAt = kind === 'pass' && t >= QB.pass2 ? QB.pass2 : first;
  const offAt = kind === 'pass' && t < QB.idle ? QB.fail1 : QB.idle;
  const lit = on ? eOut(prog(t, onAt, 0.14)) : 1 - eOut(prog(t, offAt, 0.22));
  const box = kind === 'pass' ? R1.pass : R1.fail;
  const s = slam(t, first, 0.16, 1.6) * (on ? 1 + 0.12 * wave(t, onAt, 0.32) : 1);
  return (
    <>
      <div className={`bloom ${kind === 'pass' ? 'c-mint' : 'c-red'}`} style={{ left: box.l, top: box.t, width: box.w, height: box.h, opacity: 0.55 * lit, transform: `scale(${s})` }} />
      <div className={`chipl ${kind === 'pass' ? 'c-mint' : 'c-red'}`} style={{ left: box.l, top: box.t, width: box.w, opacity: lerp(0.3, 1, lit), transform: `scale(${s})`, ...(lit < 0.5 ? { boxShadow: 'none' } : {}) }}>
        {kind === 'pass' ? 'PASS' : 'FAIL'}
      </div>
    </>
  );
};

// ───────────────────────── the GitHub lane ─────────────────────────
export const Lane: React.FC<P> = ({ t }) => {
  if (t < QB.lane) return null;
  const wipe = eOut(prog(t, QB.lane, 0.55)), tag = eOut(prog(t, QB.lane + 0.08, 0.3));
  const { l, t: top, w, h } = R1.lane;
  return (
    <>
      <div className="region lane c-violet" style={{ left: l, top, width: w, height: h, clipPath: `inset(-6px ${(1 - wipe) * 100}% -6px -6px)` }} />
      <div className="tag c-violet" style={{ left: l + 36, top: top - 28, height: 56, padding: '0 24px 0 8px', gap: 14, opacity: sat(tag * 1.5), transform: `translateY(${(1 - tag) * 26}px)` }}>
        <span className="chip flat" style={sv({ '--s': '40px' })}><G n="cloud" /></span>
        <span className="lbl" style={{ fontSize: 30 }}>GITHUB</span>
        {t >= QB.tag[0][1] && (
          <span className="sub" style={{ fontSize: 26, marginLeft: 4 }}>
            {QB.tag.filter(([, at]) => t >= at).map(([word, at]) => (
              <React.Fragment key={word}><span style={{ opacity: sat(prog(t, at, 0.14)) }}>{word === 'check' ? <em className="gold">check</em> : word}</span>{' '}</React.Fragment>
            ))}
          </span>
        )}
      </div>
      <Route pts={[[R1.twin.l + R1.twin.w + 8, 885], [R1.lane.l + R1.lane.w - 24, 885]]} color={NK.violet} dash="14 12" opacity={0.55} p={eOut(prog(t, QB.prs[0] - 0.14, 0.95))} />
    </>
  );
};

/** "that same check": a copy of the command drops from the repo into the lane. */
export const Twin: React.FC<P> = ({ t }) => {
  if (t < QB.twin[0]) return null;
  const p = eIO(prog(t, QB.twin[0], QB.twin[1] - QB.twin[0]));
  const x = bez(p, R1.term.l + 60, -100, -80, R1.twin.l), y = bez(p, R1.term.t + 50, 560, 700, R1.twin.t);
  return (
    <div className="tile hero term" style={sv({
      left: x, top: y, width: R1.twin.w, height: R1.twin.h, padding: '0 22px', display: 'flex', alignItems: 'center', borderRadius: 22, '--c': 'var(--lit-rgb)',
      opacity: sat(prog(t, QB.twin[0], 0.1)), transform: `scale(${lerp(1.25, 1, p) * pop(t, QB.twin[1], 0.1, 0.3)}) rotate(${(1 - p) * -6}deg)`,
    })}>
      <div className="who" style={{ gap: 14 }}>
        <span className="chip" style={sv({ '--s': '56px' })}><G n="term" /></span>
        <div className="cmd" style={{ fontSize: 32 }}><i>$</i> check</div>
      </div>
    </div>
  );
};

export const PullRequest: React.FC<{ i: number; t: number }> = ({ i, t }) => {
  const at = QB.prs[i];
  if (t < at) return null;
  const p = eOut(prog(t, at, 0.34)), done = i < 2 && t >= QB.prTick[i], red = i === 2 && t >= QB.red;
  const shimmer = 0.5 + 0.5 * Math.sin((t - at) * 9 - i);
  return (
    <div className="tile pr c-violet" style={{ left: R1.pr.l[i], top: R1.pr.t, width: R1.pr.w, height: R1.pr.h, opacity: sat(p * 1.6), transform: `translateX(${(1 - p) * 360}px)` }}>
      <span className="chip" style={sv({ '--s': '80px' })}><G n="pr" /></span>
      <div className="bars">
        <i style={{ width: 200, opacity: done || red ? 1 : 0.55 + 0.45 * shimmer }} />
        <i style={{ width: 130, background: 'rgba(217,207,195,.18)', opacity: done || red ? 1 : 1 - 0.4 * shimmer }} />
      </div>
      {red && <span className="disc badge c-red" style={sv({ '--s': '60px' })}><G n="cross" /></span>}
      {red ? null : done
        ? <span className="disc badge c-mint" style={sv({ '--s': '60px', transform: `scale(${slam(t, QB.prTick[i], 0.16, 1.8)})` })}><G n="check" /></span>
        : (
          <svg className="badge" width="60" height="60" viewBox="0 0 60 60" style={{ transform: `rotate(${(t - at) * 300}deg)` }}>
            <circle cx="30" cy="30" r="22" fill="#0D0A08" stroke={NK.violet} strokeWidth="5" strokeDasharray="30 16" strokeLinecap="round" />
          </svg>
        )}
    </div>
  );
};

/** The glance back at rule 1: the third pull request's check is red, and the merge is blocked. */
export const Blocked: React.FC<P> = ({ t }) => {
  if (t < QB.red) return null;
  const b = R1.blocked, y = b.t + b.h / 2, s = pop(t, QB.again, 0.1, 0.36);
  return (
    <>
      <Route pts={[[R1.pr.l[2] + R1.pr.w + 10, y], [b.l - 8, y]]} color={NK.red} head />
      <div className="bloom c-red" style={{ left: b.l, top: b.t, width: b.w, height: b.h, opacity: 0.5, transform: `scale(${s})` }} />
      <div className="chipl c-red" style={{ left: b.l, top: b.t, width: b.w, transform: `scale(${s})` }}>MERGE BLOCKED</div>
    </>
  );
};
