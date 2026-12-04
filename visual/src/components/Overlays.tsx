import React from 'react';
import type {ChordEv, Manifest, Quiz, SceneText} from '../types';
import {clamp, easeOutCubic} from '../engine/time';
import {safeBox} from '../engine/layout';
import {MusicText} from './MusicText';

const INTER = "Inter, 'Noto Music', sans-serif";
const MONO = "'IBM Plex Mono', 'Noto Music', monospace";
const TEXT = '#F5F5F7';

/** Big chord name + function line + bass indicator. New chords appear on their onset frame. */
export const ChordLabel: React.FC<{m: Manifest; chords: ChordEv[]; idx: number; t: number; y: number; scale: number; showRoman: boolean}> = ({
  m,
  chords,
  idx,
  t,
  y,
  scale,
  showRoman,
}) => {
  const safe = safeBox(m.safeZone);
  const cur = chords[idx];
  const prev = idx > 0 ? chords[idx - 1] : null;
  const since = t - cur.start;
  const k = easeOutCubic(since / 0.16);
  const ghost = prev && since < 0.1 ? (1 - since / 0.1) ** 2 : 0;
  const size = 150 * scale;
  return (
    <div style={{position: 'absolute', left: safe.left, width: safe.width, top: y, height: size * 1.9, textAlign: 'center'}}>
      {ghost > 0 && prev ? (
        <div style={{position: 'absolute', width: '100%', top: -30 * (1 - ghost), opacity: 0.28 * ghost, filter: `blur(${(1 - ghost) * 6}px)`, fontFamily: INTER, fontWeight: 700, fontSize: size, letterSpacing: '-0.03em', color: TEXT, lineHeight: 1}}>
          <MusicText text={prev.display} />
        </div>
      ) : null}
      <div style={{position: 'absolute', width: '100%', top: 14 * (1 - k), opacity: 0.55 + 0.45 * k, fontFamily: INTER, fontWeight: 700, fontSize: size, letterSpacing: '-0.03em', color: TEXT, lineHeight: 1, textShadow: `0 0 ${40 * scale}px rgba(255,255,255,0.18)`}}>
        <MusicText text={cur.display} accScale={1.12} />
      </div>
      {showRoman ? (
        <div style={{position: 'absolute', width: '100%', top: size * 1.12, fontFamily: MONO, fontWeight: 500, fontSize: 27, letterSpacing: '0.08em', color: cur.functionAccent ? m.palette.accent : 'rgba(245,245,247,0.62)', opacity: 0.55 + 0.45 * k}}>
          {/* The Roman numeral keeps its letter case (i7 = minor, I7 = major); only the words after it are capitals. */}
          <MusicText text={cur.functionLine.split(' · ')[0]} />
          {cur.functionLine.includes(' · ') ? (
            <span style={{textTransform: 'uppercase'}}>
              {' · '}
              <MusicText text={cur.functionLine.split(' · ').slice(1).join(' · ')} />
            </span>
          ) : null}
          {cur.isSlash ? (
            <span style={{marginLeft: 18, padding: '3px 12px', border: '1px solid rgba(255,255,255,0.22)', borderRadius: 999, color: m.music.voices[0]?.color ?? TEXT}}>
              BASS <MusicText text={cur.bassDisplay} />
            </span>
          ) : null}
        </div>
      ) : null}
    </div>
  );
};

export const HookText: React.FC<{m: Manifest; text: string; opacity: number; question?: string; difficulty?: string; questionOpacity?: number}> = ({
  m,
  text,
  opacity,
  question,
  difficulty,
  questionOpacity = 0,
}) => {
  const safe = safeBox(m.safeZone);
  return (
    <div style={{position: 'absolute', left: safe.left, width: safe.width, top: safe.top + 58, textAlign: 'center', opacity}}>
      <div style={{fontFamily: INTER, fontWeight: 700, fontSize: 64, letterSpacing: '-0.025em', lineHeight: 1.08, color: TEXT, textWrap: 'balance'} as React.CSSProperties}>{text}</div>
      {question ? (
        <div style={{marginTop: 22, opacity: questionOpacity, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 16}}>
          <span style={{fontFamily: INTER, fontWeight: 500, fontSize: 36, color: 'rgba(245,245,247,0.72)'}}>{question}</span>
          {difficulty ? <DifficultyIndicator level={difficulty} /> : null}
        </div>
      ) : null}
    </div>
  );
};

export const DifficultyIndicator: React.FC<{level: string}> = ({level}) => {
  const n = level === 'easy' ? 1 : level === 'medium' ? 2 : 3;
  return (
    <span style={{display: 'inline-flex', alignItems: 'center', gap: 8, padding: '6px 14px', borderRadius: 999, border: '1px solid rgba(255,255,255,0.18)', fontFamily: MONO, fontSize: 20, letterSpacing: '0.1em', color: 'rgba(245,245,247,0.7)', textTransform: 'uppercase'}}>
      {[0, 1, 2].map((i) => (
        <span key={i} style={{width: 8, height: 8, borderRadius: 4, background: i < n ? '#F5F5F7' : 'rgba(255,255,255,0.2)'}} />
      ))}
      {level}
    </span>
  );
};

export const AnswerOption: React.FC<{label: string; text: string; state: 'neutral' | 'correct' | 'dim'; enter: number; glowColor: string}> = ({
  label,
  text,
  state,
  enter,
  glowColor,
}) => {
  const correct = state === 'correct';
  return (
    <div
      style={{
        height: 86,
        borderRadius: 24,
        display: 'flex',
        alignItems: 'center',
        gap: 22,
        padding: '0 26px',
        background: correct ? 'rgba(255,255,255,0.14)' : 'rgba(255,255,255,0.055)',
        border: `1.5px solid ${correct ? 'rgba(255,255,255,0.85)' : 'rgba(255,255,255,0.12)'}`,
        boxShadow: correct ? `0 0 46px ${glowColor}55, inset 0 1px 0 rgba(255,255,255,0.25)` : 'inset 0 1px 0 rgba(255,255,255,0.08)',
        opacity: (state === 'dim' ? 0.32 : 1) * enter,
        transform: `translateY(${(1 - enter) * 26}px)`,
      }}
    >
      <span style={{width: 46, height: 46, borderRadius: 23, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: INTER, fontWeight: 700, fontSize: 24, color: correct ? '#000' : TEXT, background: correct ? '#F5F5F7' : 'rgba(255,255,255,0.1)'}}>
        {correct ? '✓' : label}
      </span>
      <span style={{fontFamily: INTER, fontWeight: 600, fontSize: 38, letterSpacing: '-0.01em', color: TEXT}}>{text}</span>
    </div>
  );
};

/** Beat-synced countdown ring: one segment per beat, number = beats remaining. */
export const CircularCountdown: React.FC<{t: number; start: number; end: number; beats: number[]; opacity: number; accent: string}> = ({
  t,
  start,
  end,
  beats,
  opacity,
  accent,
}) => {
  const segs = beats.filter((b) => b >= start - 1e-6 && b < end - 1e-6);
  const n = Math.max(1, segs.length);
  const done = segs.filter((b) => t >= b - 1e-9).length; // beats already sounded
  const remaining = Math.max(1, n - done + 1);
  const r = 40;
  const c = 2 * Math.PI * r;
  const gap = 10;
  const segLen = c / n - gap;
  const progress = clamp((t - start) / (end - start));
  return (
    <div style={{width: 112, height: 112, position: 'relative', opacity}}>
      <svg width={112} height={112} viewBox="0 0 112 112" style={{position: 'absolute', transform: 'rotate(-90deg)'}}>
        {Array.from({length: n}).map((_, i) => (
          <circle
            key={i}
            cx={56}
            cy={56}
            r={r}
            fill="none"
            stroke={i < done ? accent : 'rgba(255,255,255,0.16)'}
            strokeWidth={6}
            strokeLinecap="round"
            strokeDasharray={`${segLen} ${c - segLen}`}
            strokeDashoffset={-(i * (c / n) + gap / 2)}
          />
        ))}
        <circle cx={56} cy={56} r={r + 12} fill="none" stroke="rgba(255,255,255,0.08)" strokeWidth={1} strokeDasharray={`${progress * 2 * Math.PI * (r + 12)} 999`} />
      </svg>
      <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: INTER, fontWeight: 600, fontSize: 38, color: TEXT}}>
        {remaining}
      </div>
    </div>
  );
};

export const QuizOverlay: React.FC<{m: Manifest; quiz: Quiz; t: number; fps: number; y: number; visible: number; quizStart: number}> = ({
  m,
  quiz,
  t,
  y,
  visible,
  quizStart,
}) => {
  const safe = safeBox(m.safeZone);
  const revealed = quiz.revealAt !== null && t >= quiz.revealAt - 1e-9;
  const revealK = revealed && quiz.revealAt !== null ? easeOutCubic((t - quiz.revealAt) / 0.35) : 0;
  return (
    <div style={{position: 'absolute', left: safe.left, width: safe.width, top: y, opacity: visible}}>
      <div style={{display: 'flex', flexDirection: 'column', gap: 14}}>
        {quiz.options.map((o, i) => {
          const enter = easeOutCubic((t - quizStart - 0.12 - i * 0.15) / 0.45);
          const state = !revealed ? 'neutral' : o.correct ? 'correct' : 'dim';
          return (
            <div key={o.label} style={{opacity: state === 'dim' ? 1 - 0.0 * revealK : 1}}>
              <AnswerOption label={o.label} text={o.text} state={state} enter={enter} glowColor={m.palette.accent} />
            </div>
          );
        })}
      </div>
    </div>
  );
};

export const RevealTitle: React.FC<{m: Manifest; title: string; subtitle: string; k: number}> = ({m, title, subtitle, k}) => {
  const safe = safeBox(m.safeZone);
  return (
    <div style={{position: 'absolute', left: safe.left, width: safe.width, top: safe.top + 58, textAlign: 'center', opacity: k, transform: `translateY(${(1 - k) * 16}px)`}}>
      <div style={{fontFamily: INTER, fontWeight: 700, fontSize: 70, letterSpacing: '-0.025em', color: TEXT, lineHeight: 1.05}}>{title}</div>
      <div style={{marginTop: 14, fontFamily: MONO, fontSize: 24, letterSpacing: '0.08em', textTransform: 'uppercase', color: 'rgba(245,245,247,0.6)'}}>{subtitle}</div>
    </div>
  );
};

/** Captions: one at a time, fade 0.2 s, never before their musical event. */
export const MusicalExplanation: React.FC<{m: Manifest; texts: SceneText[]; t: number; y: number; notBefore?: number}> = ({m, texts, t, y, notBefore = -Infinity}) => {
  const safe = safeBox(m.safeZone);
  const cur = texts.find((x) => t >= x.start - 1e-9 && t < x.end - 1e-9);
  if (!cur) return null;
  const k = Math.min(easeOutCubic((t - Math.max(cur.start, notBefore)) / 0.22), clamp((cur.end - t) / 0.18));
  if (k <= 0) return null;
  return (
    <div style={{position: 'absolute', left: safe.left + 8, width: safe.width - 16, top: y, opacity: k, transform: `translateY(${(1 - k) * 10}px)`, fontFamily: INTER, fontWeight: 500, fontSize: 40, lineHeight: 1.26, letterSpacing: '-0.005em', color: 'rgba(245,245,247,0.78)', textAlign: 'center'}}>
      <MusicText text={cur.text} boldColor="#FFFFFF" />
    </div>
  );
};

export const KeyBpmDisplay: React.FC<{m: Manifest; opacity: number}> = ({m, opacity}) => {
  const safe = safeBox(m.safeZone);
  return (
    <div style={{position: 'absolute', left: safe.left, top: safe.top + 4, opacity, fontFamily: MONO, fontWeight: 500, fontSize: 22, letterSpacing: '0.1em', textTransform: 'uppercase', color: 'rgba(245,245,247,0.55)'}}>
      <MusicText text={m.music.keyDisplay} /> <span style={{opacity: 0.4}}>·</span> {Math.round(m.music.bpm)} BPM
    </div>
  );
};

// uppercase=false for text that contains Roman numerals (VI – i – VII): capitals would erase their case.
// size 'large': a layer title (a new part of the music comes in) – as large as the band between the
// safe-zone top and the big chord name allows (~50 px high).
export const Pill: React.FC<{text: string; color: string; x: 'left' | 'center' | 'right'; y: number; m: Manifest; opacity?: number; uppercase?: boolean; size?: 'normal' | 'large'}> = ({text, color, x, y, m, opacity = 1, uppercase = true, size = 'normal'}) => {
  const safe = safeBox(m.safeZone);
  const style: React.CSSProperties = {position: 'absolute', top: y, opacity, display: 'flex', justifyContent: x === 'center' ? 'center' : x === 'left' ? 'flex-start' : 'flex-end', left: safe.left, width: safe.width};
  const large = size === 'large';
  return (
    <div style={style}>
      <span style={{padding: large ? '7px 22px' : '7px 16px', borderRadius: 999, border: `${large ? 2 : 1}px solid ${color}${large ? 'CC' : '88'}`, color: large ? '#F5F5F7' : color, fontFamily: MONO, fontWeight: large ? 700 : 500, fontSize: large ? 28 : 20, lineHeight: large ? 1.2 : undefined, letterSpacing: uppercase ? '0.12em' : '0.04em', textTransform: uppercase ? 'uppercase' : 'none', background: `${color}${large ? '33' : '14'}`, boxShadow: large ? `0 0 24px ${color}40` : undefined}}>
        <MusicText text={text} />
      </span>
    </div>
  );
};
