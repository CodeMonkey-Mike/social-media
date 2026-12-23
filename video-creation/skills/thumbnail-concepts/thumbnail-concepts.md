# Thumbnail concepts: the library of example thumbnails

_Mike, 2026-12-23: "save all these examples in the assets section in the same way we save the effects into a folder. We
can have example thumbnails." A video's thumbnail starts from an example here, never from a blank page._

## What it is

A **concept** is one finished example thumbnail, the **picture** it was built on (with no words), and how it was made.
A **set** is one video's concepts. The library has 14 concepts in 2 sets:

| Set | Concepts | What is in it |
|---|---|---|
| `quantum-2026-12` | 12 | No face. 4 on white paper, 8 in dark mode, one per look of the quantum video. **12 (Lightning) shipped.** |
| `face-takes` | 2 | Takes with Mike's face that he liked but did not use. |

| Where | What |
|---|---|
| `video-creation/assets/thumbnail-concepts/library.json` | the catalog: `sets` and `concepts` (the fields are explained in its `$schema_note`) |
| `video-creation/assets/thumbnail-concepts/browse/gallery.html` | the browse page: every concept large, then at phone size on a dark and a white page |
| `video-creation/assets/thumbnail-concepts/<set>/` | the examples (`concept-NN-<name>.png` + `.jpg`), `art/` (the pictures alone), `refs/` (style reference stills), `walls/` (wall textures) |
| `scripts/concept_kit.py` | the parts: walls, light, placing a picture, type, plates, the flip counter, pills |
| `scripts/quantum_examples.py` | the worked recipe of each quantum concept, one function each |
| `scripts/concepts_gallery.py` | rebuilds the browse page; `check` tests the catalog |

The pictures are git-ignored (they live in the assets folder on the machine). The catalog, the browse page, the README
and the code are tracked.

## The direction (Mike, 2026-12-23)

- **No face** for a video that explains with boards, a whiteboard or diagrams: "I don't want to put my face in the
  thumbnail." The thumbnail should "indicate that the video has whiteboarding".
- **Dark mode, in the video's own looks.** White-paper takes "imply that the whiteboarding is in light mode". Use the
  video's walls, plates, neon outline cards, and its real diagram and chart stills.
- **A lot to choose from.** He asked for 8 more after the first 4 because "we would be reusing this style of thumbnail
  a lot going forward. it would be good to get it right". Offer several, each in a different look.
- The recipe read off the two channels he pointed at: a plain plate, a small series tag, a two-line headline in two
  colours, one picture with a single spot of colour.
- A video he wants his face on still uses the face templates (the `face-takes` set).

## Make a thumbnail from a concept

1. **Pick** by the `use_for` field of the catalog, or on the browse page. Three or four different concepts make a fair
   first round.
2. **The picture.** One of:
   - a **drawing on pure black** (dark concepts) or on **white paper** (light ones), from Higgsfield `gpt_image_2`
     (`--aspect_ratio 16:9 --resolution 2k`), with a still of the video as `--image` so it takes the video's look. The
     concept's `prompt` is the brief to adapt. Ask for no text, and for the area the words need to stay empty. Black
     lets the kit scale and move the drawing with no visible edge (`fit_content`);
   - a **real diagram or chart still** of the video (concepts 8 and 9), with no generated picture at all.
   The picture never shows a real person.
3. **The words** are set in code with the kit, so they can change without a new picture: copy the concept's function
   from `quantum_examples.py`, point it at the new picture, change the words. Two concepts carry their words inside the
   picture (`words_in_code: false`): there a new wording is a new picture. No em dashes.
4. **Show the takes** large and at phone size (about 170 px wide): that is the size a viewer picks at.
5. **Files.** Takes go in the video's `thumbnail/takes/`. The winner is `thumbnail/<project>-thumb.png` (1920x1080)
   plus a `.jpg` under 2 MB for YouTube; the longform graph stages the last `*thumb*.png` of `thumbnail/`.

## Add a set

When a video's thumbnail is picked, before its project folder is cleaned up:

1. Copy the takes, their pictures and reference stills into `video-creation/assets/thumbnail-concepts/<video>-<yyyy-mm>/`
   (`art/`, `refs/`). Working files (QA sheets, rejected generations) do not go in the library.
2. Add the set and one row per concept to `library.json`; mark the one that shipped `winner`.
3. Move the recipes that are worth keeping into a `<video>_examples.py` beside `quantum_examples.py`.
4. `python video-creation/skills/thumbnail-concepts/scripts/concepts_gallery.py check`, then run it with no argument
   to rebuild the browse page.

## The kit in one table

| Need | Function |
|---|---|
| A wall in a look's colour with its brushed texture, one pool of light | `wall`, `light_pool` |
| A drawing made on black, scaled into a box | `fit_content` (`solid=True` for a metal object on a textured wall) |
| A drawing made on white paper | `multiply_art` |
| A real still on a clean background | `edge_background`, `feathered_crop` |
| A headline line fitted to a width and a capital height | `centred_line`, `fit_font`, `glow_text` |
| The board's plates | `metal_plate` (silver, brass), `lit_plate`, `flip_counter` |
| The small tag | `pill` (dark), `metal_plate` with `tracking` |

Fonts: the looks' open-source faces are fetched once into `video-creation/cache/fonts/`; Bodoni MT and Georgia are read
from the Windows font folder.
