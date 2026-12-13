# Tu sombrero elige tu oficio (sombrero-taza), 2026-12-13

**Final 73.6 / 100** = measured 76.0 x 0.7 + visual 68 x 0.3. First video in this studio's log. Narrated in Spanish
(ElevenLabs voice), 78 shots, 119.4 s.

## Measured
| Category | Score | Note |
|---|---|---|
| colour | 66 | mean luma 85 vs 101; warmth 1.13 vs 1.71 (half the video is a grey storm) |
| narration | 68 | 213 wpm by the re-transcription (Spanish; whisper heard 418 words vs 389 written), pauses 0.31 s |
| camera | 71 | frame-to-frame change 5.1 vs 9.6; 4 % nearly still frames |
| detail | 77 | edge density 12.1 % vs 13.6 % |
| sound | 79 | silent hold 1.33 s vs 1.08 (endHoldFrames 40) |
| arc | 80 | warmth x1.05 vs x1.69: the story ends in a cold storm, not warm night |
| pacing | 87 | 39 cuts/min vs 40 |
| captions | 93 | |

## Visual review (done by the main agent, not a fresh sub-agent; no target sheet in this studio)
1 Characters 8 · 2 World 7 · 3 Framing 7 · 4 Angles 7 · 5 Camera movement 6 · 6 Staging 6 · 7 Light/colour 6 ·
8 Effects 7 · 9 Captions/faces 8 · 10 Overall 6 = 68.
Evidence: storm shots (31-70) are dark grey with little colour and few props; several gate shots are tight profiles
against a wall; the sunny first act and the kitchen read well; sparks on the "¡Bum!" shots and the rising gate work.

## What to change next time
1. Storm scenes: warm them (torches on, warm key from the camera side) instead of cold blue-grey; aim warmth >1.4.
2. Every storm shot needs a crowd or props behind the subject; avoid tight profiles against the wall.
3. Stronger push-ins (20-25 %) on ECU shots too: lock close-ups held almost still.
4. endHoldFrames 32, not 40.
5. Render: on this cloud machine one browser uses one core; render in 4 parallel `--sequence` ranges from the start.
