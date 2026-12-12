
from typing import Set, Tuple


ROOTS = {
    "C": 0,
    "Db": 1,
    "D": 2,
    "Eb": 3,
    "E": 4,
    "F": 5,
    "Gb": 6,
    "G": 7,
    "Ab": 8,
    "A": 9,
    "Bb": 10,
    "B": 11,
}

RECIPES = {
    # triads and basics
    "": [0, 4, 7],
    "m": [0, 3, 7],
    "5": [0, 7],
    "sus2": [0, 2, 7],
    "sus4": [0, 5, 7],
    "dim": [0, 3, 6],
    "aug": [0, 4, 8],
    # 6ths and add9
    "6": [0, 4, 7, 9],
    "m6": [0, 3, 7, 9],
    "add9": [0, 4, 7, 14],
    "madd9": [0, 3, 7, 14],
    # 7ths
    "maj7": [0, 4, 7, 11],
    "m7": [0, 3, 7, 10],
    "7": [0, 4, 7, 10],
    "mmaj7": [0, 3, 7, 11],
    "m7b5": [0, 3, 6, 10],
    "dim7": [0, 3, 6, 9],
    # 9ths, 11ths, 13ths
    "maj9": [0, 4, 7, 11, 14],
    "m9": [0, 3, 7, 10, 14],
    "9": [0, 4, 7, 10, 14],
    "m11": [0, 3, 7, 10, 14, 17],
    "13": [0, 4, 7, 10, 14, 21],
    # colour and tension
    "maj7#11": [0, 4, 7, 11, 18],
    "7b9": [0, 4, 7, 10, 13],
    "7#9": [0, 4, 7, 10, 15],
}

def chord_pitch_classes(name: str) -> set[int]:
    root_number, quality = parse_chord_name(name)
    if quality not in RECIPES:
        raise ValueError(f'quality {quality} not recognised from known recipes')
    return {(root_number + offset) % 12 for offset in RECIPES[quality]}

def parse_chord_name(name: str) -> Tuple[int, str]:
    isFlat = name[1:2] == 'b'
    root = name[:2] if isFlat else name[0:1]
    if root not in ROOTS:
        raise ValueError(f'{root} is not a proper root in chord {name}')
    root_number = ROOTS[root]
    quality = name[2:] if isFlat else name[1:]
    return (root_number, quality)

def nearest_note(current, allowed, low, high): 
    candidates = [n for n in range(low, high + 1) if n%12 in allowed]
    closest_candidate = min(candidates, key= lambda n: abs(n-current))
    return closest_candidate

def voice_lead(previous, allowed, low, high):
    return [nearest_note(voice, allowed, low, high) for voice in previous]

def missing_remainders(voices, allowed):
    picked = {voice % 12 for voice in voices}
    return sorted(allowed - picked)

def shared_voice_indexes(voices):
    shared = []
    normalised = [voice % 12 for voice in voices]
    for i, voice in enumerate(normalised):
        if normalised.count(voice) > 1:
            shared.append(i)
    return shared

def cover_chord(previous, voices, allowed, low, high):
    voices = list(voices)
    for remainder in missing_remainders(voices, allowed):
        free = shared_voice_indexes(voices)
        if not free:
            break
        best = min(
            free,
            key=lambda i: abs(nearest_note(previous[i], {remainder}, low, high) - previous[i]),
        )
        voices[best] = nearest_note(previous[best], {remainder}, low, high)
    return voices
