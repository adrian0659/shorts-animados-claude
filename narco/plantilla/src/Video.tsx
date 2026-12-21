import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig} from 'remotion';
import type {Plan} from './tipos';
import {EscenaVista} from './escenas/Escena';
import {Grano} from './efectos/Grano';

export const FUNDIDO = 6; // cuadros de fundido entre escenas

export const Video: React.FC<{plan: Plan}> = ({plan}) => {
  const {fps} = useVideoConfig();
  const esc = plan.escenas;
  return (
    <AbsoluteFill style={{backgroundColor: '#07090c'}}>
      {esc.map((e, i) => {
        const a = Math.round(e.inicio * fps);
        const b = Math.round(e.fin * fps);
        const sig = esc[i + 1];
        // Si la siguiente entra con fundido, esta escena se queda unos cuadros más debajo.
        const extra = sig && sig.entrada === 'fundido' ? FUNDIDO : 0;
        return (
          <Sequence key={i} from={a} durationInFrames={Math.max(1, b - a + extra)} name={`${i + 1} ${e.tipo}`}>
            <EscenaVista escena={e} duracion={b - a} />
          </Sequence>
        );
      })}
      <Grano />
      {plan.voz ? <Audio src={staticFile(plan.voz)} volume={plan.volVoz ?? 1} /> : null}
      {plan.musica ? <Audio src={staticFile(plan.musica)} volume={plan.volMusica ?? 0.22} /> : null}
      {esc.map((e, i) =>
        e.sfx ? (
          <Sequence key={`s${i}`} from={Math.max(0, Math.round(e.inicio * fps) - 3)} name={`sfx ${e.sfx}`}>
            <Audio src={staticFile(`sonidos/${e.sfx}.wav`)} volume={0.55} />
          </Sequence>
        ) : null,
      )}
    </AbsoluteFill>
  );
};
