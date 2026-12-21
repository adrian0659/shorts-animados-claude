import React from 'react';
import {AbsoluteFill, Sequence, useVideoConfig} from 'remotion';
import type {Escena, Rotulo} from '../tipos';
import {Titulo} from './Titulo';
import {Cita} from './Cita';
import {Polaroid} from './Polaroid';
import {Dato, Fuente, Ilustrativa} from './Pequenos';
import {Cifra} from './Cifra';

const DESDE_DEF = 0.15;

export const Rotulos: React.FC<{escena: Escena; duracion: number}> = ({escena, duracion}) => {
  const {fps} = useVideoConfig();
  const lista: Rotulo[] = escena.rotulos ?? [];
  const ilustrativa = escena.tipo === 'imagen' && (escena.ilustrativa !== false || !!escena.etiqueta);
  const etiqueta = escena.tipo === 'imagen' && escena.etiqueta ? escena.etiqueta : 'IMAGEN ILUSTRATIVA';
  return (
    <AbsoluteFill>
      {ilustrativa ? <Ilustrativa texto={etiqueta} /> : null}
      {lista.map((r, i) => {
        const a = Math.round((r.desde ?? DESDE_DEF) * fps);
        const b = r.hasta !== undefined ? Math.round(r.hasta * fps) : duracion;
        const n = Math.max(1, b - a);
        return (
          <Sequence key={i} from={a} durationInFrames={n} layout="none" name={r.tipo}>
            <Uno r={r} dur={n} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};

const Uno: React.FC<{r: Rotulo; dur: number}> = ({r, dur}) => {
  switch (r.tipo) {
    case 'titulo':
      return <Titulo r={r} dur={dur} />;
    case 'cita':
      return <Cita r={r} dur={dur} />;
    case 'polaroid':
      return <Polaroid r={r} dur={dur} />;
    case 'dato':
      return <Dato r={r} dur={dur} />;
    case 'fuente':
      return <Fuente r={r} dur={dur} />;
    case 'cifra':
      return <Cifra r={r} dur={dur} />;
  }
};
