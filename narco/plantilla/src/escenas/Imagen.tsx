import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {EscenaImagen} from '../tipos';
import {clamp, suave} from '../util';

const GRADOS: Record<string, {filtro: string; tinte: string}> = {
  neutro: {filtro: 'contrast(1.06) saturate(0.9)', tinte: 'transparent'},
  frio: {filtro: 'contrast(1.1) saturate(0.78) brightness(0.96)', tinte: 'rgba(20,60,90,0.16)'},
  calido: {filtro: 'contrast(1.08) saturate(0.95)', tinte: 'rgba(140,80,20,0.12)'},
  noche: {filtro: 'contrast(1.15) saturate(0.7) brightness(0.82)', tinte: 'rgba(10,25,60,0.28)'},
};

export const Imagen: React.FC<{escena: EscenaImagen; duracion: number}> = ({escena, duracion}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const mov = escena.mov ?? 'acercar';
  const k = escena.fuerza ?? 1;
  const t = interpolate(f, [0, Math.max(1, duracion)], [0, 1], {...clamp, easing: suave});

  // Ken Burns: escala y desplazamiento (en % del cuadro).
  let s0 = 1.06, s1 = 1.06 + 0.12 * k, x0 = 0, x1 = 0, y0 = 0, y1 = 0;
  if (mov === 'alejar') { s0 = 1.06 + 0.14 * k; s1 = 1.06; }
  if (mov === 'quieto') { s0 = 1.04; s1 = 1.04 + 0.03 * k; }
  const d = 3.5 * k;
  if (mov === 'izquierda') { s0 = s1 = 1.12 + 0.04 * k; x0 = d; x1 = -d; }
  if (mov === 'derecha') { s0 = s1 = 1.12 + 0.04 * k; x0 = -d; x1 = d; }
  if (mov === 'subir') { s0 = s1 = 1.12 + 0.04 * k; y0 = d; y1 = -d; }
  if (mov === 'bajar') { s0 = s1 = 1.12 + 0.04 * k; y0 = -d; y1 = d; }
  let s = s0 + (s1 - s0) * t;
  // «golpe»: entra muy cerca y retrocede rápido a su movimiento normal.
  if (escena.entrada === 'golpe') {
    s *= interpolate(f, [0, Math.round(fps * 0.3)], [1.22, 1], {...clamp, easing: suave});
  }
  const x = x0 + (x1 - x0) * t;
  const y = y0 + (y1 - y0) * t;
  const [fx, fy] = escena.foco ?? [0.5, 0.45];
  const grado = GRADOS[escena.grado ?? 'frio'];

  return (
    <AbsoluteFill style={{overflow: 'hidden', backgroundColor: '#000'}}>
      <AbsoluteFill
        style={{
          transform: `translate(${x}%, ${y}%) scale(${s})`,
          transformOrigin: `${fx * 100}% ${fy * 100}%`,
        }}
      >
        <Img
          src={staticFile(escena.img)}
          style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: `${fx * 100}% ${fy * 100}%`, filter: grado.filtro}}
        />
      </AbsoluteFill>
      <AbsoluteFill style={{backgroundColor: grado.tinte, mixBlendMode: 'soft-light'}} />
      {escena.marco === 'ovalo' ? (
        <AbsoluteFill
          style={{
            background:
              'radial-gradient(ellipse 62% 50% at 50% 50%, rgba(240,240,238,0) 70%, rgba(238,238,236,0.85) 90%, rgba(240,240,238,1) 100%)',
          }}
        />
      ) : (
        <AbsoluteFill
          style={{
            background:
              'radial-gradient(ellipse 85% 70% at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)',
          }}
        />
      )}
      {/* Sombra arriba y abajo para que se lean los rótulos */}
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(180deg, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 70%, rgba(0,0,0,0.45) 100%)',
        }}
      />
    </AbsoluteFill>
  );
};
