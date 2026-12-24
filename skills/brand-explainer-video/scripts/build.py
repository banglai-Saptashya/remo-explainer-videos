#!/usr/bin/env python3
"""Join brand.json, timeline.json and scenes.html into one page, build.html.  Usage: build.py PROJECT"""
import base64, html, json, re, sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
DEFAULTS = dict(name="", logo=None, accent="#4F91FF", background="#F9F8F6", card="#FFFFFF", ink="#262626", positive="#90CC90",
                font="Inter, 'Helvetica Neue', Arial, sans-serif", follow="Follow", following="Following")


def rgb(c):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", c):
        sys.exit(f"Colours in brand.json must look like #4F91FF, not {c!r}")
    return [int(c[i:i + 2], 16) for i in (1, 3, 5)]


def lum(c):
    v = [x / 255 for x in rgb(c)]
    v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def contrast(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + .05) / (y + .05)


def mix(a, b, p):
    return "#" + "".join(f"{round(x + (y - x) * p):02X}" for x, y in zip(rgb(a), rgb(b)))


def rgba(c, o):
    return "rgba({},{},{},{})".format(*rgb(c), o)


def main():
    proj = Path(sys.argv[1])
    b = {**DEFAULTS, **json.loads((proj / "brand.json").read_text(encoding="utf-8"))}
    tl = json.loads((proj / "timeline.json").read_text(encoding="utf-8"))
    tall = tl["format"] == "9:16"
    bg, ink = b["background"], b["ink"]
    size = dict(w="1080px", h="1920px", safe_x="70px", safe_top="290px", safe_h="1050px", bar_top="200px", cap_bottom="400px", note_top="1544px") if tall else \
        dict(w="1920px", h="1080px", safe_x="120px", safe_top="170px", safe_h="690px", bar_top="68px", cap_bottom="64px", note_top="70px")
    v = dict(**size, bg=bg, card=b["card"], ink=ink, accent=b["accent"], positive=b["positive"], font=b["font"],
             muted=mix(ink, bg, .32), label=mix(ink, bg, .42), line=mix(bg, ink, .08), dot=mix(bg, ink, .1),
             glow=rgba(b["positive"], .15), accent_soft=rgba(b["accent"], .1), cap_bg=rgba(b["card"], .94),
             positive_bg=rgba(b["positive"], .26), positive_ink=mix(b["positive"], "#0A3A0A" if lum(bg) > .4 else "#FFFFFF", .62),
             on_accent="#FFFFFF" if contrast(b["accent"], "#FFFFFF") >= 3 else "#1A1A1A")
    if contrast(b["accent"], b["card"]) < 3:
        print("WARNING: the accent colour is hard to read on the card colour. Use a darker or lighter shade of it for text.")
    if contrast(ink, bg) < 7:
        print("WARNING: low contrast between ink and background.")
    root = ":root{" + ";".join(f"--{k.replace('_', '-')}:{x}" for k, x in v.items()) + "}"

    if b["logo"]:
        f = proj / b["logo"]
        kind = {"svg": "svg+xml", "jpg": "jpeg"}.get(f.suffix[1:].lower(), f.suffix[1:].lower())
        logo = f'<div class="logo"><img alt="" src="data:image/{kind};base64,{base64.b64encode(f.read_bytes()).decode()}"></div>'
    elif b["name"]:
        logo = f'<div class="logo"><div class="wordmark">{html.escape(b["name"])}</div></div>'
    else:
        sys.exit("brand.json needs a logo or a name.")
    tag = "<i>·</i>".join(f"<span>{html.escape(x)}</span>" for x in tl["topic"][:2])
    note = f'<span class="chip note">{html.escape(tl["illustrative"])}</span>' if tl.get("illustrative") else ""
    end = next(c["cap"] for c in tl["cues"] if c["scene"] == "end")
    data = json.dumps(tl, ensure_ascii=False).replace("</", "<\\/")
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{root}
{(ASSETS / 'base.css').read_text()}</style></head><body data-format="{tl['format']}">
<div id="glow"></div><div id="dots"></div>
<div id="topbar">{logo}<div id="tag">{tag}</div></div>
<script>const TL={data};
{(ASSETS / 'runtime.js').read_text()}</script>
<div class="scene" id="end"><div id="endbox">{logo}<div id="endline">{end}</div><div id="under"></div>
<div id="fwrap"><div id="follow"><div id="ring"></div><div id="fbtn" style="position:absolute;inset:0;background:var(--accent);border-radius:99px"><span id="f0">{html.escape(b['follow'])}</span><span id="f1">✓&nbsp; {html.escape(b['following'])}</span></div>
<svg id="cursor" viewBox="0 0 24 24"><path d="M5 2l14 11-6.5 1L16 21l-3 1.4-3.4-7L5 19z" fill="#262626" stroke="#fff" stroke-width="1.4"/></svg></div></div></div></div>
{(proj / 'scenes.html').read_text(encoding='utf-8')}
<div id="note">{note}</div><div id="caps"></div><script>setupFrame();render(0);</script></body></html>"""
    (proj / "build.html").write_text(page, encoding="utf-8")
    print("Wrote", proj / "build.html")


main()
