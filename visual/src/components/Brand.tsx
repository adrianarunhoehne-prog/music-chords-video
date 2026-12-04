import React from 'react';

/**
 * letsbreakdown.adrian symbol: a glass tile in which three voice lines converge on one
 * shared, glowing note and part again - harmony, voice leading, decoding music.
 * viewBox 0 0 100 100. `mono` renders a single-colour flat version.
 */
export const BrandSymbol: React.FC<{size: number; mono?: string | null; idSuffix?: string}> = ({size, mono = null, idSuffix = 's'}) => {
  const id = (n: string) => `${n}-${idSuffix}`;
  const lines = [
    {d: 'M 17 35 C 33 35, 40 50, 56 50 C 69 50, 73 31, 85 31', c: '#7C6CFF'},
    {d: 'M 17 50 L 85 50', c: '#4CA8FF'},
    {d: 'M 17 65 C 33 65, 40 50, 56 50 C 69 50, 73 69, 85 69', c: '#5FE3D6'},
  ];
  if (mono) {
    return (
      <svg width={size} height={size} viewBox="0 0 100 100">
        <rect x={4} y={4} width={92} height={92} rx={23} fill="none" stroke={mono} strokeWidth={3.2} />
        {lines.map((l, i) => (
          <path key={i} d={l.d} fill="none" stroke={mono} strokeWidth={4} strokeLinecap="round" />
        ))}
        {[35, 50, 65].map((y) => (
          <circle key={y} cx={17} cy={y} r={3.4} fill={mono} />
        ))}
        <circle cx={56} cy={50} r={6.2} fill={mono} />
      </svg>
    );
  }
  return (
    <svg width={size} height={size} viewBox="0 0 100 100">
      <defs>
        <linearGradient id={id('tile')} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#24242C" />
          <stop offset="1" stopColor="#060608" />
        </linearGradient>
        <linearGradient id={id('rim')} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#FFFFFF" stopOpacity={0.42} />
          <stop offset="0.5" stopColor="#FFFFFF" stopOpacity={0.08} />
          <stop offset="1" stopColor="#FFFFFF" stopOpacity={0.18} />
        </linearGradient>
        <radialGradient id={id('node')}>
          <stop offset="0" stopColor="#FFFFFF" stopOpacity={0.95} />
          <stop offset="0.35" stopColor="#9FC9FF" stopOpacity={0.5} />
          <stop offset="1" stopColor="#4CA8FF" stopOpacity={0} />
        </radialGradient>
        <linearGradient id={id('sheen')} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#FFFFFF" stopOpacity={0.16} />
          <stop offset="1" stopColor="#FFFFFF" stopOpacity={0} />
        </linearGradient>
        <filter id={id('blur')} x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation={2.2} />
        </filter>
        <clipPath id={id('clip')}>
          <rect x={4} y={4} width={92} height={92} rx={23} />
        </clipPath>
      </defs>
      <rect x={4} y={4} width={92} height={92} rx={23} fill={`url(#${id('tile')})`} />
      <g clipPath={`url(#${id('clip')})`}>
        <g filter={`url(#${id('blur')})`} opacity={0.9}>
          {lines.map((l, i) => (
            <path key={i} d={l.d} fill="none" stroke={l.c} strokeWidth={5.5} strokeLinecap="round" />
          ))}
        </g>
        {lines.map((l, i) => (
          <path key={i} d={l.d} fill="none" stroke={l.c} strokeWidth={2.6} strokeLinecap="round" />
        ))}
        {[
          [35, '#7C6CFF'],
          [50, '#4CA8FF'],
          [65, '#5FE3D6'],
        ].map(([y, c]) => (
          <circle key={String(y)} cx={17} cy={Number(y)} r={2.6} fill={String(c)} />
        ))}
        <circle cx={56} cy={50} r={15} fill={`url(#${id('node')})`} />
        <circle cx={56} cy={50} r={4.4} fill="#FFFFFF" />
        <ellipse cx={50} cy={14} rx={44} ry={16} fill={`url(#${id('sheen')})`} />
      </g>
      <rect x={4.6} y={4.6} width={90.8} height={90.8} rx={22.5} fill="none" stroke={`url(#${id('rim')})`} strokeWidth={1.2} />
    </svg>
  );
};

export const Wordmark: React.FC<{fontSize: number; color?: string; dim?: string}> = ({fontSize, color = '#F5F5F7', dim = 'rgba(245,245,247,0.55)'}) => (
  <span style={{fontFamily: 'Inter, sans-serif', fontWeight: 600, fontSize, letterSpacing: '0.005em', color}}>
    letsbreakdown<span style={{color: dim}}>.adrian</span>
  </span>
);

export const BrandWatermark: React.FC<{centerX: number; y: number; opacity: number}> = ({centerX, y, opacity}) => (
  <div style={{position: 'absolute', left: centerX - 300, width: 600, top: y, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 12, opacity}}>
    <BrandSymbol size={38} idSuffix="wm" />
    <Wordmark fontSize={27} />
  </div>
);
