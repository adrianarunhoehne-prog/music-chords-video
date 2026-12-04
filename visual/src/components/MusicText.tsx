import React from 'react';

// Renders text whose ♭ ♯ 𝄪 𝄫 glyphs come from Noto Music (Inter and IBM Plex Mono have no
// accidental glyphs). `**bold**` segments are emphasised. Used for all public text.
const ACC = /([♭♯𝄪𝄫])/u;

export const MusicText: React.FC<{text: string; accScale?: number; boldColor?: string; boldWeight?: number}> = ({
  text,
  accScale = 1.28,
  boldColor,
  boldWeight = 700,
}) => {
  const bolds = text.split(/(\*\*[^*]+\*\*)/g).filter((s) => s.length > 0);
  return (
    <>
      {bolds.map((chunk, i) => {
        const isBold = chunk.startsWith('**') && chunk.endsWith('**');
        const body = isBold ? chunk.slice(2, -2) : chunk;
        const parts = body.split(ACC);
        return (
          <span key={i} style={isBold ? {fontWeight: boldWeight, color: boldColor} : undefined}>
            {parts.map((p, j) =>
              ACC.test(p) ? (
                <span key={j} style={{fontFamily: "'Noto Music'", fontSize: `${accScale}em`, fontWeight: 400, lineHeight: 0, position: 'relative', top: '-0.06em', margin: '0 0.03em 0 0.01em'}}>
                  {p}
                </span>
              ) : (
                <React.Fragment key={j}>{p}</React.Fragment>
              ),
            )}
          </span>
        );
      })}
    </>
  );
};

/** SVG variant: tspans with the music font for accidentals. */
export const SvgMusicText: React.FC<{text: string; accScale?: number}> = ({text, accScale = 1.3}) => (
  <>
    {text.split(ACC).map((p, j) =>
      ACC.test(p) ? (
        <tspan key={j} fontFamily="'Noto Music'" fontSize={`${accScale}em`} fontWeight={400}>
          {p}
        </tspan>
      ) : (
        <tspan key={j}>{p}</tspan>
      ),
    )}
  </>
);
