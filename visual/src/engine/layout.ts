// Layout states in reference coordinates (1080 x 1920). Scenes switch layouts; the switch
// is an eased morph so the visualization never jumps.
import type {LayoutName, Manifest, SafeZone} from '../types';
import {activeScene, easeInOutCubic, lerp} from './time';

export const REF_W = 1080;
export const REF_H = 1920;

export type Layout = {
  stageTop: number;
  stageBottom: number;
  chordY: number; // baseline area of the big chord label
  chordScale: number; // 1 = big, ~0.5 = small
  captionY: number;
  quizY: number;
  quizVisible: number; // 0..1
  hookVisible: number; // 0..1
  zoom: number;
};

export const LAYOUTS: Record<LayoutName, Omit<Layout, 'zoom'>> = {
  hook: {stageTop: 670, stageBottom: 1380, chordY: 548, chordScale: 0.5, captionY: 1300, quizY: 1560, quizVisible: 0, hookVisible: 1},
  quiz: {stageTop: 660, stageBottom: 1000, chordY: 548, chordScale: 0.5, captionY: 1300, quizY: 1050, quizVisible: 1, hookVisible: 1},
  breakdown: {stageTop: 610, stageBottom: 1235, chordY: 318, chordScale: 1, captionY: 1290, quizY: 1560, quizVisible: 0, hookVisible: 0},
  focus: {stageTop: 600, stageBottom: 1272, chordY: 318, chordScale: 1, captionY: 1310, quizY: 1560, quizVisible: 0, hookVisible: 0},
};

export const MORPH_SEC = 0.6;

export const layoutAt = (m: Manifest, t: number): Layout => {
  const {scene, index} = activeScene(m.scenes, t);
  const cur = {...LAYOUTS[scene.layout], zoom: scene.camera.zoom};
  if (index === 0) return cur;
  const prevScene = m.scenes[index - 1];
  const prev = {...LAYOUTS[prevScene.layout], zoom: prevScene.camera.zoom};
  const k = easeInOutCubic((t - scene.start) / MORPH_SEC);
  const out = {} as Layout;
  (Object.keys(cur) as (keyof Layout)[]).forEach((key) => {
    out[key] = lerp(prev[key], cur[key], k);
  });
  // the quiz panel stays during the reveal scene and leaves with the next layout
  return out;
};

export const safeBox = (s: SafeZone) => ({
  left: s.left,
  right: REF_W - s.right,
  top: s.top,
  bottom: REF_H - s.bottom,
  centerX: (s.left + REF_W - s.right) / 2,
  width: REF_W - s.right - s.left,
});
