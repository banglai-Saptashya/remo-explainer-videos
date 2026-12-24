# Drawing scenes

## Space
| | 9:16 (1080 x 1920) | 16:9 (1920 x 1080) |
| - | - | - |
| Side margin | 70 | 120 |
| Logo and topic tag, from top | 200 | 68 |
| Scene area | 290 to 1340 | 170 to 860 |
| Captions, from bottom | 400 | 64 |
| "Illustrative figures" chip | Centred just under the captions | Centred in the top bar |

The large margins at 9:16 keep text clear of the buttons that apps draw over a video. At 16:9, put things side by side, not stacked.

Captions: 40 px in a pill with a hairline border, 940 px wide at most, balanced over two lines. When a caption has two sentences, break between them. Let one caption leave before the next arrives, or they overlap for a moment. Text no smaller than 22 px, body 26 to 36, big numbers 84 to 150. Check that the longest value of a counting number still clears the card padding.

## Animation approach
Frames are filmed one at a time, so the page needs one function that sets every style from the time in seconds. No CSS transitions or animations, timers, or random values: they give different results from frame to frame.

Write a few small helpers and build every scene from them: progress, reveal, pop, count, bar growth, line drawing. Progress is the base of all of them:

```js
const clamp = x => Math.min(1, Math.max(0, x));
const easeOut = x => 1 - Math.pow(1 - x, 3);
const progress = (t, start, length) => easeOut(clamp((t - start) / length));
```

Have each helper also note its sound and time in a list, so that sound and picture can't drift apart. Give an element one helper for its position and put a second movement on a wrapper, because both would write the same transform.

## Motion
- Entrances last 0.45 to 0.7 s, slide 24 to 40 px or scale from 0.85, and ease out. Pops overshoot slightly.
- Visuals land 0.1 to 0.3 s after the words that name them. Reveal a number on its own line, not before.
- Scene change: a 0.5 s crossfade with a 26 px drift and up to 4 px of blur, starting 0.3 s before the scene's first line.
- Keep something alive if a scene holds for more than two seconds: a flowing dash, a pulse, a count.

## Scene ideas
- **Real place**: a flat drawing of the plant, shop, office or warehouse, with one thing moving and a chip naming the risk.
- **Reaction card**: role, one-line reaction, status chip. A role such as "Finance", not a named person with an invented quote.
- **Mismatch**: what one team sends beside what the other needs.
- **Request and stamp**: a request card and a "Declined" or "Approved" stamp with a thud.
- **Stepper**: three to five pills that light up line by line above the thing they change.
- **Waterfall or bars**: gross, reduction, what is left, with a counted headline number.
- **System diagram**: sources with line icons, dashed curves flowing into a centre card, then the output.
- **Before and after**: the old card leaves, the new one lands, the status chip flips.

## A worked example
A fictional returns desk, 46 seconds, 14 lines:
1. **Hook**: parcels drop into a pile while a counter runs to 440. Then a customer card slides in: "Where is my refund?", with a red "Day 11" chip.
2. **Why**: "3 quick checks" as the headline. Below it, eleven day cells fill one by one, and only three carry a check. The waiting is visible without being explained.
3. **Method**: three pills light up as a line scans a parcel, two questions get answered, and three shelves appear.
4. **How it works**: one card, "One scan", feeds the three shelves, and the refund goes out below.
5. **Result**: 11 days shrinks to 2, 440 items to 80, then €17,280 of stock freed up, large and in the accent colour.
6. **End card**.

The figures agree with each other: 40 returns a day, €48 an item, 360 fewer items waiting.

## End card
Everything else fades. Centred: logo, the closing line at about 92 px in weight 100 with the topic in the accent colour, an underline that grows, and a Follow button. A cursor glides in and taps it, a ring spreads, and the button changes to "✓ Following".
