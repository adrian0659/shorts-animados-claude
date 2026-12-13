import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, getStaticFiles } from "remotion";
import tiempos from "./tiempos.json";
import { GUION, EscenaId } from "./guion";
import { Edad0, Edad15, Edad18, Edad24, Edad27, Edad30, Edad7, Final, Gancho } from "./escenas";
import { Subtitulo } from "./ui";

const FPS = 30;

const COMPONENTES: Record<EscenaId, React.FC<{ dur: number }>> = {
  gancho: Gancho,
  edad0: Edad0,
  edad7: Edad7,
  edad15: Edad15,
  edad18: Edad18,
  edad24: Edad24,
  edad27: Edad27,
  edad30: Edad30,
  final: Final,
};

type Frase = { texto: string; inicio: number; fin: number };

// Si tiempos.json trae "frases" (sacadas de la voz grabada) se usan; si no, se reparten por largo de texto.
function frases(): Frase[] {
  const t = tiempos as unknown as { escenas: { id: string; inicio: number; fin: number }[]; frases: Frase[] | null };
  if (t.frases) return t.frases;
  const out: Frase[] = [];
  for (const e of t.escenas) {
    const g = GUION.find((x) => x.id === e.id)!;
    const total = g.frases.reduce((a, s) => a + s.length + 8, 0);
    let c = e.inicio + 0.1;
    const util = e.fin - e.inicio - 0.45;
    for (const s of g.frases) {
      const d = ((s.length + 8) / total) * util;
      out.push({ texto: s, inicio: c, fin: c + d });
      c += d;
    }
  }
  return out;
}

export const duracionTotal = () => {
  const e = tiempos.escenas;
  return Math.round(e[e.length - 1].fin * FPS);
};

const Subtitulos: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const fr = frases().find((x) => t >= x.inicio && t < x.fin + 0.15);
  if (!fr) return null;
  const p = Math.min(0.999, (t - fr.inicio) / (fr.fin - fr.inicio));
  return <Subtitulo texto={fr.texto} progreso={p} y={1590} />;
};

export const Short: React.FC = () => {
  const archivos = getStaticFiles().map((f) => f.name);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {tiempos.escenas.map((e) => {
        const C = COMPONENTES[e.id as EscenaId];
        const desde = Math.round(e.inicio * FPS);
        const dur = Math.round(e.fin * FPS) - desde;
        return (
          <Sequence key={e.id} from={desde} durationInFrames={dur} name={e.id}>
            <C dur={dur} />
          </Sequence>
        );
      })}
      <Subtitulos />
      {archivos.includes("mezcla.wav") && <Audio src={staticFile("mezcla.wav")} />}
    </AbsoluteFill>
  );
};
