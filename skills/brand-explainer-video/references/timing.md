# Timing

Start the first line at 0.35 s.

## Captions only
A line stays for 0.8 s plus 0.3 s a word, and never less than 1.6 s. Leave about 0.15 s between lines and 0.27 s between scenes.

## The user's own recording
Decode to mono 48 kHz. For one file per line, sort by name, check that the number of files equals the number of lines, and trim the silence at both ends (keep 20 ms before and 80 ms after).

For one take:
1. Measure loudness in 10 ms frames and mark a frame as speech when it is clearly above that recording's own noise floor. A fixed threshold fails on quiet or noisy recordings.
2. With N lines, cut at the N - 1 longest pauses.
3. If the shortest pause used is less than 1.25 times the longest pause not used, the cuts may be wrong. Compare each clip's length with its word count, and ask for one file per line if they don't fit.

Lay the clips out again with even gaps: 0.30 s after a short line (under 32 characters), 0.22 s after others, 0.45 s at the end of a scene. Peak at 0.82.

## End card
Hold it for about 5 s in total: the line, then the button, the tap, and a moment to read "Following".
