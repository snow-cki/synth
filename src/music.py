
import json
import wave
import numpy as np
import os
import argparse


def clamp01(t):
    return max(0, min(1, t))

def smoothstep(t):
    t = clamp01(t)
    return t * t * (3 - 2 * t)

def find_last_match(array, callback, index=False):
    for i in range(len(array) - 1, -1, -1):
        item = array[i]
        if callback(item):
            return (i, item) if index else item
    return None

def midi_at(events, voiceIndex, now):
    currIndex, curr = find_last_match(events, lambda e: e['t'] <= now, index=True)
    prev = events[currIndex - 1] if currIndex > 0 else curr
    midi_from = prev['targets'][voiceIndex]
    midi_to = curr['targets'][voiceIndex]
    if curr['glide'] == 0: return midi_to
    u = smoothstep((now - curr['t']) / curr['glide'])
    return midi_from + (midi_to - midi_from) * u

def validate_score(score):
    if score['voiceCount'] < 1:
        raise ValueError('voiceCount must be a positive number')
    for i, event in enumerate(score['events']):
        if len(event['targets']) != score['voiceCount']:
            raise ValueError(f'number of targets in event {i+1} not equal to voiceCount')
        if i > 0 and event['t'] < score['events'][i-1]['t']:
            raise ValueError(f'time must be non-decreasing, error for pair {i} and {i-1}')
        if event['glide'] < 0:
            raise ValueError('glide must be a non-negative number')
        for target in event['targets']:
            if target > 127 or target < 0:
                raise ValueError(f'target has to be in MIDI range 0...127, violated in event {i+1}')
    print('score validated, all good my man')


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

def score_duration(score):
    last_one = score['events'][-1]
    return last_one['t'] + last_one['glide']

def midi_curve(score, voice_index, times, control_rate=200):
    duration = score_duration(score)
    control_times = np.arange(0, duration, 1/control_rate)
    midi_values = []
    for control_time in control_times:
        # this might need improvement someday, sample_rate <> control_rate
        # we're now updating the midi 200 times per second, we could at a sample_rate 
        # but that'd requre some code to be rewritten to numpy
        midi_values.append(midi_at(score['events'], voice_index, control_time))
    return np.interp(times, control_times, midi_values)

def voice_wave(score, voice_index, times, sample_rate):
    midi_values = midi_curve(score, voice_index, times)
    hz_values = midi_to_hz(midi_values) / sample_rate
    phase = np.cumsum(hz_values)
    return np.sin(2 * np.pi *  phase)



def render(score, sample_rate=44100):
    samples_count = int(score_duration(score) * sample_rate)
    times = np.arange(samples_count) / sample_rate
    voices = []
    for i in range(score['voiceCount']):
        voices.append(voice_wave(score, i, times, sample_rate))
    voices_mixed = np.sum(np.array(voices), axis=0)
    print(np.shape(voices_mixed))
    return voices_mixed
    
    
        


# def render(score, bpm, sample_rate):
    # """
    #     Render the score. So it looks like it's just 2 values. 0.3 and -0.3. But you can make music with that.
    #     Different notes come from how fast does the speaker oscilate between them.

    #     Args:
    #         score: list of midi notes with beats
    #         bpm: which one to runs the score in, determines how fast the piece goes
    #         sample_rate: something like a framerate? but for music? how finely to measure the sound
    # """
    # # 1
    # piece_length = max([beat['start'] + beat['duration'] for beat in score])
    # # 2
    # snapshot_count = beat_to_seconds(piece_length, bpm) * sample_rate
    # #3
    # final_score = np.zeros(int(snapshot_count))

    # for beat in score:
    #     start, note, duration = beat["start"], beat["midi"], beat["duration"]
    #     slice_start = int(beat_to_seconds(start, bpm) * sample_rate)
    #     slice_end = int(slice_start + beat_to_seconds(duration, bpm) * sample_rate)
    #     n = slice_end - slice_start
    #     seconds = np.arange(n) / sample_rate #arange works like range()
    #     fraction = (seconds * midi_to_hz(note)) % 1
    #     score_slice = np.where(fraction < 0.5, 0.3, -0.3) # works like map()
    #     final_score[int(slice_start):int(slice_end)] = score_slice

    # final_score_bytes = np.astype(final_score * 32767, np.int16).tobytes()
    # save_score(score, bpm, 'web/score.json')
    # return write_wav(final_score_bytes, 'output/arrival.wav', sample_rate)
score = None
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render a piece to WAV")
    parser.add_argument("--piece", default='src/score.json', help="path to the piece JSON")
    parser.add_argument("--out", default="output/arrival.wav", help="where to write the WAV")
    args = parser.parse_args()

    with open(os.path.join(os.getcwd(), args.piece), 'r') as f:
        score = json.load(f) 
    validate_score(score)
    voices = render(score)
    voice_bytes = np.astype(voices * 32767 / score['voiceCount'] * 0.3, np.int16).tobytes()
    write_wav(voice_bytes, args.out, 44100)
    # print(len(result))
    # print(result[0])
    # print(result[-1])
    # print(min(result))
    # print(max(result))