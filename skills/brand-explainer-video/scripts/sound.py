#!/usr/bin/env python3
"""Make the music and sound effects, mix them with vo.wav if there is one, and write the final video.
Usage: sound.py PROJECT OUTPUT.mp4 [--no-music]
Everything is calculated from sine waves and filtered noise. No samples, downloads or AI models.
"""
import argparse, json, subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(7)
T = lambda d: np.arange(int(d * SR)) / SR


def filt(x, f, kind):
    return sosfilt(butter(2, f, kind, fs=SR, output="sos"), x)


def bell(f, d=.9, k=5):
    t = T(d)
    return (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) + .12 * np.sin(6.01 * np.pi * f * t)) * np.exp(-k * t) * np.minimum(1, t / .004)


def effect(e):
    k, d = e["type"], e.get("d", .9)
    if k == "whoosh":
        t, n = T(.55), rng.standard_normal(int(.55 * SR))
        y = sum(filt(n, [f, f * 1.8], "bandpass") * np.exp(-((t - c) / .1) ** 2) for f, c in ((350, .14), (800, .22), (1700, .3), (3200, .38)))
        return .5 * y * np.minimum(1, (t[-1] - t) / .08)
    if k == "pop":
        t, f = T(.2), e.get("p", 660)
        return .5 * (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t)) * np.exp(-t / .05) * np.minimum(1, t / .003)
    if k in ("tick", "click"):
        t = T(.05)
        return (.3 if k == "tick" else .6) * filt(rng.standard_normal(len(t)), 2500, "highpass") * np.exp(-t / .008)
    if k == "swipe":
        t = T(.25)
        return .3 * filt(rng.standard_normal(len(t)), 3000, "highpass") * np.sin(np.pi * t / .25) ** 2
    if k == "thud":
        t = T(.4)
        return np.sin(2 * np.pi * (50 * t + 90 * .06 * (1 - np.exp(-t / .06)))) * np.exp(-t / .11)
    if k == "error":
        return .4 * filt(np.concatenate([bell(392, .16, 9), bell(311, .4, 8)]), 1800, "lowpass")
    if k == "ding":
        return .4 * bell(1046.5)
    if k == "chime":
        y = np.zeros(int(1.8 * SR))
        for i, f in enumerate((523.25, 659.25, 783.99, 1046.5)):
            b = bell(f, 1.3, 3.5); s = int(i * .11 * SR); y[s:s + len(b)] += .3 * b
        return y
    if k == "count":
        y = np.zeros(int((d + .1) * SR))
        for i in range(14):
            b = effect({"type": "tick"}); s = int(d * (1 - (1 - i / 14) ** 2) * SR); y[s:s + len(b)] += .8 * b
        return y
    if k == "rise":
        t = T(d)
        return .16 * np.sin(2 * np.pi * (260 * t + 180 * t * t / d)) * np.sin(np.pi * t / d)
    raise SystemExit(f"Unknown sound: {k}")


def music(total):
    beat = 60 / 84
    bar, n = 4 * beat, int(total * SR)
    y = np.zeros(n + 4 * SR)
    chords = [(130.81, [261.63, 329.63, 392.0, 493.88]), (110.0, [220.0, 261.63, 329.63, 392.0]),
              (87.31, [220.0, 261.63, 329.63, 349.23]), (98.0, [246.94, 293.66, 392.0, 493.88])]

    def add(at, s, g):
        i = int(at * SR)
        if i < len(y):
            s = s[:len(y) - i]; y[i:i + len(s)] += g * s
    k = 0
    while k * 2 * bar < total:
        at, (bass, notes) = k * 2 * bar, chords[k % 4]
        t = T(2 * bar + .6)
        env = np.minimum(1, t / .7) * np.clip((t[-1] - t) / .9, 0, 1)
        add(at, sum(np.sin(2 * np.pi * f * r * t) for f in notes for r in (.997, 1.003)) * env, .05)
        for b in (0, 3, 4, 7):
            u = T(beat * 1.4); add(at + b * beat, np.sin(2 * np.pi * bass * u) * np.exp(-2.2 * u) * np.minimum(1, u / .01), .3)
        for s in range(16):
            if rng.random() < .6:
                add(at + s * beat / 2, bell(notes[rng.integers(4)] * 2, .8, 6), .07)
            if s % 2:
                add(at + s * beat / 2, filt(rng.standard_normal(2400), 6000, "highpass") * np.exp(-T(.05) / .012), .035)
        k += 1
    y = filt(y[:n], 3000, "lowpass")
    t = np.arange(n) / SR
    return y / np.abs(y).max() * np.minimum(1, t / 1.5) * np.clip((total - t) / 3, 0, 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", type=Path); ap.add_argument("output", type=Path)
    ap.add_argument("--no-music", action="store_true")
    a = ap.parse_args()
    total = json.loads((a.project / "timeline.json").read_text(encoding="utf-8"))["total"]
    n = int(total * SR)
    fx = np.zeros(n + 3 * SR)
    for e in json.loads((a.project / "sfx.json").read_text()):
        s, i = effect(e), max(0, int(e["t"] * SR))
        if i < n:
            fx[i:i + len(s)] += s[:len(fx) - i]
    vo_file = a.project / "vo.wav"
    vo = np.zeros(n)
    if vo_file.exists():
        v = wavfile.read(vo_file)[1][:n]; vo[:len(v)] = v
    # Without a voice the music carries the video, so it sits higher.
    bed = np.zeros(n) if a.no_music else music(total) * (.16 if vo.any() else .34)
    if vo.any():
        env = sosfilt(butter(1, 3, fs=SR, output="sos"), (np.abs(vo) > .02).astype(float))
        bed *= 1 - .45 * np.clip(env * 1.6, 0, 1)
    m = vo + (.55 if vo.any() else .45) * fx[:n] + bed
    m[-SR // 5:] *= np.linspace(1, 0, SR // 5)
    m *= .9 / max(.9, np.abs(m).max())
    wavfile.write(a.project / "mix.wav", SR, m.astype(np.float32))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(a.project / "silent.mp4"), "-i", str(a.project / "mix.wav"), "-map", "0:v", "-map", "1:a",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", str(a.output)], check=True)
    print("Wrote", a.output)


main()
