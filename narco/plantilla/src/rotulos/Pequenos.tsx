import React from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Rotulo} from '../tipos';
import {clamp, DORADO, entradaSalida, px} from '../util';

// «IMAGEN ILUSTRATIVA»: obligatorio en toda imagen hecha con IA o recreada.
export const Ilustrativa: React.FC<{texto?: string}> = ({texto = 'IMAGEN ILUSTRATIVA'}) => {
  const f = useCurrentFrame();
  const {height: H} = useVideoConfig();
  const P = px(H);
  const o = interpolate(f, [3, 9], [0, 1], clamp);
  return (
    <div
      style={{
        position: 'absolute', left: P(70), top: P(1440), opacity: o * 0.92,
        background: 'rgba(10,12,16,0.72)', padding: `${P(6)}px ${P(14)}px`,
        fontFamily: 'Montserrat', fontWeight: 600, fontSize: P(22), color: '#fff', letterSpacing: P(3),
      }}
    >
      {texto.toUpperCase()}
    </div>
  );
};

type D = Extract<Rotulo, {tipo: 'dato'}>;
export const Dato: React.FC<{r: D; dur: number}> = ({r, dur}) => {
  const f = useCurrentFrame();
  const {height: H} = useVideoConfig();
  const P = px(H);
  const o = entradaSalida(f, 0, dur, 8);
  const letras = Math.floor(interpolate(f, [0, r.texto.length * 0.9], [0, r.texto.length], clamp));
  return (
    <div style={{position: 'absolute', left: P(70), top: P(r.y ?? 1360), display: 'flex', alignItems: 'center', gap: P(14), opacity: o}}>
      <div style={{width: P(5), height: P(34), background: DORADO}} />
      <div style={{fontFamily: 'Montserrat', fontWeight: 600, fontSize: P(30), color: '#f0f0f0', letterSpacing: P(5), textTransform: 'uppercase', textShadow: `0 ${P(2)}px ${P(8)}px rgba(0,0,0,0.9)`}}>
        {r.texto.slice(0, letras)}
      </div>
    </div>
  );
};

type F = Extract<Rotulo, {tipo: 'fuente'}>;
export const Fuente: React.FC<{r: F; dur: number}> = ({r, dur}) => {
  const f = useCurrentFrame();
  const {height: H} = useVideoConfig();
  const P = px(H);
  const o = entradaSalida(f, 0, dur, 10);
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: P(1500), textAlign: 'center', opacity: o * 0.75, fontFamily: 'Montserrat', fontWeight: 600, fontSize: P(24), color: '#e6e8ec', textShadow: `0 ${P(2)}px ${P(6)}px #000`}}>
      {r.texto}
    </div>
  );
};
