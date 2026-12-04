import React from 'react';
import type {NoteEv} from '../types';
import {clamp, easeOutCubic, lerp} from '../engine/time';
import {SvgMusicText} from './MusicText';

export const SNAP_SEC = 0.09; // dot travels to a new pitch in 90 ms, starting AT the onset
export const FLASH_DECAY = 0.24;

/** Travel time to a new pitch; shortened for very short notes. Shared with the voice line. */
export const snapDuration = (n: NoteEv): number => Math.min(SNAP_SEC, 0.45 * (n.end - n.start));

export type DotState = {
  voiceId: string;
  note: NoteEv;
  y: number;
  opacity: number;
  flash: number;
};

/** Sounding note of a voice at time t, with eased snap from the previous pitch and onset flash. */
export const dotState = (voiceNotes: NoteEv[], t: number, yOf: (m: number) => number): DotState | null => {
  let cur: NoteEv | null = null;
  let prev: NoteEv | null = null;
  let lastEnded: NoteEv | null = null;
  for (const n of voiceNotes) {
    if (t >= n.start - 1e-9 && t < n.end - 1e-9) cur = n;
    if (n.end <= t + 1e-9 && (!lastEnded || n.end > lastEnded.end)) lastEnded = n;
  }
  if (cur) {
    for (const n of voiceNotes) if (Math.abs(n.end - cur.start) < 0.03 && n !== cur) prev = n;
    const since = t - cur.start;
    const y1 = yOf(cur.midi);
    const y = prev && prev.midi !== cur.midi ? lerp(yOf(prev.midi), y1, easeOutCubic(since / snapDuration(cur))) : y1;
    // every onset flashes (tied common tones are one long note, so they do not flash)
    const flash = cur.tied ? 0 : Math.exp(-since / FLASH_DECAY) * (cur.velocity / 110);
    const fadeIn = prev ? 1 : clamp(since / 0.05 + 0.5);
    return {voiceId: cur.voiceId, note: cur, y, opacity: fadeIn, flash};
  }
  if (lastEnded && t - lastEnded.end < 0.18) {
    return {voiceId: lastEnded.voiceId, note: lastEnded, y: yOf(lastEnded.midi), opacity: 1 - (t - lastEnded.end) / 0.18, flash: 0};
  }
  return null;
};

export const ActiveNote: React.FC<{x: number; s: DotState; color: string; glow: number}> = ({x, s, color, glow}) => {
  const haloR = 46 * (1 + 0.45 * s.flash) * glow;
  return (
    <g opacity={s.opacity}>
      <circle cx={x} cy={s.y} r={haloR} fill={`url(#halo-${s.voiceId})`} opacity={0.55 + 0.45 * s.flash} />
      <circle cx={x} cy={s.y} r={12.5} fill="none" stroke={color} strokeWidth={2.4} strokeOpacity={0.95} />
      <circle cx={x} cy={s.y} r={7.8} fill={`url(#core-${s.voiceId})`} />
      <circle cx={x - 2.4} cy={s.y - 2.6} r={2.2} fill="#FFFFFF" fillOpacity={0.9} />
    </g>
  );
};

export const NoteLabel: React.FC<{
  x: number;
  y: number;
  dotY: number;
  displaced: boolean;
  text: string;
  interval?: string;
  color: string;
  opacity: number;
}> = ({x, y, dotY, displaced, text, interval, color, opacity}) => (
  <g opacity={opacity}>
    {displaced ? <path d={`M ${x - 22} ${dotY} L ${x - 8} ${y}`} stroke={color} strokeOpacity={0.5} strokeWidth={1.2} fill="none" /> : null}
    <text
      x={x}
      y={y}
      dominantBaseline="central"
      fontFamily="'IBM Plex Mono', 'Noto Music', monospace"
      fontWeight={500}
      fontSize={27}
      fill={color}
    >
      <SvgMusicText text={text} />
      {interval ? (
        <tspan fill="#F5F5F7" fillOpacity={0.5} fontSize={22}>
          {'  '}
          <SvgMusicText text={interval} />
        </tspan>
      ) : null}
    </text>
  </g>
);
