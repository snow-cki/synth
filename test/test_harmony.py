import pytest

from src.harmony import parse_chord_name, chord_pitch_classes, RECIPES, nearest_note, voice_lead, missing_remainders, shared_voice_indexes


@pytest.mark.parametrize(
    "name, expected",
    [
        ("Bbm9", (10, "m9")),
        ("Dbmaj9", (1, "maj9")),
        ("C", (0, "")),
        ("Bm9", (11, "m9")),
    ],
)
def test_parse_chord_name(name, expected):
    assert parse_chord_name(name) == expected


@pytest.mark.parametrize("name", ["Xm9", "Cb", ""])
def test_parse_chord_name_rejects_invalid_root(name):
    with pytest.raises(ValueError):
        parse_chord_name(name)

@pytest.mark.parametrize(
    "name, expected",
    [
        ("C", {0, 4, 7}),
        ("Dbmaj9", {1, 5, 8, 0, 3}),
        ("Bbm9", {10, 1, 5, 8, 0}),
        ("Bbm11", {10, 1, 5, 8, 0, 3}),
        ("A7b9", {9, 1, 4, 7, 10}),
        ("Csus4", {0, 5, 7}),
    ],
)
def test_chord_pitch_classes(name, expected):
    assert chord_pitch_classes(name) == expected


@pytest.mark.parametrize("quality", list(RECIPES))
def test_chord_always_contains_its_root(quality):
    assert 7 in chord_pitch_classes("G" + quality)


@pytest.mark.parametrize("quality", list(RECIPES))
def test_chord_remainders_stay_on_the_clock(quality):
    assert all(0 <= n <= 11 for n in chord_pitch_classes("B" + quality))


@pytest.mark.parametrize("name", ["Cfoo", "Xm9", ""])
def test_chord_pitch_classes_rejects_invalid_names(name):
    with pytest.raises(ValueError):
        chord_pitch_classes(name)

ALLOWED = {0, 4, 7}  # a C major menu


@pytest.mark.parametrize(
    "current, expected",
    [
        (45, 43),  # remainder 7 is 2 away, the next C at 48 is 3 away
        (51, 52),  # one away
        (43, 43),  # already on the menu
        (38, 36),  # tie between 36 and 40: the lower one wins
        (20, 31),  # nothing below low is allowed
        (95, 79),  # nothing above high is allowed
    ],
)
def test_nearest_note(current, expected):
    assert nearest_note(current, ALLOWED, 30, 80) == expected


@pytest.mark.parametrize("current", range(20, 95))
def test_nearest_note_result_is_on_the_menu_and_in_range(current):
    result = nearest_note(current, ALLOWED, 30, 80)
    assert result % 12 in ALLOWED
    assert 30 <= result <= 80


def test_nearest_note_raises_when_no_note_fits():
    with pytest.raises(ValueError):
        nearest_note(38, {0}, 37, 39)


@pytest.mark.parametrize(
    "previous, allowed, expected",
    [
        # same chord again: nobody moves
        ([37, 44, 53, 60, 63], {1, 5, 8, 0, 3}, [37, 44, 53, 60, 63]),
        # C major menu, three voices (38 is a tie, the lower one wins)
        ([38, 45, 51], {0, 4, 7}, [36, 43, 52]),
        # Dbmaj9 -> Ebm9
        ([37, 44, 53, 60, 63], {3, 6, 10, 1, 5}, [37, 42, 53, 61, 63]),
    ],
)
def test_voice_lead(previous, allowed, expected):
    assert voice_lead(previous, allowed, 34, 81) == expected


@pytest.mark.parametrize("voice_count", [1, 5, 13])
def test_voice_lead_keeps_the_number_of_voices(voice_count):
    previous = [40 + i for i in range(voice_count)]
    assert len(voice_lead(previous, {0, 4, 7}, 34, 81)) == voice_count

@pytest.mark.parametrize(
    "voices, allowed, expected",
    [
        ([37, 44, 53, 61, 61], {6, 10, 1, 5, 8}, [6, 10]),
        ([37, 44, 53, 58, 66], {6, 10, 1, 5, 8}, []),
        ([], {0, 4, 7}, [0, 4, 7]),
        ([36, 48, 60], {0, 4, 7}, [4, 7]),
    ],
)
def test_missing_remainders(voices, allowed, expected):
    assert missing_remainders(voices, allowed) == expected

@pytest.mark.parametrize(
    "voices, expected",
    [
        ([37, 44, 53, 61, 61], [0, 3, 4]),
        ([37, 44, 53, 58, 66], []),
        ([36, 48, 60], [0, 1, 2]),
        ([40, 52, 43], [0, 1]),
    ],
)
def test_shared_voice_indexes(voices, expected):
    assert shared_voice_indexes(voices) == expected

def lead_and_cover(previous, allowed, low=34, high=81):
    moved = voice_lead(previous, allowed, low, high)
    return cover_chord(previous, moved, allowed, low, high)


@pytest.mark.parametrize(
    "previous, allowed, expected",
    [
        # Dbmaj9 -> Gbmaj9: the example from the cheat sheet
        ([37, 44, 53, 60, 63], {6, 10, 1, 5, 8}, [37, 44, 53, 58, 66]),
        # Gbmaj9 -> Ebm9
        ([37, 44, 53, 58, 66], {3, 6, 10, 1, 5}, [37, 42, 53, 58, 63]),
        # Ebm9 -> Dbmaj9
        ([37, 46, 53, 63, 66], {1, 5, 8, 0, 3}, [37, 44, 48, 63, 65]),
    ],
)
def test_cover_chord_five_voices(previous, allowed, expected):
    assert lead_and_cover(previous, allowed) == expected


def test_cover_chord_with_fewer_voices_than_chord_notes():
    # 2 voices, 3-note menu: the chord cannot be complete, nothing crashes
    assert lead_and_cover([36, 48], {0, 4, 7}, 30, 80) == [40, 48]


@pytest.mark.parametrize("allowed", [{6, 10, 1, 5, 8}, {3, 6, 10, 1, 5}])
def test_cover_chord_uses_every_chord_note_with_13_voices(allowed):
    previous = [37, 41, 44, 48, 49, 53, 56, 60, 61, 65, 68, 72, 75]
    result = lead_and_cover(previous, allowed)
    assert allowed <= {note % 12 for note in result}