import {describe, expect, it} from 'vitest';
import {activeChordIndex, firstFrameAtOrAfter, frameToTime, TIME_EPS} from '../src/engine/time';
import type {ChordEv} from '../src/types';

const chord = (start: number, end: number): ChordEv => ({start, end} as unknown as ChordEv);

describe('time model', () => {
  it('shows an event stored with 6 decimals on its exact frame', () => {
    // 20/3 s = frame 200 @30 fps / frame 400 @60 fps, stored as 6.666667
    expect(firstFrameAtOrAfter(6.666667, 30)).toBe(200);
    expect(firstFrameAtOrAfter(6.666667, 60)).toBe(400);
    const chords = [chord(0, 6.666667), chord(6.666667, 10)];
    expect(activeChordIndex(chords, frameToTime(200, 30))).toBe(1);
    expect(activeChordIndex(chords, frameToTime(199, 30))).toBe(0);
  });

  it('never shows an event early and lags at most one frame', () => {
    for (const fps of [30, 60]) {
      for (let i = 0; i < 400; i++) {
        const t = i * 0.0137;
        const f = firstFrameAtOrAfter(t, fps);
        expect(f / fps - t).toBeGreaterThanOrEqual(-TIME_EPS);
        expect(f / fps - t).toBeLessThan(1 / fps + 1e-9);
      }
    }
  });
});
