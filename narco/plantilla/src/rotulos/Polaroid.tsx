import React from 'react';
import {Img, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Rotulo} from '../tipos';
import {AMARILLO, entradaSalida, px} from '../util';

type R = Extract<Rotulo, {tipo: 'polaroid'}>;

// Foto chica de la persona real con su nombre en una franja amarilla.
// Usa SOLO fotos públicas con permiso o de dominio público (ficha oficial, recompensa del gobierno, etc.).
export const Polaroid: React.FC<{r: R; dur: number}> = ({r, dur}) => {
  const f = useCurrentFrame();
  const {height: H, fps} = useVideoConfig();
  const P = px(H);
  const o = entradaSalida(f, 0, dur, 4);
  const s = spring({frame: f, fps, config: {damping: 12, stiffness: 160}});
  const der = (r.lado ?? 'der') === 'der';
  const rot = der ? 3 : -3;
  const w = P(300);
  return (
    <div
      style={{
        position: 'absolute', top: P(r.y ?? 1020), [der ? 'right' : 'left']: P(90), width: w, opacity: o,
        transform: `scale(${0.5 + 0.5 * s}) rotate(${rot * s}deg)`, transformOrigin: 'center',
        background: '#f4f1ea', padding: P(12), paddingBottom: P(0), boxShadow: `0 ${P(10)}px ${P(30)}px rgba(0,0,0,0.6)`,
      }}
    >
      <Img src={staticFile(r.img)} style={{width: '100%', height: w * 0.95, objectFit: 'cover', display: 'block', filter: 'contrast(1.05) saturate(0.85)'}} />
      <div style={{background: AMARILLO, margin: `${P(10)}px -${P(12)}px 0`, padding: `${P(8)}px 0`, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: P(36), color: '#111', textTransform: 'uppercase'}}>
        {r.nombre}
      </div>
    </div>
  );
};
