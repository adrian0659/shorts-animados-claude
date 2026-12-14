import React from "react";
import { AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { INK, LEONIDAS, OTROS, Persona, parpadeoEn, Aspecto } from "./personajes";
import { Camara, Destello, Etiqueta, MarcaEnojo, Particulas, TextoGrande, TituloEdad, Vineta, clamp, ruido } from "./ui";

type P = { dur: number };
const L = LEONIDAS;

const Grad: React.FC<{ id: string; c: string[] }> = ({ id, c }) => (
  <linearGradient id={id} x1="0" y1="0" x2="0" y2="1">
    {c.map((col, i) => (
      <stop key={i} offset={i / (c.length - 1)} stopColor={col} />
    ))}
  </linearGradient>
);

const Capa: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
    {children}
  </svg>
);

const Titulo: React.FC<{ texto: string; color?: string; y?: number; tam?: number }> = ({ texto, color = "#fff", y = 330, tam = 130 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - 3, fps, config: { damping: 9, stiffness: 160 } });
  return (
    <Capa>
      <TextoGrande x={540} y={y} texto={texto} tam={tam} color={color} rot={interpolate(s, [0, 1], [-8, -3])} escala={s} />
    </Capa>
  );
};

// Escudo hoplita de bronce con la lambda (Λ) de Lacedemonia
export const Escudo: React.FC<{ x: number; y: number; s?: number; rot?: number }> = ({ x, y, s = 1, rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <circle r={150} fill="#b97f28" stroke={INK} strokeWidth={12} />
    <circle r={124} fill="#d29a3c" stroke="#9a6a1e" strokeWidth={8} />
    <path d="M -70 70 L 0 -80 L 70 70" fill="none" stroke="#b3261e" strokeWidth={30} strokeLinejoin="round" strokeLinecap="round" />
    <path d="M -90 -70 Q -40 -115 20 -110" fill="none" stroke="#f3d68a" strokeWidth={12} strokeLinecap="round" opacity={0.8} />
  </g>
);

const Lanza: React.FC<{ x: number; y: number; alto?: number; rot?: number }> = ({ x, y, alto = 900, rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot})`}>
    <rect x={-8} y={0} width={16} height={alto} fill="#7a5530" stroke={INK} strokeWidth={6} />
    <path d="M 0 -90 L 22 0 L -22 0 Z" fill="#c9c4b8" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
  </g>
);

// Fila de hoplitas en silueta (falange)
const Falange: React.FC<{ y: number; color?: string; n?: number; s?: number; desfase?: number }> = ({ y, color = "#2a1410", n = 9, s = 1, desfase = 0 }) => {
  const f = useCurrentFrame();
  return (
    <g fill={color} stroke={INK} strokeWidth={5}>
      {Array.from({ length: n }, (_, i) => {
        const x = (i + 0.5) * (1080 / n) + desfase;
        const b = Math.sin(f / 6 + i) * 4;
        return (
          <g key={i} transform={`translate(${x} ${y + b}) scale(${s})`}>
            <rect x={-4} y={-330} width={8} height={300} />
            <path d="M 0 -360 L 12 -330 L -12 -330 Z" />
            <path d="M -50 -190 Q -50 -260 0 -262 Q 50 -260 50 -190 L 40 -150 L -40 -150 Z" />
            <path d="M -40 -255 Q 0 -330 40 -255 Z" />
            <circle cx={0} cy={-80} r={78} />
          </g>
        );
      })}
    </g>
  );
};

const Montes: React.FC<{ y: number; c: string; c2?: string }> = ({ y, c, c2 }) => (
  <g stroke={INK} strokeWidth={8} strokeLinejoin="round">
    <path d={`M -50 ${y} L 160 ${y - 330} L 300 ${y - 200} L 520 ${y - 470} L 760 ${y - 220} L 900 ${y - 330} L 1130 ${y} Z`} fill={c} />
    <path d={`M 460 ${y - 390} L 520 ${y - 470} L 580 ${y - 400} L 545 ${y - 380} L 520 ${y - 410} L 495 ${y - 375} Z`} fill={c2 ?? "#fff"} />
  </g>
);

// ---------------------------------------------------------------- GANCHO
export const gancho: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t1 = spring({ frame: f - 4, fps, config: { damping: 10, stiffness: 150 } });
  const t2 = spring({ frame: f - Math.round(dur * 0.45), fps, config: { damping: 9, stiffness: 140 } });
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.0, 1.12]} origen={[540, 1000]}>
        <defs>
          <Grad id="g-oc" c={["#2a0f12", "#8c2b17", "#e8873a"]} />
        </defs>
        <rect width={1080} height={1920} fill="url(#g-oc)" />
        <circle cx={540} cy={980} r={330} fill="#ffcf6a" opacity={0.35} />
        <Falange y={1380} color="#2a1410" n={8} s={1.1} desfase={-40} />
        <rect y={1360} width={1080} height={600} fill="#1e0d0b" />
        <Particulas n={35} color="#ffcf8a" semilla={4} velocidad={0.6} tam={[3, 7]} />
        <Persona x={540} y={1060} s={1.3} aspecto={L.reyCasco} expr="determinado" bordeLuz="#ffb347" parpadeo={parpadeoEn(f, 1)} respirar={f / 90} />
      </Camara>
      <Vineta fuerza={0.55} />
      <Capa>
        <TextoGrande x={540} y={250} texto="¿Y SI NACIERAS" tam={115} escala={t1} rot={-3} />
        <TextoGrande x={540} y={420} texto="LEÓNIDAS?" tam={170} color="#ffc23f" escala={t2} rot={-3} />
      </Capa>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- EDAD 0
export const edad0: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const alzar = spring({ frame: f - 10, fps, config: { damping: 14 } });
  const monte = f > dur * 0.62;
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.0, 1.08]} origen={[540, 1000]}>
        <defs>
          <Grad id="g-cielo0" c={["#f6d9a0", "#f2b46d"]} />
        </defs>
        <rect width={1080} height={1920} fill="url(#g-cielo0)" />
        <Montes y={1150} c="#9a8a7a" />
        {/* columnas */}
        {[60, 1020].map((x) => (
          <g key={x}>
            <rect x={x - 55} y={560} width={110} height={900} fill="#efe6d4" stroke={INK} strokeWidth={9} />
            {[0, 1, 2].map((k) => (
              <path key={k} d={`M ${x - 25 + k * 25} 580 L ${x - 25 + k * 25} 1440`} stroke="#cfc3ab" strokeWidth={6} />
            ))}
            <rect x={x - 80} y={540} width={160} height={40} fill="#efe6d4" stroke={INK} strokeWidth={9} />
          </g>
        ))}
        <rect y={1440} width={1080} height={500} fill="#b7a47e" />
        <Persona x={230} y={1180} s={0.8} aspecto={OTROS.anciano} expr={f > dur * 0.8 ? "sorpresa" : "serio"} mirar={0.7} parpadeo={parpadeoEn(f, 2)} />
        <Persona x={850} y={1200} s={0.8} aspecto={OTROS.anciano2} expr={f > dur * 0.8 ? "sorpresa" : "serio"} mirar={-0.7} parpadeo={parpadeoEn(f, 3)} />
        {/* bebé alzado */}
        <g transform={`translate(0 ${interpolate(alzar, [0, 1], [300, 0])})`}>
          <Persona x={540} y={880} s={0.85} aspecto={L.bebe} expr="enojado" parpadeo={parpadeoEn(f, 4)} mirar={Math.sin(f / 12) * 0.5} />
          {/* manos de los ancianos */}
          <circle cx={360} cy={1100} r={44} fill="#f3c9a1" stroke={INK} strokeWidth={9} />
          <circle cx={720} cy={1100} r={44} fill="#f3c9a1" stroke={INK} strokeWidth={9} />
        </g>
        <MarcaEnojo x={800} y={680} s={1.1} desde={Math.round(dur * 0.78)} />
      </Camara>
      <TituloEdad edad="0" />
      {monte && <Etiqueta texto="EL MONTE" x={300} y={560} hacia={[480, 760]} desde={Math.round(dur * 0.62)} tam={64} />}
      <Destello />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- EDAD 7
export const edad7: React.FC<P> = ({ dur }) => {
  const corte = Math.round(dur * 0.42);
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Sequence durationInFrames={corte}>
        <Hermanos dur={corte} />
      </Sequence>
      <Sequence from={corte}>
        <Agoge dur={dur - corte} />
        <Destello />
      </Sequence>
      <TituloEdad edad="7" />
      {f < 8 && <Destello />}
    </AbsoluteFill>
  );
};

const Hermanos: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ninos: [number, number, Aspecto, string][] = [
    [240, 0.55, { pelo: "largo", ropa: "espartano", colorPelo: "#4a3426" }, "1°"],
    [540, 0.5, { pelo: "largo", ropa: "espartano", colorPelo: "#5a3a26" }, "2°"],
    [830, 0.42, L.nino, "3°"],
  ];
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.0, 1.06]} origen={[540, 1100]}>
        <rect width={1080} height={1920} fill="#e9d3a8" />
        <rect y={560} width={1080} height={30} fill="#8e1c16" />
        <Persona x={540} y={700} s={0.7} aspecto={OTROS.padreRey} expr="serio" parpadeo={parpadeoEn(f, 5)} />
        <rect y={920} width={1080} height={1000} fill="#c7ad7c" />
        {ninos.map(([x, s, a, n], i) => {
          const e = spring({ frame: f - 8 - i * 8, fps, config: { damping: 10 } });
          return (
            <g key={i}>
              <Persona x={x} y={1200 - (0.55 - s) * 300} s={s} aspecto={a} expr={i === 2 ? "determinado" : "feliz"} parpadeo={parpadeoEn(f, 6 + i)} />
              <TextoGrande x={x} y={950 - (0.55 - s) * 300} texto={n} tam={90} escala={e} color={i === 2 ? "#ffc23f" : "#fff"} />
            </g>
          );
        })}
      </Camara>
      <Etiqueta texto="LEÓNIDAS" x={830} y={1500} hacia={[850, 1380]} desde={Math.round(dur * 0.45)} tam={62} color="#ffc23f" />
    </AbsoluteFill>
  );
};

const Agoge: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const robar = interpolate(f, [dur * 0.55, dur * 0.75], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const acercar = interpolate(f, [0, dur * 0.5], [-120, 0], clamp);
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.02, 1.1]} origen={[540, 1000]}>
        <defs>
          <Grad id="g-noche7" c={["#141a2e", "#2c3550"]} />
        </defs>
        <rect width={1080} height={1920} fill="url(#g-noche7)" />
        <circle cx={860} cy={420} r={70} fill="#f3ecd0" />
        <Montes y={1150} c="#1d2338" c2="#3a4466" />
        <rect y={1150} width={1080} height={800} fill="#2a2420" />
        {/* hoguera */}
        <ellipse cx={850} cy={1260} rx={120} ry={30} fill="#ff9a3a" opacity={0.35} />
        <Persona x={380 + acercar} y={1080} s={1.05} aspecto={L.nino} expr={robar > 0.9 ? "feliz" : "determinado"} mirar={robar > 0.9 ? 0 : Math.sin(f / 8)} parpadeo={parpadeoEn(f, 9)} />
        {/* mesa con pan */}
        <rect x={600} y={1330} width={480} height={50} fill="#6a4a2c" stroke={INK} strokeWidth={9} />
        <g transform={`translate(${interpolate(robar, [0, 1], [820, 470])} ${interpolate(robar, [0, 1], [1290, 1420]) - Math.sin(robar * Math.PI) * 120})`}>
          <ellipse rx={90} ry={50} fill="#d9963f" stroke={INK} strokeWidth={9} />
          <path d="M -40 -30 L -25 10 M 0 -40 L 10 5 M 35 -30 L 40 10" stroke="#a8692a" strokeWidth={8} strokeLinecap="round" />
        </g>
        <Particulas n={20} color="#ffb04a" semilla={8} velocidad={0.4} tam={[2, 5]} />
      </Camara>
      <Vineta fuerza={0.55} />
      {f < dur * 0.5 && <Etiqueta texto="DESCALZO Y CON HAMBRE" x={540} y={560} hacia={[420, 760]} desde={6} tam={58} />}
      {robar > 0.95 && (
        <Capa>
          <TextoGrande x={540} y={600} texto="¡QUE NO TE ATRAPEN!" tam={84} color="#ffc23f" rot={-4} />
        </Capa>
      )}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- EDAD 20
export const edad20: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const a = spring({ frame: f - Math.round(dur * 0.5), fps, config: { damping: 10 } });
  const b = spring({ frame: f - Math.round(dur * 0.75), fps, config: { damping: 8, stiffness: 160 } });
  const entrega = interpolate(f, [dur * 0.15, dur * 0.45], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.0, 1.08]} origen={[540, 1000]}>
        <defs>
          <Grad id="g-tarde20" c={["#f4c27a", "#e08d4f"]} />
        </defs>
        <rect width={1080} height={1920} fill="url(#g-tarde20)" />
        <Montes y={1100} c="#b06a48" c2="#f2e0c8" />
        <rect y={1100} width={1080} height={900} fill="#8a6a44" />
        <Persona x={250} y={1060} s={0.85} aspecto={OTROS.madre} expr="serio" mirar={0.8} parpadeo={parpadeoEn(f, 10)} />
        <Persona x={760} y={1040} s={1.0} aspecto={L.joven} expr="determinado" mirar={-0.6} parpadeo={parpadeoEn(f, 11)} respirar={f / 70} />
        <Escudo x={interpolate(entrega, [0, 1], [360, 560])} y={1430} s={0.95} rot={interpolate(entrega, [0, 1], [-20, 0])} />
      </Camara>
      <TituloEdad edad="20" />
      <Capa>
        <TextoGrande x={540} y={560} texto="CON TU ESCUDO..." tam={84} escala={a} rot={-3} />
        <TextoGrande x={540} y={680} texto="...O SOBRE ÉL" tam={110} color="#ff6a3d" escala={b} rot={-3} />
      </Capa>
      <Destello />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- EDAD 50
export const edad50: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const gris = interpolate(f, [dur * 0.1, dur * 0.35], [0, 1], clamp);
  const corte = Math.round(dur * 0.45);
  const rey = spring({ frame: f - corte, fps, config: { damping: 10 } });
  return (
    <AbsoluteFill>
      {f < corte ? (
        <Camara dur={corte} zoom={[1.0, 1.05]} origen={[540, 1000]}>
          <rect width={1080} height={1920} fill="#2b2622" />
          {[
            [290, "CLEÓMENES", { pelo: "largo", barba: true, ropa: "espartano", colorPelo: "#4a3426" } as Aspecto],
            [790, "DORIEO", { pelo: "largo", barbaCorta: true, ropa: "espartano", colorPelo: "#3a2618" } as Aspecto],
          ].map(([x, n, a], i) => (
            <g key={i} style={{ filter: `grayscale(${gris})` }}>
              <rect x={(x as number) - 210} y={700} width={420} height={560} fill="#e9d3a8" stroke={INK} strokeWidth={12} />
              <g clipPath={`url(#marco${i})`}>
                <Persona x={x as number} y={980} s={0.6} aspecto={a as Aspecto} expr="serio" />
              </g>
              <defs>
                <clipPath id={`marco${i}`}>
                  <rect x={(x as number) - 204} y={706} width={408} height={548} />
                </clipPath>
              </defs>
              <rect x={(x as number) - 210} y={700} width={420} height={560} fill="#000" opacity={gris * 0.35} />
              <TextoGrande x={x as number} y={1340} texto={n as string} tam={56} />
              <path d={`M ${(x as number) + 130} 700 L ${(x as number) + 210} 780`} stroke="#111" strokeWidth={34 * gris} />
            </g>
          ))}
        </Camara>
      ) : (
        <Camara dur={dur - corte} zoom={[1.05, 1.12]} origen={[540, 1000]}>
          <rect width={1080} height={1920} fill="#b3261e" />
          {Array.from({ length: 14 }, (_, i) => (
            <path key={i} d={`M 540 1000 L ${540 + Math.cos(i * 0.45 + f / 70) * 1700} ${1000 + Math.sin(i * 0.45 + f / 70) * 1700} L ${540 + Math.cos(i * 0.45 + 0.2 + f / 70) * 1700} ${1000 + Math.sin(i * 0.45 + 0.2 + f / 70) * 1700} Z`} fill="#ffc23f" opacity={0.25} />
          ))}
          <g transform={`translate(540 1000) scale(${rey}) translate(-540 -1000)`}>
            <Persona x={540} y={1000} s={1.25} aspecto={L.rey} expr="determinado" parpadeo={parpadeoEn(f, 12)} respirar={f / 80} />
          </g>
        </Camara>
      )}
      <TituloEdad edad="50" />
      {f >= corte && (
        <Capa>
          <TextoGrande x={540} y={560} texto="REY DE ESPARTA" tam={100} color="#ffc23f" escala={rey} rot={-3} />
        </Capa>
      )}
      {f >= corte && f < corte + 8 && <Destello />}
      <Destello />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- EDAD 60
export const edad60: React.FC<P> = ({ dur }) => {
  const c1 = Math.round(dur * 0.42);
  const c2 = Math.round(dur * 0.78);
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Sequence durationInFrames={c1}>
        <Mapa dur={c1} />
      </Sequence>
      <Sequence from={c1} durationInFrames={c2 - c1}>
        <Oraculo dur={c2 - c1} />
        <Destello color="#7fd0c8" />
      </Sequence>
      <Sequence from={c2}>
        <Trescientos dur={dur - c2} />
        <Destello />
      </Sequence>
      <TituloEdad edad="60" />
      {f < 8 && <Destello />}
    </AbsoluteFill>
  );
};

const Mapa: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const avance = interpolate(f, [6, dur * 0.85], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) });
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.0, 1.06]} origen={[540, 1100]}>
        <rect width={1080} height={1920} fill="#5aa0c8" />
        <g transform="translate(0 -160)">
        {/* Grecia estilizada */}
        <path d="M 120 760 L 330 720 L 420 820 L 380 930 L 450 1000 L 400 1080 L 470 1180 L 420 1300 L 300 1380 L 340 1250 L 250 1200 L 290 1100 L 200 1000 L 230 900 Z" fill="#e9d3a8" stroke={INK} strokeWidth={9} strokeLinejoin="round" />
        <path d="M 260 1300 L 340 1420 L 260 1520 L 180 1440 Z" fill="#e9d3a8" stroke={INK} strokeWidth={9} />
        {/* Asia Menor */}
        <path d="M 760 700 L 1100 650 L 1100 1500 L 860 1420 L 800 1250 L 720 1150 L 780 1000 L 700 880 Z" fill="#d9c08a" stroke={INK} strokeWidth={9} strokeLinejoin="round" />
        <circle cx={330} cy={1460} r={18} fill="#b3261e" stroke={INK} strokeWidth={6} />
        <text x={330} y={1530} textAnchor="middle" fontFamily="Lilita" fontSize={46} fill={INK}>
          ESPARTA
        </text>
        {/* flechas persas */}
        {[0, 1, 2].map((i) => {
          const y = 860 + i * 140;
          const x1 = 1000;
          const x2 = interpolate(avance, [0, 1], [x1, 470 + i * 20]);
          return (
            <g key={i}>
              <path d={`M ${x1} ${y + 40} Q ${(x1 + x2) / 2} ${y - 80} ${x2} ${y}`} fill="none" stroke={INK} strokeWidth={52} strokeLinecap="round" />
              <path d={`M ${x1} ${y + 40} Q ${(x1 + x2) / 2} ${y - 80} ${x2} ${y}`} fill="none" stroke="#d1302a" strokeWidth={36} strokeLinecap="round" />
              <path d={`M ${x2 - 50} ${y - 6} L ${x2 + 10} ${y - 50} L ${x2 + 14} ${y + 40} Z`} fill="#d1302a" stroke={INK} strokeWidth={7} strokeLinejoin="round" />
            </g>
          );
        })}
        </g>
        <Persona x={920} y={1180} s={0.45} aspecto={OTROS.jerjes} expr="feliz" parpadeo={parpadeoEn(f, 13)} />
      </Camara>
      <Etiqueta texto="JERJES" x={700} y={1500} hacia={[860, 1380]} desde={Math.round(dur * 0.3)} tam={64} color="#ffc23f" />
    </AbsoluteFill>
  );
};

const Oraculo: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.05, 1.15]} origen={[540, 1000]}>
        <rect width={1080} height={1920} fill="#1d1830" />
        {Array.from({ length: 8 }, (_, i) => (
          <ellipse key={i} cx={540 + Math.sin(f / 20 + i) * 260} cy={1600 - ((f * 3 + i * 200) % 1400)} rx={220} ry={90} fill="#6fbfa8" opacity={0.18} />
        ))}
        <Persona x={540} y={1050} s={1.25} aspecto={OTROS.oraculo} expr="sorpresa" bordeLuz="#7fd0c8" parpadeo={0} mirar={0} />
      </Camara>
      <Vineta fuerza={0.6} />
      <Capa>
        <TextoGrande x={540} y={560} texto="EL ORÁCULO" tam={96} color="#9fe0d0" rot={-3} />
      </Capa>
    </AbsoluteFill>
  );
};

const Trescientos: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const n = spring({ frame: f - 4, fps, config: { damping: 8, stiffness: 150 } });
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.0, 1.08]} origen={[540, 1100]}>
        <defs>
          <Grad id="g-300" c={["#3a1410", "#b3261e"]} />
        </defs>
        <rect width={1080} height={1920} fill="url(#g-300)" />
        {[0, 1, 2].map((fila) =>
          Array.from({ length: 5 }, (_, i) => (
            <Persona key={`${fila}-${i}`} x={130 + i * 205 + (fila % 2) * 100} y={1050 + fila * 260} s={0.42 + fila * 0.05} aspecto={L.jovenCasco} expr="determinado" cuerpo={fila === 2} />
          )),
        )}
      </Camara>
      <Capa>
        <TextoGrande x={540} y={680} texto="300" tam={300} color="#ffc23f" escala={n} rot={-4} />
      </Capa>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- TERMÓPILAS
export const termopilas: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const b1 = spring({ frame: f - 6, fps, config: { damping: 11 } });
  const b2 = spring({ frame: f - Math.round(dur * 0.62), fps, config: { damping: 8, stiffness: 180 } });
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.0, 1.05]} temblor={f > dur * 0.62 && f < dur * 0.62 + 6 ? 1.5 : 0} origen={[540, 960]}>
        {/* arriba: Jerjes */}
        <rect width={1080} height={960} fill="#5b2d7a" />
        {Array.from({ length: 10 }, (_, i) => (
          <rect key={i} x={i * 120} y={0} width={60} height={960} fill="#4a2366" />
        ))}
        <Persona x={300} y={640} s={0.85} aspecto={OTROS.jerjes} expr="enojado" parpadeo={parpadeoEn(f, 14)} mirar={0.5} />
        {/* abajo: el paso entre la montaña y el mar */}
        <rect y={960} width={1080} height={960} fill="#d9a35c" />
        <path d="M 0 960 L 420 960 L 300 1920 L 0 1920 Z" fill="#7a5a3a" stroke={INK} strokeWidth={9} />
        <path d="M 760 960 L 1080 960 L 1080 1920 L 860 1920 Z" fill="#3f86b0" stroke={INK} strokeWidth={9} />
        <Persona x={600} y={1430} s={0.9} aspecto={L.viejoCasco} expr="determinado" parpadeo={parpadeoEn(f, 15)} mirar={-0.3} />
        <Escudo x={780} y={1760} s={0.75} />
        <path d="M 0 960 L 1080 960" stroke="#fff" strokeWidth={18} />
        <path d="M 0 960 L 1080 960" stroke={INK} strokeWidth={6} />
      </Camara>
      <Capa>
        <g transform={`translate(760 560) scale(${b1})`}>
          <path d="M -280 -120 L 280 -120 L 280 90 L -120 90 L -230 170 L -190 90 L -280 90 Z" fill="#fff" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
          <text y={-28} textAnchor="middle" fontFamily="Lilita" fontSize={62} fill={INK}>
            ¡ENTREGA
          </text>
          <text y={50} textAnchor="middle" fontFamily="Lilita" fontSize={62} fill={INK}>
            LAS ARMAS!
          </text>
        </g>
        <g transform={`translate(540 1080) scale(${b2}) rotate(-3)`}>
          <path d="M -390 -110 L 390 -110 L 390 110 L 60 110 L 0 200 L -40 110 L -390 110 Z" fill="#ffc23f" stroke={INK} strokeWidth={12} strokeLinejoin="round" />
          <text y={10} textAnchor="middle" fontFamily="Lilita" fontSize={80} fill={INK}>
            ¡VEN A TOMARLAS!
          </text>
          <text y={80} textAnchor="middle" fontFamily="Lilita" fontSize={48} fill="#8e1c16">
            ΜΟΛΩΝ ΛΑΒΕ
          </text>
        </g>
      </Capa>
      <Titulo texto="TERMÓPILAS" y={170} tam={100} />
      <Destello />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- TRAICIÓN
export const traicion: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const c1 = Math.round(dur * 0.3);
  const c2 = Math.round(dur * 0.68);
  return (
    <AbsoluteFill>
      <Sequence durationInFrames={c1}>
        <Dias dur={c1} />
      </Sequence>
      <Sequence from={c1} durationInFrames={c2 - c1}>
        <Sendero dur={c2 - c1} />
        <Destello />
      </Sequence>
      <Sequence from={c2}>
        <SeQueda dur={dur - c2} />
        <Destello />
      </Sequence>
      {f < 8 && <Destello />}
    </AbsoluteFill>
  );
};

const Dias: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dia = Math.min(3, 1 + Math.floor((f / dur) * 3));
  const local = f - Math.floor(((dia - 1) * dur) / 3);
  const pop = spring({ frame: local, fps, config: { damping: 8, stiffness: 200 } });
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.0, 1.1]} temblor={0.5} origen={[540, 1000]}>
        <rect width={1080} height={1920} fill={["#e8a25a", "#d9773f", "#b3261e"][dia - 1]} />
        <Falange y={1500} color="#2a1410" n={6} s={1.3} desfase={-30} />
        <Persona x={540} y={1000} s={1.1} aspecto={L.viejoCasco} expr="determinado" parpadeo={parpadeoEn(f, 16)} />
        <Escudo x={300} y={1380} s={0.9} rot={-10} />
        <Lanza x={820} y={700} alto={1200} rot={8} />
      </Camara>
      <Capa>
        <TextoGrande x={540} y={360} texto={`DÍA ${dia}`} tam={150} color="#fff" escala={pop} rot={-3} />
      </Capa>
    </AbsoluteFill>
  );
};

const Sendero: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [0, dur], [0, 1], clamp);
  // camino en zigzag por la montaña
  const pts: [number, number][] = [
    [150, 1600],
    [700, 1450],
    [300, 1250],
    [800, 1080],
    [400, 900],
    [760, 760],
  ];
  const punto = (k: number): [number, number] => {
    const t = Math.max(0, Math.min(0.999, k)) * (pts.length - 1);
    const i = Math.floor(t);
    const r = t - i;
    return [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * r, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * r];
  };
  const [tx, ty] = punto(p * 0.85);
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.0, 1.08]} origen={[540, 1100]}>
        <rect width={1080} height={1920} fill="#121628" />
        <circle cx={880} cy={380} r={60} fill="#e9e3c8" />
        <path d="M -50 1800 L 540 600 L 1130 1800 Z" fill="#2c3247" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
        <path d={`M ${pts.map((q) => q.join(" ")).join(" L ")}`} fill="none" stroke="#d9c08a" strokeWidth={12} strokeDasharray="26 22" opacity={0.8} />
        {/* persas siguiendo al traidor */}
        {[0.05, 0.1, 0.15, 0.2, 0.25].map((d, i) => {
          const [x, y] = punto(Math.max(0, p * 0.85 - d));
          return (
            <g key={i} transform={`translate(${x} ${y - Math.abs(Math.sin(f / 4 + i)) * 8})`} fill="#0b0d16" stroke={INK} strokeWidth={4}>
              <circle cy={-70} r={34} />
              <path d="M -30 -100 L 0 -150 L 30 -100 Z" />
              <rect x={-36} y={-40} width={72} height={80} rx={18} />
            </g>
          );
        })}
        <Persona x={tx} y={ty - 90} s={0.3} aspecto={OTROS.traidor} expr="feliz" mirar={0.6} />
      </Camara>
      <Vineta fuerza={0.6} />
      <Etiqueta texto="TRAIDOR" x={tx < 540 ? 760 : 300} y={ty - 330} hacia={[tx + (tx < 540 ? 50 : -50), ty - 190]} desde={8} tam={70} color="#ff6a3d" />
    </AbsoluteFill>
  );
};

const SeQueda: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const se = interpolate(f, [0, dur * 0.8], [0, 1], clamp);
  const t = spring({ frame: f - Math.round(dur * 0.55), fps, config: { damping: 9 } });
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.0, 1.1]} origen={[540, 1000]}>
        <defs>
          <Grad id="g-alba" c={["#4a3a5a", "#d98a5a"]} />
        </defs>
        <rect width={1080} height={1920} fill="url(#g-alba)" />
        <rect y={1250} width={1080} height={700} fill="#6a4a34" />
        {/* aliados alejándose */}
        <g opacity={1 - se * 0.7}>
          {[0, 1, 2, 3].map((i) => (
            <g key={i} transform={`translate(${-60 - se * 260 + i * 70} ${1240 - i * 20}) scale(${0.6 - se * 0.25})`} fill="#3a2a22" stroke={INK} strokeWidth={5}>
              <circle cy={-160} r={60} />
              <rect x={-60} y={-100} width={120} height={150} rx={30} />
            </g>
          ))}
        </g>
        <Persona x={600} y={1030} s={1.2} aspecto={L.viejo} expr="determinado" parpadeo={parpadeoEn(f, 17)} mirar={-0.4} respirar={f / 80} />
      </Camara>
      <Capa>
        <TextoGrande x={540} y={430} texto="SE QUEDA" tam={150} color="#ffc23f" escala={t} rot={-4} />
      </Capa>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- LEGADO
export const legado: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const corte = Math.round(dur * 0.5);
  const v = spring({ frame: f - corte, fps, config: { damping: 9 } });
  return (
    <AbsoluteFill>
      {f < corte ? (
        <Camara dur={corte} zoom={[1.0, 1.08]} origen={[540, 1200]}>
          <defs>
            <Grad id="g-ocaso" c={["#2a1a2a", "#a8402a", "#f0a050"]} />
          </defs>
          <rect width={1080} height={1920} fill="url(#g-ocaso)" />
          <circle cx={540} cy={1180} r={260} fill="#ffcf6a" opacity={0.5} />
          <rect y={1250} width={1080} height={700} fill="#3a2418" />
          <Lanza x={620} y={760} alto={700} rot={6} />
          <Escudo x={420} y={1250} s={1.1} rot={-12} />
          {/* casco en el suelo */}
          <g transform="translate(720 1330) scale(0.55)">
            <Persona x={0} y={0} aspecto={{ gorro: "corintio", pelo: "ninguno", piel: "#1a1210", pielSombra: "#120c0a", colorOjos: "#1a1210", colorPelo: "#1a1210" }} cuerpo={false} parpadeo={1} expr="serio" />
          </g>
          <Particulas n={30} color="#ffd9a0" semilla={31} velocidad={0.4} tam={[3, 6]} />
        </Camara>
      ) : (
        <Camara dur={dur - corte} zoom={[1.05, 1.12]} origen={[540, 1000]}>
          <rect width={1080} height={1920} fill="#2f6aa0" />
          {Array.from({ length: 14 }, (_, i) => (
            <path key={i} d={`M 540 1000 L ${540 + Math.cos(i * 0.45 + f / 70) * 1700} ${1000 + Math.sin(i * 0.45 + f / 70) * 1700} L ${540 + Math.cos(i * 0.45 + 0.2 + f / 70) * 1700} ${1000 + Math.sin(i * 0.45 + 0.2 + f / 70) * 1700} Z`} fill="#fff" opacity={0.15} />
          ))}
          {/* corona de laurel */}
          <g transform={`translate(540 1000) scale(${v * 1.6})`}>
            {Array.from({ length: 9 }, (_, i) => {
              const a = (-200 + i * 22) * (Math.PI / 180);
              return (
                <g key={i}>
                  <ellipse cx={Math.cos(a) * 200} cy={Math.sin(a) * 200} rx={46} ry={20} transform={`rotate(${(a * 180) / Math.PI + 60} ${Math.cos(a) * 200} ${Math.sin(a) * 200})`} fill="#7aa84a" stroke={INK} strokeWidth={6} />
                  <ellipse cx={-Math.cos(a) * 200} cy={Math.sin(a) * 200} rx={46} ry={20} transform={`rotate(${-(a * 180) / Math.PI - 60} ${-Math.cos(a) * 200} ${Math.sin(a) * 200})`} fill="#7aa84a" stroke={INK} strokeWidth={6} />
                </g>
              );
            })}
            <Escudo x={0} y={0} s={0.9} />
          </g>
        </Camara>
      )}
      <Capa>
        {f < corte && <TextoGrande x={540} y={430} texto="LEYENDA" tam={150} color="#ffc23f" rot={-3} escala={spring({ frame: f - 10, fps, config: { damping: 10 } })} />}
        {f >= corte && <TextoGrande x={540} y={430} texto="¡GRECIA VENCE!" tam={120} color="#fff" rot={-3} escala={v} />}
      </Capa>
      {f >= corte && f < corte + 8 && <Destello />}
      <Destello />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- FINAL
export const final: React.FC<P> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const a = spring({ frame: f - 2, fps, config: { damping: 10, stiffness: 140 } });
  const b = spring({ frame: f - Math.round(dur * 0.45), fps, config: { damping: 8, stiffness: 160 } });
  const pulso = 1 + 0.05 * Math.sin(f / 4);
  return (
    <AbsoluteFill>
      <Camara dur={dur} zoom={[1.0, 1.1]} origen={[540, 1000]}>
        <defs>
          <radialGradient id="g-finL" cx="50%" cy="50%" r="70%">
            <stop offset="0" stopColor="#3a2a1a" />
            <stop offset="1" stopColor="#08080a" />
          </radialGradient>
        </defs>
        <rect width={1080} height={1920} fill="url(#g-finL)" />
        <Persona x={540} y={1030} s={1.25} aspecto={OTROS.traidor} expr="feliz" bordeLuz="#ff6a3d" mirar={Math.sin(f / 9) * 0.8} parpadeo={parpadeoEn(f, 18)} />
      </Camara>
      <Vineta fuerza={0.6} />
      <Capa>
        <TextoGrande x={540} y={300} texto="¿Y EL TRAIDOR?" tam={110} escala={a} rot={-3} />
        <TextoGrande x={540} y={470} texto="PARTE 2" tam={150} color="#ff6a3d" escala={b} rot={-3} />
        <g transform={`translate(540 1400) scale(${b * pulso})`}>
          <rect x={-250} y={-70} width={500} height={130} rx={65} fill="#b3261e" stroke={INK} strokeWidth={10} />
          <text y={24} textAnchor="middle" fontFamily="Lilita" fontSize={72} fill="#fff">
            SÍGUENOS
          </text>
        </g>
      </Capa>
      <Destello />
    </AbsoluteFill>
  );
};
