import React from "react";
import { AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { INK, LEO, Persona, parpadeoEn } from "./personajes";
import {
  Camara,
  Destello,
  Etiqueta,
  Llamas,
  MarcaEnojo,
  Particulas,
  TextoGrande,
  TituloEdad,
  Vineta,
  clamp,
  ruido,
} from "./ui";

type P = { dur: number };

const Degradado: React.FC<{ id: string; c: string[]; y2?: number; x2?: number }> = ({ id, c, x2 = 0, y2 = 1 }) => (
  <linearGradient id={id} x1="0" y1="0" x2={x2} y2={y2}>
    {c.map((col, i) => (
      <stop key={i} offset={i / (c.length - 1)} stopColor={col} />
    ))}
  </linearGradient>
);

// ---------------------------------------------------------------- GANCHO
export const Gancho: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t1 = spring({ frame: f - 4, fps, config: { damping: 10, stiffness: 150 } });
  const t2 = spring({ frame: f - 14, fps, config: { damping: 10, stiffness: 150 } });
  return (
    <AbsoluteFill style={{ background: "#160b0b" }}>
      <Camara dur={dur} zoom={[1.0, 1.12]} origen={[540, 1000]}>
        <defs>
          <Degradado id="g-cielo" c={["#1a0b10", "#5a1a14", "#c4441c"]} />
        </defs>
        <rect width={1080} height={1920} fill="url(#g-cielo)" />
        {/* humo */}
        {[0, 1, 2].map((i) => (
          <ellipse key={i} cx={200 + i * 340 + Math.sin(f / 40 + i) * 40} cy={420 - i * 40} rx={320} ry={120} fill="#2a1414" opacity={0.5} />
        ))}
        {/* pueblo en llamas (siluetas) */}
        <g fill="#1d0f0e" stroke={INK} strokeWidth={6}>
          <path d="M -20 1250 L -20 980 L 120 900 L 260 980 L 260 1250 Z" />
          <path d="M 230 1250 L 230 1020 L 330 1020 L 330 880 L 470 880 L 470 1250 Z" />
          <path d="M 640 1250 L 640 940 L 780 840 L 920 940 L 920 1250 Z" />
          <path d="M 900 1250 L 900 1000 L 1100 1000 L 1100 1250 Z" />
        </g>
        {[
          [70, 1060],
          [380, 960],
          [700, 1000],
          [840, 1000],
          [990, 1080],
        ].map(([x, y], i) => (
          <rect key={i} x={x} y={y} width={46} height={60} fill="#ffb347" opacity={0.6 + 0.4 * Math.abs(Math.sin(f / 6 + i))} stroke={INK} strokeWidth={5} />
        ))}
        <Llamas x={140} y={930} s={1.1} semilla={1} />
        <Llamas x={420} y={900} s={0.9} semilla={2} />
        <Llamas x={800} y={870} s={1.2} semilla={3} />
        <rect y={1250} width={1080} height={700} fill="#140a09" />
        <Particulas n={40} color="#ffb04a" semilla={3} velocidad={1.3} tam={[3, 8]} />
        <Persona x={540} y={1060} s={1.35} aspecto={LEO.cuervo} expr="serio" bordeLuz="#ff8a3d" parpadeo={parpadeoEn(f, 1)} respirar={f / 90} />
      </Camara>
      <Vineta fuerza={0.6} />
      <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <TextoGrande x={540} y={250} texto="¿Y SI NACIERAS" tam={110} escala={t1} rot={-3} />
        <TextoGrande x={540} y={390} texto="SOLDADO DE ÉLITE?" tam={110} color="#ff6a3d" escala={t2} rot={-3} />
      </svg>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- EDAD 0
export const Edad0: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const p = f / dur;
  // a partir de "solo mira a todos" mueve los ojos de lado a lado
  const mirar = p > 0.62 ? Math.sin((f - dur * 0.62) / 7) : 0;
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.02, 1.12]} origen={[540, 1000]}>
        <rect width={1080} height={1920} fill="#efe4cf" />
        <rect y={560} width={1080} height={26} fill="#24375a" />
        <rect y={600} width={1080} height={10} fill="#24375a" />
        {/* ventana */}
        <g>
          <rect x={-40} y={700} width={250} height={330} fill="#bcd7ee" stroke={INK} strokeWidth={10} />
          <ellipse cx={60 + Math.sin(f / 50) * 20} cy={800} rx={90} ry={28} fill="#fff" opacity={0.8} />
          <rect x={-40} y={1030} width={280} height={22} fill="#d8c6a4" stroke={INK} strokeWidth={8} />
        </g>
        {/* cuadro en la pared */}
        <rect x={840} y={700} width={170} height={210} fill="#f8f3e8" stroke={INK} strokeWidth={9} />
        <path d="M 860 880 L 910 800 L 950 850 L 975 820 L 995 880 Z" fill="#8bb07a" stroke={INK} strokeWidth={5} />
        <rect y={1450} width={1080} height={500} fill="#b98b5e" />
        <rect y={1450} width={1080} height={14} fill="#8a6440" />
        <Persona x={540} y={1060} s={1.3} aspecto={LEO.bebe} expr="enojado" mirar={mirar} parpadeo={parpadeoEn(f, 2)} respirar={f / 70} />
        {/* cuna por delante */}
        <g>
          {Array.from({ length: 15 }, (_, i) => (
            <rect key={i} x={20 + i * 74} y={1240} width={26} height={460} fill="#fbf8f1" stroke={INK} strokeWidth={7} />
          ))}
          <rect x={-20} y={1210} width={1120} height={48} rx={22} fill="#fbf8f1" stroke={INK} strokeWidth={10} />
          <rect x={-20} y={1680} width={1120} height={40} fill="#fbf8f1" stroke={INK} strokeWidth={10} />
        </g>
        <MarcaEnojo x={850} y={760} s={1.3} desde={Math.round(dur * 0.45)} />
      </Camara>
      <TituloEdad edad="0" />
      <Etiqueta texto="NI UNA LÁGRIMA" x={300} y={560} hacia={[420, 900]} desde={Math.round(dur * 0.45)} tam={60} />
      <Destello />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- EDAD 7
const Torre: React.FC = () => (
  <g stroke={INK} strokeWidth={9} strokeLinejoin="round">
    <path d="M 620 1500 L 680 900 M 940 1500 L 880 900 M 650 1200 L 910 1200 M 640 1350 L 925 1350" fill="none" />
    <path d="M 655 1200 L 905 1350 M 905 1200 L 655 1350" fill="none" strokeWidth={6} />
    <rect x={600} y={620} width={360} height={290} rx={20} fill="#c75b48" />
    <path d="M 590 630 Q 780 520 970 630 Z" fill="#9b3e30" />
    <rect x={600} y={880} width={360} height={30} fill="#9b3e30" />
    <text x={780} y={790} textAnchor="middle" fontFamily="Lilita" fontSize={64} fill="#fff" stroke="none">
      PUEBLO
    </text>
    {/* escalera */}
    <path d="M 560 1500 L 560 640 M 600 1500 L 600 640" fill="none" strokeWidth={7} />
    {Array.from({ length: 18 }, (_, i) => (
      <path key={i} d={`M 560 ${1480 - i * 48} L 600 ${1480 - i * 48}`} strokeWidth={6} />
    ))}
  </g>
);

export const Edad7: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const corte = Math.round(dur * 0.56);
  const subida = interpolate(f, [8, corte - 6], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const pelota = Math.abs(Math.sin(f / 7)) * 120;
  return (
    <AbsoluteFill>
      <Sequence durationInFrames={corte}>
        <Camara dur={corte} zoom={[1.0, 1.1]} origen={[600, 900]}>
          <defs>
            <Degradado id="g-dia" c={["#6fc0ef", "#bfe6fb"]} />
          </defs>
          <rect width={1080} height={1920} fill="url(#g-dia)" />
          {[0, 1].map((i) => (
            <ellipse key={i} cx={((f * (0.6 + i * 0.4) + i * 500) % 1400) - 160} cy={300 + i * 180} rx={130} ry={40} fill="#fff" opacity={0.9} />
          ))}
          <path d="M -50 1380 Q 300 1180 640 1340 Q 900 1200 1150 1330 L 1150 1950 L -50 1950 Z" fill="#7cbf5c" stroke={INK} strokeWidth={9} />
          <rect y={1500} width={1080} height={450} fill="#69a84c" />
          <Torre />
          {/* niños jugando a la pelota */}
          <Persona x={150} y={1560} s={0.24} aspecto={{ pelo: "corto", ropa: "camiseta", colorRopa: "#3f7fd0" }} expr="feliz" />
          <Persona x={380} y={1580} s={0.24} aspecto={{ pelo: "despeinado", ropa: "camiseta", colorRopa: "#f2b73a", colorPelo: "#8a5a2b" }} expr="feliz" />
          <circle cx={265} cy={1600 - pelota} r={26} fill="#fff" stroke={INK} strokeWidth={7} />
          {/* Leo trepando */}
          <Persona x={580} y={interpolate(subida, [0, 1], [1450, 560])} s={0.22} aspecto={LEO.nino} expr="determinado" />
        </Camara>
        <Etiqueta texto="LEO" x={330} y={interpolate(subida, [0, 1], [1220, 420])} hacia={[540, interpolate(subida, [0, 1], [1380, 520])]} desde={14} tam={70} />
      </Sequence>
      <Sequence from={corte}>
        <Edad7Cerca dur={dur - corte} />
        <Destello />
      </Sequence>
      <TituloEdad edad="7" />
      {f < 8 && <Destello />}
    </AbsoluteFill>
  );
};

const Edad7Cerca: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const sonrisa = f > dur * 0.45;
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.05, 1.13]} origen={[540, 1000]}>
        <rect width={1080} height={1920} fill="#a9dcf7" />
        <path d="M -50 1300 Q 400 1150 1150 1280 L 1150 1950 L -50 1950 Z" fill="#7cbf5c" stroke={INK} strokeWidth={9} />
        {/* rayos de fondo */}
        {Array.from({ length: 12 }, (_, i) => (
          <path key={i} d={`M 540 900 L ${540 + Math.cos(i * 0.52 + f / 80) * 1600} ${900 + Math.sin(i * 0.52 + f / 80) * 1600} L ${540 + Math.cos(i * 0.52 + 0.22 + f / 80) * 1600} ${900 + Math.sin(i * 0.52 + 0.22 + f / 80) * 1600} Z`} fill="#fff" opacity={0.18} />
        ))}
        <Persona x={540} y={930} s={1.3} aspecto={LEO.ninoYeso} expr={sonrisa ? "feliz" : "dolor"} parpadeo={parpadeoEn(f, 3)} respirar={f / 60} inclinar={sonrisa ? 4 : -3} />
      </Camara>
      <Etiqueta texto="BRAZO ROTO" x={250} y={1230} hacia={[400, 1390]} desde={6} tam={66} color="#ffd23f" />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- EDAD 15
const Pino: React.FC<{ x: number; y: number; s: number; c: string }> = ({ x, y, s, c }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} stroke={INK} strokeWidth={8 / s} strokeLinejoin="round">
    <rect x={-18} y={-40} width={36} height={120} fill="#4a3426" />
    <path d="M -130 0 L 0 -200 L 130 0 Z" fill={c} />
    <path d="M -105 -110 L 0 -300 L 105 -110 Z" fill={c} />
    <path d="M -75 -220 L 0 -390 L 75 -220 Z" fill={c} />
  </g>
);

export const Edad15: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const desaparece = interpolate(f, [dur * 0.6, dur * 0.9], [1, 0.1], clamp);
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.0, 1.08]} deriva={[-30, 0]} origen={[540, 1000]}>
        <defs>
          <Degradado id="g-tarde" c={["#f0a35e", "#e7c27f", "#7f9d63"]} />
        </defs>
        <rect width={1080} height={1920} fill="url(#g-tarde)" />
        {[60, 300, 560, 820, 1060].map((x, i) => (
          <Pino key={`a${i}`} x={x} y={1050} s={1.1} c="#7c9a64" />
        ))}
        {[-40, 200, 450, 700, 950].map((x, i) => (
          <Pino key={`b${i}`} x={x} y={1250} s={1.35} c="#55784a" />
        ))}
        <rect y={1330} width={1080} height={700} fill="#3f5a36" />
        <Persona x={290} y={1080} s={0.95} aspecto={{ pelo: "corto", barba: true, gorro: "sombrero", ropa: "guardabosques", colorPelo: "#5a3a26" }} expr="serio" parpadeo={parpadeoEn(f, 4)} mirar={0.6} respirar={f / 80} />
        <Persona x={790} y={1120} s={0.9} aspecto={LEO.teen} expr="serio" parpadeo={parpadeoEn(f, 5)} mirar={-0.6} opacidad={desaparece} respirar={f / 75} />
        <Pino x={1000} y={1700} s={1.9} c="#2f4a2b" />
        <Pino x={60} y={1760} s={1.7} c="#2f4a2b" />
        <Particulas n={18} color="#c98a3a" semilla={7} velocidad={0.7} subir={false} tam={[10, 18]} forma="hoja" />
      </Camara>
      <TituloEdad edad="15" />
      <Etiqueta texto="PAPÁ" x={210} y={560} hacia={[260, 780]} desde={Math.round(dur * 0.15)} tam={66} />
      {f > dur * 0.3 && f < dur * 0.6 && (
        <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
          <TextoGrande x={560} y={820} texto="SHHH..." tam={80} rot={-6} />
        </svg>
      )}
      <Destello />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- EDAD 18
export const Edad18: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const corte = Math.round(dur * 0.7);
  const cuenta = Math.round(interpolate(f, [dur * 0.3, dur * 0.6], [100, 3], { ...clamp, easing: Easing.out(Easing.cubic) }));
  const caen = interpolate(f, [dur * 0.3, dur * 0.6], [0, 1], clamp);
  const quedan = new Set([2, 6, 9]);
  return (
    <AbsoluteFill>
      <Sequence durationInFrames={corte}>
        <Camara dur={corte} zoom={[1.0, 1.06]} origen={[540, 1100]}>
          <defs>
            <Degradado id="g-gris" c={["#8fa3b5", "#c9d3d9"]} />
          </defs>
          <rect width={1080} height={1920} fill="url(#g-gris)" />
          {/* muro de obstáculos y alambre */}
          <rect x={100} y={760} width={880} height={200} fill="#8a6a4a" stroke={INK} strokeWidth={9} />
          {[0, 1, 2, 3].map((i) => (
            <path key={i} d={`M ${100 + i * 220} 760 L ${100 + i * 220} 960`} stroke={INK} strokeWidth={6} />
          ))}
          <rect y={950} width={1080} height={1000} fill="#6d5a40" />
          {Array.from({ length: 12 }, (_, i) => {
            const fila = Math.floor(i / 6);
            const x = 110 + (i % 6) * 172 + fila * 60;
            const y = 1180 + fila * 260;
            const cae = quedan.has(i) ? 0 : Math.min(1, Math.max(0, caen * 1.6 - (i % 5) * 0.14));
            return (
              <Persona
                key={i}
                x={x}
                y={y + cae * 300}
                s={0.33}
                aspecto={{ pelo: "rapado", ropa: "recluta", piel: ["#f3c9a1", "#c99a7a", "#8d5d3f", "#e9b88f"][i % 4], colorPelo: ["#2a201c", "#6b4a2a", "#111"][i % 3] }}
                expr={cae > 0 ? "dolor" : i === 6 ? "determinado" : "serio"}
                opacidad={1 - cae}
                inclinar={cae * 40 * (i % 2 ? 1 : -1)}
                parpadeo={parpadeoEn(f, i)}
              />
            );
          })}
          <rect y={1800} width={1080} height={200} fill="#5a4a34" />
        </Camara>
        <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
          <TextoGrande x={540} y={600} texto={`${cuenta} RECLUTAS`} tam={110} color={cuenta <= 3 ? "#ff6a3d" : "#ffffff"} escala={1 + (f > dur * 0.6 && f < dur * 0.65 ? 0.12 : 0)} />
        </svg>
      </Sequence>
      <Sequence from={corte}>
        <Edad18Ganador dur={dur - corte} />
        <Destello />
      </Sequence>
      <TituloEdad edad="18" />
      {f < 8 && <Destello />}
    </AbsoluteFill>
  );
};

const Edad18Ganador: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const m = spring({ frame: f - 6, fps, config: { damping: 8, stiffness: 160 } });
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.06, 1.12]} origen={[540, 1000]}>
        <rect width={1080} height={1920} fill="#f2c14e" />
        {Array.from({ length: 14 }, (_, i) => (
          <path key={i} d={`M 540 1000 L ${540 + Math.cos(i * 0.45 + f / 60) * 1700} ${1000 + Math.sin(i * 0.45 + f / 60) * 1700} L ${540 + Math.cos(i * 0.45 + 0.2 + f / 60) * 1700} ${1000 + Math.sin(i * 0.45 + 0.2 + f / 60) * 1700} Z`} fill="#fff" opacity={0.25} />
        ))}
        <Persona x={540} y={1020} s={1.3} aspecto={LEO.recluta} expr="determinado" parpadeo={parpadeoEn(f, 6)} respirar={f / 60} />
        {/* medalla */}
        <g transform={`translate(540 1440) scale(${m})`}>
          <path d="M -60 -150 L -20 0 L 20 0 L 60 -150" fill="#c8372d" stroke={INK} strokeWidth={9} strokeLinejoin="round" />
          <circle r={80} fill="#ffcf3a" stroke={INK} strokeWidth={10} />
          <circle r={58} fill="none" stroke="#d69b18" strokeWidth={8} />
          <text y={30} textAnchor="middle" fontFamily="Lilita" fontSize={90} fill="#8a5a08">
            1°
          </text>
        </g>
      </Camara>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <TextoGrande x={540} y={560} texto="¡PRIMERO!" tam={120} color="#ffffff" escala={m} rot={-4} />
      </svg>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- EDAD 24
export const Edad24: React.FC<P> = ({ dur }) => {
  const corte = Math.round(dur * 0.55);
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Sequence durationInFrames={corte}>
        <Expediente dur={corte} />
      </Sequence>
      <Sequence from={corte}>
        <Revelacion dur={dur - corte} />
        <Destello color="#e8382e" />
      </Sequence>
      <TituloEdad edad="24" />
      {f < 8 && <Destello />}
    </AbsoluteFill>
  );
};

const Expediente: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sello = spring({ frame: f - Math.round(dur * 0.35), fps, config: { damping: 11, stiffness: 260 } });
  const golpe = f > dur * 0.35 && f < dur * 0.35 + 5 ? 1 : 0;
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.0, 1.1]} temblor={golpe * 1.5} origen={[540, 1150]}>
        <rect width={1080} height={1920} fill="#17191e" />
        {/* cono de la lámpara */}
        <path d="M 470 500 L 610 500 L 1000 1500 L 80 1500 Z" fill="#f6e3a1" opacity={0.18} />
        <path d="M 430 420 Q 540 330 650 420 L 620 500 L 460 500 Z" fill="#3a3d44" stroke={INK} strokeWidth={9} />
        <rect x={530} y={0} width={20} height={350} fill="#2a2c31" />
        <rect y={1400} width={1080} height={600} fill="#4a3324" stroke={INK} strokeWidth={10} />
        {/* carpeta */}
        <g transform="translate(540 1180) rotate(-4)">
          <rect x={-330} y={-230} width={660} height={460} rx={14} fill="#d9b679" stroke={INK} strokeWidth={10} />
          <rect x={-330} y={-262} width={220} height={50} rx={10} fill="#d9b679" stroke={INK} strokeWidth={10} />
          <rect x={-250} y={-150} width={200} height={240} fill="#eee" stroke={INK} strokeWidth={7} />
          <g transform="translate(-150 -20) scale(0.3)">
            <Persona x={0} y={0} aspecto={LEO.recluta} expr="serio" />
          </g>
          {[0, 1, 2, 3].map((i) => (
            <rect key={i} x={0} y={-140 + i * 60} width={260 - i * 40} height={18} rx={8} fill="#8f7a55" />
          ))}
          <g transform={`rotate(-14) scale(${interpolate(sello, [0, 1], [2.4, 1])})`} opacity={sello}>
            <rect x={-300} y={20} width={600} height={130} rx={12} fill="none" stroke="#d1302a" strokeWidth={14} />
            <text x={0} y={115} textAnchor="middle" fontFamily="Lilita" fontSize={96} fill="#d1302a">
              CLASIFICADO
            </text>
          </g>
        </g>
      </Camara>
      <Vineta fuerza={0.7} />
    </AbsoluteFill>
  );
};

const Cuervo: React.FC<{ f: number; x0: number; y0: number; s?: number; vel?: number }> = ({ f, x0, y0, s = 1, vel = 14 }) => {
  const ala = Math.sin(f / 2.2) * 30;
  return (
    <g transform={`translate(${x0 + f * vel} ${y0 - f * 2 + Math.sin(f / 8) * 20}) scale(${s})`} fill="#0d0d10">
      <ellipse rx={70} ry={30} />
      <circle cx={70} cy={-14} r={28} />
      <path d="M 92 -16 L 140 -4 L 92 2 Z" />
      <path d="M -70 0 L -140 -20 L -130 20 Z" />
      <path d={`M -20 -10 Q 10 ${-90 - ala} 60 ${-120 - ala} Q 40 -40 30 -10 Z`} />
      <path d={`M -30 0 Q -10 ${-70 + ala} -60 ${-110 + ala * 1.4} Q -50 -30 -10 -6 Z`} opacity={0.85} />
      <circle cx={78} cy={-20} r={5} fill="#e8382e" />
    </g>
  );
};

const Revelacion: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const nombre = spring({ frame: f - Math.round(dur * 0.55), fps, config: { damping: 9, stiffness: 140 } });
  const sub = spring({ frame: f - 4, fps, config: { damping: 12, stiffness: 140 } });
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.08, 1.16]} origen={[540, 1000]}>
        <defs>
          <radialGradient id="g-rojo" cx="50%" cy="45%" r="70%">
            <stop offset="0" stopColor="#5a1312" />
            <stop offset="1" stopColor="#0e0a0b" />
          </radialGradient>
        </defs>
        <rect width={1080} height={1920} fill="url(#g-rojo)" />
        <Persona x={540} y={1030} s={1.35} aspecto={LEO.cuervo} expr="determinado" bordeLuz="#e8382e" parpadeo={parpadeoEn(f, 7)} respirar={f / 90} />
        {f > dur * 0.5 && <Cuervo f={f - dur * 0.5} x0={-200} y0={760} s={1.1} vel={22} />}
      </Camara>
      <Vineta fuerza={0.6} />
      <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <TextoGrande x={540} y={560} texto="NUEVO NOMBRE:" tam={76} escala={sub} />
        <TextoGrande x={540} y={1440} texto="CUERVO" tam={190} color="#e8382e" escala={nombre} rot={-4} />
      </svg>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- EDAD 27
export const Edad27: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const alarma = 0.18 + 0.14 * Math.sin(f / 5);
  const paso = Math.abs(Math.sin(f / 7));
  const explosion = (t0: number) => {
    const k = (f - t0) / 14;
    return k >= 0 && k <= 1 ? k : -1;
  };
  const exps: [number, number, number][] = [
    [6, 180, 820],
    [Math.round(dur * 0.3), 900, 760],
    [Math.round(dur * 0.55), 300, 700],
    [Math.round(dur * 0.8), 820, 880],
  ];
  const sacudida = exps.some(([t0]) => f - t0 >= 0 && f - t0 < 8) ? 1.4 : 0.35;
  const scroll = (f * 6) % 600;
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.02, 1.1]} temblor={sacudida} origen={[540, 1000]}>
        <defs>
          <Degradado id="g-noche" c={["#0c1020", "#232a44", "#3c2a33"]} />
        </defs>
        <rect width={1080} height={1920} fill="url(#g-noche)" />
        {/* ruinas desplazándose (sensación de avance) */}
        <g transform={`translate(${-scroll} 0)`} fill="#151722" stroke={INK} strokeWidth={6}>
          {[0, 600, 1200].map((ox) => (
            <g key={ox}>
              <path d={`M ${ox + 0} 1150 L ${ox + 0} 860 L ${ox + 80} 820 L ${ox + 120} 900 L ${ox + 200} 880 L ${ox + 220} 1150 Z`} />
              <path d={`M ${ox + 300} 1150 L ${ox + 300} 940 L ${ox + 360} 900 L ${ox + 420} 960 L ${ox + 500} 930 L ${ox + 520} 1150 Z`} />
            </g>
          ))}
        </g>
        {exps.map(([t0, x, y], i) => {
          const k = explosion(t0);
          if (k < 0) return null;
          return (
            <g key={i} opacity={1 - k}>
              <circle cx={x} cy={y} r={60 + k * 260} fill="#ff8a2a" />
              <circle cx={x} cy={y} r={30 + k * 160} fill="#ffd34a" />
            </g>
          );
        })}
        <rect y={1150} width={1080} height={900} fill="#1a1b22" />
        <Particulas n={30} color="#ff9a4a" semilla={11} velocidad={1.5} tam={[3, 7]} />
        {/* compañero herido cargado en la espalda */}
        <g transform={`translate(0 ${-paso * 14})`}>
          <Persona x={760} y={820} s={0.7} aspecto={{ pelo: "rapado", ropa: "tactico", gorro: "casco", piel: "#c99a7a" }} expr="dolor" inclinar={22} parpadeo={0.7} />
          <Persona x={500} y={1060} s={1.15} aspecto={LEO.cuervoCasco} expr="determinado" parpadeo={parpadeoEn(f, 8)} />
          {/* brazo del compañero sobre el hombro */}
          <path d="M 790 1060 Q 760 1200 660 1330" stroke={INK} strokeWidth={70} strokeLinecap="round" fill="none" />
          <path d="M 790 1060 Q 760 1200 660 1330" stroke="#555c44" strokeWidth={52} strokeLinecap="round" fill="none" />
          <circle cx={652} cy={1342} r={30} fill="#c99a7a" stroke={INK} strokeWidth={9} />
        </g>
      </Camara>
      <div style={{ position: "absolute", inset: 0, background: "#e01b1b", opacity: alarma, mixBlendMode: "multiply" }} />
      <Vineta fuerza={0.65} />
      <TituloEdad edad="27" color="#ff6a3d" />
      <Etiqueta texto="SU COMPAÑERO" x={760} y={560} hacia={[800, 640]} desde={Math.round(dur * 0.7)} tam={60} />
      <Destello />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- EDAD 30
export const Edad30: React.FC<P> = ({ dur }) => {
  const corte = Math.round(dur * 0.38);
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Sequence durationInFrames={corte}>
        <Misterio dur={corte} />
      </Sequence>
      <Sequence from={corte}>
        <RadioYHuida dur={dur - corte} />
        <Destello />
      </Sequence>
      <TituloEdad edad="30" />
      {f < 8 && <Destello />}
    </AbsoluteFill>
  );
};

const Misterio: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.25, 1.45]} origen={[540, 1000]}>
        <rect width={1080} height={1920} fill="#1d2028" />
        <Persona x={540} y={1000} s={1.35} aspecto={LEO.cuervo} expr="serio" mirar={Math.sin(f / 10) * 0.6} parpadeo={parpadeoEn(f, 9)} bordeLuz="#9aa3b5" />
      </Camara>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        {[
          [180, 760, 0],
          [900, 700, 6],
          [820, 1320, 12],
          [220, 1300, 18],
        ].map(([x, y, d], i) => (
          <TextoGrande key={i} x={x} y={y} texto="?" tam={150} escala={spring({ frame: f - d, fps, config: { damping: 8 } })} rot={(i % 2 ? 1 : -1) * 12} />
        ))}
      </svg>
      <Vineta fuerza={0.6} />
    </AbsoluteFill>
  );
};

const RadioYHuida: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const huida = interpolate(f, [dur * 0.55, dur * 0.95], [0, 1], { ...clamp, easing: Easing.in(Easing.quad) });
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.0, 1.04]} origen={[540, 960]}>
        {/* panel superior: radio */}
        <rect width={1080} height={1000} fill="#2a3242" />
        <g transform={`translate(540 720) rotate(${ruido(f / 3, 4) * 3})`}>
          <rect x={20} y={-330} width={24} height={150} rx={10} fill="#22252b" stroke={INK} strokeWidth={8} />
          <rect x={-130} y={-200} width={260} height={420} rx={36} fill="#3e4652" stroke={INK} strokeWidth={10} />
          <rect x={-95} y={-160} width={190} height={110} rx={12} fill="#9fe0a6" stroke={INK} strokeWidth={8} />
          <text x={0} y={-90} textAnchor="middle" fontFamily="Lilita" fontSize={44} fill="#1e4a26">
            CH 7
          </text>
          {Array.from({ length: 5 }, (_, i) => (
            <rect key={i} x={-90} y={-10 + i * 36} width={180} height={14} rx={7} fill="#262a31" />
          ))}
          <circle cx={90} cy={-185} r={12} fill={f % 10 < 5 ? "#ff4a3a" : "#5a2020"} />
        </g>
        {/* ondas */}
        {[0, 1, 2].map((i) => {
          const k = ((f / 18 + i / 3) % 1);
          return <path key={i} d={`M ${720 + k * 160} ${540 - k * 60} Q ${790 + k * 220} 640 ${720 + k * 160} ${740 + k * 60}`} stroke="#9fe0a6" strokeWidth={12} fill="none" opacity={1 - k} strokeLinecap="round" />;
        })}
        {/* panel inferior: el enemigo se retira */}
        <rect y={1000} width={1080} height={920} fill="#c9b89a" />
        <path d="M 0 1000 L 1080 1000" stroke="#fff" strokeWidth={18} />
        <path d="M 0 1000 L 1080 1000" stroke={INK} strokeWidth={6} />
        {[0, 1, 2].map((i) => (
          <g key={i} transform={`translate(${huida * (900 + i * 150)} ${Math.abs(Math.sin(f / 4 + i)) * -18 * (huida > 0 ? 1 : 0)})`}>
            <Persona x={230 + i * 300} y={1330 + (i % 2) * 70} s={0.62} aspecto={{ ropa: "enemigo", gorro: "casco", piel: ["#c99a7a", "#e9b88f", "#8d5d3f"][i] }} expr="sorpresa" mirar={1} parpadeo={0} />
            {/* gotas de sudor */}
            <path d={`M ${330 + i * 300} ${1210 + (i % 2) * 70} q 12 22 0 30 q -12 -8 0 -30 Z`} fill="#8fd0f5" stroke={INK} strokeWidth={4} />
          </g>
        ))}
      </Camara>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <TextoGrande x={540} y={300 + 0} texto="«...CUERVO...»" tam={84} color="#9fe0a6" rot={-3} escala={f > 4 ? 1 : 0} />
        {huida > 0.05 && <TextoGrande x={540} y={1150} texto="¡RETIRADA!" tam={96} color="#ff6a3d" rot={4} />}
      </svg>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- FINAL
export const Final: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const a = spring({ frame: f - 2, fps, config: { damping: 10, stiffness: 140 } });
  const b = spring({ frame: f - Math.round(dur * 0.45), fps, config: { damping: 8, stiffness: 160 } });
  const pulso = 1 + 0.05 * Math.sin(f / 4);
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.0, 1.1]} origen={[540, 1000]}>
        <defs>
          <radialGradient id="g-fin" cx="50%" cy="50%" r="70%">
            <stop offset="0" stopColor="#3a1a14" />
            <stop offset="1" stopColor="#08080a" />
          </radialGradient>
        </defs>
        <rect width={1080} height={1920} fill="url(#g-fin)" />
        <Particulas n={30} color="#ffb04a" semilla={21} velocidad={1} tam={[3, 7]} />
        <Persona x={540} y={1030} s={1.25} aspecto={LEO.cuervoCasco} expr="serio" bordeLuz="#ff8a3d" parpadeo={parpadeoEn(f, 10)} respirar={f / 90} />
      </Camara>
      <Vineta fuerza={0.6} />
      <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
        <TextoGrande x={540} y={300} texto="¿SU ÚLTIMA MISIÓN?" tam={92} escala={a} rot={-3} />
        <TextoGrande x={540} y={470} texto="PARTE 2" tam={150} color="#ff6a3d" escala={b} rot={-3} />
        <g transform={`translate(540 1400) scale(${b * pulso})`}>
          <rect x={-250} y={-70} width={500} height={130} rx={65} fill="#e8382e" stroke={INK} strokeWidth={10} />
          <text y={24} textAnchor="middle" fontFamily="Lilita" fontSize={72} fill="#fff">
            SÍGUENOS
          </text>
        </g>
      </svg>
      <Destello />
    </AbsoluteFill>
  );
};
