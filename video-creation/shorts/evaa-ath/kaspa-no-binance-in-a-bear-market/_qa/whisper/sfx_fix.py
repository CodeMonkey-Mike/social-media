"""evaa-ath clip 4: apply the SFX-masking batch's verdicts to SFX_EATH4 (audio-only; render_short.py audio after)."""
import os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 5, 'remotion', 'src', 'constants-evaa-ath-kaspa-no-binance-in-a-bear-market.ts')
p = os.path.abspath(p)
s = open(p, encoding='utf-8').read()
a = s.index('export const SFX_EATH4'); b = s.index('];', a) + 2
new = '''export const SFX_EATH4: Sfx[] = [
  // frame-0 cover -> base cut. MASKING BATCH: the mix lost the very first syllable in both windows (the control reads
  // "Alright, I keep..." at the window start; the base pass and the whole-file decode hear only "I keep"). Kept as the
  // cover-cut whoosh, gentler: vol 0.10 -> 0.07, dur 0.28 -> 0.24.
  { t: 0.00, src: staticFile('sfx/transition_rapid_whoosh-tight.wav'), vol: 0.07, dur: 0.24, fade: 0.08 },
  // HOOK full-screen XBrawl in (2.40), crest 2.38 in the "on | X" dip. MASKING: w0 SAME, w1 garbled from its start
  // (decoder variance over the whole window), but "X" sits 0.04 s after the crest: TIMING, the tail now ends at 2.42.
  { t: 2.20, src: staticFile('sfx/transition_rapid_whoosh-tight.wav'), vol: 0.10, dur: 0.22, fade: 0.06 },
  // K1 reply card pops (7.14), in the "today | says" dip (7.06-7.16). MASKING: SAME x2.
  { t: 7.12, src: staticFile('sfx/kinetic-text/knock-pop.wav'), vol: 0.25, dur: 0.20, fade: 0.08 },
  // the FUD line lands in the reply card, crest in the dip before "it" (8.84-8.94). MASKING: SAME x2.
  { t: 8.73, src: staticFile('sfx/Impacts/Kick_Impact_01-short.wav'), vol: 0.12, dur: 0.40, fade: 0.20 },
  // K2 "PROOF OF WORK". MASKING: w0 read "because if it worked" vs the control's "because proof of work" (crest 14.26 sat
  // on "proof", 14.30). TIMING: crest 14.20 in the silence 14.10-14.24, the ring cut at 14.33 (gain kept).
  { t: 14.15, src: staticFile('sfx/accents/accent-timpani-clicker-01-a.wav'), vol: 0.10, dur: 0.18, fade: 0.10 },
  // B3 bear-market full-screen (17.50), crest on the dip before "Binance". MASKING: SAME (w0 "none the less" = spelling).
  { t: 17.36, src: staticFile('sfx/Impacts/Impact_Hit_01-2-short.wav'), vol: 0.22, dur: 0.55, fade: 0.20 },
  // K4 "FOMO" stamp. MASKING: mixed (w0 mix reads FOMO better than the control, w1 mix "Building a promo" vs "build on a
  // formal"): TIMING, the 0.24 s attack ramp moved off "on" (ends 24.74), crest on the FOMO onset 24.88.
  { t: 24.64, src: staticFile('sfx/Punch 1.mp3'), vol: 0.16, dur: 0.45, fade: 0.15 },
  // B4 cutaway in (27.66), crest in the "like | wow" dip. MASKING: SAME (w0 diff is its own window start, 26.4).
  { t: 27.46, src: staticFile('sfx/transition_rapid_whoosh-tight.wav'), vol: 0.10, dur: 0.42 },
  // B5 listing-day reveal (31.10). MASKING: BOTH windows lost "And then" ("the top so that Binance"); the 0.55 s body ran
  // over 31.12-31.54. TIMING: the hit kept on the cut, cut to 0.16 s (ends 31.23) with a short fade; gain 0.18 -> 0.14.
  { t: 31.07, src: staticFile('sfx/Impacts/DSGNImpt-single_impact_sound_-Elevenlabs.mp3'), vol: 0.14, dur: 0.16, fade: 0.08 },
  // K5 the "BUY KASPA" click (35.50). MASKING: BOTH windows read "let me FIND Caspar" with the Cash Register ching
  // ringing over "buy". REPLACED by a dry click (knock-pop, 0 attack, 0.10 s) in the "me | buy" dip (35.42-35.48).
  { t: 35.42, src: staticFile('sfx/kinetic-text/knock-pop.wav'), vol: 0.22, dur: 0.10, fade: 0.04 },
  // O1 frozen rocket: its sudden-shock stinger (crest 38.40) was DELETED: BOTH windows lost "Who the hell" under it
  // ("We could have a launch" vs "Who the hell are launching"), its 0.29 s attack sits on "price up" and "Who" starts
  // 0.02 s after the crest. Decoration, not a payoff hit (SKILL row 7: delete it).
  // riser INTO the climax. MASKING: the 1 s riser (from 41.88) turned "rally" into "rivalry". REPLACED by the 0.4 s
  // tail cut of the same riser, starting after "rally." ends (42.10): crest 42.34, inside the silence 42.10-42.38.
  { t: 42.20, src: staticFile('sfx/risers/Tension_Rise_Logo_Reveal_3-tail04.wav'), vol: 0.16, dur: 0.16, fade: 0.04 },
  // THE climax: B6 blast-off full-screen (42.36). MASKING: w2 lost "So" (42.58) under the 0.6 s body. TIMING: the hit
  // kept at full gain, cut to 0.26 s (ends 42.59) with a 0.12 s fade.
  { t: 42.33, src: staticFile('sfx/Boom - Big Reveal-short.wav'), vol: 0.18, dur: 0.26, fade: 0.12 },
];'''
s = s[:a] + new + s[b:]
s = s.replace("//   Tension_Rise_Logo_Reveal_3-1s 0.48 · Boom - Big Reveal-short 0.03", "//   Tension_Rise_Logo_Reveal_3-tail04 0.14 · Boom - Big Reveal-short 0.03")
open(p, 'w', encoding='utf-8').write(s)
print('ok', p)
