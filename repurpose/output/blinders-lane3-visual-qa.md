# blinders: Lane 3 visual QA

Re-run by hand on 2026-12-12: the graph's own visual-qa agent returned no output, and that node treats a missing
report as non-fatal. 19 images opened: **16 PASS, 3 FAIL**, none blocking. Nothing changed.

Checked on every image: nothing cut off at the edges, nothing blank, no stray text, signature or watermark in any
corner, and the right size for each platform (X 1254x1254, IG 4:5 at 1122x1402). No image shows a microphone, audio
or trouble on the stream.
The quantum carousel is about the NSA news, not the "quantum hacking my stream" joke.

- Longest-bear-market carousel (version 2, code-rendered): every number matches the spec exactly (425, 410, 49, 63,
  57, 44, 7, 6, $6.3 billion, $50,000), and the counters run 1 OF 6 to 6 OF 6, once each.
- Quantum-scare carousel (version 1): the green on every headline measured 119.8° to 123.4°, against the house
  122.6°, so no chartreuse drift. Each slide shows its counter exactly once, top-left. Every headline matches the
  prompt word for word, with no em dashes.

| # | Asset | Verdict | Defects / notes | Fix |
|---|---|---|---|---|
| 1 | x-tweets-762de2a5-bear-in-blinders-walks-past-the-bull | PASS | nit: the bridle's nose strap reads a little like a muzzle | none |
| 2 | x-tweets-6db561a6-bitcoin-unimpressed-by-the-toy-robot-shadow | PASS | | none |
| 3 | x-tweets-ad0cd694-bitcoin-camped-on-the-canyon-floor | PASS | | none |
| 4 | x-tweets-9f369141-calm-shopper-walks-in-as-the-crowd-runs-out | PASS | | none |
| 5 | x-tweets-cc3519f1-kaspa-at-the-gate-as-the-bitcoin-maxis-arrive | PASS | Kaspa logo correct | none |
| 6 | x-tweets-9ce0800d-loading-the-cart-with-kaspa-off-the-low-shelf | PASS | nit: a few background coins have half-drawn logos, too small to see at feed size | none |
| 7 | ig-single-cc3519f1-kaspa-at-the-gate-as-the-bitcoin-maxis-arrive | **FAIL** (minor) | the coin's sneakers carry a swoosh-like mark (reads as a Nike logo) and small tongue tags with made-up lettering | paint over the marks and tags in the shoe's own colours; regenerate only if the touch-up shows |
| 8 | ig-single-9ce0800d-loading-the-cart-with-kaspa-off-the-low-shelf | **FAIL** | Mike's likeness is cross-eyed: both pupils turn in toward his nose | regenerate this image only, adding "both eyes looking down-left at the coin in his hand" |
| 9 | yt-posts-e65fc561-01-hook (V2) | PASS | | none |
| 10 | yt-posts-585e78bd-02-count-the-weeks (V2) | PASS | nit: the accent line wraps and leaves "SMA" alone on line 2 | optional: shorten the accent line |
| 11 | yt-posts-d24e14b3-03-the-blinders (V2) | PASS | nit: the accent line leaves "weeks" alone on line 2 | optional: shorten the accent line |
| 12 | yt-posts-db74137a-04-two-bear-markets (V2) | PASS | | none |
| 13 | yt-posts-dab297c6-05-what-it-took (V2) | PASS | | none |
| 14 | yt-posts-5d61e175-06-question (V2) | PASS | | none |
| 15 | yt-posts-316384f3-01-hook (V1) | PASS | nit: tiny made-up lettering on the coin's rim, the same as the exemplar | none |
| 16 | yt-posts-b4793191-02-what-the-nsa-said (V1) | **FAIL** (minor) | the green headline line ends 17 px from the right edge (36 px on the left), so it hugs the edge and sits off-centre; not clipped | shrink the slide about 5% and pad it with its own corner colour, or regenerate with a wide-margin note |
| 17 | yt-posts-c4204252-03-does-not-exist (V1) | PASS | | none |
| 18 | yt-posts-a59fad82-04-public-key (V1) | PASS | | none |
| 19 | yt-posts-200c3066-05-question (V1) | PASS | nit: margins of 40 px left and 30 px right are tight but inside the frame | none |

Must fix, most important first: #8 (regenerate), #16 (shrink and pad), #7 (touch up).
