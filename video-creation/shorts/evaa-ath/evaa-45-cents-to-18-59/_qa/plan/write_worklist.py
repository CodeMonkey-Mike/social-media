"""Stage-1 helper: writes broll-images.json for evaa-ath clip 1 (evaa-45-cents-to-18-59) and validates it."""
import json, os

RA = r"C:\Users\mnede\Documents\Claude\social-media\video-creation\shorts\evaa-ath\render-assets"
REF = r"C:\Users\mnede\Documents\Claude\social-media\schedule-tweets\images\reference\evaa.png"
OUT = r"C:\Users\mnede\Documents\Claude\social-media\video-creation\shorts\evaa-ath\evaa-45-cents-to-18-59\broll-images.json"

EMBLEM = ("the EVAA emblem from the attached reference image, rendered exactly like the reference: three thick white "
          "slanted slabs stacked vertically that together form a bold stylized letter E (the top and bottom slabs are "
          "wide and angle up to the right, the middle slab is shorter, each with a small angled notch at its left end), "
          "with the electric indigo-blue of the reference as its glow colour")
TAIL = ("No text, no words, no letters, no numbers, no price labels, no currency symbols, no axis labels, no other "
        "logos, no watermark, no real people, no human faces.")
ONLY = "The emblem is the only logo-like shape in the image. "
STYLE = "Pixar-style 3D render, cinematic lighting, rich saturated colors, "
V = "Vertical 9:16 portrait image. "
W = "Wide horizontal landscape image, 3:2 aspect ratio (wider than tall). "

items = [
 {"beat": "T (frame-0 cover)",
  "file": "broll-eat1-thumb.png", "ref": REF,
  "prompt": STYLE + "electric indigo-blue and gold palette with neon green accents. " + V +
   "A small plain copper coin with no markings at all (no face, no portrait, no symbols, no writing on it) lies on a dark "
   "polished floor, cracked wide open like an egg, and bursting up out of the crack is " + EMBLEM + ", as a big glossy 3D "
   "object glowing with electric indigo-blue light, rising out of the broken coin on a short burst of indigo light, gold "
   "sparks and small copper shards flying outward, a soft green glow on the floor around the coin. Something tiny turning "
   "into something huge. COMPOSITION (the most important instruction, a large title is placed over the upper part of the "
   "image later): everything is pushed into the BOTTOM HALF of the frame. The broken copper coin sits near the bottom edge "
   "and the emblem rises just above it; the emblem is about half the width of the image and its highest point sits at "
   "about the middle of the frame's height, never higher than 45 percent of the way down from the top edge. The whole TOP "
   "45 PERCENT of the image is empty, plain, very dark night sky: no emblem, no slab, no glow, no halo, no light rays, no "
   "sparks, no shards in that area. The sparks and shards stay at the emblem's height or below it. Dramatic, triumphant, "
   "scroll-stopping. " + ONLY + TAIL},
 {"beat": "B1 FULL hook 2.16-3.70 \"It just went up to four hundred and...\"",
  "file": "broll-eat1-hook-bubble.png", "ref": REF,
  "prompt": STYLE + "deep space palette with electric indigo-blue, neon green and red glows. " + V +
   "A vast dark space filled with hundreds of floating glossy glass bubbles of many sizes, each a smooth sphere with a "
   "glowing rim, some rims glowing red and some glowing green, and every one of these small bubbles is completely EMPTY "
   "inside (no symbols, no icons, no letters, no numbers in any of them). In the middle, one colossal bubble with a thick, "
   "bright neon-green glowing rim is swelling up, many times bigger than all the others, shoving the smaller bubbles aside "
   "so they scatter and pop in little bursts of light, a bright shockwave ring rippling outward from it. Inside the "
   "colossal bubble floats " + EMBLEM + ", as a glossy 3D object glowing electric indigo-blue. Explosive growth, an epic "
   "hook moment. Full-frame vertical composition: the colossal bubble fills the center of the frame, about 75 percent of "
   "the image width, fully inside the frame, with the smaller bubbles all around it out to the edges. " + ONLY + TAIL},
 {"beat": "B3 content 11.00-13.90 \"And it ran up. So far it ran up to...\"",
  "file": "broll-eat1-beanstalk.png", "ref": REF,
  "prompt": STYLE + "twilight sky palette with electric indigo-blue and neon green glow. " + W +
   "A colossal magical beanstalk with thick twisting stalks glowing neon green with electric indigo-blue veins shoots up "
   "from a tiny patch of soil on a small grassy hill and spirals up through layer after layer of clouds, big glowing "
   "leaves along the way. At the very top of the beanstalk, high above the clouds, " + EMBLEM + ", blazes like a bright "
   "glossy 3D crown glowing electric indigo-blue with light rays around it. Wide shot that shows the whole height, from the "
   "small hill at the bottom to the emblem at the top. Wonder, unstoppable growth. COMPOSITION (important, the image is "
   "shown in a wide strip whose left and right edges get trimmed): the beanstalk climbs up through the CENTER of the "
   "image, inside the central 50 percent of the width; the emblem at the top is fully inside the frame with its top at "
   "least 12 percent of the image height below the top edge, and the small hill with the soil patch is fully inside the "
   "frame at the bottom. Only clouds and sky near the left and right edges. " + ONLY + TAIL},
 {"beat": "B4 content 17.18-19.58 \"There were unlocks and there was token dilution.\"",
  "file": "broll-eat1-unlock-vault.png", "ref": REF,
  "prompt": STYLE + "dark steel vault palette with electric indigo-blue glow and gold accents. " + W +
   "A huge round steel bank-vault door swinging wide open in a dark vault room, with " + EMBLEM + ", embossed large in "
   "the center of the door as a glowing 3D relief. Heavy chains and several big padlocks burst off the door and fall, and "
   "out of the open vault pours an avalanche of hundreds of glowing electric indigo-blue tokens, each token a plain smooth "
   "round indigo disc with NO marking on it, spilling across the floor and spreading thin into a wide shallow flood. The "
   "floodgates opening, too many tokens. COMPOSITION (important, the image is shown in a wide strip whose left and right "
   "edges get trimmed): the open door with its emblem and the pouring tokens sit in the CENTER, inside the central 70 "
   "percent of the width, the whole emblem clearly visible on the door and fully inside the frame; only dark vault walls "
   "near the edges. The emblem on the door is the only logo-like shape in the image. " + TAIL},
 {"beat": "B5 content 24.10-27.00 \"the lowest possible entry point that any of us could have had\"",
  "file": "broll-eat1-mine-bottom.png", "ref": REF,
  "prompt": STYLE + "dark cave palette with electric indigo-blue glow and warm lantern-gold accents. " + W +
   "Deep underground at the very bottom of a dark mine, a small, completely faceless miner silhouette seen from behind, "
   "with a glowing headlamp and a pickaxe, has just broken open the rock wall and uncovered " + EMBLEM + ", as a big "
   "glowing 3D crystal set into the rock, blazing electric indigo-blue light across the whole cave, sparkles and small "
   "rock chips in the air, a little mine cart and old wooden support beams nearby. Behind the miner a long wooden ladder "
   "rises up out of the top of the frame into darkness, showing how deep down this is. Found at the very bottom, the "
   "cheapest way in. COMPOSITION (important, the image is shown in a wide strip whose left and right edges get trimmed): "
   "the emblem crystal and the miner are inside the central 70 percent of the width, the whole emblem fully inside the "
   "frame and clearly visible, not hidden behind the miner; only dark rock near the left and right edges. " + ONLY + TAIL},
 {"beat": "B6 content 30.00-31.95 \"I think most of us got in at around...\"",
  "file": "broll-eat1-boarding-train.png", "ref": REF,
  "prompt": STYLE + "night palette with electric indigo-blue and neon green glow. " + W +
   "A sleek futuristic electric indigo-blue bullet train stands at a small glowing night platform with its doors open, "
   "and a cheerful crowd of small, completely faceless dark silhouettes is boarding it, some waving. On the train's "
   "rounded nose glows " + EMBLEM + ", in white and indigo light. Ahead of the train the glowing neon-green track curves "
   "steeply UP into the starry sky like a roller coaster climbing toward the moon. Getting on early, before it takes off. "
   "COMPOSITION (important, the image is shown in a wide strip whose left and right edges get trimmed): the train's nose "
   "with the emblem and the boarding crowd are inside the central 70 percent of the width, the emblem fully visible and "
   "fully inside the frame; the track climbing into the sky stays inside the frame. " + ONLY + TAIL},
 {"beat": "B7 FULL climax 41.20-44.60 \"It's crazy. Holy guacamole. That is absolutely insane.\"",
  "file": "broll-eat1-volcano.png", "ref": REF,
  "prompt": STYLE + "night palette with electric indigo-blue light, molten gold and neon green accents. " + V +
   "A colossal volcano erupting at night, but instead of lava it blasts a towering geyser of glowing electric indigo-blue "
   "light and thousands of plain gold coins with no markings high into the starry sky, the coins raining down all around. "
   "At the top of the eruption column " + EMBLEM + ", blazes huge and bright as a glossy 3D object glowing white and "
   "electric indigo-blue, light rays and shockwave rings around it. In the foreground on a dark rocky ridge, a few small, "
   "completely faceless dark silhouettes seen from behind grab their heads in disbelief, one with both arms thrown up. "
   "Absolutely insane, explosive. Full-frame vertical composition: the volcano in the lower half, the eruption column and "
   "the emblem in the upper middle, the whole emblem fully inside the frame with sky above it. " + ONLY + TAIL},
 {"beat": "O1 alpha overlay 44.70-47.24 \"this is going to keep going\"",
  "file": "broll-eat1-ovl-arrow.png",
  "prompt": "A single thick cartoon arrow, brightly glowing neon green and fully opaque, zigzagging upward from the lower "
   "left to the upper right like a rising stock chart line, ending in a big bold arrowhead pointing up and to the right, "
   "small bright green and white sparkles and star bursts around the arrowhead, centered in the frame and filling about "
   "two thirds of it, on a PURE SOLID BLACK (#000000) background and nothing else. No checkerboard, no transparency "
   "pattern, no scenery, no grid, no axes, no floor, no shadows or reflections on the background. Absolutely no text, no "
   "words, no letters, no numbers, no logos, no watermark, no real people, no human faces."},
]

out = []
for it in items:
    o = {"beat": it["beat"], "file": os.path.join(RA, it["file"])}
    if "ref" in it:
        o["ref"] = it["ref"]
    o["prompt"] = it["prompt"]
    out.append(o)

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)

d = json.load(open(OUT, encoding="utf-8"))
names = [os.path.basename(x["file"]) for x in d]
print(len(d), names, "unique:", len(set(names)) == len(names))
print("refs exist:", all(os.path.isfile(x["ref"]) for x in d if "ref" in x), "with ref:", sum("ref" in x for x in d))
print("all abs + in render-assets:", all(os.path.isabs(x["file"]) and os.path.dirname(x["file"]) == RA for x in d))
print("em dash:", any("\u2014" in x["prompt"] or "\u2014" in x["beat"] for x in d))
print("already on disk:", [n for n in names if os.path.exists(os.path.join(RA, n))])
