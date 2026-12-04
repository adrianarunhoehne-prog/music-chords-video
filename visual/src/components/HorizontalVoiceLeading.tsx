import React, {useMemo} from 'react';
import type {ChordEv, Manifest, NoteEv, Overlays} from '../types';
import {layoutLabels} from '../engine/labels';
import type {Layout} from '../engine/layout';
import {REF_W, safeBox} from '../engine/layout';
import {makePitchMap, midiName, octaveLines} from '../engine/pitch';
import {activeChordIndex, displayChords, displayNotes, displayTimes} from '../engine/time';
import {ActiveNote, dotState, NoteLabel} from './ActiveNote';
import {SvgMusicText} from './MusicText';
import {CommonToneMarkers, MovementLabels, StageGeo, VoiceLine, voicePath} from './VoiceLine';

export const BASE_PPS = 150; // pixels per second at zoom 1

/**
 * Horizontal Voice Leading Visualization: time runs right -> left past a fixed playhead,
 * vertical position = pitch (linear in semitones), one line and one colour per voice.
 */
/** Fade levels (0–1) of the stage's own overlays; they cross-fade like every other overlay. */
export type StageLevels = {timeline: number; commonTones: number; movement: number};

export const HorizontalVoiceLeading: React.FC<{m: Manifest; t: number; layout: Layout; overlays: Overlays; noteLabelOpacity: number; levels: StageLevels}> = ({
  m,
  t,
  layout,
  overlays,
  noteLabelOpacity,
  levels,
}) => {
  const safe = safeBox(m.safeZone);
  const notes = useMemo(() => displayNotes(m), [m]);
  const chords = useMemo(() => displayChords(m), [m]);
  const bars = useMemo(() => displayTimes(m.music.bars, m), [m]);
  const beats = useMemo(() => displayTimes(m.music.beats, m), [m]);
  const byVoice = useMemo(() => {
    const map: Record<string, NoteEv[]> = {};
    for (const v of m.music.voices) map[v.id] = notes.filter((n) => n.voiceId === v.id).sort((a, b) => a.start - b.start);
    return map;
  }, [m, notes]);

  const playheadX = safe.left + 0.4 * safe.width;
  const pps = BASE_PPS * layout.zoom;
  const xOf = (time: number) => playheadX + (time - t) * pps;
  const top = layout.stageTop;
  const bottom = layout.stageBottom;
  const pr = m.music.pitchRange;
  // zoom also widens the vertical scale around the centre of the stage
  const cy = (top + bottom) / 2;
  const half = ((bottom - top) / 2) * (1 + (layout.zoom - 1) * 0.35);
  const pm = makePitchMap({min: pr.min, max: pr.max, bassMax: pr.bassMax, upperMin: pr.upperMin, top: cy - half, bottom: cy + half});
  const g: StageGeo = {t, playheadX, pps, xOf, pm, top, bottom, tMin: t - playheadX / pps, tMax: t + (REF_W - playheadX) / pps};
  const colorOf = (id: string) => m.music.voices.find((v) => v.id === id)?.color ?? '#fff';
  const glow = m.palette.glow;

  const paths = m.music.voices.map((v) => ({v, ...voicePath(byVoice[v.id], g)}));
  const dots = m.music.voices
    .map((v) => ({v, s: dotState(byVoice[v.id], t, pm.y)}))
    .filter((d): d is {v: (typeof d)['v']; s: NonNullable<(typeof d)['s']>} => d.s !== null);
  const labelX = playheadX + 34;
  const labels = layoutLabels(
    dots.map((d) => ({id: d.v.id, y: d.s.y})),
    31,
    top - 10,
    bottom + 10,
  );

  // common tones: notes held across a chord boundary
  const commonMarks: {x: number; y: number; color: string}[] = [];
  if (levels.commonTones > 0.001) {
    for (const c of chords) {
      if (c.start < g.tMin - 0.2 || c.start > g.tMax + 0.2) continue;
      for (const n of notes) {
        if (n.start < c.start - 0.02 && n.end > c.start + 0.02) commonMarks.push({x: xOf(c.start), y: pm.y(n.midi), color: colorOf(n.voiceId)});
      }
    }
  }
  const curIdx = activeChordIndex(chords, t);

  // past / present / future: one opacity gradient across the stage
  const stops = [
    {o: 0, a: 0},
    {o: (safe.left + 30) / REF_W, a: 0.16},
    {o: (playheadX - 60) / REF_W, a: 0.55},
    {o: playheadX / REF_W, a: 1},
    {o: (playheadX + 70) / REF_W, a: 0.62},
    {o: 1, a: 0.3},
  ];

  return (
    <g>
      <defs>
        <linearGradient id="timeFade" x1="0" y1="0" x2={REF_W} y2="0" gradientUnits="userSpaceOnUse">
          {stops.map((s, i) => (
            <stop key={i} offset={s.o} stopColor="#fff" stopOpacity={s.a} />
          ))}
        </linearGradient>
        <mask id="timeMask" maskUnits="userSpaceOnUse" x={0} y={0} width={REF_W} height={1920}>
          <rect x={0} y={0} width={REF_W} height={1920} fill="url(#timeFade)" />
        </mask>
        <linearGradient id="playheadGrad" x1="0" y1={top - 40} x2="0" y2={bottom + 20} gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#fff" stopOpacity={0} />
          <stop offset="0.5" stopColor="#fff" stopOpacity={0.32} />
          <stop offset="1" stopColor="#fff" stopOpacity={0} />
        </linearGradient>
        <linearGradient id="playheadGlow" x1={playheadX - 40} y1="0" x2={playheadX + 40} y2="0" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#fff" stopOpacity={0} />
          <stop offset="0.5" stopColor="#fff" stopOpacity={0.045} />
          <stop offset="1" stopColor="#fff" stopOpacity={0} />
        </linearGradient>
        {m.music.voices.map((v) => (
          <React.Fragment key={v.id}>
            <radialGradient id={`halo-${v.id}`}>
              <stop offset="0" stopColor={v.color} stopOpacity={0.85} />
              <stop offset="0.3" stopColor={v.color} stopOpacity={0.32} />
              <stop offset="0.65" stopColor={v.color} stopOpacity={0.08} />
              <stop offset="1" stopColor={v.color} stopOpacity={0} />
            </radialGradient>
            <radialGradient id={`core-${v.id}`} cx="0.4" cy="0.38" r="0.7">
              <stop offset="0" stopColor="#FFFFFF" />
              <stop offset="0.55" stopColor="#FFFFFF" stopOpacity={0.92} />
              <stop offset="1" stopColor={v.color} />
            </radialGradient>
          </React.Fragment>
        ))}
      </defs>

      {/* octave reference grid (static: gives depth against the scrolling layers) */}
      <g>
        {octaveLines(pr.min - 2, pr.max + 2).map((midi) => {
          const y = pm.y(midi);
          if (y < top - 20 || y > bottom + 20) return null;
          // no grid line inside the compressed gap: the scale is not linear there, and the
          // label would sit on the axis-break mark
          if (pm.breakAt && midi > pm.breakAt.lo && midi < pm.breakAt.hi) return null;
          return (
            <g key={midi}>
              <line x1={safe.left + 52} x2={REF_W} y1={y} y2={y} stroke="#fff" strokeOpacity={0.055} strokeWidth={1} />
              <text x={safe.left} y={y} dominantBaseline="central" fontFamily="'IBM Plex Mono', monospace" fontSize={18} fill="#fff" fillOpacity={0.3}>
                <SvgMusicText text={midiName(midi)} />
              </text>
            </g>
          );
        })}
        {pm.breakAt ? (
          <g stroke="#fff" strokeOpacity={0.22} strokeWidth={1.2}>
            <line x1={safe.left + 4} x2={safe.left + 16} y1={pm.breakAt.y + 5} y2={pm.breakAt.y - 3} />
            <line x1={safe.left + 12} x2={safe.left + 24} y1={pm.breakAt.y + 5} y2={pm.breakAt.y - 3} />
            <line x1={safe.left + 52} x2={REF_W} y1={pm.breakAt.y} y2={pm.breakAt.y} strokeOpacity={0.05} strokeDasharray="4 10" />
          </g>
        ) : null}
      </g>

      {/* scrolling time layers */}
      <g mask="url(#timeMask)">
        {bars.map((b, i) => {
          const x = xOf(b);
          if (x < -10 || x > REF_W + 10) return null;
          return <line key={`bar${i}`} x1={x} x2={x} y1={top - 24} y2={bottom + 12} stroke="#fff" strokeOpacity={0.06} strokeWidth={1} />;
        })}
        {beats.map((b, i) => {
          const x = xOf(b);
          if (x < -10 || x > REF_W + 10) return null;
          return <line key={`beat${i}`} x1={x} x2={x} y1={bottom + 6} y2={bottom + 16} stroke="#fff" strokeOpacity={0.22} strokeWidth={1.4} />;
        })}
        {levels.timeline > 0.001 ? (
          <g opacity={levels.timeline}>
          {chords.map((c: ChordEv, i) => {
              const x = xOf(c.start);
              if (x < -200 || x > REF_W + 10) return null;
              return (
                <g key={`ct${i}`}>
                  <line x1={x} x2={x} y1={top - 50} y2={top - 22} stroke="#fff" strokeOpacity={0.45} strokeWidth={1.4} />
                  <text x={x + 10} y={top - 38} dominantBaseline="central" fontFamily="Inter, 'Noto Music', sans-serif" fontWeight={600} fontSize={28} fill="#F5F5F7" fillOpacity={i === curIdx ? 1 : 0.7}>
                    <SvgMusicText text={c.display} />
                  </text>
                </g>
              );
            })}
          </g>
        ) : null}
        {paths.map((p) => (
          <VoiceLine key={p.v.id} d={p.d} color={p.v.color} glow={glow} isBass={p.v.role === 'bass'} onsets={p.onsets} />
        ))}
        {levels.commonTones > 0.001 ? <g opacity={levels.commonTones}><CommonToneMarkers marks={commonMarks} /></g> : null}
        {levels.movement > 0.001 ? <g opacity={levels.movement}><MovementLabels transitions={paths.flatMap((p) => p.transitions)} colorOf={colorOf} /></g> : null}
      </g>

      {/* playhead */}
      <rect x={playheadX - 40} y={top - 40} width={80} height={bottom - top + 60} fill="url(#playheadGlow)" />
      <line x1={playheadX} x2={playheadX} y1={top - 40} y2={bottom + 20} stroke="url(#playheadGrad)" strokeWidth={1.6} />

      {/* sounding notes */}
      {dots.map((d) => (
        <ActiveNote key={d.v.id} x={playheadX} s={d.s} color={d.v.color} glow={glow} />
      ))}
      {noteLabelOpacity > 0.001
        ? labels.map((l) => {
            const d = dots.find((x) => x.v.id === l.id)!;
            return (
              <NoteLabel
                key={l.id}
                x={labelX}
                y={l.y}
                dotY={l.dotY}
                displaced={l.displaced}
                text={d.s.note.display}
                interval={overlays.intervalRoles ? d.s.note.interval : undefined}
                color={d.v.color}
                opacity={noteLabelOpacity * d.s.opacity}
              />
            );
          })
        : null}
    </g>
  );
};
