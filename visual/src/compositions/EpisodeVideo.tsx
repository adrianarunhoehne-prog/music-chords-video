import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, useCurrentFrame} from 'remotion';
import type {Manifest, Overlays, Scene} from '../types';
import {AtmosphereLayer} from '../components/AtmosphereLayer';
import {BrandWatermark} from '../components/Brand';
import {BASE_PPS, HorizontalVoiceLeading} from '../components/HorizontalVoiceLeading';
import {ChordLabel, CircularCountdown, HookText, KeyBpmDisplay, MusicalExplanation, Pill, QuizOverlay, RevealTitle} from '../components/Overlays';
import {layoutAt, REF_H, REF_W, safeBox} from '../engine/layout';
import {activeChordIndex, activeScene, easeInOutCubic, easeOutCubic, frameToTime} from '../engine/time';

const FADE_SEC = 0.4;
/** Outgoing overlays leave faster than incoming ones arrive, so two text blocks never sit on
 * top of each other at a scene change (found in the contact-sheet review: quiz options and
 * the first caption overlapped for ~0.3 s). */
export const FADE_OUT_SEC = 0.25;
/** When the layout morphs, incoming overlays wait until the stage has mostly arrived, so new
 * small text never slides through the moving chord label: out → move → in. */
export const MORPH_IN_DELAY_SEC = 0.3;

/** Opacity of an overlay flag at time t, cross-fading at scene boundaries. */
const overlayLevel = (scenes: Scene[], t: number, key: keyof Overlays): number => {
  const {scene, index} = activeScene(scenes, t);
  const cur = scene.overlays[key] ? 1 : 0;
  if (index === 0) return cur;
  const before = scenes[index - 1];
  const prev = before.overlays[key] ? 1 : 0;
  const dt = t - scene.start;
  const k = cur < prev
    ? easeInOutCubic(dt / FADE_OUT_SEC)
    : easeInOutCubic((dt - (before.layout !== scene.layout ? MORPH_IN_DELAY_SEC : 0)) / FADE_SEC);
  return prev + (cur - prev) * k;
};

const useFonts = () => {
  const [handle] = useState(() => delayRender('fonts'));
  useEffect(() => {
    const faces = ['700 100px Inter', '600 40px Inter', '500 40px Inter', '500 27px "IBM Plex Mono"', '400 30px "Noto Music"'];
    Promise.all(faces.map((f) => document.fonts.load(f, 'Ab♭♯09')))
      .then(() => document.fonts.ready)
      .then(() => continueRender(handle))
      .catch(() => continueRender(handle));
  }, [handle]);
};

export const EpisodeVideo: React.FC<{manifest: Manifest}> = ({manifest: m}) => {
  useFonts();
  const frame = useCurrentFrame();
  const t = frameToTime(frame, m.fps);
  const safe = safeBox(m.safeZone);
  const layout = layoutAt(m, t);
  const {scene, index: sceneIdx} = activeScene(m.scenes, t);
  const ov = (k: keyof Overlays) => overlayLevel(m.scenes, t, k);
  const chordIdx = activeChordIndex(m.music.chords, t);
  const firstQuiz = useMemo(() => m.scenes.find((s) => s.overlays.quiz), [m]);
  const hookTextStr = m.scenes[0].texts.find((x) => x.role === 'hook')?.text ?? '';
  const captions = scene.texts.filter((x) => x.role === 'caption');
  // A scene can hold several titles in turn (e.g. a short layer title, then the highlight title):
  // the active one fades in over 0.4 s and, if it ends before the scene, fades out over 0.4 s.
  const title = scene.texts.find((x) => x.role === 'title' && t >= x.start - 1e-6 && t < x.end);
  const badge = scene.texts.find((x) => x.role === 'badge' && t >= x.start && t < x.end);
  const titleK = title
    ? Math.min(easeOutCubic((t - title.start) / 0.4),
        title.end < scene.end - 1e-3 ? 1 - easeInOutCubic((t - (title.end - 0.4)) / 0.4) : 1)
    : 0;
  // The reveal title lives in the reveal scene and fades out over FADE_OUT_SEC after it
  // (it used to vanish in one frame).
  const revealScene = m.scenes.find((s) => s.type === 'reveal');
  const revealT = revealScene?.texts.find((x) => x.role === 'revealTitle');
  const revealS = revealScene?.texts.find((x) => x.role === 'revealSubtitle');
  const revealK = revealScene
    ? Math.min(easeOutCubic((t - revealScene.start - 0.35) / 0.45), 1 - easeInOutCubic((t - revealScene.end) / FADE_OUT_SEC))
    : 0;
  const scale = m.width / REF_W;
  // A caption shares the lower area with the quiz options: it waits until they have faded out.
  const prevScene = sceneIdx > 0 ? m.scenes[sceneIdx - 1] : undefined;
  const captionNotBefore = prevScene?.overlays.quiz && !scene.overlays.quiz ? scene.start + FADE_OUT_SEC : -Infinity;

  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <div style={{position: 'absolute', width: REF_W, height: REF_H, transform: `scale(${scale})`, transformOrigin: 'top left'}}>
        <AtmosphereLayer t={t} accent={m.palette.accent} stageCenterY={(layout.stageTop + layout.stageBottom) / 2} pps={BASE_PPS} />
        <svg width={REF_W} height={REF_H} viewBox={`0 0 ${REF_W} ${REF_H}`} style={{position: 'absolute', inset: 0}}>
          <HorizontalVoiceLeading
            m={m}
            t={t}
            layout={layout}
            overlays={scene.overlays}
            noteLabelOpacity={ov('noteLabels')}
            levels={{timeline: ov('timeline'), commonTones: ov('commonTones'), movement: ov('movement')}}
          />
        </svg>

        {/* The scene title pill sits on the key/BPM line: key/BPM gives way while a title is shown. */}
        {ov('keyBpm') * (1 - titleK) > 0.001 ? <KeyBpmDisplay m={m} opacity={ov('keyBpm') * (1 - titleK)} /> : null}
        {m.internalTest ? <Pill m={m} text="Internal engine test · not for publishing" color="#FFB547" x="center" y={safe.top - 56} opacity={0.8} /> : null}
        {title ? <Pill m={m} text={title.text} color={m.palette.accent} x="center" y={safe.top} opacity={titleK} uppercase={false} size={title.layer ? 'large' : 'normal'} /> : null}

        {ov('chordLabel') > 0 ? (
          <div style={{opacity: ov('chordLabel')}}>
            <ChordLabel m={m} chords={m.music.chords} idx={chordIdx} t={t} y={layout.chordY} scale={layout.chordScale} showRoman={ov('roman') > 0.5} />
          </div>
        ) : null}
        {badge ? <Pill m={m} text={badge.text} color="#F5F5F7" x="center" y={safe.top + 46} opacity={easeOutCubic((t - badge.start) / 0.3) * 0.85} /> : null}

        {ov('hookText') > 0 ? (
          <HookText
            m={m}
            text={hookTextStr}
            opacity={ov('hookText')}
            question={firstQuiz ? m.quiz.question : undefined}
            difficulty={m.quiz.difficulty}
            questionOpacity={ov('quiz')}
          />
        ) : null}
        {revealT && revealScene && t >= revealScene.start && revealK > 0 ? (
          <RevealTitle m={m} title={revealT.text} subtitle={revealS?.text ?? ''} k={revealK} />
        ) : null}

        {layout.quizVisible > 0.01 && firstQuiz ? (
          <QuizOverlay m={m} quiz={m.quiz} t={t} fps={m.fps} y={layout.quizY} visible={Math.min(layout.quizVisible, Math.max(ov('quiz'), 0))} quizStart={firstQuiz.start} />
        ) : null}

        {m.quiz.countdown && ov('countdown') > 0.001 ? (
          <div style={{position: 'absolute', left: safe.right - 112, top: layout.chordY - 22}}>
            <CircularCountdown t={t} start={m.quiz.countdown.start} end={m.quiz.countdown.end} beats={m.music.beats} opacity={ov('countdown')} accent={m.palette.accent} />
          </div>
        ) : null}
        <MusicalExplanation m={m} texts={captions} t={t} y={layout.captionY} notBefore={captionNotBefore} />
        <BrandWatermark centerX={safe.centerX} y={safe.bottom - 52} opacity={0.78} />
      </div>
    </AbsoluteFill>
  );
};
