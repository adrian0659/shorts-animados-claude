import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { INK } from "./personajes";

export const FUENTE = "Lilita";
export const W = 1080;
export const H = 1920;

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// Ruido suave determinista para temblores de cámara
export function ruido(t: number, semilla = 1) {
  return (
    Math.sin(t * 1.7 + semilla * 3.1) * 0.5 +
    Math.sin(t * 3.3 + semilla * 1.3) * 0.3 +
    Math.sin(t * 7.1 + semilla * 5.7) * 0.2
  );
}

// Cámara: zoom lento + deriva, con "golpe" de entrada al empezar la escena
export const Camara: React.FC<{
  children: React.ReactNode;
  dur: number; // frames
  zoom?: [number, number];
  deriva?: [number, number]; // px en x,y a lo largo de la escena
  temblor?: number;
  origen?: [number, number];
}> = ({ children, dur, zoom = [1.0, 1.08], deriva = [0, 0], temblor = 0, origen = [540, 900] }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = interpolate(f, [0, dur], [0, 1], clamp);
  const ease = Easing.inOut(Easing.sin)(p);
  const golpe = 1 + 0.06 * (1 - spring({ frame: f, fps, config: { damping: 14, stiffness: 140 } }));
  const z = interpolate(ease, [0, 1], zoom) * golpe;
  const tx = deriva[0] * ease + temblor * ruido(f / 2, 1) * 10;
  const ty = deriva[1] * ease + temblor * ruido(f / 2, 2) * 10;
  return (
    <svg viewBox={`0 0 ${W} ${H}`} width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <g transform={`translate(${origen[0] + tx} ${origen[1] + ty}) scale(${z}) translate(${-origen[0]} ${-origen[1]})`}>{children}</g>
    </svg>
  );
};

// Texto grande con contorno (estilo del formato: blanco con borde oscuro)
export const TextoGrande: React.FC<{
  x: number;
  y: number;
  texto: string;
  tam?: number;
  color?: string;
  borde?: string;
  rot?: number;
  escala?: number;
  sombra?: boolean;
}> = ({ x, y, texto, tam = 130, color = "#ffffff", borde = INK, rot = 0, escala = 1, sombra = true }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${escala})`}>
    {sombra && (
      <text x={8} y={12} textAnchor="middle" fontFamily={FUENTE} fontSize={tam} fill="#000" opacity={0.35} stroke="#000" strokeWidth={tam * 0.2} strokeLinejoin="round">
        {texto}
      </text>
    )}
    <text textAnchor="middle" fontFamily={FUENTE} fontSize={tam} fill={color} stroke={borde} strokeWidth={tam * 0.17} strokeLinejoin="round" paintOrder="stroke">
      {texto}
    </text>
  </g>
);

// Rótulo "EDAD X" que entra con rebote
export const TituloEdad: React.FC<{ edad: string; color?: string; y?: number }> = ({ edad, color = "#ffffff", y = 330 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - 3, fps, config: { damping: 9, stiffness: 160 } });
  const rot = interpolate(s, [0, 1], [-8, -3]);
  return (
    <svg viewBox={`0 0 ${W} ${H}`} width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <TextoGrande x={540} y={y} texto={`EDAD ${edad}`} tam={150} color={color} rot={rot} escala={s} />
    </svg>
  );
};

// Etiqueta con flecha curva, como "VERSION →" del formato
export const Etiqueta: React.FC<{
  texto: string;
  x: number;
  y: number;
  hacia: [number, number];
  desde: number; // frame local de aparición
  tam?: number;
  color?: string;
}> = ({ texto, x, y, hacia, desde, tam = 64, color = "#ffffff" }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - desde, fps, config: { damping: 12, stiffness: 170 } });
  const trazo = interpolate(f - desde, [4, 16], [0, 1], clamp);
  if (f < desde) return null;
  const [hx, hy] = hacia;
  const cx = (x + hx) / 2 + (hy - y) * 0.25;
  const cy = (y + hy) / 2 - (hx - x) * 0.25;
  const d = `M ${x} ${y + tam * 0.35} Q ${cx} ${cy} ${hx} ${hy}`;
  const ang = Math.atan2(hy - cy, hx - cx);
  const L = 600;
  return (
    <svg viewBox={`0 0 ${W} ${H}`} width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <path d={d} fill="none" stroke={INK} strokeWidth={16} strokeLinecap="round" strokeDasharray={L} strokeDashoffset={L * (1 - trazo)} />
      <path d={d} fill="none" stroke={color} strokeWidth={8} strokeLinecap="round" strokeDasharray={L} strokeDashoffset={L * (1 - trazo)} />
      {trazo > 0.95 && (
        <g transform={`translate(${hx} ${hy}) rotate(${(ang * 180) / Math.PI})`}>
          <path d="M 0 0 L -34 -18 L -34 18 Z" fill={color} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
        </g>
      )}
      <g transform={`translate(${x} ${y}) scale(${s})`}>
        <TextoGrande x={0} y={0} texto={texto} tam={tam} color={color} sombra={false} />
      </g>
    </svg>
  );
};

// Subtítulos: frase actual, palabra por palabra resaltada
export const Subtitulo: React.FC<{ texto: string; progreso: number; y?: number }> = ({ texto, progreso, y = 1420 }) => {
  const palabras = texto.split(" ");
  const activa = Math.min(palabras.length - 1, Math.floor(progreso * palabras.length));
  // partir en líneas de ~22 caracteres
  const lineas: string[][] = [[]];
  let largo = 0;
  palabras.forEach((p) => {
    if (largo + p.length > 22 && lineas[lineas.length - 1].length) {
      lineas.push([]);
      largo = 0;
    }
    lineas[lineas.length - 1].push(p);
    largo += p.length + 1;
  });
  let idx = 0;
  const tam = 66;
  return (
    <svg viewBox={`0 0 ${W} ${H}`} width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      {lineas.map((l, i) => (
        <text key={i} x={540} y={y + i * tam * 1.15} textAnchor="middle" fontFamily={FUENTE} fontSize={tam} strokeLinejoin="round" paintOrder="stroke" stroke={INK} strokeWidth={14}>
          {l.map((p, j) => {
            const k = idx++;
            return (
              <tspan key={j} fill={k === activa ? "#ffd23f" : "#ffffff"}>
                {(j ? " " : "") + p.toUpperCase()}
              </tspan>
            );
          })}
        </text>
      ))}
    </svg>
  );
};

// Viñeta oscura en los bordes
export const Vineta: React.FC<{ fuerza?: number }> = ({ fuerza = 0.55 }) => (
  <div
    style={{
      position: "absolute",
      inset: 0,
      background: `radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 45%, rgba(0,0,0,${fuerza}) 100%)`,
      pointerEvents: "none",
    }}
  />
);

// Destello blanco al cambiar de escena
export const Destello: React.FC<{ dur?: number; color?: string }> = ({ dur = 7, color = "#fff" }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, dur], [0.85, 0], clamp);
  return <div style={{ position: "absolute", inset: 0, background: color, opacity: o }} />;
};

// Marca de enojo (símbolo de vena) que late
export const MarcaEnojo: React.FC<{ x: number; y: number; s?: number; desde?: number }> = ({ x, y, s = 1, desde = 0 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f < desde) return null;
  const e = spring({ frame: f - desde, fps, config: { damping: 8, stiffness: 200 } });
  const late = 1 + 0.08 * Math.sin((f - desde) / 3);
  const brazo = "M 14 -48 Q 16 -16 48 -14";
  return (
    <g transform={`translate(${x} ${y}) scale(${s * e * late})`}>
      {[0, 90, 180, 270].map((r) => (
        <g key={r} transform={`rotate(${r})`}>
          <path d={brazo} fill="none" stroke={INK} strokeWidth={26} strokeLinecap="round" />
          <path d={brazo} fill="none" stroke="#e8382e" strokeWidth={14} strokeLinecap="round" />
        </g>
      ))}
    </g>
  );
};

// Partículas (brasas, hojas, polvo) deterministas
export const Particulas: React.FC<{
  n: number;
  color: string;
  semilla?: number;
  velocidad?: number;
  tam?: [number, number];
  subir?: boolean;
  opacidad?: number;
  forma?: "circulo" | "hoja";
}> = ({ n, color, semilla = 1, velocidad = 1, tam = [4, 10], subir = true, opacidad = 0.9, forma = "circulo" }) => {
  const f = useCurrentFrame();
  const items = Array.from({ length: n }, (_, i) => {
    const r1 = frac(Math.sin(i * 12.9898 + semilla * 78.233) * 43758.5453);
    const r2 = frac(Math.sin(i * 39.3468 + semilla * 11.135) * 24634.6345);
    const r3 = frac(Math.sin(i * 73.156 + semilla * 52.235) * 12414.123);
    const vy = (2 + r2 * 4) * velocidad * (subir ? -1 : 1);
    const y0 = r1 * H;
    let y = (y0 + vy * f) % H;
    if (y < 0) y += H;
    const x = r3 * W + Math.sin(f / 20 + i) * 30;
    const t = tam[0] + r2 * (tam[1] - tam[0]);
    const o = opacidad * (0.4 + 0.6 * Math.abs(Math.sin(f / 10 + i)));
    return { x, y, t, o, rot: (f * (3 + r1 * 5) + i * 40) % 360 };
  });
  return (
    <g>
      {items.map((p, i) =>
        forma === "hoja" ? (
          <ellipse key={i} cx={p.x} cy={p.y} rx={p.t} ry={p.t * 0.45} fill={color} opacity={p.o} transform={`rotate(${p.rot} ${p.x} ${p.y})`} />
        ) : (
          <circle key={i} cx={p.x} cy={p.y} r={p.t} fill={color} opacity={p.o} />
        ),
      )}
    </g>
  );
};

function frac(x: number) {
  return x - Math.floor(x);
}

// Llamas estilizadas que titilan
export const Llamas: React.FC<{ x: number; y: number; s?: number; semilla?: number }> = ({ x, y, s = 1, semilla = 0 }) => {
  const f = useCurrentFrame();
  const fl = (k: number) => Math.sin(f / 3 + k + semilla) * 0.08 + Math.sin(f / 5.3 + k * 2 + semilla) * 0.06;
  const llama = (w: number, h: number, k: number, c: string) =>
    `M ${-w} 0 Q ${-w} ${-h * 0.5} ${-w * 0.3 + fl(k) * 100} ${-h * (1 + fl(k + 1))} Q ${w * 0.1} ${-h * 0.55} ${w * 0.35} ${-h * 0.75 * (1 + fl(k + 2))} Q ${w} ${-h * 0.4} ${w} 0 Z`;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path d={llama(90, 260, 0, "")} fill="#e8521f" />
      <path d={llama(65, 190, 3, "")} fill="#f7932a" />
      <path d={llama(38, 110, 6, "")} fill="#ffd34a" />
    </g>
  );
};
