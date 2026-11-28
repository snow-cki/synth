# Synth agent guide

## Audience and mentoring

- The developer is an SDET learning Python through this project. They have never played an instrument.
- Do not write project source files for them. Write code only when they are stuck.
- Piece JSON files (data, not source) may be authored by the agent when the developer asks for a longer or different piece. Validate them against the rules below before handing them over.
- Give hints, pointers to docs, and reviews of their code. When stuck, show the smallest fragment that unblocks them and explain it.
- Full help is welcome on music theory, math, design, testing strategy, and Python concepts. Explain music terms from zero, with concrete numbers.
- Point out bugs and better idioms, and explain why.
- If the developer has to correct the agent twice on the same or similar mistake, turn that correction into an explicit rule in this file and follow it from then on.
- Instructions for the next coding step must be concrete: what to change, where, what to type conceptually, and how to verify. No vague “solid steps” or abstract outlines when they are mid-implementation.
- Teaching style that worked: one idea at a time, tiny tables with concrete numbers (for example 4 samples per second), an everyday analogy, then a small exercise. When the developer says an explanation is "too condensed", slow down and expand it instead of adding more detail to the same dense answer.
- When something fails silently in the browser, send the developer to the dev tools Console first (F12). Most JS mistakes show up there with a line number.

## Goal

A generative multi-voice frequency visualizer and synth in the style of `output/example.mp4` (Arrival-like): black strands on white, tips at a fixed "now" column with Hz labels, history trailing left, voices that hold pitch then S-curve to new targets, audio as stacked sustained oscillators. Reference analysis lives under `output/example_analysis/`.

Long term: editable targets, math-driven voices `f(t)`, save/load, scales, more waveforms.

Learning scaffolds (Happy Birthday square-wave, piano-roll rects, single Catmull-Rom melody trail) are practice only — they are not the end visual or sound model.

## Pitch

- Notes are MIDI note numbers: one integer per piano key. +1 is one semitone, +12 is one octave.
- Middle C is 60. A4 is 69 and equals 440 Hz.
- Convert to hertz only at render time: `f(n) = 440 * 2 ** ((n - 69) / 12)`.
- No scale snapping yet. Note names are labels.
- MIDI 80 is about 831 Hz, not 80 Hz. MIDI 34 is about 58 Hz and is barely audible on small speakers.

## Time

- Fan model: piece time is in **seconds** from piece start.
- Legacy (Happy Birthday only): score time in beats, tempo 120 BPM, one beat is `60 / bpm` seconds.

## Score format (legacy, learning only)

- A score is a list of `(start_beat, midi_note, duration_beats)` tuples.
- Notes do not overlap. A gap is silence.
- The old note-list `render`, `save_score` and `write_wav` path for this format must not touch the fan piece JSON.

## Sound

- Sample rate 44100, mono, 16-bit WAV. Floats in `-1.0..1.0` scale to integers in `-32767..32767`.
- Legacy square wave: `+0.3` for the first half of each period, `-0.3` for the second half. Not used for the fan.

### Fan render (decided design)

Pipeline, in this order, each stage its own small function:

1. `times = np.arange(int(duration * sample_rate)) / sample_rate` — one global time axis for the whole piece. `duration` is `last_event.t + last_event.glide`. Use `int(...)` for the sample count.
2. `midi_curve(piece, voice_index, times, control_rate=200)`: call the scalar `midi_at` at the **control rate** (200 per second, a pitch "keyframe" grid), then stretch to the audio rate with `np.interp`. The control rate is not the sample rate: audio stays at 44100.
3. `midi_to_hz` on the whole array (it works elementwise; no per-sample Python loop).
4. **Phase is a running total of frequency**: `phase = np.cumsum(hz / sample_rate)`. Never compute `time * hz` for a voice whose pitch changes: that jumps the phase and clicks. One cumsum over the whole piece per voice, never one per event segment.
5. `voice_wave = np.sin(2 * np.pi * phase)`. Soft waveform (sine) for the fan.
6. Mix: sum the voices sample by sample (`axis=0` over a voices-by-samples array), include **all** `voiceCount` voices (`range(voiceCount)`, no `- 1`).
7. Scale: divide by `voiceCount` (worst case all voices peak together), then apply a comfort volume (about 0.3, chosen by ear). Without this the unison section is full scale and piercing, and an unscaled sum clips.
8. `to_int16(samples)` and `write_wav(...)` are separate from `render_fan`.

Rules:

- `render_fan` returns a float array in `-1..1`. It does not write files, print, or convert to int16. That makes it testable without disk.
- The scalar `midi_at` is the reference implementation. If a faster vectorized version is ever written, test it against the scalar one at a handful of times.
- For long pieces, accumulate `mix += voice_wave(...)` instead of storing all voices (13 voices of a 5-minute piece is about 1.4 GB as float64).
- Still to do for musicality: slight per-voice detune in unison, gentle fade in/out so the file has no click at start or end.

## Stack

- Python 3.11 or newer.
- The app uses the standard library (`math`, `wave`, `io`, `http.server`) plus NumPy for the sample arrays.
- Tests use pytest. Run `python -m pytest` from the project root.

## Layout

```
synth/
  src/
    __init__.py
    music.py      # pitch, time, piece validate, midi_at, midi_curve, render, write_wav
    score.json    # piece used when running music.py directly
  web/            # hand-written static frontend (HTML, JS)
  output/         # generated files: arrival.wav etc. Not committed.
  test/
    test_*.py
```

- `__init__.py` is empty. It only marks `src` as a package.
- Tests import `from src.music import ...`.
- `music.py` holds pure logic: no HTTP and no HTML.
- No I/O at import time. File reads, validation and rendering live under `if __name__ == "__main__":`.
- Build file paths from `__file__` (`pathlib.Path(__file__).parent...`), never from the current working directory.
- Python naming is snake_case (`midi_at`, not `midiAt`). Library code raises on invalid input and never prints.
- Terminology: the docs say "piece"; the code currently says `score` (`validate_score`, `score_duration`). Rename to `piece` when convenient.
- A split into `src/audio.py` (render, WAV) and a piece module is an open decision; ask before splitting.

## Testing conventions

- Tests live under `test/`. Files are `test_*.py`, and tests are plain functions named `test_*`. No `unittest.TestCase`.
- One behavior per test. Use `@pytest.mark.parametrize` for tables of inputs.
- Compare floats with `pytest.approx`.
- Tests import the library and never reimplement its formulas. They do not open sockets, write WAV files, or play audio. Build tiny piece dicts inside the test instead of loading `web/score.json`.
- Add `conftest.py` only when two or more test modules share a fixture.
- Missing tests that should come next: `score_duration` (demo piece gives 4.5), `midi_curve` (voice 0 of the demo: 80 at t=0, 80 at t=3, 58.5 at t=3.75, about 37 at the end), phase of a constant-pitch voice (hz times seconds), voice count of the mix, and one test per validation rule using `pytest.raises(ValueError)`.

## Frontend and backend

- Design for interactivity from the start. The browser draws the timeline and will own the score once editing exists. Python owns the music: validation, render, and WAV output.
- The server is stateless: whatever the browser needs is in the request. Localhost only for now.
- **Canonical piece format (fan model)** is voice-target events, written by Python and read by the browser (and by Python render). Happy Birthday `notes: [{start,midi,duration}]` was a learning format only.
- Fan JSON shape (the **piece document** — one format for hand-authored and seed-generated):
  ```json
  {
    "voiceCount": 13,
    "seed": null,
    "events": [
      { "t": 0, "targets": [80, 80, ...], "glide": 0, "chord": "unison G#5" },
      { "t": 3, "targets": [75, 72, ...], "glide": 1.5, "chord": "Dbmaj9" }
    ]
  }
  ```
  `targets.length === voiceCount`. Times `t` are **seconds** from piece start. `glide` is seconds to S-curve from the previous targets to these ones (`0` = instant). `seed` is optional metadata: `null` / omitted if written by hand; set when produced by `generate(seed)`.
- **Two authors, one IR:** `generate(seed) -> piece` and a hand-edited piece file both produce the same schema. Downstream (`midi_at`, WAV render, browser) only accepts a piece document — never calls the PRNG.
- Shared pure function on both sides (same math): `midi_at(events, voiceIndex, timeSec) -> float` using the latest event with `event.t <= time` and smoothstep over `glide` from the previous event’s target. Python owns the reference implementation + tests; JS mirrors it.
- For now there is no API. Python writes `web/score.json` (or `output/`) and a WAV. Static file server serves them. Later: `GET /api/score`, `POST /api/render`.
- Validation in Python: `voiceCount` matches every `targets` length, times non-decreasing, MIDI in `0..127`, `glide >= 0`. Also worth checking: an event exists at `t == 0`, and each glide ends before the next event starts.
- Piece authoring conventions (hand-written or agent-written): each event has `voiceCount` targets in ascending order so strands don't cross needlessly; notes belong to the named chord; voices move a few semitones between chords (voice leading); deliberate big moves (collapse to a cluster, burst open) are fine and should be short glides.
- Beat/pixel mapping stays in the browser. Pitch timebase for the fan is **seconds**, not beats (bpm optional later for HUD).

## Target visual / sound (from example.mp4)

- Up to N voices (example uses 13). Each voice is a continuous frequency over time.
- **X = time**, scrolling window: tips stay near a fixed screen column ("now"); history extends left. Old history leaves the left edge.
- **Y = pitch** (MIDI / log-frequency). Horizontal run = hold; S-curve = glide to a new target (ease, not Catmull-Rom through a melody). Higher pitch should be drawn higher on screen: the scale range is `[bottom, top]`, not `[top, bottom]`.
- Tips are dots + Hz labels. Strands split/merge when voices leave or enter unison.
- HUD: MIDI→Hz formula, voice count, timecode, frame, chord name, Σf, f_max/f_min, seed.
- Sound: sum of sustained voices, pitch follows the same targets as the strands. Not monophonic square-wave plucks.
- Sound must be musical, not bare identical oscillators. Prefer soft waveforms (e.g. sine/triangle), pitches in a listenable register (example unison is ~MIDI 80 / ~830 Hz, not sub-100 Hz drones), gentle amp envelopes (no clicks), and slight per-voice detune when stacked in unison so 13 voices sound rich instead of one louder harsh tone.
- Music model: chord / target sets over time (and seed), not a single Happy Birthday note list — that song was a learning piece only.

## Browser page

- Served from `http://127.0.0.1:8000/`.
- SVG + d3 v7 for scales and paths.
- **Clock:** the animation reads `audio.currentTime`, not `performance.now()`. Visuals and sound then share one clock (no drift, pause and seek work). Clear a voice's samples on `ended` and on `seeked`. Guard against starting more than one `requestAnimationFrame` loop (the `playing` event fires again after every pause).
- **Per-voice SVG elements are created once, in the `Voice` constructor** (path, tip circle, Hz label `<text>`), each with `data-voice`. Per-frame code only updates attributes (`cy`, `y`) and calls `.text(...)`. Never `.append(...)` inside code that runs every frame; the element count in the `<svg>` must stay constant.
- Hz label: `440 * 2 ** ((midi - 69) / 12)` (JS has no `pow`; use `**` or `Math.pow`), formatted with a `d3.format(".1f")` formatter created once at module level, plus `" Hz"`. Labels overlap in unison; resolve with a pass that sorts voices by y and enforces a minimum gap (about 12 px), or hide near-duplicates.
- `midiRange` must cover the lowest and highest targets of the pieces in use (the demo pieces go from MIDI 34 to 81, so `[30, 84]`).
- Play controls audio (or live Web Audio later); motion driven by time.
- Stable hooks: voice paths / tips / labels with `data-voice` and frequency or MIDI attributes for tests.

## Later

Multiple voices / fan of curves, drag to edit, the render route, save and load, Playwright browser tests, a coverage run, ruff, and CI.