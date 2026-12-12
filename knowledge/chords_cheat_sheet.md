# Chords from zero: a cheat sheet

Dec 7, 2026 · @Szymon

## Quick formulas

Every note is a whole number n (a MIDI number), and three small rules cover almost everything.

```latex
f(n) = 440 \cdot 2^{(n - 69)/12}
```

This gives the frequency in hertz (Hz). n = 69 is 440 Hz, n = 60 (middle C) is about 261.6 Hz, and n = 80 is about 830.6 Hz, not 80 Hz.

- **One octave up or down:** n + 12 or n − 12. The frequency doubles or halves.
- **One semitone up:** n + 1. The frequency is multiplied by about 1.0595.
- **Same note name:** n mod 12, the remainder after dividing by 12. The numbers 37, 49 and 61 all leave 1, so they are the same note (Db) at different heights.

## The 12-key clock

The piano repeats the same 12 names over and over, like the hours on a clock. A note's name comes from its remainder after dividing by 12.

| Remainder | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Name | C | Db | D | Eb | E | F | Gb | G | Ab | A | Bb | B |

Example: 60 ÷ 12 leaves 0, so 60 is a C. 63 leaves 3, so it is an Eb. 37, 49, 61 and 73 all leave 1, so they are all Db. Names are only labels for people; the numbers are what you type into a piece.

## Chord recipes

A chord is a root note plus fixed distances above it, counted in semitones (keys on the piano).

| Chord type | Add to the root | Sound |
| --- | --- | --- |
| major | 0, 4, 7 | bright, stable |
| minor | 0, 3, 7 | darker |
| major 7 | 0, 4, 7, 11 | dreamy |
| minor 7 | 0, 3, 7, 10 | soft, melancholy |
| major 9 | 0, 4, 7, 11, 14 | open, floating |
| minor 9 | 0, 3, 7, 10, 14 | deep, calm |
| sus2 | 0, 2, 7 | airy, unresolved |
| sus4 | 0, 5, 7 | airy, unresolved |

The number 14 is 2 semitones above the octave (12 + 2). Whenever a result goes past 11, subtract 12 to get its place on the clock.

## Reading a chord name

A chord name is a shopping list of remainders: the letter gives the start, and the rest says what to add. Worked example for **Bbm9**:

1. **Bb** is remainder 10, so the start is 10.
2. **m** (minor) adds 0, 3 and 7 to the start.
3. **9** is shorthand that also brings in the 7th (add 10) and the 9th (add 14). Together that is the minor 9 recipe: 0, 3, 7, 10, 14.
4. Add each to 10, and wrap around the clock by subtracting 12 whenever the result passes 11:

| Add | 0 | 3 | 7 | 10 | 14 |
| --- | --- | --- | --- | --- | --- |
| 10 + add | 10 | 13 | 17 | 20 | 24 |
| Remainder | 10 | 1 | 5 | 8 | 0 |
| Name | Bb | Db | F | Ab | C |

Bbm9 therefore means: use notes whose remainders are 10, 1, 5, 8 and 0. You never have to remember how it sounds; you only need the list.

A slash such as **Gbmaj9/Db** means the same chord, with the note after the slash placed lowest.

## Picking numbers for each voice

For every voice, choose any number whose remainder is on the chord's list, then check three things.

1. **Same name, different height.** For remainder 5 (F), the numbers 41, 53, 65 and 77 all work. Add or subtract 12 to move a note between heights.
2. **Spacing: wide at the bottom, tight at the top.** Below about MIDI 48, keep neighbouring notes 7 to 12 semitones apart, because close low notes blur into a growl. Above about 60, gaps of 2 to 4 semitones sound shimmering rather than muddy.
3. **Voice leading: move as little as possible between chords.** If a voice's current number already fits the next chord, leave it. Otherwise move it to the nearest number that fits, ideally by 1 to 3 semitones. Small moves make one chord sound like it is turning into the next.

A note that stays the same through several chords, usually the lowest one, is called a **pedal tone**. It anchors the harmony while the notes above it change.

For listening comfort in this project, keep targets roughly between MIDI 34 and 81. Below about 40 the notes are very deep (MIDI 34 is 58 Hz) and small speakers barely reproduce them.

## Worked example: 5 voices

With 5 voices, a 9th chord (5 different notes) gives each voice exactly one chord note. This loop keeps the lowest voice on 37 (Db) the whole time, and the checks from the previous section all hold.

| Chord | Voices 1–5 (MIDI) | Remainders | Gaps | Moves from previous chord |
| --- | --- | --- | --- | --- |
| Dbmaj9 | 37, 44, 53, 60, 63 | 1, 8, 5, 0, 3 | 7, 9, 7, 3 | – |
| Gbmaj9/Db | 37, 44, 53, 58, 66 | 1, 8, 5, 10, 6 | 7, 9, 5, 8 | 0, 0, 0, −2, +3 |
| Ebm9 | 37, 46, 53, 63, 66 | 1, 10, 5, 3, 6 | 9, 7, 10, 3 | 0, +2, 0, +5, 0 |
| Dbmaj9 (home) | 37, 44, 53, 60, 63 | 1, 8, 5, 0, 3 | 7, 9, 7, 3 | 0, −2, 0, −3, −3 |

Each row uses all five remainders of its chord: Dbmaj9 is 1, 5, 8, 0, 3; Gbmaj9 is 6, 10, 1, 5, 8; Ebm9 is 3, 6, 10, 1, 5. In a piece file, each row becomes one event with these five numbers as `targets` and `"voiceCount": 5`.
