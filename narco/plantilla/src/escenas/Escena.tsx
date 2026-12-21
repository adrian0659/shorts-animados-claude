import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Escena} from '../tipos';
import {Imagen} from './Imagen';
import {Mapa} from './Mapa';
import {Rotulos} from '../rotulos/Rotulos';
import {clamp} from '../util';

const FUNDIDO = 6;

export const EscenaVista: React.FC<{escena: Escena; duracion: number}> = ({escena, duracion}) => {
  const f = useCurrentFrame();
  const entrada = escena.entrada ?? 'corte';
  const opacidad = entrada === 'fundido' ? interpolate(f, [0, FUNDIDO], [0, 1], clamp) : 1;
  return (
    <AbsoluteFill style={{opacity: opacidad}}>
      {escena.tipo === 'imagen' ? (
        <Imagen escena={escena} duracion={duracion} />
      ) : (
        <Mapa escena={escena} duracion={duracion} />
      )}
      <Rotulos escena={escena} duracion={duracion} />
      {entrada === 'flash' ? <Flash /> : null}
    </AbsoluteFill>
  );
};

const Flash: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const o = interpolate(f, [0, 1, Math.round(fps * 0.25)], [0.95, 0.8, 0], clamp);
  return <AbsoluteFill style={{backgroundColor: 'white', opacity: o}} />;
};
