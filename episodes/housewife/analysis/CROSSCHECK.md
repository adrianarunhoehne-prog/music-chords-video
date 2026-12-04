# Cross-check: external chord reference vs audio

Reference: owner screenshots of a chord app that plays the YouTube video 'Tate McRae - Housewife (Lyrics)' (channel 7clouds, 3:28) - the same lyric video the analysis MP3 comes from; the chords are most likely detected automatically by the app (app name not yet confirmed), i.e. a second machine opinion, not a human transcription.

Each external chord is scored against the audio of its bar (bass by CQT chroma and pYIN, third and chord tones from the treble chroma). Levels are rule-based agreement levels, not probabilities. **Nothing here is approved**; the owner decides at the analysis approval.

| Bar | App bar | Song time | External | Audio bass | Strongest treble | 3rd | Tones | Level | Status |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 80 | 2:22.0 | E | F/E | G# E B A A# | yes | 1.00 | **high** | verified |
| 2 | 81 | 2:23.8 | G#m | D#/E | G# C# B D# A# | yes | 1.00 | **low** | needs_review |
| 3 | 82 | 2:25.6 | G#m | A# | G# D# F# A# A | yes | 0.67 | **conflict** | conflict |
| 4 | 83 | 2:27.4 | G#m | A# | G# D# F# A# A | yes | 0.67 | **low** | needs_review |
| 4 (beat 2) | 83 | 2:27.8 | F# | A#/B | A# C# D# F# B | yes | 1.00 | **low** | needs_review |
| 5 | 84 | 2:29.2 | E | F | G# E B D# A | yes | 1.00 | **low** | needs_review |
| 6 | 85 | 2:31.0 | G#m | D#/E | B C# G# D# A# | yes | 1.00 | **low** | needs_review |
| 7 | 86 | 2:32.8 | F# | B | A# D# F# B C# | yes | 1.00 | **conflict** | conflict |
| 8 | 87 | 2:34.6 | F# | E/B | B A# D# F# C | yes | 0.67 | **conflict** | conflict |
| 9 | 88 | 2:36.4 | E | E/F | G# E B D# A | yes | 1.00 | **high** | verified |
| 10 | 89 | 2:38.2 | G#m | G# | G# D# C# B C | yes | 1.00 | **high** | verified |
| 11 | 90 | 2:40.0 | F# | F# | G# F# D# A# C# | yes | 1.00 | **high** | verified |
| 12 | 91 | 2:41.8 | F# | F# | A# D# F# C# G# | yes | 1.00 | **high** | verified |
| 13 | 92 | 2:43.6 | E | E/F | G# E B D# A | yes | 1.00 | **high** | verified |
| 14 | 93 | 2:45.4 | G#m | G# | C# G# B D# C | yes | 1.00 | **high** | verified |
| 15 | 94 | 2:47.2 | F# | F# | A# F# C# B D# | yes | 1.00 | **high** | verified |
| 16 | 95 | 2:49.0 | F# | F# | A# F# B C# D# | yes | 1.00 | **high** | verified |
| 16 (beat 3) | 95 | 2:49.9 | G#m | F#/B | B A# F# D# G# | yes | 1.00 | **low** | needs_review |
| 18 | 97 | 2:52.6 | G#m | C/A | C# C D G# B | NO | 0.67 | **conflict** | conflict |
| 19 | 98 | 2:54.5 | G#m | F#/A | C# D D# C E | NO | 0.33 | **conflict** | conflict |
| 20 | 99 | 2:56.3 | F# | F# | A# C# D# F# D | yes | 1.00 | **high** | verified |
| 21 | 100 | 2:58.1 | F# | F# | D# C# A# F# D | yes | 1.00 | **high** | verified |
| 22 | 101 | 2:59.9 | E | E/F | D# E B G# C# | yes | 1.00 | **high** | verified |
| 23 | 102 | 3:01.7 | G#m | G# | D# G# B C# D | yes | 1.00 | **high** | verified |
| 24 | 103 | 3:03.5 | F# | F# | D# C# A# F# B | yes | 1.00 | **high** | verified |
| 25 | 104 | 3:05.3 | F# | F# | D# C# A# F# D | yes | 1.00 | **high** | verified |
| 26 | 105 | 3:07.1 | E | E | C# E B G# D# | yes | 1.00 | **high** | verified |
| 27 | 106 | 3:08.9 | E | C#/D | C# G# B D# E | yes | 1.00 | **conflict** | conflict |
| 28 | 107 | 3:10.7 | G#m | G# | D# A# C# G# B | yes | 1.00 | **high** | verified |
| 29 | 108 | 3:12.5 | F# | F# | C# D# A# F# D | yes | 1.00 | **high** | verified |
| 30 | 109 | 3:14.3 | E | E | D# B E G# D | yes | 1.00 | **high** | verified |
| 31 | 110 | 3:16.1 | G#m | G# | D# B G# E D | yes | 1.00 | **high** | verified |
| 32 | 111 | 3:17.9 | F# | F# | D# C# A# E F# | yes | 1.00 | **high** | verified |
| 33 | 112 | 3:19.7 | F# | F# | A# F# C# G# A | yes | 1.00 | **high** | verified |
| 34 | 113 | 3:21.5 | Emaj7 | F/E | E B G# D# A# | yes | 1.00 | **medium** | needs_review |
| 35 | 114 | 3:23.3 | G#m | B/C | B G# D# A# C# | yes | 1.00 | **low** | needs_review |
| 35 (beat 4) | 114 | 3:24.7 | C#7 | B/C | G# B D# A# C | yes | 0.33 | **low** | needs_review |
| 36 | 115 | 3:25.1 | G#m7 | A#/D# | D# F# A# B C# | yes | 0.67 | **low** | needs_review |
| 37 | 116 | 3:26.9 | G#m7 | A#/D# | D# F# A# C# B | yes | 0.67 | **low** | needs_review |

Summary: 39 chord spans – high 22, medium 1, low 10, conflict 6.
Excerpt bars without external data (automatic result kept): [17].

Near-silent bars without reference (no chord, automatic detections dropped): 28.94–30.74 s.

Owner decision 2026-12-04: "Die app ist richtig" – the app's chord is used and marked approved by the owner; the measured agreement level stays as measured (applies to levels: conflict, low, medium).
