// Render manifest types (produced by engine/lbe/render/manifest.py). No song data lives in code.

export type Voice = {id: string; role: 'bass' | 'harmony' | 'melody'; label: string; color: string};

export type VoicingNote = {
  voiceId: string;
  midi: number;
  display: string;
  interval: string;
  commonTone: boolean;
  movement: number | null;
};

export type ChordEv = {
  id: string;
  start: number;
  end: number;
  symbol: string;
  display: string;
  functionLine: string;
  functionAccent: boolean;
  bassDisplay: string;
  isSlash: boolean;
  inversionName: string;
  classification: string;
  voicing: VoicingNote[];
};

export type NoteEv = {
  id: string;
  voiceId: string;
  start: number;
  end: number;
  midi: number;
  display: string;
  velocity: number;
  articulation: string;
  chordId: string | null;
  interval: string;
  tied?: boolean; // continues the previous note of this voice (loop seam): no new attack
};

export type Overlays = {
  hookText: boolean;
  chordLabel: boolean;
  chordSmall: boolean;
  noteLabels: boolean;
  keyBpm: boolean;
  quiz: boolean;
  countdown: boolean;
  roman: boolean;
  commonTones: boolean;
  movement: boolean;
  timeline: boolean;
  intervalRoles?: boolean;
};

export type SceneText = {role: string; text: string; start: number; end: number; chordId?: string; layer?: string};

export type Scene = {
  id: string;
  type: string;
  start: number;
  end: number;
  layout: LayoutName;
  overlays: Overlays;
  texts: SceneText[];
  camera: {zoom: number};
};

export type LayoutName = 'hook' | 'quiz' | 'breakdown' | 'focus';

export type Quiz = {
  question: string;
  options: {label: string; text: string; correct: boolean}[];
  difficulty: 'easy' | 'medium' | 'hard';
  revealAt: number | null;
  countdown: {start: number; end: number} | null;
};

export type SafeZone = {top: number; bottom: number; left: number; right: number};

export type Manifest = {
  version: string;
  episodeId: string;
  internalTest: boolean;
  preset: string;
  fps: number;
  width: number;
  height: number;
  durationSec: number;
  durationInFrames: number;
  loop: boolean;
  brand: {name: string; colors: Record<string, string | string[]>};
  palette: {id: string; name: string; bass: string; voices: string[]; accent: string; glow: number};
  safeZone: SafeZone;
  music: {
    bpm: number;
    beatsPerBar: number;
    keyDisplay: string;
    voices: Voice[];
    chords: ChordEv[];
    notes: NoteEv[];
    beats: number[];
    bars: number[];
    pitchRange: {min: number; max: number; bassMax: number | null; upperMin: number | null};
  };
  scenes: Scene[];
  quiz: Quiz;
};
