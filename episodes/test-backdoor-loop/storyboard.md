# Storyboard – test-backdoor-loop

Format: guess-the-song · duration 66.67 s · loop True

## scene01-hook  (0.00–3.33 s)

- Music: Cmaj7
- Layout: hook · camera zoom 1.0
- Animation: visualization already running on frame 0; hook text visible immediately
- Transition in: none (frame 0)
- Retention: music + visualization from frame 0, one short question
- Palette: emotional
- Overlays: hookText, chordLabel, chordSmall
- Text [hook] 0.00–3.33: Guess the song from its chords.
- Audio events: 0.000s chord Cmaj7 (5 notes)

## scene02-quiz  (3.33–10.00 s)

- Music: Am7 → Dm9
- Layout: quiz · camera zoom 1.0
- Animation: answer cards rise in one by one (spring), 0.15 s apart
- Transition in: layout morph 0.6 s (eased)
- Retention: answer options appear one by one while the progression continues
- Palette: emotional
- Overlays: hookText, chordLabel, chordSmall, quiz
- Text [hook] 3.33–10.00: Guess the song from its chords.
- Text [question] 3.33–10.00: Which loop is this?
- Audio events: 3.333s chord Am7 (5 notes); 6.667s chord Dm9 (5 notes)

## scene03-countdown  (10.00–13.33 s)

- Music: G7sus4 → G7
- Layout: quiz · camera zoom 1.0
- Animation: ring fills one segment per beat; number counts down per beat
- Transition in: layout morph 0.6 s (eased)
- Retention: beat-synced countdown ring builds tension
- Palette: emotional
- Overlays: hookText, chordLabel, chordSmall, quiz, countdown
- Text [hook] 10.00–13.33: Guess the song from its chords.
- Text [question] 10.00–13.33: Which loop is this?
- Audio events: 10.000s chord G7sus4 (5 notes); 11.667s chord G7 (5 notes)

## scene04-reveal  (13.33–16.67 s)

- Music: C/E
- Layout: quiz · camera zoom 1.0
- Animation: correct card brightens, others fade to 35%; no sound effect
- Transition in: layout morph 0.6 s (eased)
- Retention: only the correct answer lights up; music flows on
- Palette: emotional
- Overlays: chordLabel, chordSmall, quiz
- Text [revealTitle] 13.33–16.67: Test Loop A
- Text [revealSubtitle] 13.33–16.67: Internal engine test · no song
- Audio events: 13.333s chord C/E (5 notes)

## scene05-chord-breakdown  (16.67–33.33 s)

- Music: Fmaj7 → Fm6 → B♭9 → Cmaj7 → Am7
- Layout: breakdown · camera zoom 1.0
- Animation: note labels and chord functions fade in; captions per chord
- Transition in: layout morph 0.6 s (eased)
- Retention: progressive reveal: chord names, notes, functions
- Palette: emotional
- Overlays: chordLabel, noteLabels, keyBpm, roman, timeline
- Text [caption] 16.67–20.00: **Fmaj7** — lifts away from home, a soft major 7th on top.
- Text [caption] 20.00–23.33: **Fm6** — borrowed from C minor: the A♭ darkens it.
- Text [caption] 23.33–26.67: **B♭9** — borrowed from C minor: the B♭ darkens it.
- Text [caption] 26.67–30.00: **Cmaj7** — home, a soft major 7th on top.
- Text [caption] 30.00–33.33: **Am7** — home's minor relative, mellow minor 7th colour.
- Audio events: 16.667s chord Fmaj7 (5 notes); 20.000s chord Fm6 (5 notes); 23.333s chord B♭9 (5 notes); 26.667s chord Cmaj7 (5 notes); 30.000s chord Am7 (5 notes)

## scene06-voice-leading  (33.33–50.00 s)

- Music: Dm9 → G7sus4 → G7 → C/E → Fmaj7 → Fm6
- Layout: focus · camera zoom 1.18
- Animation: zoom into the lines; common-tone rings and semitone movement labels
- Transition in: layout morph 0.6 s (eased)
- Retention: perspective change: closer view of moving lines, common tones
- Palette: emotional
- Overlays: chordLabel, noteLabels, keyBpm, commonTones, movement, timeline
- Text [caption] 33.33–36.67: **Am7 → Dm9**: 3 notes stay. G3 slides down a whole step.
- Text [caption] 36.67–38.33: **Dm9 → G7sus4**: 1 note stays, 3 move by step.
- Text [caption] 38.33–40.00: **G7sus4 → G7**: 3 notes stay. C4 slides down a half step.
- Text [caption] 40.00–43.33: **G7 → C/E**: 2 notes stay, 2 move by step.
- Text [caption] 43.33–46.67: **C/E → Fmaj7**: 2 notes stay, 2 move by step.
- Text [caption] 46.67–50.00: **Fmaj7 → Fm6**: 2 notes stay, 2 move by step.
- Audio events: 33.333s chord Dm9 (5 notes); 36.667s chord G7sus4 (5 notes); 38.333s chord G7 (5 notes); 40.000s chord C/E (5 notes); 43.333s chord Fmaj7 (5 notes); 46.667s chord Fm6 (5 notes)

## scene07-highlight  (50.00–64.67 s)

- Music: B♭9 → C/E → Fmaj7 → Fm6 → B♭9
- Layout: focus · camera zoom 1.12
- Animation: chord built note by note (marked didactic), then resolution
- Transition in: layout morph 0.6 s (eased)
- Retention: one aha-moment, built step by step
- Palette: emotional
- Overlays: chordLabel, noteLabels, keyBpm, roman, commonTones, timeline, intervalRoles
- Text [title] 50.00–64.67: The backdoor
- Text [caption] 53.33–56.67: B♭9 → C/E: the 'backdoor' way home, from a step below.
- Text [caption] 60.00–63.33: Fm6: the minor iv, borrowed from the parallel minor.
- Text [caption] 63.33–64.67: Fm6 and B♭9 share their upper notes. Only the bass moves.
- Text [badge] 60.00–63.33: Built note by note (didactic)
- Audio events: 50.000s chord B♭9 (5 notes); 53.333s chord C/E (5 notes); 56.667s chord Fmaj7 (5 notes); 60.000s chord Fm6 (5 notes); 63.333s chord B♭9 (5 notes)

## scene08-loop  (64.67–66.67 s)

- Music: B♭9
- Layout: hook · camera zoom 1.0
- Animation: overlays return to the opening state; timeline is cyclic so frame 0 continues the last frame
- Transition in: layout morph 0.6 s (eased)
- Retention: overlays return to the opening state for a seamless loop
- Palette: emotional
- Overlays: hookText, chordLabel, chordSmall
- Text [hook] 64.67–66.67: Guess the song from its chords.
- Audio events: 63.333s chord B♭9 (5 notes)

## Quiz

- Question: Which loop is this? (difficulty medium)
- Reveal at 13.33 s; countdown {'start': 10.0, 'end': 13.333333}
- A: Test Loop A  ✓
- B: Test Loop B
- C: Test Loop C
- D: Test Loop D
