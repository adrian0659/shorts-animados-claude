# nadie-dice-no — «En este pueblo nadie puede decir no 🙅» (2026-12-13)

Final score **68.6** (measured 70.2 × 0.7 + visual 65 × 0.3). Previous: sombrero-taza 73.6. Goal 85: loop stays on.
First 1-minute video: 41 shots, 56.97 s, 193 words.

## Measured
| Category | Score | Note |
|---|---|---|
| camera | 53 | frame-to-frame change median 2.26 vs 9.62 |
| narration | 54 | re-transcription 221 wpm vs 188 (aligner: 211) — the user's voice is fast for a 1-minute script |
| arc | 65 | day all the way; last third warmth x1.04 vs x1.69 |
| colour | 66 | brighter and cooler than the target |
| detail | 68 | edge density 9.8 % vs 13.6 % (sign close-ups are flat boards) |
| sound | 79 | silent hold 1.33 s vs 1.08 |
| pacing | 91 | 40 cuts/min, same as target |
| captions | 95 | 192/192 exact |

## Visual review (done by the assistant, no sub-agent)
1 characters 8 · 2 world 7 · 3 framing 7 · 4 angles 7 · 5 movement 5 · 6 staging 6 · 7 lighting 6 · 8 effects 6 · 9 captions/faces 7 · 10 overall 6 = **65**
- Close-ups barely move; the sign close-ups are static boards.
- The reveal shot («tenía solo dos letras») keeps the faded letters: the per-item `appear` did not show the dark letters.
- Ana's `pointUp` and the mayor's `armsUp` put an arm across the face in close-ups.
- Cows, the falling strike bar, the flying hat and the warm coda read well.

## What to change next time
1. Close-ups need movement: add a 1-1.5 stud sideways drift or a slow arc on every close-up, not just a 4-8 % push.
2. Even a day story needs an arc: from the turn on, grade warmer (golden afternoon), and end at dusk.
3. Per-item `appear` inside a `props` group did not work in the reveal shot: use a separate props effect with `from`.
4. In close-ups use `shrugOut`/`castUpBoth`, never `pointUp`/`armsUp` (the arm crosses the face).
5. 1-minute scripts: aim for ~180 words so the user's fast voice lands nearer 188 wpm with room for pauses.

## Fixed after delivery (user request)
- The reveal letters: the real cause was `L()` being evaluated with the previous shot's cue (generator bug, also in
  sombrero-taza). Fixed; letras, raya and vacas shots re-rendered; sounds re-mixed.
- Ana and the mayor no longer cover their faces (`shrugOut` / `castUpBoth`).
