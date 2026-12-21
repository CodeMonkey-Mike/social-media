# reference/: one board world at full size, as it rendered, and the look kit it stands on

The three files of RULE 1 ("one check command") of the `kitchen` video (AI Engineering Simplified, 2026-12-20):
21 seconds, 18 camera keys, the motion gate passed (14 moves, 9 zooms, a move every 1.44 s). They are copied here
from the Remotion repo so the pattern survives that video's own files, which are not kept after it is published
(unchanged, but for one comment line in `KitchenNightTheme.tsx` that named the kitchen's own generator script by path). **They are a reference to READ, not code to import:** nothing here is compiled, and a new world never copies
another project's parts.

| File | What it shows |
|---|---|
| `KitchenRule1Cues.ts` | where every object sits (world pixels) and when it arrives (spine seconds), each cue beside the word it lands on |
| `KitchenRule1Parts.tsx` | one component per object, drawn at second `t`, with no knowledge of the camera: how a thing drops in, types, ticks, flips, stamps |
| `KitchenRule1World.tsx` | the views, the camera plan `KEYS` (+ `checkKeys`), the assembly inside `BoardCamera`, and the review exports |
| `KitchenNightTheme.tsx` | a LOOK KIT at full size (the night kitchen): the approved stylesheet scoped under one class (`nkCss`), the fonts, the glyph sprite (`NkDefs`, `G`), the palette (`NK`), the grain, and the drawing helpers several parts share (`Route`, `Dots`, `Typed`). Its stylesheet strings come from a generated file, `KitchenNightSystem.ts`, which is not kept here: it is the approved pages' own CSS, copied out by a script |

Its plan in words, beat by beat: section "B · rule 1" of
`video-creation/assets/effects/themes/board-camera-2026/CUE-SHEET.md`. The same passage as video: the "Board camera" page
of the effects dashboard (`video-creation/assets/effects/browse/board-camera/gallery.html`).

**What the imports are today.** These files import the kitchen's own files, some of which are now shared kit:

| In these files | For a new world |
|---|---|
| `./board/camera` | the same: `src/board/camera.tsx` in the Remotion repo |
| the maths from `./KitchenWorldCues` (`sat`, `prog`, `lerp`, `eOut`, `slam`, `pop` ...) | `./board/ease` |
| `./KitchenBoardReview` (`boardReview`, `reviewFrames`) | `./board/review` |
| `./KitchenNightTheme`, `./KitchenNightSystem` (the night-kitchen look: its stylesheet, glyphs, routes, typed text) | the NEW video's own look kit, built from its own approved parts; the kitchen's is that video's and is not shared |

The smallest world that does compile and run on the shared kit alone is `src/board/demo.tsx` in the Remotion repo.
The rules: `../board-camera.md`. Who builds a world: the `board-builder` agent (`.claude/agents/longform-edited/board-builder.md`).
