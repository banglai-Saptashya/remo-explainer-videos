# Sound and render

## Effects
Calculate them with NumPy at 48 kHz. Keep them short and quiet, a few per scene.

| Sound | How | Use |
| - | - | - |
| Whoosh | Noise bands moving from 350 to 3200 Hz over 0.55 s | Scene change, just before it |
| Pop | Sine at 330 to 1100 Hz with its octave, 50 ms decay | Things appearing, rising pitch in a series |
| Tick, click | 8 ms burst of high noise | Steps, the button tap |
| Thud | Sine dropping in pitch, 110 ms decay | A stamp landing |
| Error | Two soft notes, 392 then 311 Hz | Bad news |
| Ding | Bell at 1046 Hz | Success |
| Chime | Rising C, E, G, C | End card |
| Count | Ticks that slow down | A number counting |

## Music
84 beats a minute, two bars each of Cmaj7, Am7, Fmaj7 and G. A soft detuned pad, a quiet bass, a sparse plucked pattern that plays about 60% of the notes, and a faint shaker, all under a 3 kHz low-pass filter. Fade in over 1.5 s and out over 3 s. Skip it if the user asks for no music.

## Mix
| | With a voice | Captions only |
| - | - | - |
| Music | 0.16, dropping by about 45% under speech | 0.34 |
| Effects | 0.55 | 0.45 |

Fade the last 0.2 s to silence, then bring the whole mix to -14 LUFS with peaks under -1.5 dB, using FFmpeg's loudnorm filter.

## Picture
- Photograph each frame at 30 a second with Playwright, with networking switched off, and pass the frames straight to FFmpeg as JPEG at quality 92.
- Split the frames over the available processor cores, up to four, and join the parts without encoding them again.
- Encode as H.264, quality 18, yuv420p. Convert to BT.709 and tag the file with it, or brand colours shift on some players.
- Sound: AAC at 192 kb/s, 48 kHz. Put the index at the start of the file so that it plays while loading.
- Use the timing data for the length, so that sound and picture end together.
