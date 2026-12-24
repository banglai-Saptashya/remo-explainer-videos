#!/usr/bin/env python3
"""Turn script.json into timeline.json (when each line starts and ends).

Captions only:    timeline.py PROJECT
Own recording:    timeline.py PROJECT --voice take.m4a      one take, with a pause of about a second between lines
                  timeline.py PROJECT --voice folder/       one file per line, sorted by name (01.m4a, 02.m4a ...)
With a recording it also writes vo.wav. No audio is generated here: only the person's own recording is used.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile

SR = 48000


def load(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True)
    if r.returncode:
        sys.exit(f"Could not read {path}: {r.stderr.decode()[:300]}")
    return np.frombuffer(r.stdout, np.float32).copy()


def loud_mask(a, hop=480):
    """True for each 10 ms frame that holds speech, relative to this recording's own noise floor."""
    n = len(a) // hop
    db = 20 * np.log10(np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-7)
    lo, hi = np.percentile(db, 5), np.percentile(db, 95)
    return db > max(lo + 0.3 * (hi - lo), hi - 35)


def trim(a, hop=480):
    i = np.flatnonzero(loud_mask(a))
    if not len(i):
        sys.exit("One of the clips is silent.")
    return a[max(0, i[0] * hop - SR // 50):min(len(a), (i[-1] + 1) * hop + SR // 12)]


def split_take(a, n, hop=480):
    """Cut one take into n lines at its n-1 longest pauses."""
    a = trim(a)
    if n == 1:
        return [a]
    m, gaps, start = loud_mask(a), [], None
    for k, on in enumerate(m):
        if not on and start is None:
            start = k
        elif on and start is not None:
            gaps.append((k - start, start, k)); start = None
    gaps.sort(reverse=True)
    if len(gaps) < n - 1:
        sys.exit(f"Found only {len(gaps) + 1} separate phrases for {n} lines. Record again with a clear pause between lines, or one file per line.")
    kept, rest = gaps[:n - 1], gaps[n - 1:]
    if rest and kept[-1][0] < rest[0][0] * 1.25:
        print(f"WARNING: the shortest line break ({kept[-1][0] / 100:.2f}s) is close to a pause inside a line "
              f"({rest[0][0] / 100:.2f}s). Check that captions match the voice, or use one file per line.")
    cuts = [0] + sorted((s + e) // 2 * hop for _, s, e in kept) + [len(a)]
    return [trim(a[x:y]) for x, y in zip(cuts, cuts[1:])]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path)
    ap.add_argument("--voice", type=Path)
    ap.add_argument("--pace", type=float, default=1.0, help="captions only: 1.1 is 10%% faster")
    a = ap.parse_args()
    script = json.loads((a.project / "script.json").read_text(encoding="utf-8"))
    scenes = script["scenes"]
    if scenes[-1]["id"] != "end" or len(scenes[-1]["lines"]) != 1:
        sys.exit('The last scene must have the id "end" and exactly one line.')
    if len({s["id"] for s in scenes}) != len(scenes):
        sys.exit("Scene ids must be unique.")
    lines = [(s["id"], i, l) for s in scenes for i, l in enumerate(s["lines"])]

    clips = None
    if a.voice:
        if a.voice.is_dir():
            natural = lambda p: [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", p.name)]
            files = sorted((p for p in a.voice.iterdir() if p.is_file() and not p.name.startswith(".")), key=natural)
            if len(files) != len(lines):
                sys.exit(f"{len(files)} recordings for {len(lines)} lines. There must be one file per line.")
            clips = [trim(load(f)) for f in files]
        else:
            clips = split_take(load(a.voice), len(lines))

    t, cues, out, audio = 0.35, [], [], []
    for k, (sid, i, text) in enumerate(lines):
        plain = re.sub(r"<[^>]+>", "", text)
        if clips:
            dur = len(clips[k]) / SR
            audio.append((t, clips[k]))
        else:
            dur = max(1.6, 0.8 + 0.3 * len(plain.split())) / a.pace
        if not out or out[-1]["id"] != sid:
            out.append({"id": sid, "start": round(t, 3)})
        cues.append({"scene": sid, "i": i, "cap": text, "start": round(t, 3), "end": round(t + dur, 3)})
        last = k + 1 == len(lines) or lines[k + 1][0] != sid
        t += dur + (0.45 if last else 0.30 if len(plain) < 32 else 0.22) * (1 if clips else 0.6)
        out[-1]["end"] = round(t, 3)
    total = round(max(t, cues[-1]["start"] + 1.4) + 2.4, 2)
    out[-1]["end"] = total
    if clips:
        vo = np.zeros(int(total * SR), np.float32)
        for s, c in audio:
            x = int(s * SR); vo[x:x + len(c)] += c[:len(vo) - x]
        vo *= 0.82 / (np.abs(vo).max() + 1e-9)
        wavfile.write(a.project / "vo.wav", SR, vo)
    else:
        (a.project / "vo.wav").unlink(missing_ok=True)
    tl = {"total": total, "format": script.get("format", "9:16"), "topic": script.get("topic", []),
          "illustrative": script.get("illustrative"), "scenes": out, "cues": cues}
    (a.project / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{total:.1f}s, {len(cues)} lines, {'own voice' if clips else 'captions only'}")
    for c in cues:
        print(f"  {c['start']:6.2f}  {c['scene']}[{c['i']}]  {re.sub(r'<[^>]+>', '', c['cap'])}")
    if total > 60:
        print("WARNING: over 60s. Cut words first.")


main()
