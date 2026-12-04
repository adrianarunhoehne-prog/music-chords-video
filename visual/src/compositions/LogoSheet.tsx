import React, {useEffect, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender} from 'remotion';
import {BrandSymbol, Wordmark} from '../components/Brand';

export type LogoVariant = 'primary' | 'profile' | 'mono' | 'transparent' | 'small';

/** Static logo exports (rendered with renderStill, transparent PNG where needed). */
export const LogoSheet: React.FC<{variant: LogoVariant}> = ({variant}) => {
  const [h] = useState(() => delayRender('fonts'));
  useEffect(() => {
    document.fonts.load('600 100px Inter').then(() => continueRender(h)).catch(() => continueRender(h));
  }, [h]);
  if (variant === 'primary') {
    return (
      <AbsoluteFill style={{backgroundColor: '#000', alignItems: 'center', justifyContent: 'center', flexDirection: 'row', gap: 40}}>
        <BrandSymbol size={300} idSuffix="p" />
        <Wordmark fontSize={104} />
      </AbsoluteFill>
    );
  }
  if (variant === 'profile') {
    return (
      <AbsoluteFill style={{backgroundColor: '#000', alignItems: 'center', justifyContent: 'center'}}>
        <div style={{position: 'absolute', width: 900, height: 900, borderRadius: 450, background: 'radial-gradient(circle, rgba(76,168,255,0.16) 0%, rgba(124,108,255,0.06) 45%, rgba(0,0,0,0) 70%)'}} />
        <BrandSymbol size={660} idSuffix="pp" />
      </AbsoluteFill>
    );
  }
  if (variant === 'mono') {
    return (
      <AbsoluteFill style={{backgroundColor: 'transparent', alignItems: 'center', justifyContent: 'center'}}>
        <BrandSymbol size={900} mono="#FFFFFF" idSuffix="m" />
      </AbsoluteFill>
    );
  }
  if (variant === 'small') {
    return (
      <AbsoluteFill style={{backgroundColor: 'transparent', alignItems: 'center', justifyContent: 'center'}}>
        <BrandSymbol size={240} idSuffix="sm" />
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{backgroundColor: 'transparent', alignItems: 'center', justifyContent: 'center'}}>
      <BrandSymbol size={940} idSuffix="t" />
    </AbsoluteFill>
  );
};
