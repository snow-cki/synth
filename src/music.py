
import json
import wave
import numpy as np
import os

# happy birthday song
# score = [
#     {"start": 0, "midi": 60, "duration": 0.5},
#     {"start": 0.5, "midi": 60, "duration": 0.5},
#     {"start": 1, "midi": 62, "duration": 1},
#     {"start": 2, "midi": 60, "duration": 1},
#     {"start": 3, "midi": 65, "duration": 1},
#     {"start": 4, "midi": 64, "duration": 2},
#     {"start": 6, "midi": 60, "duration": 0.5},
#     {"start": 6.5, "midi": 60, "duration": 0.5},
#     {"start": 7, "midi": 62, "duration": 1},
#     {"start": 8, "midi": 60, "duration": 1},
#     {"start": 9, "midi": 67, "duration": 1},
#     {"start": 10, "midi": 65, "duration": 2},
#     {"start": 12, "midi": 60, "duration": 0.5},
#     {"start": 12.5, "midi": 60, "duration": 0.5},
#     {"start": 13, "midi": 72, "duration": 1},
#     {"start": 14, "midi": 69, "duration": 1},
#     {"start": 15, "midi": 65, "duration": 1},
#     {"start": 16, "midi": 64, "duration": 1},
#     {"start": 17, "midi": 62, "duration": 1},
#     {"start": 18, "midi": 70, "duration": 0.5},
#     {"start": 18.5, "midi": 70, "duration": 0.5},
#     {"start": 19, "midi": 69, "duration": 1},
#     {"start": 20, "midi": 65, "duration": 1},
#     {"start": 21, "midi": 67, "duration": 1},
#     {"start": 22, "midi": 65, "duration": 2},
# ]

score = [
    {"start": 0, "midi": 80, "duration": 20}
]

def save_score(score, bpm, outpath):
    with open(os.path.join(os.getcwd(), outpath), 'w') as outfile:
        json.dump({
            'score': score,
            'bpm': bpm
        }, outfile)

def midi_to_hz(midi_value):
    return 440 * pow(2, (midi_value - 69) / 12)

def beat_to_seconds(beat, bpm):
    # 120 bpm -> 2 bps, 1 beat 0.5s
    return beat / bpm * 60

def write_wav(bytes, path, sample_rate):
    with wave.open(os.path.join(os.getcwd(), path) , 'wb') as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(bytes)

def render(score, bpm, sample_rate):
    """
        Render the score. So it looks like it's just 2 values. 0.3 and -0.3. But you can make music with that.
        Different notes come from how fast does the speaker oscilate between them.

        Args:
            score: list of midi notes with beats
            bpm: which one to runs the score in, determines how fast the piece goes
            sample_rate: something like a framerate? but for music? how finely to measure the sound
    """
    # 1
    piece_length = max([beat['start'] + beat['duration'] for beat in score])
    # 2
    snapshot_count = beat_to_seconds(piece_length, bpm) * sample_rate
    #3
    final_score = np.zeros(int(snapshot_count))

    for beat in score:
        start, note, duration = beat["start"], beat["midi"], beat["duration"]
        slice_start = int(beat_to_seconds(start, bpm) * sample_rate)
        slice_end = int(slice_start + beat_to_seconds(duration, bpm) * sample_rate)
        n = slice_end - slice_start
        seconds = np.arange(n) / sample_rate #arange works like range()
        fraction = (seconds * midi_to_hz(note)) % 1
        score_slice = np.where(fraction < 0.5, 0.3, -0.3) # works like map()
        final_score[int(slice_start):int(slice_end)] = score_slice

    final_score_bytes = np.astype(final_score * 32767, np.int16).tobytes()
    save_score(score, bpm, 'web/score.json')
    return write_wav(final_score_bytes, 'output/arrival.wav', sample_rate)

render(score, 120, 44100)