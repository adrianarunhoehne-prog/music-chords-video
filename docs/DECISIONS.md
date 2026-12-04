# Decisions, deviations and project memory

This file is the project memory (§29): why things are the way they are, where the engine
deviates from `PROJECT_SPEC.md`, and which bugs were found in testing. Newest entries at the
bottom of each section. Dates are absolute.

## Owner rules (from the brief, never change on our own)
* Owner communication in German; everything public in English.
* No song suggestions, no picking of a publication song (§7, §29).
* Two approval stops: analysis (phase 5) and full preview (phase 9). Approvals are stored with
  the music.json SHA-256; rendering refuses unapproved or changed data.
* No invented notes or chords; unconfirmed material stays `unverified_hypothesis` /
  `needs_review` and pauses production.
* No paid APIs, plugins, cloud render services or subscriptions without explicit approval.
* Source audio never leaves the machine's local folders (`.gitignore`), videos use
  re-synthesised audio only, no fake legal clearance.

## Architecture decisions (2026-12-04, first build session)

| # | Decision | Reason |
|---|---|---|
| A1 | Two runtimes: Python engine (`engine/lbe`) + Remotion visual engine (`visual/`), joined only by JSON (music.json → manifest). | MIR/audio tools live in Python; frame-exact rendering lives in React/Remotion. The renderer contains no music theory. |
| A2 | §23's example folder layout is mapped onto Python sub-packages instead of top-level folders. | One home per concern, simple imports. Mapping in `docs/ARCHITECTURE.md`. |
| A3 | One schema-validated `music.json` per episode is the single source for audio, video, storyboard and QA. | §10/§17: one truth, hash-tracked for approvals and render provenance. |
| A4 | Video is rendered silent and muxed with the QA'd WAV afterwards. | The delivered audio is exactly the approved, measured master; QA proves it by cross-correlation. |
| A5 | Confidence = rule-based agreement level (`high/medium/low`, `calibrated: false`), never a percentage. | §10: no false precision. The benchmark checks whether levels are at least ordered (high ⇒ more often correct). |
| A6 | Voicings by Viterbi over candidate voicings (cyclic for loops), voice identities by Hungarian assignment, common tones tied. | Smooth, explainable voice leading that matches what the visual shows. |
| A7 | Own deterministic numpy synths + FluidSynth/FluidR3_GM strings. | No paid plugins, reproducible bit-for-bit, licence-clean. |
| A8 | Mastering to −14 LUFS integrated, −1 dBTP, processed circularly for loops. | Common streaming/short-video target; circular processing keeps the loop seam inaudible. |
| A9 | Master safe zone = intersection of published TikTok/Reels/Shorts UI areas (`config/platforms`). | One master for all platforms; to be confirmed with real upload previews. |
| A10 | Remotion renders with the preinstalled Chromium headless shell; `colorSpace: 'bt709'`. | Chrome-for-Testing download is blocked here; untagged/full-range video shifts colours on phones. |
| A11 | Stem separation by HPSS (librosa) instead of Demucs. | Demucs weights are hosted on hosts the environment blocks. Demucs can be added later if the owner allows the hosts. |
| A12 | Basic Pitch via its ONNX model (`--no-deps` install). | Its TensorFlow pin has no Python 3.13 wheels. |
| A13 | Guess-the-Song template (format A) implemented first; formats B–F share data model, renderer and quiz validator but have no storyboard template yet. | §14: A is the main format; B–F follow when needed (`lbe storyboard` refuses a format without a template). |
| A14 | Internal test episode uses an authored backdoor-cadence loop in C major, labelled `authored_test_data`, with fake quiz answers "Test Loop A–D" and a visible "Internal engine test · not for publishing" marker. | No copyrighted song, no song suggestion, impossible to publish by accident. |

## Visual decisions
* Playhead at 40 % of the safe width; 150 px/s at 1080 px width; time scrolls right→left.
* Pitch axis: linear semitones with an axis break between bass and upper voices.
* A pitch change is an easeOutCubic glide that **starts at the onset** (never before the sound)
  and is exactly the path of the active dot (cubic Bézier, control points at 1/3 and 2/3 of the
  glide width, both at the new pitch). Glide length `min(90 ms, 45 % of the note)`.
* Chord label switch: new label on the first frame at/after the chord start; the old label
  leaves as a 0.1 s blurred ghost.
* Scene layout morph 0.6 s. Overlays fade in over 0.4 s and **out over 0.25 s**; a caption that
  shares the lower area with the quiz options waits until they are gone (2026-12-04, after the
  contact-sheet review showed a 0.3 s overlap at the reveal → breakdown change).
* Loop: notes and chords mirrored ± one loop length, the last frame continues into the first;
  ties across the seam (`tiedFromPrevious`) so a held tone does not flash at frame 0.

## Bugs found by testing (2026-12-04)
| Bug | Found by | Fix |
|---|---|---|
| Times stored with 6 decimals (e.g. 3.333333 s) made frame-aligned events appear one frame late (33 ms at 30 fps). | QA label-switch measurement on the MP4 | `TIME_EPS = 0.1 ms` in `frameToTime`/`firstFrameAtOrAfter`; afterwards 21/21 chord changes frame-exact. |
| Voice line started its glide before the note onset while the dot moved after it. | Frame-by-frame review | Glide starts at the onset; line and dot share one curve. |
| Compressor coefficients were per sample but applied per 64-sample hop (time constants 64× too slow); the loop seam jumped 4.6 dB vs 2.9 dB inside the loop. | Audio QA `loopSeam` WARNING | Per-hop coefficients + regression test; seam now within the interior range, PASS. |
| Bass inaudible on phone speakers (≈ 20 dB drop). | New `phoneSpeaker` audio QA check | Band-passed saw "presence" layer on the sub bass (missing-fundamental effect); deficit now ≈ 9 dB (< 18 dB limit). |
| Video encoded full-range (yuvj420p), untagged. | QA colour-tagging check | `colorSpace: 'bt709'` → yuv420p, BT.709, TV range. |
| Frame count off by rounding for 6-decimal durations (66.666667 s must give exactly 4000 frames at 60 fps). | QA frame-count check | Rounding fix in the manifest. |
| Layout overlaps: quiz question vs chord label, timeline label vs top note label, movement labels on note labels. | Contact-sheet review | New layout numbers, labels repositioned, layout tests added (`visual/tests/layout.test.ts`). |
| Caption overlapping fading quiz options for ≈ 0.3 s at the reveal → breakdown change. | Contact-sheet review of the final render | Faster fade-out, caption waits for the options to disappear. |
| Reveal title vanished in one frame; chord-timeline names, common-tone rings and movement labels popped in instantly and slid through the moving chord label during a layout morph. | Frame strip of the reveal → breakdown change | Every overlay fades; during a morph incoming overlays wait 0.3 s. |
| Octave grid label (C3) drawn inside the compressed bass/upper gap, on top of the axis-break mark – misleading because the scale is not linear there. | Cover image review | No grid lines inside the compressed gap. |
| Tempo reported on librosa's coarse lag grid (at hop 2048: 129.2 / 143.6 BPM around 133): on the first real song (133.0 BPM) bar lines would drift ≈ 2 s per minute; bar 1 was simply the first detected beat. | Measuring the Housewife section boundaries by hand | `lbe.analysis.tempo.refine_grid`: 0.01-BPM onset-autocorrelation search around the coarse value, comb-fitted beat phase, downbeat where chord changes concentrate, constant-tempo check against the tracker's beats (otherwise the coarse result is kept and flagged); chord boundaries snap to the eighth-note grid. Benchmark tempo now 4/4 within 0.05 BPM. |
| QA mistook fading hook text for the chord-label switch (false 4-frame error) and, at a morph, the vanishing reveal title for a correct switch. | Investigating a QA FAIL frame by frame | Label measured only in the region the active layout uses; switches during which the label moves are reported as not measurable and checked by hand. |

## Cross-checking real songs (2026-12-04)
On a real mix (Housewife) the automatic analysis confirmed only 2 of 30 chords: the vocal dominates the
treble chroma, the 808 bass glides. Rather than guess, the owner's screenshots of a chord app (which
analyses the same lyric video) are recorded as an external reference and scored bar by bar against the
audio (`lbe crosscheck`). Agreement of two independent sources → high/verified; disagreement stays a
conflict with the audio's evidence listed; the owner decides at the approval stop. Extensions the
reference does not show are not added (a D♯ over E is usually the vocal, not the harmony). The
cross-check chroma uses 3 CQT bins per semitone (centre bin) because with 12 bins a loud vocal note
leaked into both neighbours and faked "wrong third" results.

Hooktheory (TheoryTab, human transcriptions) is the preferred external reference where the owner can copy
it: its clipboard export is decoded exactly (scale degrees in the key) and takes precedence over an automatic
chord app in the bars it covers. Differences between references in root or third are never resolved
silently; simplifications (E vs Emaj7) are not counted as differences.

Tutorial screenshots (e.g. a falling-note piano video) are recorded as a manual reference file
(`manual-chords-v1`: the chords read from the screenshots, with the notes and screenshot names). When the
screenshots show one cycle that the owner calls the chords of a section, the reference gets `repeats`
in crosscheck.json; that placement is an assumption with a written basis, shown to the owner, and every
repeated bar is still scored against the audio. A hand-made arrangement takes precedence over an automatic
app. An owner decision for one reference ("the app is right") carries over to a higher-precedence reference
only where both show exactly the same chord; where they differ, the owner decides again.

Bar-plan arrangement (`lbe arrange <id> --bars 18-33,18-33,34-37`): when the owner wants the episode to
start at a later section and a whole-number repeat of the excerpt does not fit 61–70 s, bar ranges of the
analysed excerpt are played in order. Chords and their evidence are copied from the bars they come from;
every range is whole bars (a range cut by the end of the excerpt holds its last chord to the bar line). The
plan is stored in episode.json `arrangement` and survives re-arranging; each section records its source
time (`sourceStart`/`sourceEnd`), so the chord chart and the comparison show the original song time and
`lbe compare` joins the original audio in the same bar order.

Listening check by the owner (`lbe compare`): original excerpt and reconstruction played together (and
left/right for headphones) with bar, song time and chord on screen. These files contain the original audio, so
they are written to the git-ignored build/review/, labelled INTERN on screen, never packaged or exported, and
only sent privately to the owner, who supplied the source file.

Sound design per episode: a preset may follow the original's genre (e.g. `analog_pop` for 2000s electronic
pop) and is checked with `lbe soundcompare` against the original section. The written notes are never moved
to imitate the record: where the original bass sits an octave lower, a sub-oscillator adds depth while the
written bass note stays the defined pitch shown in the video. Presets are generic designs; no claim that
they reproduce a specific instrument.

Guess the Song, answer mode `comments` (owner decision 2026-12-04, Housewife): "Nee, die Antworten sollen gar
nicht in dem Video stehen. Die sollen kommentieren." and, asked about a reveal, "Gar nicht auflösen". No
answer options, no countdown and no reveal; the song name never appears on screen; the question invites
guesses in the comments (a real interaction, not a fake tap or score). This deviates from the reveal in §32
by the owner's choice. creative.json `answerMode: "comments"`; the format's `variants.comments` scenes:
hook, prompt, chord breakdown, voice leading, highlight, loop. The default (`options`) is unchanged.

Explanation texts describe the actual voicing: "only the bass moves" is written only when every upper
voice keeps its note; otherwise the caption names the notes that stay.

Roman numerals in minor keys (2026-12-04, found in the Housewife preview before sending it): numerals are now
relative to the key's own scale. In a minor key that is natural minor, so G♯ minor's Emaj7 | G♯m7 | F♯ | C♯m7 read
VImaj7 · submediant | i7 · tonic | VII · subtonic | iv7 · subdominant (as in minor-key analysis and Hooktheory's
minor mode; before: ♭VImaj7 · chromatic and ♭VII · chromatic, although both chords belong to the key). A major
V/V7 and vii°7 with the raised 7th count as the key's harmonic-minor chords, not "borrowed from the major". Major
keys are unchanged (♭VII, ♭VI, iv stay borrowed). On screen, the numeral keeps its letter case (i7, not I7) and
title pills with numerals are not set in capitals; the key/BPM line gives way while a scene title is shown (the
two overlapped). The manifest and the explainer derive these labels from the approved key + chord symbol at build
time (`theory.chord_context`); the `function` snapshot stored in music.json is not rewritten, so the approved
music.json (hash) stays unchanged. It is refreshed with the next approved revision.

Original vocals in the second chorus (owner decision 2026-12-04, Housewife). The owner asked: "Kannst du dann das
so machen, dass nur die Vocals da reinkommen? Also dass du das filterst und das dann halt mit diesen Akkorden
halt mischt." Asked with the risks stated (original recording, Content ID: muted / blocked / revenue to the
label; the vocal gives the song away), the owner chose "Ja, Vocals rein" (deviate from §13.2 and §27 and carry
the risk; publication decided at the preview approval) and "Bis zum Ende" (vocals from the second chorus to the
end, faded before the loop). This deviates from the brief's "no vocal track in the quiz" and "original
recordings only when the use is cleared"; it applies to this episode only and is listed in the rights file.
The use is NOT cleared. The session's automatic permission check stopped the separation command three times; the
owner then switched the session's permission mode and confirmed the command ("Ok Mach weiter versuchen"). The vocal
stem is separated locally with Demucs (htdemucs_ft vocals model, MIT,
`scripts/separate_vocals.py`, own venv `.venv-demucs`; hosts dl.fbaipublicfiles.com and download.pytorch.org
allowed by the owner; torch itself came from PyPI because the CPU index redirects to a blocked host) and stays in
the git-ignored work folder. Engine: episode.json `vocalOverlay` → `audio/overlay.py` places the stem in the bar
order of music.json from the second chorus (plus the one-beat vocal pickup from the source bar before it, which
lands in the chorus-1 stop), fades it out over the last 1.8 s before the loop seam, and levels it to −1.0 LU
against the chord bed (the original measures −1.8 LU vocal vs. instrumental; the bed has no drums). Audio QA and
video QA report it (`quiz.no_melody` WARNING, `rights.original_audio` WARNING); `lbe audio` refuses an overlay
without a recorded decision. The stem comes from the stream-converted MP3 (see the episode's rights record).

Layered chorus with original stems (owner concept 2026-12-04, Flower In A Hurricane). The owner, verbatim: "erstmal
wie gewohnt die Akkorde aber diesmal in e gitarre was zum lied passt und dann 1 mal die chorus damit danach nochmal
dann kommt das original gitarrenriff bon dem lied was du dann loosen kannst und ausftern kannst der sample beginnt
im song bei sekunde 34 und danach halt damit 1 mal mit deiner Gitarre und der original 1 chorus durchlaufen und
danach dann die beiden plus die drums des Liedes und die rest instrumental und zu aller letzt dann. auch mit stimme
und alles ist dann zu hören" (full quote in episode.json `originalLayers.decision`). Read as four passes of the
first chorus (song bars 35–42): (1) our chords on an electric guitar + our bass, (2) + the original guitar riff
(song bars 19–26 from 0:34.6, separated, looped), (3) + original drums and the rest of the instrumental (our bass
rests there so the two basses do not double), (4) + original vocals. 4 × 8 bars = 60.9 s is below the 61 s minimum,
so one more bar (song bar 43, C♯m → C♯m11, i.e. the record's own next bar, not invented) is added in which all
original audio fades out; the loop then restarts with our guitar alone. Use NOT cleared; the source is again a
stream conversion; publication is decided at the preview approval.
* Bar grid: the automatic downbeat was 2 beats late (half-bar ambiguity of kick/snare). Corrected in
  crosscheck.json `grid` (new, needs a basis): 10 of 11 vocal phrase entries in the whole song fall on the corrected
  beat 1, and Hooktheory's A → B → F♯ bass changes then land on beat 1 / 2.5 / 4 as transcribed. The full-song grid
  itself was 45 ms late against the separated drums (median of 69 onsets in bars 35–51), so the excerpt and the
  riff block start 45 ms earlier (65.038 s, 34.572 s). Measured result: our strummed guitar sits 4–10 ms after the
  original layers (onset cross-correlation, 0.67–0.74), before the fix it was 50 ms late.
* Electric guitar (`audio/guitar.py`, preset `electric_guitar`): an own plucked-string physical model (extended
  Karplus-Strong, FIR loop filter computed one period at a time, pick-position and pickup combs) with an amp stage
  (asymmetric tanh) and a cabinet filter, chosen over FluidR3_GM's GM guitars for control over tone and strumming;
  no samples, no plugins. Tuning error < 1 cent (measured). It strums the music.json chords in eighths (full
  downstroke on every change, downstrokes on the beat, lighter upstrokes over the top 3 strings off the beat; strings
  an upstroke misses keep ringing), because the original chorus' harmony instruments play on every eighth (onset
  histogram of the separated "other" stem). Same notes and chord times as the video; only articulation is added.
  Tone: roll-off 85 % ≈ 2.5 kHz, between the original chorus synths (2.8 kHz) and darker than the riff (4.0 kHz),
  so the riff stays audible on top.
* Original layers (`audio/overlay.py build_original_layers`, episode.json `originalLayers`): stems from Demucs
  htdemucs_6s run on the whole local song (`scripts/separate_stems.py`, git-ignored `work/stems6/`). "block" layers
  loop a fixed song span from each listed section start (riff); "follow" layers take the section's own bars from
  the song (band = drums + bass + other + piano + guitar, vocals). Joints crossfade over 10 ms (equal power), all
  layers fade over the last 1.9 s. Levels: riff −1 LU against our guitar + bass; band +2 LU against guitar + riff;
  vocals share the band's gain (the record's own balance). Loudness per pass after mastering: −15.9, −14.9, −13.3,
  −12.8 LUFS (a build-up). The audio click heuristic flags one strong snare-like hit of the original drum stem
  (song 1:19.56, masked in the full mix): a recorded hit, not an edit; WARNING stays until heard.
* `layerSections` (episode.json) lets a preset layer play only in some sections (our bass in passes 1–2).
* Rock guitar (owner after preview v1, 2026-12-04: "Mir gefällt der Akkorde-Sound nicht. Das hört sich nicht an wie so
  eine richtige Rockgitarre."): new preset `rock_guitar` replaces `electric_guitar` for this episode. Double-tracked
  (two strums with other humanising seeds, hard left/right, each into its own amp; L/R correlation 0.10, mono check
  PASS), `highgain_amp` (mid-hump booster before two asymmetric tanh stages, 4x oversampled: aliasing 18x lower than
  without), 4x12-style cabinet (low resonance, low-mid dip, presence, 8th-order roll-off at 5.2 kHz), downstrokes
  only with palm-muted off-beats, bridge-pickup string settings. Voices `upper_bass8va`: the chord plus the visible
  bass note an octave up on the low strings (a doubling as in Hooktheory's guitar shapes; no new pitch class; a
  unison with an upper voice is dropped). Our bass now also returns in the fade-out bar, so the loop seam joins
  the pass-1 sound (with the palm-muted last stroke the seam was 18.8 dB quieter before than after; now 4.2 dB,
  PASS). Guitar vs original layers: 0–8 ms.
* Video: creative.json `sceneStarts` puts the scene changes on the pass starts (0:15.2 breakdown, 0:30.5 voice
  leading, 0:45.7 highlight, 1:00.9 loop) and `layerTitles` shows "+ the original guitar riff / drums & band /
  vocals" for 2.6 s where each layer comes in (a larger pill, as large as the band between the safe-zone top and the
  chord name allows; the highlight title waits until it has gone). Comments mode as in Housewife (no options, no
  reveal, the song name never on screen); hook "How many layers until you know the song?".

## QA-method decisions
* A/V sync is measured on the delivered MP4: label region frame differences per chord change
  (two regions, contrast floor 0.25) plus MP4-vs-WAV audio cross-correlation. Global brightness
  changes were too small (≈ 1/255) to be usable.
* `freezedetect` flags slowly scrolling, mostly black frames as frozen; replaced by a
  max-pixel-difference run detector.
* The visual loop seam is judged against the frame differences at normal chord changes (the seam
  is a chord change), not against zero.
* Statuses: PASS / WARNING / FAIL / NOT TESTED; PASS only for checks that actually ran. Human
  visual review, platform upload previews and real-phone playback stay NOT TESTED until done.

## Open items / deviations from the brief
* Reference video (§4) not provided yet → `docs/REFERENCE_ANALYSIS.md` is a prepared template;
  tooling is built and validated on a synthetic clip.
* Demucs unavailable (blocked hosts) – see A11.
* Formats B–F: no storyboard templates yet – see A13.
* Benchmark accuracy is measured on synthetic audio only (upper bound).
* GitHub Actions render workflow written but never run (NOT TESTED).
