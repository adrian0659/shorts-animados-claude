import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Rotulo} from '../tipos';
import {AMARILLO, clamp, entradaSalida, px, salida} from '../util';

type R = Extract<Rotulo, {tipo: 'cita'}>;
const TOP = {arriba: 300, centro: 760, abajo: 1130};

// Lo que dijo alguien: caja blanca con letra negra + palabra fuerte en amarillo con contorno.
export const Cita: React.FC<{r: R; dur: number}> = ({r, dur}) => {
  const f = useCurrentFrame();
  const {height: H, fps} = useVideoConfig();
  const P = px(H);
  const o = entradaSalida(f, 0, dur, 4);
  const caja = interpolate(f, [0, 7], [0, 1], {...clamp, easing: salida});
  const pop = spring({frame: f - (r.arriba ? 6 : 0), fps, config: {damping: 11, stiffness: 180}});
  const largo = r.abajo.length;
  const tam = largo > 16 ? 76 : largo > 11 ? 96 : 118;
  return (
    <div style={{position: 'absolute', left: P(60), right: P(60), top: P(TOP[r.posicion ?? 'abajo']), opacity: o}}>
      {r.arriba ? (
        <div style={{display: 'inline-block', clipPath: `inset(0 ${(1 - caja) * 100}% 0 0)`, background: '#fff', padding: `${P(8)}px ${P(18)}px`, boxShadow: `0 ${P(4)}px ${P(14)}px rgba(0,0,0,0.5)`}}>
          <span style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: P(44), color: '#111', textTransform: 'uppercase', letterSpacing: P(1)}}>
            {r.arriba}
          </span>
        </div>
      ) : null}
      <div
        style={{
          fontFamily: 'Montserrat', fontWeight: 900, fontSize: P(tam), color: AMARILLO, textTransform: 'uppercase',
          lineHeight: 1.05, marginTop: P(10), transform: `scale(${0.6 + 0.4 * pop})`, transformOrigin: 'left center',
          opacity: Math.min(1, pop * 1.5), WebkitTextStroke: `${P(5)}px #000`, paintOrder: 'stroke fill',
          textShadow: `0 ${P(6)}px ${P(18)}px rgba(0,0,0,0.7)`,
        }}
      >
        {r.abajo}
      </div>
    </div>
  );
};
