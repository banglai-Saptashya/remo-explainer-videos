# Brand rules

`build.py` takes six colours and works out every tint, line, label and shadow from them.

| Key | Used for |
| - | - |
| `accent` | Key phrases, active steps, key bars, the Follow button |
| `background`, `card`, `ink` | Page, cards, text |
| `positive` | "Good" chips and the faint corner glows |

## Choosing them
- Take the accent from the logo or the user's site. If it is too pale to read as text on the card colour, `build.py` warns: use a darker shade of the same hue for `accent`, and keep the original inside illustrations.
- One accent. Use soft tints for everything else, so that the eye goes to the number that matters.
- Dark brand: set `background`, `card` and `ink` together, for example `#14161A`, `#1E2127`, `#F2F2F0`. In scenes, use the variables (`var(--card)`, `var(--line)`, `var(--positive-bg)`) and not fixed light colours.

## Type
Three weights only: 100 for headlines and big numbers, 400 for body, 500 for emphasis. Emphasise with the accent or weight 500, not bold. If the brand has its own font, use it only if it is installed or the user supplies the file and has the right to use it.

## Logo
Shown 44 px high at the top and 64 px on the end card. SVG or PNG with a transparent background works best.

A white logo disappears on a light background. If the logo has one colour, recolour it to the ink colour and tell the user:

```python
from PIL import Image
a = Image.open("logo.png").convert("RGBA").getchannel("A")
a = a.crop(a.getbbox())
out = Image.new("RGBA", a.size, (38, 38, 38, 255)); out.putalpha(a); out.save("logo_dark.png")
```

Don't recolour a logo with several colours. Ask for the version made for light backgrounds, or use a dark theme.
