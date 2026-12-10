# overlay-alpha: a true transparent overlay from a glow-on-black PNG

_One tool since 2026-12-10; it replaces six one-off copies of the same loop. The method is Mike's (2026-05-25), and
`video-creation/SKILL.md` ("Transparent overlays") says when to use it._

**When:** an overlay (a coin badge, an arrow, a sticker, a meme character) has to float over the video with real
transparency. ChatGPT can't draw that: asked for a transparent background, it paints a checkerboard into a flat image.

**How:**

1. Generate the subject "brightly glowing and fully opaque, centered, on a PURE SOLID BLACK (#000000) background and
   nothing else, no checkerboard".
2. Convert it in place (the comp keeps the file name):

   ```
   python video-creation/skills/overlay-alpha/overlay_alpha.py <png> [<png> ...]
   ```

   `--out-dir DIR` writes converted copies there instead. `--floor 12` (darker than this is fully transparent) and
   `--gain 1.8` (how fast the rest turns opaque) are the values every overlay so far used.

Alpha is the pixel's luminance, boosted: black turns fully transparent, the glowing subject stays opaque, and the glow
feathers out. The colours are kept as they are, so the file still shows the original on black wherever its alpha is
ignored, and converting a file twice gives the same file.

Tests: `python -m pytest -p no:cacheprovider video-creation/skills/overlay-alpha/test_overlay_alpha.py`
