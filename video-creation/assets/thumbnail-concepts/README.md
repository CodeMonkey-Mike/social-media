# assets/thumbnail-concepts: the library of example thumbnails

Skill (how to pick a concept, make a thumbnail from it and add a set): **`video-creation/skills/thumbnail-concepts/thumbnail-concepts.md`**.
Catalog of record: **`library.json`** here (`sets` + `concepts`). Browse page: **`browse/gallery.html`**, rebuilt with
`python video-creation/skills/thumbnail-concepts/scripts/concepts_gallery.py` (`check` tests the catalog).

This folder lives outside `media/<project>/` on purpose: project folders are deleted after publish, so a concept saved
inside one is lost.

```
library.json                      sets (one video's examples) + concepts (one row per example)
browse/gallery.html               every concept large, then at phone size on a dark and a white page
<set>/concept-NN-<name>.png|.jpg  the finished examples (1920x1080)
<set>/art/                        the pictures alone, with no words: what a new thumbnail is built on
<set>/refs/                       the stills given to the image model as style references
<set>/walls/                      wall textures of the video's looks
```

The pictures are git-ignored; the catalog, the browse page and this file are tracked. The code is not here: it is in the
skill's `scripts/` folder.

Sets:
- `quantum-2026-12` (2026-12-23): 12 no-face concepts for the quantum video. 1 to 4 on white paper, 5 to 12 in dark mode,
  one per look of the video. Concept 12 (Lightning) shipped. Rebuild them with `scripts/quantum_examples.py`.
- `face-takes`: two takes with Mike's face that he liked but did not use. They sit at the top of this folder:

| Concept | From | How it was made |
|---|---|---|
| `skeptical-hand-on-chin-yellow-banners.png` | evals (2026-10-20), take B, the runner-up to the shipped take A | Higgsfield `nano_banana_pro`, 16:9, 2k. `--image` 1 = a face frame of Mike from the spine (pillarbox cropped off), `--image` 2 = the reference thumbnail (`.reference.jpg`, youtu.be/ategZqxHkz4). Prompt: `.prompt.txt`. Expression + two yellow banners with heavy black type copied from the reference; mic and boom removed; Mike's own room as background. For a new video, change the banner words in the prompt and pass a fresh face frame. |
| `inference-thumb-take-a.jpg` | inference, take A | The same skeptical look on a blue wall, two yellow banners ("What is" / "Inference"). How it was made was not recorded when it was saved. |
