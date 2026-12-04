import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';
import '@fontsource/inter/700.css';
import '@fontsource/ibm-plex-mono/400.css';
import '@fontsource/ibm-plex-mono/500.css';
import '@fontsource/noto-music/400.css';
import React from 'react';
import {Composition} from 'remotion';
import {EpisodeVideo} from './compositions/EpisodeVideo';
import {LogoSheet} from './compositions/LogoSheet';
import type {Manifest} from './types';

// The manifest always arrives as inputProps (see visual/render.mjs). The stub only keeps
// the Studio from crashing when opened without one.
const STUB = {manifest: null as unknown as Manifest};

export const Root: React.FC = () => (
  <>
    <Composition
      id="Episode"
      component={EpisodeVideo}
      defaultProps={STUB}
      durationInFrames={1}
      fps={30}
      width={1080}
      height={1920}
      calculateMetadata={({props}) => {
        const m = props.manifest;
        if (!m) return {durationInFrames: 1};
        return {durationInFrames: m.durationInFrames, fps: m.fps, width: m.width, height: m.height};
      }}
    />
    <Composition
      id="LogoSheet"
      component={LogoSheet}
      defaultProps={{variant: 'primary' as const}}
      durationInFrames={1}
      fps={30}
      width={1080}
      height={1080}
      calculateMetadata={({props}) => {
        const sizes: Record<string, [number, number]> = {
          primary: [1600, 520],
          profile: [1080, 1080],
          profileHd: [2160, 2160],
          profileHdName: [2160, 2160],
          mono: [1024, 1024],
          transparent: [1024, 1024],
          small: [256, 256],
        };
        const [w, h] = sizes[props.variant] ?? [1080, 1080];
        return {width: w, height: h};
      }}
    />
  </>
);
