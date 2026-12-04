# Sound design – Housewife (preset `analog_pop`, 2026-12-04)

Owner request: warm analog-style poly synth as the main chord instrument, a subtle analog synth-strings
layer, a clean deep synth bass; 2000s electronic pop; subtle stereo chorus, controlled reverb; no
orchestral strings, no cheap MIDI sounds, no aggressive EDM synths, no melody, no vocals.

## What plays
| Layer | Notes it plays | Design (generic subtractive synthesis, `engine/lbe/audio/synth.py`) |
|---|---|---|
| poly (main) | the 4 harmony voices | saw + PWM pulse, ±5 cents detune, slow 2-cent drift, 24 dB/oct low-pass with a fast filter envelope (bright onset settling into a warm body), soft saturation, a little 4–12 kHz "air"; amp attack 12 ms, release 0.5 s; stereo chorus (7.5 ms ± 2.2 ms, 0.5 Hz, mix 0.55) |
| strings (subtle) | the same 4 harmony voices | three detuned saws, gentle low-pass, 0.35 s swell, ensemble chorus; high-passed at 280 Hz; about 12 dB below the poly |
| bass | the bass voice | sine + low-passed saw with a short filter envelope (defined attack), sub-oscillator one octave down at 0.7, light drive, mono; phone-speaker presence layer |
| reverb | whole mix (high-passed at 180 Hz) | 3.0 s decay, wet 0.26, 30 ms pre-delay, damped above 6 kHz |

Nothing in music.json changed: same chords, voicings, bass notes, tempo and timing. The audio is rendered from
the same note events as the animation (sample = round(t·sr)). Measured onsets: the harmony starts a median 2 ms
(at most 10 ms) after each chord change, and rises 10→90 % in a median 21 ms.

## Compared with the original section (`lbe soundcompare`, see SOUND_COMPARE.md)
The first version was clearly darker and narrower than the original, and its bass sat higher. Changes, measured:
- brighter poly filter and a little air: centroid 555 → 656 Hz, 2–5 kHz −7.7 → −1.4 dB from the original
  (part of the original's level there is the vocal), 5–12 kHz −22 → −11 dB;
- wider chorus and voice spread: stereo width 250 Hz–5 kHz −1.8 → −0.2 dB from the original;
- sub-oscillator: 30–60 Hz −17.9 → −3.9 dB from the original. The original's bass (an 808-style sub) sits about an
  octave lower than the written bass notes. The written notes stay, because they are the ones in the video.
- Not matched on purpose: the original is much brighter above 5 kHz and keeps sounding in the stops. Both come
  largely from the vocal, breaths and hi-hats, which the reconstruction must not contain.
- This is an instrumentation in the style of the genre, not a model of the synthesizer used on the record.

Audio QA of the final render: PASS on every check (clipping, true peak, −14 LUFS, DC, mono compatibility,
frequency balance, clicks, immediate start, loop seam, phone speaker). Nobody has listened to it yet: the owner's
ears decide.
