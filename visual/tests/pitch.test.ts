import {describe, expect, it} from 'vitest';
import {makePitchMap, midiName} from '../src/engine/pitch';
import {layoutLabels} from '../src/engine/labels';

describe('pitch map', () => {
  const pm = makePitchMap({min: 36, max: 76, bassMax: 48, upperMin: 55, top: 600, bottom: 1200});
  it('is strictly monotonic: higher pitch = higher on screen (smaller y)', () => {
    for (let m = 36; m < 76; m++) expect(pm.y(m + 1)).toBeLessThan(pm.y(m));
  });
  it('keeps every note inside the stage', () => {
    for (let m = 36; m <= 76; m++) {
      expect(pm.y(m)).toBeGreaterThanOrEqual(600);
      expect(pm.y(m)).toBeLessThanOrEqual(1200);
    }
  });
  it('names MIDI notes with C4 = 60', () => {
    expect(midiName(60)).toBe('C4');
  });
});

describe('note label layout', () => {
  it('keeps order and a minimum gap, and flags displaced labels', () => {
    const out = layoutLabels([{id: 'a', y: 500}, {id: 'b', y: 505}, {id: 'c', y: 700}], 30, 400, 900);
    const ys = out.map((o) => o.y);
    expect(ys[1] - ys[0]).toBeGreaterThanOrEqual(30 - 1e-6);
    expect(out.find((o) => o.id === 'c')!.displaced).toBe(false);
    expect(out.some((o) => o.displaced)).toBe(true);
  });
});
