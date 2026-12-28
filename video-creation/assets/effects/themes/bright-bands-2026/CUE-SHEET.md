# bright-bands-2026 · CUE-SHEET: the test scene, second by second

_Theme `bright-bands-2026` ("Bright bands") of the effects library (`../../library.json`). Times are the clip's own seconds
(`_source/robinhood-free/robinhood-free.mp4`, 18.2 s). The voice is Mike's own, 140.60 to 158.02 of the Robinhood spine._

| Time | His words | On screen | Sound | Device |
|---|---|---|---|---|
| 0:00-0:03.0 | If the trade is free, who's paying for it? | the dark look: people on their phones in a street at night, FREE, WHO'S PAYING FOR IT? | soft impact 1.10 | `dc-type-in-the-scene` (the dark look) |
| 0:03.0-0:03.6 | You | the picture tears open across the middle | whoosh, peak 3.16 | `bb-tear-open` |
| 0:03.2-0:05.6 | tap the buy button on Robinhood, | green: BUY pops in, the hand clicks it, YOUR ORDER comes out | pop 3.34, click 3.88, swoosh 4.70 | `bb-thick-button`, `bb-one-thing-travels` |
| 0:05.6-0:08.1 | but your order doesn't go through the stock exchange. | down to blue: the order goes at the exchange, a red X slams on it | swoosh 5.95, pop 6.16, impact 7.08 | `bb-band-drop`, `bb-crossed-out` |
| 0:08.1-0:11.6 | Robinhood sends it to a big trading firm called the market maker. | down to gold: a tower rises, the order flies into it, the two names slide in | swoosh 8.43, three low sounds under the names | `bb-band-drop`, `bb-one-thing-travels`, `bb-thick-letters` |
| 0:11.6-0:16.0 | That firm buys at one price, sells a tiny bit higher, | down to green: BUYS AT $10.00, SELLS AT $10.01, PRICES ARE AN EXAMPLE | swoosh 11.95, pops 12.44 and 14.38 | `bb-band-drop`, `bb-thick-button` |
| 0:16.0-0:17.9 | and keeps the difference. | the prices move aside, a 1 cent coin comes up | cash register 16.46 | `bb-what-is-left` |

## Make the clip again

`_source/robinhood-free/recipe.zip` holds the sound script and the render script (both ran in the project's `test-bands/`
folder). The picture: `src/effects/documentary/bandsDemo.tsx` in the Remotion repo, with `_source/robinhood-free/pub/` as its
public folder, bundled from `src/effects/documentary/bandsDemoEntry.tsx`.
