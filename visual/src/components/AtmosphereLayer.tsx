import React, {useMemo} from 'react';
import {REF_H, REF_W} from '../engine/layout';

// Deterministic pseudo-random (no Math.random: every render of a frame must be identical).
const hash = (i: number, s: number) => {
  const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453;
  return x - Math.floor(x);
};

/** Background depth: faint accent light behind the stage, vignette and slow parallax dust. */
export const AtmosphereLayer: React.FC<{t: number; accent: string; stageCenterY: number; pps: number}> = ({t, accent, stageCenterY, pps}) => {
  const particles = useMemo(
    () =>
      Array.from({length: 46}).map((_, i) => ({
        x: hash(i, 1) * REF_W,
        y: 380 + hash(i, 2) * 1180,
        r: 0.8 + hash(i, 3) * 1.8,
        depth: 0.12 + hash(i, 4) * 0.3,
        phase: hash(i, 5) * Math.PI * 2,
        a: 0.05 + hash(i, 6) * 0.13,
      })),
    [],
  );
  return (
    <svg width={REF_W} height={REF_H} viewBox={`0 0 ${REF_W} ${REF_H}`} style={{position: 'absolute', inset: 0}}>
      <defs>
        <radialGradient id="atmo" cx="0.42" cy={stageCenterY / REF_H} r="0.62">
          <stop offset="0" stopColor={accent} stopOpacity={0.085} />
          <stop offset="0.5" stopColor={accent} stopOpacity={0.025} />
          <stop offset="1" stopColor={accent} stopOpacity={0} />
        </radialGradient>
        <radialGradient id="vignette" cx="0.5" cy="0.5" r="0.75">
          <stop offset="0.6" stopColor="#000" stopOpacity={0} />
          <stop offset="1" stopColor="#000" stopOpacity={0.6} />
        </radialGradient>
      </defs>
      <rect width={REF_W} height={REF_H} fill="#000000" />
      <rect width={REF_W} height={REF_H} fill="url(#atmo)" />
      {particles.map((p, i) => {
        const x = (((p.x - t * pps * p.depth) % (REF_W + 40)) + REF_W + 40) % (REF_W + 40) - 20;
        const tw = 0.6 + 0.4 * Math.sin(t * 0.7 + p.phase);
        return <circle key={i} cx={x} cy={p.y} r={p.r} fill="#FFFFFF" fillOpacity={p.a * tw} />;
      })}
      <rect width={REF_W} height={REF_H} fill="url(#vignette)" />
    </svg>
  );
};
