# Drawing scenes

## Space
| Format | Scene box, px | Notes |
| - | - | - |
| 9:16 | 940 x 1050 | Captions sit below it. Fill most of the height. |
| 16:9 | 1680 x 690 | Put things side by side, not stacked. |

Position inside `.scene` with `class="abs"` and px values. Text no smaller than 22 px, body 26 to 36, big numbers 84 to 150.

Ready classes: `card`, `label` (small capitals), `hero` (big thin number or line), `body`, `muted`, `num`, and `chip` with `good`, `bad`, `note` or `accent`. Prefix your own ids and CSS by scene, so that scenes don't clash.

## Helpers
Every style must come from `t`, because frames are rendered out of order. No CSS transitions, animations, timers or `Math.random()`.

| Call | Does |
| - | - |
| `cs('hook', 1)`, `ce('hook', 1)` | Start and end second of line 1 (lines count from 0) |
| `A('#id', time, {dy, dx, s, d, ease, tout, snd})` | Reveal: slide from dx/dy, scale from s, over d seconds, leave at tout |
| `pop('#id', time, {p})` | Small bounce with a pop at pitch p (330 to 1100) |
| `count('#id', time, from, to, {d, pre, post, dec, ease})` | Count a number |
| `grow('#id', time, {axis, a, b, d})` | Grow a bar from fraction a to b. Set `transform-origin` in CSS. |
| `draw('#path', time, d)` | Draw an SVG path |
| `UP.push(t => ...)` | Anything else, each frame |
| `P(t, start, d, ease)`, `pulse(t)` | Progress 0 to 1, slow pulse. Eases: `E.out`, `E.inOut`, `E.back`, `E.lin` |
| `sfx(time, type)` | Sound only |

`A`, `pop` and `grow` each write the element's `transform`, so use one per element and put a second movement on a wrapper or child.

Sounds for `snd`: whoosh, pop, tick, click, swipe, thud, error, ding, chime, count, rise. `snd: null` silences a helper. Use a few per scene, on the moments that matter.

## Motion
- Entrances last 0.45 to 0.7 s and slide 24 to 40 px. Visuals land 0.1 to 0.3 s after the words.
- Keep something alive if a scene holds for more than two seconds: a flowing dash, a pulse, a count.
- Reveal a number on its own line, not before.

## Scene ideas
- **Real place**: a flat SVG of the plant, shop, office or warehouse, with one thing moving and a chip naming the risk.
- **Reaction card**: role, one-line reaction, status chip. A role such as "Finance", not a named person with an invented quote.
- **Mismatch**: what one team sends beside what the other needs.
- **Request and stamp**: a request card and a "Declined" or "Approved" stamp with a thud.
- **Stepper**: three to five pills that light up line by line above the thing they change.
- **Waterfall or bars**: gross, reduction, what is left, with a counted headline number.
- **System diagram**: sources with line icons, dashed curves flowing into a centre card, then the output.
- **Before and after**: the old card leaves, the new one lands, the status chip flips.
