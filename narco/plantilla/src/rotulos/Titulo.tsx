import React from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Rotulo} from '../tipos';
import {clamp, DORADO, entradaSalida, px, salida} from '../util';

type R = Extract<Rotulo, {tipo: 'titulo'}>;
const TOP = {arriba: 250, centro: 820, abajo: 1180};

// Título con barra dorada: nombre en serif grande + subtítulo que se escribe a máquina.
export const Titulo: React.FC<{r: R; dur: number}> = ({r, dur}) => {
  const f = useCurrentFrame();
  const {height: H, fps} = useVideoConfig();
  const P = px(H);
  const o = entradaSalida(f, 0, dur, 6);
  const barra = interpolate(f, [0, 8], [0, 1], {...clamp, easing: salida});
  const desliz = interpolate(f, [2, 12], [1, 0], {...clamp, easing: salida});
  const sub = r.sub ?? '';
  const inicioSub = 10;
  const letras = Math.floor(interpolate(f, [inicioSub, inicioSub + sub.length * 1.4], [0, sub.length], clamp));
  const cursor = Math.floor(f / (fps / 4)) % 2 === 0 || letras < sub.length;
  const largo = r.titulo.length;
  const tam = largo > 18 ? 74 : largo > 13 ? 88 : 104;
  return (
    <div style={{position: 'absolute', left: P(70), right: P(150), top: P(TOP[r.posicion ?? 'arriba']), display: 'flex', gap: P(22), opacity: o}}>
      <div style={{width: P(7), background: DORADO, transform: `scaleY(${barra})`, transformOrigin: 'top', flexShrink: 0}} />
      <div style={{overflow: 'hidden'}}>
        <div
          style={{
            fontFamily: 'Playfair Display', fontWeight: 900, fontSize: P(tam), lineHeight: 1.0, color: '#fff',
            textTransform: 'uppercase', transform: `translateX(${-desliz * P(60)}px)`, opacity: 1 - desliz,
            textShadow: `0 ${P(4)}px ${P(16)}px rgba(0,0,0,0.75), 0 0 ${P(2)}px rgba(0,0,0,0.9)`,
          }}
        >
          {r.titulo}
        </div>
        {sub ? (
          <div
            style={{
              fontFamily: 'Courier Prime', fontWeight: 700, fontSize: P(36), color: '#f2f2f2', letterSpacing: P(4),
              marginTop: P(14), textTransform: 'uppercase', textShadow: `0 ${P(2)}px ${P(8)}px rgba(0,0,0,0.9)`,
              whiteSpace: 'pre-wrap',
            }}
          >
            {sub.slice(0, letras)}
            <span style={{display: 'inline-block', width: P(14), height: P(32), marginLeft: P(4), background: DORADO, verticalAlign: '-8%', opacity: cursor ? 1 : 0}} />
          </div>
        ) : null}
      </div>
    </div>
  );
};
