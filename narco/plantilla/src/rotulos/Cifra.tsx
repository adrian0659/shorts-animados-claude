import React from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Rotulo} from '../tipos';
import {AMARILLO, clamp, entradaSalida, px, salida} from '../util';

type R = Extract<Rotulo, {tipo: 'cifra'}>;
const TOP = {arriba: 300, centro: 780, abajo: 1150};

// Número que cuenta hacia arriba: «$15,000,000», «12 AÑOS», «400 TONELADAS».
export const Cifra: React.FC<{r: R; dur: number}> = ({r, dur}) => {
  const f = useCurrentFrame();
  const {height: H, fps} = useVideoConfig();
  const P = px(H);
  const o = entradaSalida(f, 0, dur, 5);
  const n = Math.round(interpolate(f, [0, fps * 0.9], [0, r.numero], {...clamp, easing: salida}));
  return (
    <div style={{position: 'absolute', left: P(60), right: P(60), top: P(TOP[r.posicion ?? 'centro']), textAlign: 'center', opacity: o}}>
      <div style={{fontFamily: 'Anton', fontSize: P(150), color: AMARILLO, lineHeight: 1, WebkitTextStroke: `${P(4)}px #000`, paintOrder: 'stroke fill', textShadow: `0 ${P(8)}px ${P(24)}px rgba(0,0,0,0.7)`}}>
        {(r.prefijo ?? '') + n.toLocaleString('en-US') + (r.sufijo ?? '')}
      </div>
      {r.texto ? (
        <div style={{display: 'inline-block', marginTop: P(10), background: '#fff', padding: `${P(6)}px ${P(16)}px`, fontFamily: 'Montserrat', fontWeight: 800, fontSize: P(38), color: '#111', textTransform: 'uppercase'}}>
          {r.texto}
        </div>
      ) : null}
    </div>
  );
};
