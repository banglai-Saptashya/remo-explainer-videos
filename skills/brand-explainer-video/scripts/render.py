#!/usr/bin/env python3
"""Film build.html.
Check stills:  render.py PROJECT --stills            one contact sheet, a frame near the end of every line
               render.py PROJECT --stills 3.2,17.5   chosen seconds
Full render:   render.py PROJECT                     silent.mp4 and sfx.json
"""
import argparse, io, json, os, subprocess, sys
from multiprocessing import Process
from pathlib import Path
from playwright.sync_api import sync_playwright

FPS = 30


def open_page(pw, proj, size):
    errors = []
    try:
        browser = pw.chromium.launch()
    except Exception:
        browser = pw.chromium.launch(channel="chrome")
    # The page is self-contained, so it is filmed offline.
    ctx = browser.new_context(viewport={"width": size[0], "height": size[1]}, offline=True)
    page = ctx.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto((proj / "build.html").resolve().as_uri())
    page.evaluate("document.fonts.ready.then(()=>1)")
    if errors:
        sys.exit("The page has an error: " + errors[0])
    return page


def film(proj, size, a, b, out):
    with sync_playwright() as pw:
        page = open_page(pw, proj, size)
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                               "-vf", "scale=in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                               "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(out)],
                              stdin=subprocess.PIPE)
        for f in range(a, b):
            page.evaluate(f"render({f / FPS})")
            ff.stdin.write(page.screenshot(type="jpeg", quality=92))
        ff.stdin.close()
        sys.exit(ff.wait())


def stills(proj, size, times):
    from PIL import Image
    w = 400 if size[0] < size[1] else 640
    h = round(w * size[1] / size[0])
    cols = 5 if w == 400 else 3
    sheet = Image.new("RGB", (cols * (w + 10), -(-len(times) // cols) * (h + 10)), "#888")
    with sync_playwright() as pw:
        page = open_page(pw, proj, size)
        for k, t in enumerate(times):
            page.evaluate(f"render({t})")
            im = Image.open(io.BytesIO(page.screenshot(type="jpeg", quality=92))).resize((w, h), Image.LANCZOS)
            sheet.paste(im, (k % cols * (w + 10), k // cols * (h + 10)))
    sheet.save(proj / "stills.jpg", quality=90)
    print("Wrote", proj / "stills.jpg", "at", ", ".join(f"{t:.1f}" for t in times))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path)
    ap.add_argument("--stills", nargs="?", const="auto")
    a = ap.parse_args()
    tl = json.loads((a.project / "timeline.json").read_text(encoding="utf-8"))
    size = (1080, 1920) if tl["format"] == "9:16" else (1920, 1080)
    if a.stills:
        times = [c["end"] - .05 for c in tl["cues"][:-1]] + [tl["total"] - .3] if a.stills == "auto" else [float(x) for x in a.stills.split(",")]
        return stills(a.project, size, times)
    with sync_playwright() as pw:
        (a.project / "sfx.json").write_text(json.dumps(open_page(pw, a.project, size).evaluate("SFX")))
    total, n = round(tl["total"] * FPS), max(1, min(4, os.cpu_count() or 1))
    edges = [total * k // n for k in range(n + 1)]
    parts = [a.project / f"part{k}.mp4" for k in range(n)]
    ps = [Process(target=film, args=(a.project, size, edges[k], edges[k + 1], parts[k])) for k in range(n)]
    [p.start() for p in ps]; [p.join() for p in ps]
    if any(p.exitcode for p in ps):
        sys.exit("Rendering failed.")
    lst = a.project / "parts.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", str(lst), "-c", "copy", str(a.project / "silent.mp4")], check=True)
    for p in parts + [lst]:
        p.unlink()
    print(f"Wrote {a.project / 'silent.mp4'} ({total} frames)")


if __name__ == "__main__":
    main()
