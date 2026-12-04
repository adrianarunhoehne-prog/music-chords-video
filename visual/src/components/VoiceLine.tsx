import React from 'react';
import type {NoteEv} from '../types';
import type {PitchMap} from '../engine/pitch';
import {SvgMusicText} from './MusicText';
import {snapDuration} from './ActiveNote';

export type StageGeo = {
  t: number;
  playheadX: number;
  pps: number;
  xOf: (time: number) => number;
  pm: PitchMap;
  top: number;
  bottom: number;
  tMin: number;
  tMax: number;
};

export type Transition = {x: number; y0: number; y1: number; semis: number; voiceId: string};

/**
 * Builds the SVG path of one voice. Held notes are horizontal. A change of pitch between
 * contiguous notes STARTS exactly at the onset of the new note and is the trace of the active
 * dot: the dot moves with easeOutCubic over snapDuration(), and the connector is the exact
 * cubic Bézier of easeOutCubic (control points at 1/3 and 2/3 of the width, both at the new
 * pitch), so dot and line coincide on every frame. Nothing moves before the sound.
 */
export const voicePath = (notes: NoteEv[], g: StageGeo): {d: string; transitions: Transition[]; onsets: {x: number; y: number}[]} => {
  const vis = notes.filter((n) => n.end > g.tMin - 0.5 && n.start < g.tMax + 0.5).sort((a, b) => a.start - b.start);
  let d = '';
  const transitions: Transition[] = [];
  const onsets: {x: number; y: number}[] = [];
  for (let i = 0; i < vis.length; i++) {
    const n = vis[i];
    const prev = vis[i - 1];
    const next = vis[i + 1];
    const y = g.pm.y(n.midi);
    const x0 = g.xOf(n.start);
    const x1 = g.xOf(n.end);
    const contiguousPrev = prev && Math.abs(n.start - prev.end) < 0.03;
    if (!contiguousPrev) d += `M ${x0.toFixed(2)} ${y.toFixed(2)} `;
    if ((!contiguousPrev || (prev && prev.midi === n.midi)) && !n.tied) onsets.push({x: x0, y});
    const contiguousNext = next && Math.abs(next.start - n.end) < 0.03;
    if (contiguousNext && next.midi !== n.midi) {
      const w = snapDuration(next) * g.pps;
      const y2 = g.pm.y(next.midi);
      d += `L ${x1.toFixed(2)} ${y.toFixed(2)} `;
      d += `C ${(x1 + w / 3).toFixed(2)} ${y2.toFixed(2)}, ${(x1 + (2 * w) / 3).toFixed(2)} ${y2.toFixed(2)}, ${(x1 + w).toFixed(2)} ${y2.toFixed(2)} `;
      transitions.push({x: x1 + w / 2, y0: y, y1: y2, semis: next.midi - n.midi, voiceId: n.voiceId});
    } else {
      d += `L ${x1.toFixed(2)} ${y.toFixed(2)} `;
    }
  }
  return {d, transitions, onsets};
};

export const VoiceLine: React.FC<{d: string; color: string; glow: number; isBass: boolean; onsets: {x: number; y: number}[]}> = ({
  d,
  color,
  glow,
  isBass,
  onsets,
}) => {
  const core = isBass ? 3.2 : 2.6;
  return (
    <g>
      <path d={d} fill="none" stroke={color} strokeOpacity={0.07 * glow} strokeWidth={core * 7} strokeLinecap="round" strokeLinejoin="round" />
      <path d={d} fill="none" stroke={color} strokeOpacity={0.2 * glow} strokeWidth={core * 2.8} strokeLinecap="round" strokeLinejoin="round" />
      <path d={d} fill="none" stroke={color} strokeOpacity={0.95} strokeWidth={core} strokeLinecap="round" strokeLinejoin="round" />
      {onsets.map((o, i) => (
        <circle key={i} cx={o.x} cy={o.y} r={3.6} fill={color} fillOpacity={0.85} />
      ))}
    </g>
  );
};

export const MovementLabels: React.FC<{transitions: Transition[]; colorOf: (id: string) => string}> = ({transitions, colorOf}) => (
  <g fontFamily="'IBM Plex Mono', 'Noto Music', monospace" fontSize={20} fontWeight={500}>
    {transitions.map((tr, i) => {
      const up = tr.semis > 0;
      const label = `${up ? '+' : '−'}${Math.abs(tr.semis)}`;
      return (
        // centred on the glide, above an upward / below a downward move: never on the note label
        <text key={i} x={tr.x} y={up ? Math.min(tr.y0, tr.y1) - 22 : Math.max(tr.y0, tr.y1) + 34} textAnchor="middle" fill={colorOf(tr.voiceId)} fillOpacity={0.9}>
          <SvgMusicText text={label} />
        </text>
      );
    })}
  </g>
);

export const CommonToneMarkers: React.FC<{marks: {x: number; y: number; color: string}[]}> = ({marks}) => (
  <g>
    {marks.map((m, i) => (
      <g key={i}>
        <circle cx={m.x} cy={m.y} r={12} fill="none" stroke={m.color} strokeOpacity={0.85} strokeWidth={1.6} />
        <circle cx={m.x} cy={m.y} r={18} fill="none" stroke={m.color} strokeOpacity={0.25} strokeWidth={1} />
      </g>
    ))}
  </g>
);
