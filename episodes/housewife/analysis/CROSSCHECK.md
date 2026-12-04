# Cross-check: external chord reference vs audio

Reference: owner screenshots of a chord app that plays the YouTube video 'Tate McRae - Housewife (Lyrics)' (channel 7clouds, 3:28) - the same lyric video the analysis MP3 comes from; the chords are most likely detected automatically by the app (app name not yet confirmed), i.e. a second machine opinion, not a human transcription.

Reference `tutorial` (4× its cycle), from excerpt bar 1: owner screenshots of the YouTube piano tutorial 'Tate McRae - Housewife (Piano Tutorial)' (channel @PianoLoop, falling-note piano video): a piano arrangement, lower part plain triads; probably arranged by hand (not confirmed). Owner: 'Das sind die bridge Akkorde vom video'. Replaces the app's chords in bars 1-16 (a piano arrangement, probably by hand, against an automatic app); the app's chords are listed for comparison

Reference `hooktheory`, from excerpt bar 18: Hooktheory clipboard export pasted by the owner (TheoryTab data: a human transcription; section label and page not yet confirmed). Replaces the app's chords in the time it covers (human transcription); the app's chords are listed for comparison

Reference `owner`, from excerpt bar 34: owner statement (2026-12-04): the ending keeps the chorus progression; replaces the app's Emaj7 | G#m->C#7 | G#m7 | G#m7 in excerpt bars 34-37. The owner's statement; replaces the app's chords in the ending (bars 34-37)

Each external chord is scored against the audio of its bar (bass by CQT chroma and pYIN, third and chord tones from the treble chroma). Levels are rule-based agreement levels, not probabilities. **Nothing here is approved**; the owner decides at the analysis approval.

| Bar | Ref (app bar) | Song time | External | Other ref | Audio bass | Strongest treble | 3rd | Tones | Ext | Level |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | tutorial | 2:22.0 | E | E | F/E | G# E B A A# | yes | 1.00 | – | **high** |
| 2 | tutorial | 2:23.8 | G#m | G#m | D#/E | G# C# B D# A# | yes | 1.00 | – | **low** |
| 3 | tutorial | 2:25.6 | F# | G#m | A# | G# D# F# A# A | yes | 0.67 | – | **low** |
| 4 | tutorial | 2:27.4 | F# | G#m, F# | A#/B | A# D# C# F# G# | yes | 1.00 | – | **low** |
| 5 | tutorial | 2:29.2 | E | E | F | G# E B D# A | yes | 1.00 | – | **low** |
| 6 | tutorial | 2:31.0 | G#m | G#m | D#/E | B C# G# D# A# | yes | 1.00 | – | **low** |
| 7 | tutorial | 2:32.8 | F# | F# | B | A# D# F# B C# | yes | 1.00 | – | **conflict** |
| 8 | tutorial | 2:34.6 | F# | F# | E/B | B A# D# F# C | yes | 0.67 | – | **conflict** |
| 9 | tutorial | 2:36.4 | E | E | E/F | G# E B D# A | yes | 1.00 | – | **high** |
| 10 | tutorial | 2:38.2 | G#m | G#m | G# | G# D# C# B C | yes | 1.00 | – | **high** |
| 11 | tutorial | 2:40.0 | F# | F# | F# | G# F# D# A# C# | yes | 1.00 | – | **high** |
| 12 | tutorial | 2:41.8 | F# | F# | F# | A# D# F# C# G# | yes | 1.00 | – | **high** |
| 13 | tutorial | 2:43.6 | E | E | E/F | G# E B D# A | yes | 1.00 | – | **high** |
| 14 | tutorial | 2:45.4 | G#m | G#m | G# | C# G# B D# C | yes | 1.00 | – | **high** |
| 15 | tutorial | 2:47.2 | F# | F# | F# | A# F# C# B D# | yes | 1.00 | – | **high** |
| 16 | tutorial | 2:49.0 | F# | F#, G#m | F# | B A# F# D# C# | yes | 1.00 | – | **high** |
| 18 | hooktheory | 2:52.6 | Emaj7 | G#m | C/A | C# C D G# B | yes | 0.33 | yes | **conflict** |
| 19 | hooktheory | 2:54.5 | G#m7 | G#m | F#/A | C# D D# C E | NO | 0.00 | NO | **low** |
| 20 | hooktheory | 2:56.3 | F# | F#, F# | F# | D# C# A# F# D | yes | 1.00 | – | **high** |
| 21 (beat 3.0) | hooktheory | 2:59.0 | D#7 | F# | D# | D# C# A# D E | NO | 0.67 | yes | **medium** |
| 22 | hooktheory | 2:59.9 | Emaj7 | E | E/F | D# E B G# C# | yes | 1.00 | yes | **high** |
| 23 | hooktheory | 3:01.7 | G#m7 | G#m | G# | D# G# B C# D | yes | 0.67 | NO | **medium** |
| 24 | hooktheory | 3:03.5 | F# | F#, F# | F# | D# C# A# F# D | yes | 1.00 | – | **high** |
| 26 | hooktheory | 3:07.1 | Emaj7 | E | E | C# E B G# D# | yes | 1.00 | yes | **high** |
| 27 | hooktheory | 3:08.9 | C#m7 | E | C#/D | C# G# B D# E | yes | 1.00 | yes | **medium** |
| 28 | hooktheory | 3:10.7 | G#m7 | G#m | G# | D# A# C# G# B | yes | 0.67 | NO | **medium** |
| 29 | hooktheory | 3:12.5 | F# | F# | F# | C# D# A# F# D | yes | 1.00 | – | **high** |
| 30 | hooktheory | 3:14.3 | Emaj7 | E | E | D# B E G# D | yes | 1.00 | yes | **high** |
| 31 | hooktheory | 3:16.1 | G#m7 | G#m | G# | D# B G# E D | yes | 0.67 | NO | **medium** |
| 32 | hooktheory | 3:17.9 | F# | F#, F# | F# | C# D# F# A# E | yes | 1.00 | – | **high** |
| 34 | owner | 3:21.5 | Emaj7 | Emaj7 | F/E | E B G# D# A# | yes | 1.00 | yes | **medium** |
| 35 | owner | 3:23.3 | G#m7 | G#m, C#7 | B/C | G# B D# A# C# | yes | 0.67 | NO | **low** |
| 36 | owner | 3:25.1 | F# | G#m7 | A#/D# | D# F# A# B C# | yes | 1.00 | – | **low** |
| 37 | owner | 3:26.9 | F# | G#m7 | A#/D# | D# F# A# C# B | yes | 1.00 | – | **low** |

Summary: 34 chord spans – high 16, medium 6, low 9, conflict 3.
Excerpt bars without external data (automatic result kept): [17].

Rests in a reference (no chord): 58.38–59.62 s.
Near-silent bars without reference (no chord, automatic detections dropped): 28.94–30.74 s.

Owner decision 2026-12-04: "Die app ist richtig" – the app's chord is used and marked approved by the owner; the measured agreement level stays as measured (applies to levels: conflict, low, medium).

Owner decision 2026-12-04: "Und am Ende wechselt das ja nochmal zu C Sharp Moll. Das ist falsch, das bleibt einfach die gleiche Chord Progression wie in der Chorus am Ende." – the ending (bars 34-37) is the chorus progression Emaj7 | G#m7 | F# | F#, approved by the owner; the measured agreement level stays as measured (applies to levels: high, medium, low, conflict).
