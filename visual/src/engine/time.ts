// Time model. The audio sample timeline is the master clock: frame f shows the musical
// state at t = f / fps. A chord or note becomes visible on the first frame whose time is
// >= its start (never early), so the maximum visual lag is one frame (1/fps).
//
// TIME_EPS: music.json stores times with 6 decimals, so an event authored exactly on a frame
// (e.g. 20/3 s = frame 200 at 30 fps) is stored as 6.666667 s, 0.3 µs after the frame. The
// audio renders it at sample round(t * sr), i.e. on time. Without a tolerance the picture would
// show it one frame late. 0.1 ms is far above the storage rounding (≤ 0.5 µs) and far below
// one frame (≥ 16.7 ms), and it is mirrored in engine/lbe/qa (TIME_EPS).
import type {ChordEv, Manifest, NoteEv, Scene} from '../types';

export const TIME_EPS = 1e-4;

export const frameToTime = (frame: number, fps: number): number => frame / fps + TIME_EPS;

/** First frame on which an event starting at `t` is shown. */
export const firstFrameAtOrAfter = (t: number, fps: number): number => Math.max(0, Math.ceil((t - TIME_EPS) * fps));

export const clamp = (x: number, a = 0, b = 1): number => Math.min(b, Math.max(a, x));
export const easeOutCubic = (x: number): number => 1 - Math.pow(1 - clamp(x), 3);
export const easeInOutCubic = (x: number): number => {
  const v = clamp(x);
  return v < 0.5 ? 4 * v * v * v : 1 - Math.pow(-2 * v + 2, 3) / 2;
};
export const lerp = (a: number, b: number, k: number): number => a + (b - a) * k;

export const activeChordIndex = (chords: ChordEv[], t: number): number => {
  for (let i = 0; i < chords.length; i++) {
    if (t >= chords[i].start - 1e-9 && t < chords[i].end - 1e-9) return i;
  }
  return t <= 0 ? 0 : chords.length - 1;
};

export const activeScene = (scenes: Scene[], t: number): {scene: Scene; index: number} => {
  for (let i = 0; i < scenes.length; i++) {
    if (t >= scenes[i].start - 1e-9 && t < scenes[i].end - 1e-9) return {scene: scenes[i], index: i};
  }
  return {scene: scenes[scenes.length - 1], index: scenes.length - 1};
};

/**
 * Seamless loop: with a cyclic timeline the notes are mirrored one loop length before and
 * after, so the first frame continues the last frame (past lines on the left at t=0 are the
 * end of the loop) and the end shows the beginning approaching on the right.
 */
export const displayNotes = (m: Manifest): NoteEv[] => {
  if (!m.loop) return m.music.notes;
  const d = m.durationSec;
  const shifted = (k: number) => m.music.notes.map((n) => ({...n, id: `${n.id}@${k}`, start: n.start + k * d, end: n.end + k * d}));
  return [...shifted(-1), ...m.music.notes, ...shifted(1)];
};

export const displayChords = (m: Manifest): ChordEv[] => {
  if (!m.loop) return m.music.chords;
  const d = m.durationSec;
  const shifted = (k: number) => m.music.chords.map((c) => ({...c, id: `${c.id}@${k}`, start: c.start + k * d, end: c.end + k * d}));
  return [...shifted(-1), ...m.music.chords, ...shifted(1)];
};

export const displayTimes = (times: number[], m: Manifest): number[] => {
  if (!m.loop) return times;
  const d = m.durationSec;
  return [...times.map((x) => x - d), ...times, ...times.map((x) => x + d)];
};
