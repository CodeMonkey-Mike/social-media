# reference/: one board world at full size, two look kits, and the code that mounts a world

Everything a board needs from the first board video is here. Its project folder and its Remotion files are not needed.

The world is RULE 1 ("one check command") of the `kitchen` video (AI Engineering Simplified, 2026-12-20): 21 seconds, 18
camera keys, the motion gate passed (14 moves, 9 zooms, a move every 1.44 s). The two look kits are the same video's: the
night kitchen, which rule 1 stands on, and the order tickets of its Chapter 2. All of it was copied from the Remotion repo
so the pattern survives that video's own files, which are not kept after it is published. The copies are unchanged, but for
a comment line or two that named files of the video's own folder; a path in a comment is a record of where something came from, not a place to
look. **They are a reference to READ, not code to import:** nothing here is compiled, and a new world never copies another
project's parts.

| File | What it shows |
|---|---|
| `KitchenRule1Cues.ts` | where every object sits (world pixels) and when it arrives (spine seconds), each cue beside the word it lands on |
| `KitchenRule1Parts.tsx` | one component per object, drawn at second `t`, with no knowledge of the camera: how a thing drops in, types, ticks, flips, stamps |
| `KitchenRule1World.tsx` | the views, the camera plan `KEYS` (+ `checkKeys`), the assembly inside `BoardCamera`, and the review exports |
| `KitchenNightTheme.tsx` | a LOOK KIT at full size (the night kitchen): the approved stylesheet scoped under one class (`nkCss`), the fonts, the glyph sprite (`NkDefs`, `G`), the palette (`NK`), the grain, and the drawing helpers several parts share (`Route`, `Dots`, `Typed`) |
| `KitchenNightSystem.ts` | that look's stylesheet and glyphs (`NK_SYSTEM_CSS`, `NK_OWN_CSS`, `NK_SPRITE`): the approved HTML pages' own `<style>` blocks and SVG symbols, copied out by a small script so nothing was retyped. Open it to see how a glass tile, a chip, a region or a plate is painted; no need to read it end to end. Its glyph ids have no prefix (`g-key`): a new kit prefixes them |
| `KitchenWorldTheme.tsx` | a second LOOK KIT, in one file (order tickets: brushed steel, paper, stamps): the scoped stylesheet (`KW_CSS`), textures made in SVG, prefixed glyphs (`KwDefs`). The better pattern for a look made of MATERIALS. It does NOT load its two fonts (that video's composition did): a new kit loads its own, as `KitchenNightTheme.tsx` does |
| `SteelWall.tsx` | that look's wall and the order of the layers around `BoardCamera` |
| `mount.tsx` | how the composition shows a world: spine clock against paused clock (`spineAt`), the `world` rows, the hold at a cut (`ChartFor` with `lo` / `hi`) |

Its plan in words, beat by beat: section "B · rule 1" of
`video-creation/assets/effects/themes/board-camera-2026/CUE-SHEET.md`. The same passage as video: the "Board camera" page
of the effects dashboard (`video-creation/assets/effects/browse/board-camera/gallery.html`).

**What the imports are today.** These files import the kitchen's own files, some of which are now shared kit:

| In these files | For a new world |
|---|---|
| `./board/camera` | the same: `src/board/camera.tsx` in the Remotion repo |
| the maths from `./KitchenWorldCues` (`sat`, `prog`, `lerp`, `eOut`, `slam`, `pop` ...) | `./board/ease` |
| `./KitchenBoardReview` (`boardReview`, `reviewFrames`) | `./board/review` |
| `./KitchenNightTheme`, `./KitchenNightSystem` (the night-kitchen look: its stylesheet, glyphs, routes, typed text) | the NEW video's own look kit, one per look (`<Project><Look>Theme.tsx`), built from its own approved parts; never a recoloured copy of one of these |

**Where the reference is looser than today's rules, the rules win.** Two places in `KitchenRule1World.tsx`: the `all` view
lands 0.46 s after "GitHub" and the `repo` view 0.2 s after "repo" (the rule: a tenth of a second at most), and the `tray2`
view shows a sliver of the repo box at its left edge (the rule: no neighbour cut by the frame at rest).

The smallest world that does compile and run on the shared kit alone is `src/board/demo.tsx` in the Remotion repo.
The rules: `../board-camera.md`. Who builds a world: the `board-builder` agent (`.claude/agents/longform-edited/board-builder.md`).

## charts/: the chart code of a second video

Copied on 2026-12-28 (only comments that named scripts of the project were reworded) from `strange-bitcoin` (crypto channel), the video whose charts Mike asked to keep as the standard. The
rules it follows: `../board-camera.md`, "Charts on a board". Same terms as above: to READ, never to import, and some imports point at files of that
video that are not here (its cues, its data, its word times). The prices, dates and seconds in it are that video's.

| File | What it shows |
|---|---|
| `StrangeBitcoinB1PriceLine.tsx` | a line that draws itself, stretches that take their colour, the time scale |
| `StrangeBitcoinB1PriceKit.tsx` | cutting a line at a point, the ring, the eye and rod of a marked day, a calendar page |
| `StrangeBitcoinB1TallyLegs.tsx` | coloured stretches over an older line, and the numbered loops (its helper `drawn(p)`, not copied, sets `pathLength` to 1 and `strokeDasharray` to p and 1) |
| `StrangeBitcoinB1ArrowsChart.tsx` | the candles, how they run in and flare, the row of names |
| `StrangeBitcoinB1ArrowsMarks.tsx`, `StrangeBitcoinB1ArrowsKit.tsx` | the numbered arrows, the bracket between two dates, the arrow's drawing |
| `StrangeBitcoinVaultTheme.tsx`, `StrangeBitcoinVaultSystem.ts` | that look's kit: `Wire` (the lit line) and `Plate`, and the stylesheet they are painted with |
