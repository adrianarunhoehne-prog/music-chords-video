// Pitch -> vertical position. Linear in semitones (equal visual distance = equal musical
// interval). If the register between the bass and the upper voices is empty and large, that
// empty band is compressed to a fixed size and marked with an axis break, so the two zones
// keep identical linear scaling inside themselves and the break is never hidden.

export type PitchMapConfig = {
  min: number;
  max: number;
  bassMax: number | null;
  upperMin: number | null;
  top: number;
  bottom: number;
  padSemis?: number;
  breakThreshold?: number; // compress gaps larger than this (semitones)
  breakSize?: number; // compressed size of the gap (semitones)
};

export type PitchMap = {
  y: (midi: number) => number;
  semitonePx: number;
  breakAt: {lo: number; hi: number; y: number} | null;
};

export const makePitchMap = (c: PitchMapConfig): PitchMap => {
  const pad = c.padSemis ?? 2;
  const lo = c.min - pad;
  const hi = c.max + pad;
  const thr = c.breakThreshold ?? 9;
  const size = c.breakSize ?? 5;
  let gapLo = 0;
  let gapHi = 0;
  let removed = 0;
  if (c.bassMax !== null && c.upperMin !== null && c.upperMin - c.bassMax > thr) {
    gapLo = c.bassMax + 2;
    gapHi = c.upperMin - 2;
    removed = Math.max(0, gapHi - gapLo - size);
  }
  const span = hi - lo - removed;
  const semitonePx = (c.bottom - c.top) / span;
  const unit = (midi: number): number => {
    // semitones above `lo` after compression
    if (removed <= 0 || midi <= gapLo) return midi - lo;
    if (midi >= gapHi) return midi - lo - removed;
    const k = (midi - gapLo) / (gapHi - gapLo);
    return gapLo - lo + k * (gapHi - gapLo - removed);
  };
  const y = (midi: number) => c.bottom - unit(midi) * semitonePx;
  return {
    y,
    semitonePx,
    breakAt: removed > 0 ? {lo: gapLo, hi: gapHi, y: y((gapLo + gapHi) / 2)} : null,
  };
};

const NAMES = ['C', 'C♯', 'D', 'E♭', 'E', 'F', 'F♯', 'G', 'A♭', 'A', 'B♭', 'B'];
export const midiName = (m: number): string => `${NAMES[m % 12]}${Math.floor(m / 12) - 1}`;

/** C notes inside the visible range, for the octave reference grid. */
export const octaveLines = (min: number, max: number): number[] => {
  const out: number[] = [];
  for (let m = Math.ceil(min / 12) * 12; m <= max; m += 12) out.push(m);
  return out;
};
