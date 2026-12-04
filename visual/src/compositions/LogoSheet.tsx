import React, {useEffect, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender} from 'remotion';
import {BrandSymbol, Wordmark} from '../components/Brand';

export type LogoVariant = 'primary' | 'profile' | 'profileHd' | 'profileHdName' | 'mono' | 'transparent' | 'small';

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
  // HD profile pictures (2160x2160). Platforms crop avatars to a circle: the symbol's rounded square is sized
  // so its corners stay about 130 px inside that circle.
  if (variant === 'profileHd') {
    return (
      <AbsoluteFill style={{backgroundColor: '#000', alignItems: 'center', justifyContent: 'center'}}>
        <div style={{position: 'absolute', width: 2000, height: 2000, borderRadius: 1000, background: 'radial-gradient(circle, rgba(76,168,255,0.16) 0%, rgba(124,108,255,0.06) 45%, rgba(0,0,0,0) 70%)'}} />
        <BrandSymbol size={1640} idSuffix="phd" />
      </AbsoluteFill>
    );
  }
  if (variant === 'profileHdName') {
    return (
      <AbsoluteFill style={{backgroundColor: '#000', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 30}}>
        <div style={{position: 'absolute', width: 2000, height: 2000, borderRadius: 1000, background: 'radial-gradient(circle, rgba(76,168,255,0.14) 0%, rgba(124,108,255,0.05) 45%, rgba(0,0,0,0) 70%)'}} />
        <div style={{marginTop: -120}}><BrandSymbol size={1080} idSuffix="phn" /></div>
        <Wordmark fontSize={148} />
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
