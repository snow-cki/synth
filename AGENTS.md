# Synth agent guide

## Audience and mentoring

- The developer is an SDET learning Python through this project. They have never played an instrument.
- Do not write project source files for them. Write code only when they explicitly ask for a specific piece.
- Give hints, pointers to docs, and reviews of their code. When stuck, show the smallest fragment that unblocks them and explain it.
- Full help is welcome on music theory, math, design, testing strategy, and Python concepts. Explain music terms from zero, with concrete numbers.
- Point out bugs and better idioms, and explain why.
- If the developer has to correct the agent twice on the same or similar mistake, turn that correction into an explicit rule in this file and follow it from then on.
- Instructions for the next coding step must be concrete: what to change, where, what to type conceptually, and how to verify. No vague “solid steps” or abstract outlines when they are mid-implementation.

## Goal

A generative multi-voice frequency visualizer and synth in the style of `output/example.mp4` (Arrival-like): black strands on white, tips at a fixed "now" column with Hz labels, history trailing left, voices that hold pitch then S-curve to new targets, audio as stacked sustained oscillators. Reference analysis lives under `output/example_analysis/`.

Long term: editable targets, math-driven voices `f(t)`, save/load, scales, more waveforms.

Learning scaffolds (Happy Birthday square-wave, piano-roll rects, single Catmull-Rom melody trail) are practice only — they are not the end visual or sound model.

## Pitch

- Notes are MIDI note numbers: one integer per piano key. +1 is one semitone, +12 is one octave.
- Middle C is 60. A4 is 69 and equals 440 Hz.
- Convert to hertz only at render time: `f(n) = 440 * 2 ** ((n - 69) / 12)`.
- No scale snapping yet. Note names are labels.

## Time

- Score time is in beats.
- Tempo is 120 BPM, so one beat is `60 / bpm` seconds.

## Score format

- A score is a list of `(start_beat, midi_note, duration_beats)` tuples.
- Notes do not overlap. A gap is silence.

## Sound

- Square wave (retro): `+0.3` for the first half of each period, `-0.3` for the second half, `0.0` for silence.
- Period is `1 / frequency` seconds. Sample time is `i / sample_rate`.
- Sample rate 44100, mono, 16-bit WAV. Floats in `-1.0..1.0` scale to integers in `-32767..32767`.

## Stack

- Python 3.11 or newer.
- The app uses the standard library (`math`, `wave`, `io`, `http.server`) plus NumPy for the sample arrays.
- Tests use pytest. Run `python -m pytest` from the project root.

## Layout

```
synth/
  src/
    __init__.py
    music.py      # score, pitch, time, render, write_wav, score <-> JSON
  web/            # hand-written static frontend (HTML, JS)
  output/         # generated files: score.json, arrival.wav. Not committed.
  test/
    test_*.py
```

- `__init__.py` is empty. It only marks `src` as a package.
- Tests import `from src.music import ...`.
- `music.py` holds pure logic: no HTTP and no HTML.

## Testing conventions

- Tests live under `test/`. Files are `test_*.py`, and tests are plain functions named `test_*`. No `unittest.TestCase`.
- One behavior per test. Use `@pytest.mark.parametrize` for tables of inputs.
- Compare floats with `pytest.approx`.
- Tests import the library and never reimplement its formulas. They do not open sockets or play audio.
- Add `conftest.py` only when two or more test modules share a fixture.

## Frontend and backend

- Design for interactivity from the start. The browser draws the timeline and will own the score once editing exists. Python owns the music: validation, render, and WAV output.
- The server is stateless: whatever the browser needs is in the request. Localhost only for now.
- The score travels as JSON: `{"bpm": 120, "notes": [{"start": 0, "midi": 55, "duration": 1}, ...]}`. Python converts to and from the `(start_beat, midi_note, duration_beats)` tuples at the edge.
- For now there is no API. A Python step writes `output/score.json` and `output/arrival.wav`. Any static file server serves `web/` and `output/` (for example `python -m http.server`). Opening the page from `file://` does not work, because browsers block `fetch` there.
- Later the file step becomes two routes with the same payloads: `GET /api/score` and `POST /api/render` (score in, `audio/wav` out).
- Validation lives in Python as a pure function: no overlapping notes, no negative beats, MIDI in `0..127`.
- Beat to x and MIDI to y mapping lives in the browser, written once and easy to invert, so dragging can convert pixels back to beats and notes.

## Target visual / sound (from example.mp4)

- Up to N voices (example uses 13). Each voice is a continuous frequency over time.
- **X = time**, scrolling window: tips stay near a fixed screen column ("now"); history extends left. Old history leaves the left edge.
- **Y = pitch** (MIDI / log-frequency). Horizontal run = hold; S-curve = glide to a new target (ease, not Catmull-Rom through a melody).
- Tips are dots + Hz labels. Strands split/merge when voices leave or enter unison.
- HUD: MIDI→Hz formula, voice count, timecode, frame, chord name, Σf, f_max/f_min, seed.
- Sound: sum of sustained voices, pitch follows the same targets as the strands. Not monophonic square-wave plucks.
- Sound must be musical, not bare identical oscillators. Prefer soft waveforms (e.g. sine/triangle), pitches in a listenable register (example unison is ~MIDI 80 / ~830 Hz, not sub-100 Hz drones), gentle amp envelopes (no clicks), and slight per-voice detune when stacked in unison so 13 voices sound rich instead of one louder harsh tone.
- Music model: chord / target sets over time (and seed), not a single Happy Birthday note list — that song was a learning piece only.

## Browser page

- Served from `http://127.0.0.1:8000/`.
- SVG + d3 v7 for scales and paths.
- Play controls audio (or live Web Audio later); motion driven by time.
- Stable hooks: voice paths / tips with `data-voice` and frequency or MIDI attributes for tests.

## Later

Multiple voices / fan of curves, drag to edit, the render route, save and load, Playwright browser tests, a coverage run, ruff, and CI.
