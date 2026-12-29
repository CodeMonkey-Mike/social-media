# Loudness: every finished video leaves at YouTube's level

**Why (Mike, 2026-12-28):** his videos were much quieter than everybody else's on the TV's YouTube app. YouTube turns a loud
video DOWN to about -14 LUFS and never turns a quiet one UP. His last videos were delivered at -19 to -24, so they played
5 to 10 dB under the video before them.

**The rule:** a finished video is **-14 LUFS, within 1**, its peaks held under -1.5 dB. One gain for the whole mix, so the
balance of voice, music and sound effects is what it was. The picture is copied, never re-encoded.

## It runs by itself

| Video | Where it is raised | What refuses a quiet one |
|---|---|---|
| longform-edited (drafts too) | graph nodes `mix_audio`, `final_render` | the same nodes, then `verify_final` |
| its vertical / its short | `v_mix` / `s_mix` | `v_verify_final` / `s_verify_final` |
| presentation: cards, scripted, vertical | `card_overlays.py` render | the same script |
| presentation: with music | `drone_bed.py`, `music_bed.py` | the same scripts |
| presentation: deck lecture | `stitch.py`, `splice.py` | the same scripts |
| presentation: silence removal only (`media/desilence-only/`) | `desilence_preset.py` | the same script |
| LinkedIn version | `linkedin_cut.py` | the same script |

**The livestream pipeline is left out on purpose (Mike, 2026-12-28):** his Shorts play as loud as everyone's. Their
files are quiet too (-23 to -24), but YouTube's page data showed an evened-out copy of the sound ("isDrc", its Stable volume)
for all four Shorts looked at, and none for the two long videos that play quiet. Don't add it unless he asks.

**Not caused by Adobe's Enhance Speech:** over six videos it moved the voice by -3.0 to +1.8 dB, and the raw recordings were
at -18.6 to -23.6 before it.

A splice into a leveled FINAL gives the raw recording's sound the FINAL's gain first (`splice.py`).

## By hand

Anything made outside those (Yuli y Ana, an AI persona video, a one-off render):

```
python video-creation/skills/loudness/youtube_level.py raise "<FINAL>.mp4"    # in place; a file already at the level is left alone
python video-creation/skills/loudness/youtube_level.py check "<FINAL>.mp4"    # LOUDNESS PASS|FAIL, exit 1 on a fail
```

Do this LAST, on the finished mix, never on a spine or a voice track: the music is seated under the voice as it was recorded.
A video that is live already can't be changed; a new upload would lose its views.
