import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';

// Grano de película: ruido que cambia cada 2 cuadros (8 variantes).
export const Grano: React.FC<{opacidad?: number}> = ({opacidad = 0.1}) => {
  const f = useCurrentFrame();
  const semilla = Math.floor(f / 2) % 8;
  const id = `grano${semilla}`;
  return (
    <AbsoluteFill style={{pointerEvents: 'none', mixBlendMode: 'overlay', opacity: opacidad}}>
      <svg width="100%" height="100%">
        <filter id={id}>
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={semilla} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#${id})`} />
      </svg>
    </AbsoluteFill>
  );
};
