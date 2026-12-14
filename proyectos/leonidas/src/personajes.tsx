import React, { useId } from "react";

// Estilo: 2D plano, cabeza redonda grande, contorno grueso oscuro, una sombra suave en un lado,
// ojos grandes marrones con brillo, mejillas sonrosadas. Todo dibujado alrededor de (0,0) = centro de la cabeza.

export const INK = "#201a19";
export const SW = 10;

export type Expr = "neutral" | "enojado" | "feliz" | "serio" | "sorpresa" | "determinado" | "dolor";
export type Pelo = "bebe" | "corto" | "rapado" | "ninguno" | "despeinado" | "largo";
export type Ropa =
  | "pijama"
  | "camiseta"
  | "chaqueta"
  | "recluta"
  | "tactico"
  | "guardabosques"
  | "enemigo"
  | "espartano"
  | "tunica"
  | "persa"
  | "anciano"
  | "madre";
export type Gorro = "ninguno" | "sombrero" | "casco" | "gorra" | "corintio" | "tiara" | "velo";

export type Aspecto = {
  piel?: string;
  pielSombra?: string;
  pelo?: Pelo;
  colorPelo?: string;
  ropa?: Ropa;
  colorRopa?: string;
  mascara?: boolean; // pasamontañas negro de Cuervo
  cicatriz?: boolean;
  barba?: boolean;
  barbaCorta?: boolean;
  yeso?: boolean; // brazo enyesado con cabestrillo
  auricular?: boolean;
  gorro?: Gorro;
  colorOjos?: string;
  bebe?: boolean;
};

export type PersonaProps = {
  x: number;
  y: number;
  s?: number;
  aspecto: Aspecto;
  expr?: Expr;
  mirar?: number; // -1 izquierda .. 1 derecha
  parpadeo?: number; // 0 abierto .. 1 cerrado
  hablar?: number; // 0..1 apertura de boca (no se usa con máscara)
  inclinar?: number; // grados
  opacidad?: number;
  bordeLuz?: string; // color de luz de borde (contorno brillante)
  cuerpo?: boolean;
  respirar?: number; // fase 0..1
};

const R = 200;

const piel0 = "#f3c9a1";
const pielS0 = "#e2a97f";

function Ojo({
  cx,
  cy,
  r,
  mirar,
  parpadeo,
  color,
}: {
  cx: number;
  cy: number;
  r: number;
  mirar: number;
  parpadeo: number;
  color: string;
}) {
  const abierto = Math.max(0.06, 1 - parpadeo);
  const dx = mirar * r * 0.28;
  return (
    <g transform={`translate(${cx} ${cy}) scale(1 ${abierto})`}>
      <circle r={r} fill={color} stroke={INK} strokeWidth={6} />
      <circle cx={dx} cy={2} r={r * 0.58} fill="#1b1210" />
      <circle cx={dx + r * 0.3} cy={-r * 0.32} r={r * 0.27} fill="#fff" />
      <circle cx={dx - r * 0.28} cy={r * 0.3} r={r * 0.12} fill="#fff" opacity={0.85} />
    </g>
  );
}

function Cejas({ expr, y, color }: { expr: Expr; y: number; color: string }) {
  // [x exterior, y exterior, x interior, y interior] para la ceja derecha; la izquierda se refleja
  const forma: Record<Expr, [number, number, number, number]> = {
    neutral: [0.52, -0.02, 0.2, -0.04],
    enojado: [0.54, -0.1, 0.16, 0.06],
    feliz: [0.52, -0.06, 0.2, -0.08],
    serio: [0.54, -0.03, 0.17, 0.02],
    sorpresa: [0.52, -0.16, 0.2, -0.18],
    determinado: [0.54, -0.08, 0.16, 0.03],
    dolor: [0.54, 0.02, 0.17, -0.1],
  };
  const [xo, yo, xi, yi] = forma[expr];
  const w = 22;
  return (
    <g stroke={color} strokeWidth={w} strokeLinecap="round" fill="none">
      <path d={`M ${xo * R} ${y + yo * R} Q ${((xo + xi) / 2) * R} ${y + Math.min(yo, yi) * R - 10} ${xi * R} ${y + yi * R}`} />
      <path d={`M ${-xo * R} ${y + yo * R} Q ${(-(xo + xi) / 2) * R} ${y + Math.min(yo, yi) * R - 10} ${-xi * R} ${y + yi * R}`} />
    </g>
  );
}

function Boca({ expr, y, hablar }: { expr: Expr; y: number; hablar: number }) {
  if (hablar > 0.15) {
    const h = 14 + hablar * 34;
    return (
      <g transform={`translate(0 ${y})`}>
        <path d={`M -34 -4 Q 0 ${-10} 34 -4 Q 30 ${h} 0 ${h + 4} Q -30 ${h} -34 -4 Z`} fill="#5b1f1d" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
        <path d={`M -18 ${h - 2} Q 0 ${h - 14} 18 ${h - 2}`} fill="#e46a66" />
      </g>
    );
  }
  const d: Record<Expr, string> = {
    neutral: "M -26 4 Q 0 10 26 4",
    enojado: "M -34 14 Q 0 -10 34 14",
    feliz: "M -48 -6 Q 0 46 48 -6",
    serio: "M -30 6 L 30 6",
    sorpresa: "",
    determinado: "M -32 8 Q 0 0 32 10",
    dolor: "M -36 12 Q -12 0 0 10 Q 14 0 36 12",
  };
  if (expr === "sorpresa") {
    return <ellipse cx={0} cy={y + 10} rx={20} ry={26} fill="#5b1f1d" stroke={INK} strokeWidth={6} />;
  }
  if (expr === "feliz") {
    return (
      <g transform={`translate(0 ${y})`}>
        <path d="M -48 -6 Q 0 50 48 -6 Q 0 8 -48 -6 Z" fill="#5b1f1d" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
        <path d="M -40 -2 Q 0 10 40 -2 L 36 6 Q 0 16 -36 6 Z" fill="#fff" />
      </g>
    );
  }
  return <path d={d[expr]} transform={`translate(0 ${y})`} fill="none" stroke={INK} strokeWidth={9} strokeLinecap="round" />;
}

function Cuerpo({ a, respirar }: { a: Aspecto; respirar: number }) {
  const bebe = a.bebe;
  const ancho = bebe ? 0.78 : 1.05;
  const top = bebe ? R * 0.78 : R * 0.86;
  const y2 = R * 2.4;
  const sube = Math.sin(respirar * Math.PI * 2) * 5;
  const ropaColor =
    a.colorRopa ??
    ({
      pijama: "#9fc3e6",
      camiseta: "#e0574b",
      chaqueta: "#4f6b3b",
      recluta: "#6e7a4a",
      tactico: "#3d4535",
      guardabosques: "#5e7a3a",
      enemigo: "#3b3f45",
      espartano: "#b3261e",
      tunica: "#cdb894",
      persa: "#5b2d7a",
      anciano: "#e8e2d4",
      madre: "#7a2a24",
    } as Record<Ropa, string>)[a.ropa ?? "camiseta"];
  const torso = `M ${-R * ancho} ${y2} C ${-R * ancho} ${top + 60}, ${-R * 0.62} ${top + sube}, 0 ${top + sube} C ${R * 0.62} ${top + sube}, ${R * ancho} ${top + 60}, ${R * ancho} ${y2} Z`;
  return (
    <g>
      {a.ropa === "espartano" && (
        <path d={`M ${-R * 1.25} ${y2} C ${-R * 1.3} ${top + 120}, ${-R * 0.9} ${top + 30}, ${-R * 0.5} ${top + 20} L ${R * 0.5} ${top + 20} C ${R * 0.9} ${top + 30}, ${R * 1.3} ${top + 120}, ${R * 1.25} ${y2} Z`} fill="#8e1c16" stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
      )}
      {/* cuello */}
      {!a.mascara && <rect x={-R * 0.22} y={R * 0.7} width={R * 0.44} height={R * 0.3} fill={a.piel ?? piel0} stroke={INK} strokeWidth={SW} />}
      {a.mascara && <rect x={-R * 0.26} y={R * 0.7} width={R * 0.52} height={R * 0.32} fill="#26272b" stroke={INK} strokeWidth={SW} />}
      <path d={torso} fill={ropaColor} stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
      {/* sombra lateral del torso */}
      <path d={`M ${R * 0.35} ${top + 30 + sube} C ${R * 0.8} ${top + 50}, ${R * ancho - 6} ${top + 120}, ${R * ancho - 6} ${y2} L ${R * 0.55} ${y2} Z`} fill="#000" opacity={0.13} />
      {a.ropa === "pijama" && (
        <g>
          {[0, 1, 2].map((i) => (
            <circle key={i} cx={0} cy={top + 70 + i * 60} r={11} fill="#fff" stroke={INK} strokeWidth={5} />
          ))}
          <path d={`M ${-R * 0.35} ${top + 6} Q 0 ${top + 60} ${R * 0.35} ${top + 6}`} fill="none" stroke="#6f97c2" strokeWidth={12} />
        </g>
      )}
      {a.ropa === "camiseta" && (
        <path d={`M ${-R * 0.3} ${top + 4 + sube} Q 0 ${top + 50} ${R * 0.3} ${top + 4 + sube}`} fill="none" stroke={INK} strokeWidth={7} />
      )}
      {(a.ropa === "recluta" || a.ropa === "chaqueta" || a.ropa === "guardabosques") && (
        <g>
          <path d={`M ${-R * 0.34} ${top + 4 + sube} L 0 ${top + 110} L ${R * 0.34} ${top + 4 + sube}`} fill="none" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
          <rect x={-R * 0.72} y={top + 150} width={R * 0.42} height={R * 0.32} rx={10} fill="#000" opacity={0.14} stroke={INK} strokeWidth={6} />
          <rect x={R * 0.3} y={top + 150} width={R * 0.42} height={R * 0.32} rx={10} fill="#000" opacity={0.14} stroke={INK} strokeWidth={6} />
        </g>
      )}
      {a.ropa === "guardabosques" && (
        <g transform={`translate(${-R * 0.55} ${top + 90})`}>
          <path d="M 0 -26 L 22 -14 L 22 12 Q 0 30 0 30 Q 0 30 -22 12 L -22 -14 Z" fill="#d9b44a" stroke={INK} strokeWidth={5} />
        </g>
      )}
      {(a.ropa === "tactico" || a.ropa === "enemigo") && (
        <g>
          {/* chaleco */}
          <path d={`M ${-R * 0.78} ${y2} L ${-R * 0.7} ${top + 70} Q ${-R * 0.4} ${top + 40} ${-R * 0.26} ${top + 30} L ${R * 0.26} ${top + 30} Q ${R * 0.4} ${top + 40} ${R * 0.7} ${top + 70} L ${R * 0.78} ${y2} Z`} fill={a.ropa === "enemigo" ? "#2c2f34" : "#555c44"} stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
          {[-0.5, -0.17, 0.17].map((p, i) => (
            <rect key={i} x={R * p - 4} y={top + 150} width={R * 0.3} height={R * 0.42} rx={8} fill={a.ropa === "enemigo" ? "#3a3e44" : "#6b7354"} stroke={INK} strokeWidth={6} />
          ))}
          <rect x={R * 0.5} y={top + 150} width={R * 0.16} height={R * 0.5} rx={6} fill="#2e3226" stroke={INK} strokeWidth={6} />
          {/* parche de cuervo en el hombro */}
          {a.ropa === "tactico" && (
            <g transform={`translate(${-R * 0.86} ${top + 120}) rotate(-12)`}>
              <circle r={30} fill="#1d1e21" stroke={INK} strokeWidth={5} />
              <path d="M -18 6 Q -4 -16 10 -6 L 20 -10 L 12 0 Q 4 14 -18 6 Z" fill="#c8372d" />
            </g>
          )}
          {/* correa de radio */}
          <path d={`M ${-R * 0.24} ${top + 34} L ${-R * 0.34} ${top + 140}`} stroke={INK} strokeWidth={8} />
        </g>
      )}
      {a.ropa === "espartano" && (
        <g>
          {/* coraza de bronce musculada */}
          <path d={`M ${-R * 0.62} ${y2} L ${-R * 0.6} ${top + 60} Q ${-R * 0.3} ${top + 30 + sube} 0 ${top + 34 + sube} Q ${R * 0.3} ${top + 30 + sube} ${R * 0.6} ${top + 60} L ${R * 0.62} ${y2} Z`} fill="#d29a3c" stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
          <path d={`M ${-R * 0.42} ${top + 150} Q ${-R * 0.2} ${top + 190} 0 ${top + 150} Q ${R * 0.2} ${top + 190} ${R * 0.42} ${top + 150}`} fill="none" stroke="#9a6a1e" strokeWidth={8} />
          <path d={`M 0 ${top + 160} L 0 ${top + 330}`} stroke="#9a6a1e" strokeWidth={7} />
          <path d={`M ${-R * 0.3} ${top + 250} Q 0 ${top + 275} ${R * 0.3} ${top + 250}`} fill="none" stroke="#9a6a1e" strokeWidth={6} />
          <path d={`M ${R * 0.2} ${top + 60} L ${R * 0.55} ${top + 70} L ${R * 0.6} ${y2} L ${R * 0.62} ${y2} Z`} fill="#000" opacity={0.15} />
          {/* broche de la capa */}
          <circle cx={-R * 0.62} cy={top + 60} r={18} fill="#e8c25a" stroke={INK} strokeWidth={6} />
          <circle cx={R * 0.62} cy={top + 60} r={18} fill="#e8c25a" stroke={INK} strokeWidth={6} />
        </g>
      )}
      {a.ropa === "tunica" && (
        <g>
          <path d={`M ${-R * 0.25} ${top + 6 + sube} Q 0 ${top + 40} ${R * 0.25} ${top + 6 + sube}`} fill="none" stroke={INK} strokeWidth={7} />
          <path d={`M ${-R * 0.5} ${top + 120} l 30 40 M ${R * 0.3} ${top + 200} l 24 -30 M ${-R * 0.1} ${top + 260} l 20 26`} stroke="#9c855e" strokeWidth={7} strokeLinecap="round" />
          <path d={`M ${-R * ancho} ${top + 90} Q 0 ${top + 140} ${R * 0.2} ${top + 60}`} fill="none" stroke="#a8936c" strokeWidth={16} />
        </g>
      )}
      {a.ropa === "persa" && (
        <g>
          <path d={`M 0 ${top + sube} L 0 ${y2}`} stroke="#e3b443" strokeWidth={22} />
          <path d={`M ${-R * 0.36} ${top + 6 + sube} Q 0 ${top + 70} ${R * 0.36} ${top + 6 + sube}`} fill="none" stroke="#e3b443" strokeWidth={16} />
          {[0, 1, 2].map((i) => (
            <circle key={i} cx={0} cy={top + 140 + i * 70} r={12} fill="#7fd0c8" stroke={INK} strokeWidth={5} />
          ))}
        </g>
      )}
      {(a.ropa === "anciano" || a.ropa === "madre") && (
        <path d={`M ${-R * 0.7} ${top + 30} Q ${R * 0.1} ${top + 160} ${R * 0.55} ${y2}`} fill="none" stroke="#000" strokeOpacity={0.15} strokeWidth={26} />
      )}
      {a.yeso && (
        <g>
          {/* cabestrillo */}
          <path d={`M ${-R * 0.3} ${top + 10} L ${R * 0.5} ${top + 200}`} stroke="#f2f2f0" strokeWidth={26} />
          <path d={`M ${-R * 0.3} ${top + 10} L ${R * 0.5} ${top + 200}`} stroke={INK} strokeWidth={34} opacity={0.0} />
          <rect x={-R * 0.62} y={top + 170} width={R * 1.25} height={R * 0.42} rx={R * 0.2} fill="#fbfbf7" stroke={INK} strokeWidth={SW} />
          <path d={`M ${-R * 0.35} ${top + 200} l 20 14 M ${-R * 0.1} ${top + 188} l 14 22 M ${R * 0.2} ${top + 196} l 10 18`} stroke="#3b6fc4" strokeWidth={5} strokeLinecap="round" />
          <circle cx={R * 0.62} cy={top + 212} r={26} fill={a.piel ?? piel0} stroke={INK} strokeWidth={8} />
        </g>
      )}
    </g>
  );
}

export const Persona: React.FC<PersonaProps> = ({
  x,
  y,
  s = 1,
  aspecto: a,
  expr = "neutral",
  mirar = 0,
  parpadeo = 0,
  hablar = 0,
  inclinar = 0,
  opacidad = 1,
  bordeLuz,
  cuerpo = true,
  respirar = 0,
}) => {
  const id = useId().replace(/:/g, "");
  const piel = a.piel ?? piel0;
  const pielS = a.pielSombra ?? pielS0;
  const colorPelo = a.colorPelo ?? "#2a201c";
  const ojosY = a.bebe ? R * 0.1 : R * 0.02;
  const ojoR = a.bebe ? R * 0.17 : R * 0.15;
  const cabeza = a.mascara ? "#2a2b2f" : piel;
  const cabezaS = a.mascara ? "#1b1c1f" : pielS;
  const sube = Math.sin(respirar * Math.PI * 2) * 4;

  const contenido = (
    <g>
      {cuerpo && <Cuerpo a={a} respirar={respirar} />}
      <g transform={`translate(0 ${sube}) rotate(${inclinar})`}>
        {a.pelo === "largo" && !a.mascara && (
          <path d={`M ${-R * 1.02} ${-R * 0.2} Q ${-R * 1.2} ${R * 0.9} ${-R * 0.8} ${R * 1.15} L ${R * 0.8} ${R * 1.15} Q ${R * 1.2} ${R * 0.9} ${R * 1.02} ${-R * 0.2} Z`} fill={colorPelo} stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
        )}
        {a.gorro === "velo" && (
          <path d={`M ${-R * 1.18} ${R * 1.4} Q ${-R * 1.35} ${-R * 1.35} 0 ${-R * 1.3} Q ${R * 1.35} ${-R * 1.35} ${R * 1.18} ${R * 1.4} Z`} fill={a.colorRopa ?? "#3d2b4a"} stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
        )}
        {/* orejas */}
        {!a.mascara && a.gorro !== "corintio" && a.gorro !== "velo" && (
          <g>
            <circle cx={-R * 0.98} cy={R * 0.1} r={R * 0.2} fill={piel} stroke={INK} strokeWidth={SW} />
            <circle cx={R * 0.98} cy={R * 0.1} r={R * 0.2} fill={pielS} stroke={INK} strokeWidth={SW} />
          </g>
        )}
        <defs>
          <clipPath id={`cab${id}`}>
            <circle r={R} />
          </clipPath>
          <clipPath id={`ban${id}`}>
            <rect x={-R * 0.8} y={-R * 0.26} width={R * 1.6} height={R * 0.52} rx={R * 0.24} />
          </clipPath>
        </defs>
        <circle r={R} fill={cabeza} />
        <g clipPath={`url(#cab${id})`}>
          {/* sombra en el lado derecho */}
          <circle cx={R * 0.62} cy={R * 0.2} r={R * 0.95} fill={cabezaS} />
          <circle cx={-R * 0.12} cy={-R * 0.05} r={R * 0.98} fill={cabeza} />
          {a.mascara ? (
            <g>
              {/* franja de piel con pintura oscura alrededor de los ojos */}
              <rect x={-R * 0.8} y={-R * 0.26} width={R * 1.6} height={R * 0.52} rx={R * 0.24} fill={piel} stroke={INK} strokeWidth={8} />
              <g clipPath={`url(#ban${id})`}>
                <rect x={-R} y={-R * 0.3} width={R * 2} height={R * 0.6} fill="#3a2a24" opacity={0.42} />
                <ellipse cx={-R * 0.34} cy={ojosY} rx={R * 0.28} ry={R * 0.2} fill="#120d0c" opacity={0.55} />
                <ellipse cx={R * 0.34} cy={ojosY} rx={R * 0.28} ry={R * 0.2} fill="#120d0c" opacity={0.55} />
                <rect x={R * 0.2} y={-R * 0.3} width={R} height={R * 0.6} fill="#000" opacity={0.18} />
              </g>
              {/* costuras de la tela */}
              <path d={`M 0 ${-R} L 0 ${-R * 0.27}`} stroke="#45474d" strokeWidth={6} strokeDasharray="14 10" />
              <path d={`M ${-R * 0.5} ${R * 0.55} Q 0 ${R * 0.68} ${R * 0.5} ${R * 0.55}`} stroke="#3d3f44" strokeWidth={8} fill="none" />
              {/* franja roja de la unidad */}
              <path d={`M ${-R * 0.95} ${-R * 0.42} Q 0 ${-R * 0.62} ${R * 0.95} ${-R * 0.42}`} stroke="#c8372d" strokeWidth={14} fill="none" />
            </g>
          ) : (
            <g>
              {a.barbaCorta && (
                <path d={`M ${-R} ${R * 0.15} Q ${-R * 0.7} ${R * 0.95} 0 ${R * 1.0} Q ${R * 0.7} ${R * 0.95} ${R} ${R * 0.15} L ${R} ${R * 1.2} L ${-R} ${R * 1.2} Z`} fill="#3a2c24" opacity={0.28} />
              )}
              {a.barba && (
                <path d={`M ${-R * 0.98} ${R * 0.05} Q ${-R * 0.8} ${R * 0.98} 0 ${R * 1.05} Q ${R * 0.8} ${R * 0.98} ${R * 0.98} ${R * 0.05} Q ${R * 0.7} ${R * 0.55} ${R * 0.3} ${R * 0.5} Q 0 ${R * 0.38} ${-R * 0.3} ${R * 0.5} Q ${-R * 0.7} ${R * 0.55} ${-R * 0.98} ${R * 0.05} Z`} fill={colorPelo} stroke={INK} strokeWidth={7} />
              )}
              <PeloForma pelo={a.pelo ?? "corto"} color={colorPelo} />
            </g>
          )}
        </g>
        <circle r={R} fill="none" stroke={bordeLuz ?? INK} strokeWidth={bordeLuz ? SW + 6 : SW} />
        {bordeLuz && <circle r={R + 9} fill="none" stroke={INK} strokeWidth={6} />}
        {/* mechón de bebé por encima de la cabeza */}
        {a.pelo === "bebe" && !a.mascara && (
          <path d={`M ${-R * 0.25} ${-R * 0.92} C ${-R * 0.3} ${-R * 1.25}, ${R * 0.25} ${-R * 1.3}, ${R * 0.12} ${-R * 1.02} C ${R * 0.05} ${-R * 1.15}, ${-R * 0.12} ${-R * 1.12}, ${-R * 0.05} ${-R * 0.98}`} fill={colorPelo} stroke={INK} strokeWidth={8} strokeLinejoin="round" />
        )}
        {a.pelo === "despeinado" && !a.mascara && (
          <g fill={colorPelo} stroke={INK} strokeWidth={8} strokeLinejoin="round">
            <path d={`M ${-R * 0.5} ${-R * 0.82} L ${-R * 0.62} ${-R * 1.1} L ${-R * 0.25} ${-R * 0.95} Z`} />
            <path d={`M ${-R * 0.1} ${-R * 0.98} L ${R * 0.0} ${-R * 1.22} L ${R * 0.2} ${-R * 0.96} Z`} />
            <path d={`M ${R * 0.35} ${-R * 0.9} L ${R * 0.6} ${-R * 1.08} L ${R * 0.6} ${-R * 0.78} Z`} />
          </g>
        )}
        {/* cara */}
        <Ojo cx={-R * 0.34} cy={ojosY} r={ojoR} mirar={mirar} parpadeo={parpadeo} color={a.colorOjos ?? "#6b3f1d"} />
        <Ojo cx={R * 0.34} cy={ojosY} r={ojoR} mirar={mirar} parpadeo={parpadeo} color={a.colorOjos ?? "#6b3f1d"} />
        <Cejas expr={expr} y={ojosY - ojoR - R * 0.08} color={a.mascara ? "#141010" : colorPelo} />
        {!a.mascara && (
          <g>
            <ellipse cx={-R * 0.55} cy={R * 0.34} rx={R * 0.2} ry={R * 0.11} fill="#f08a83" opacity={0.45} />
            <ellipse cx={R * 0.55} cy={R * 0.34} rx={R * 0.2} ry={R * 0.11} fill="#f08a83" opacity={0.45} />
            <path d={`M -10 ${R * 0.26} Q 0 ${R * 0.32} 10 ${R * 0.26}`} fill="none" stroke={INK} strokeWidth={6} strokeLinecap="round" />
            <Boca expr={expr} y={R * 0.5} hablar={hablar} />
          </g>
        )}
        {a.cicatriz && (
          <g stroke="#b8665a" strokeWidth={7} strokeLinecap="round">
            <path d={`M ${R * 0.52} ${-R * 0.3} L ${R * 0.36} ${R * 0.3}`} />
            <path d={`M ${R * 0.4} ${-R * 0.18} l 26 6 M ${R * 0.44} ${-R * 0.02} l 26 6 M ${R * 0.4} ${R * 0.14} l 26 6`} strokeWidth={5} />
          </g>
        )}
        {a.auricular && (
          <g>
            <path d={`M ${-R * 1.0} ${-R * 0.1} Q ${-R * 1.08} ${-R * 1.18} 0 ${-R * 1.12} Q ${R * 1.08} ${-R * 1.18} ${R * 1.0} ${-R * 0.1}`} fill="none" stroke="#3e4a2f" strokeWidth={22} />
            <rect x={-R * 1.14} y={-R * 0.32} width={R * 0.3} height={R * 0.6} rx={18} fill="#4a5638" stroke={INK} strokeWidth={8} />
            <rect x={R * 0.84} y={-R * 0.32} width={R * 0.3} height={R * 0.6} rx={18} fill="#3c4630" stroke={INK} strokeWidth={8} />
            <path d={`M ${-R * 1.0} ${R * 0.2} Q ${-R * 0.9} ${R * 0.75} ${-R * 0.35} ${R * 0.68}`} fill="none" stroke={INK} strokeWidth={9} strokeLinecap="round" />
            <circle cx={-R * 0.33} cy={R * 0.68} r={14} fill="#2a2b2f" stroke={INK} strokeWidth={5} />
          </g>
        )}
        {a.gorro === "corintio" && (
          <g>
            {/* penacho rojo */}
            <path d={`M ${-R * 0.95} ${-R * 0.75} Q ${-R * 0.9} ${-R * 1.75} 0 ${-R * 1.78} Q ${R * 0.9} ${-R * 1.75} ${R * 0.95} ${-R * 0.75} Q 0 ${-R * 1.25} ${-R * 0.95} ${-R * 0.75} Z`} fill="#c42a1f" stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
            <path d={`M ${-R * 0.6} ${-R * 1.2} Q 0 ${-R * 1.6} ${R * 0.6} ${-R * 1.2} M ${-R * 0.75} ${-R * 1.0} Q 0 ${-R * 1.45} ${R * 0.75} ${-R * 1.0}`} fill="none" stroke="#8e1c16" strokeWidth={7} />
            {/* casco de bronce con abertura en T */}
            <path
              fillRule="evenodd"
              d={`M ${-R * 1.06} ${R * 0.95} L ${-R * 1.08} ${-R * 0.1} Q ${-R * 1.1} ${-R * 1.12} 0 ${-R * 1.12} Q ${R * 1.1} ${-R * 1.12} ${R * 1.08} ${-R * 0.1} L ${R * 1.06} ${R * 0.95} Q ${R * 0.7} ${R * 1.08} ${R * 0.24} ${R * 1.0} L ${R * 0.2} ${R * 0.24} L ${R * 0.66} ${R * 0.24} Q ${R * 0.74} ${R * 0.0} ${R * 0.64} ${-R * 0.22} L ${R * 0.09} ${-R * 0.22} L ${R * 0.09} ${R * 0.18} L ${-R * 0.09} ${R * 0.18} L ${-R * 0.09} ${-R * 0.22} L ${-R * 0.64} ${-R * 0.22} Q ${-R * 0.74} ${R * 0.0} ${-R * 0.66} ${R * 0.24} L ${-R * 0.2} ${R * 0.24} L ${-R * 0.24} ${R * 1.0} Q ${-R * 0.7} ${R * 1.08} ${-R * 1.06} ${R * 0.95} Z`}
              fill="#c98f2e"
              stroke={INK}
              strokeWidth={SW}
              strokeLinejoin="round"
            />
            {/* sombra y brillo del bronce */}
            <path d={`M ${R * 0.7} ${-R * 0.85} Q ${R * 1.05} ${-R * 0.4} ${R * 1.0} ${R * 0.9} L ${R * 0.75} ${R * 0.98} Q ${R * 0.85} ${R * 0.3} ${R * 0.7} ${R * 0.28} Q ${R * 0.85} ${-R * 0.2} ${R * 0.55} ${-R * 0.85} Z`} fill="#000" opacity={0.18} />
            <path d={`M ${-R * 0.75} ${-R * 0.55} Q ${-R * 0.6} ${-R * 0.95} ${-R * 0.2} ${-R * 0.98}`} fill="none" stroke="#f3d68a" strokeWidth={14} strokeLinecap="round" />
            <path d={`M ${-R * 1.0} ${-R * 0.3} Q 0 ${-R * 0.45} ${R * 1.0} ${-R * 0.3}`} fill="none" stroke="#9a6a1e" strokeWidth={7} />
          </g>
        )}
        {a.gorro === "tiara" && (
          <g>
            <path d={`M ${-R * 0.85} ${-R * 0.45} L ${-R * 0.75} ${-R * 1.45} L ${-R * 0.5} ${-R * 1.3} L ${-R * 0.25} ${-R * 1.5} L 0 ${-R * 1.32} L ${R * 0.25} ${-R * 1.5} L ${R * 0.5} ${-R * 1.3} L ${R * 0.75} ${-R * 1.45} L ${R * 0.85} ${-R * 0.45} Q 0 ${-R * 0.6} ${-R * 0.85} ${-R * 0.45} Z`} fill="#e3b443" stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
            <path d={`M ${-R * 0.82} ${-R * 0.75} Q 0 ${-R * 0.9} ${R * 0.82} ${-R * 0.75}`} fill="none" stroke="#b5832a" strokeWidth={10} />
            <circle cx={0} cy={-R * 1.0} r={R * 0.12} fill="#7fd0c8" stroke={INK} strokeWidth={6} />
          </g>
        )}
        {a.gorro === "velo" && (
          <path d={`M ${-R * 1.08} ${R * 0.2} Q ${-R * 1.1} ${-R * 1.22} 0 ${-R * 1.2} Q ${R * 1.1} ${-R * 1.22} ${R * 1.08} ${R * 0.2} Q ${R * 0.95} ${-R * 0.55} 0 ${-R * 0.62} Q ${-R * 0.95} ${-R * 0.55} ${-R * 1.08} ${R * 0.2} Z`} fill={a.colorRopa ?? "#3d2b4a"} stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
        )}
        {a.gorro === "sombrero" && (
          <g>
            <ellipse cx={0} cy={-R * 0.6} rx={R * 1.35} ry={R * 0.26} fill="#8a6a3c" stroke={INK} strokeWidth={SW} />
            <path d={`M ${-R * 0.72} ${-R * 0.62} Q ${-R * 0.72} ${-R * 1.35} 0 ${-R * 1.32} Q ${R * 0.72} ${-R * 1.35} ${R * 0.72} ${-R * 0.62} Z`} fill="#a07d48" stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
            <path d={`M ${-R * 0.72} ${-R * 0.76} Q 0 ${-R * 0.66} ${R * 0.72} ${-R * 0.76}`} stroke="#5a3f22" strokeWidth={22} fill="none" />
          </g>
        )}
        {a.gorro === "casco" && (
          <g>
            <path d={`M ${-R * 1.08} ${-R * 0.28} Q ${-R * 1.12} ${-R * 1.22} 0 ${-R * 1.2} Q ${R * 1.12} ${-R * 1.22} ${R * 1.08} ${-R * 0.28} Z`} fill={a.ropa === "enemigo" ? "#2f3237" : "#5b6446"} stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
            <path d={`M ${-R * 1.12} ${-R * 0.3} L ${R * 1.12} ${-R * 0.3}`} stroke={INK} strokeWidth={SW} />
            {a.ropa !== "enemigo" && (
              <g>
                <rect x={-R * 0.18} y={-R * 1.16} width={R * 0.36} height={R * 0.2} rx={6} fill="#2d3226" stroke={INK} strokeWidth={6} />
                <rect x={-R * 0.4} y={-R * 1.02} width={R * 0.8} height={R * 0.22} rx={R * 0.1} fill="#22262a" stroke={INK} strokeWidth={6} />
                <circle cx={-R * 0.2} cy={-R * 0.91} r={R * 0.08} fill="#4fd17a" opacity={0.8} />
                <circle cx={R * 0.2} cy={-R * 0.91} r={R * 0.08} fill="#4fd17a" opacity={0.8} />
              </g>
            )}
          </g>
        )}
        {a.gorro === "gorra" && (
          <g>
            <path d={`M ${-R * 0.98} ${-R * 0.3} Q ${-R} ${-R * 1.15} 0 ${-R * 1.12} Q ${R} ${-R * 1.15} ${R * 0.98} ${-R * 0.3} Z`} fill={a.colorRopa ?? "#6e7a4a"} stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
            <path d={`M ${-R * 1.0} ${-R * 0.3} Q 0 ${-R * 0.12} ${R * 1.25} ${-R * 0.26}`} fill="#4f5935" stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
          </g>
        )}
      </g>
    </g>
  );

  return (
    <g transform={`translate(${x} ${y}) scale(${s})`} opacity={opacidad}>
      {contenido}
    </g>
  );
};

function PeloForma({ pelo, color }: { pelo: Pelo; color: string }) {
  if (pelo === "ninguno" || pelo === "bebe") {
    if (pelo === "bebe") {
      return <path d={`M ${-R * 0.5} ${-R * 0.88} Q 0 ${-R * 0.7} ${R * 0.5} ${-R * 0.88} L ${R * 0.5} ${-R * 1.1} L ${-R * 0.5} ${-R * 1.1} Z`} fill={color} stroke={INK} strokeWidth={7} />;
    }
    return null;
  }
  if (pelo === "rapado") {
    return <path d={`M ${-R * 1.1} ${-R * 0.25} Q ${-R * 0.8} ${-R * 0.62} 0 ${-R * 0.66} Q ${R * 0.8} ${-R * 0.62} ${R * 1.1} ${-R * 0.25} L ${R * 1.1} ${-R * 1.2} L ${-R * 1.1} ${-R * 1.2} Z`} fill={color} opacity={0.82} />;
  }
  // corto / despeinado / largo: flequillo con ondas
  return (
    <path
      d={`M ${-R * 1.1} ${-R * 0.05} L ${-R * 0.96} ${-R * 0.18} Q ${-R * 0.8} ${-R * 0.5} ${-R * 0.55} ${-R * 0.42} Q ${-R * 0.42} ${-R * 0.66} ${-R * 0.12} ${-R * 0.5} Q ${R * 0.08} ${-R * 0.7} ${R * 0.32} ${-R * 0.5} Q ${R * 0.6} ${-R * 0.6} ${R * 0.78} ${-R * 0.4} Q ${R * 0.92} ${-R * 0.3} ${R * 1.0} ${-R * 0.1} L ${R * 1.1} ${-R * 0.05} L ${R * 1.1} ${-R * 1.2} L ${-R * 1.1} ${-R * 1.2} Z`}
      fill={color}
      stroke={INK}
      strokeWidth={8}
      strokeLinejoin="round"
    />
  );
}

// ---------- Leónidas en cada edad ----------
const PELO_L = "#3a2618";
export const LEONIDAS = {
  bebe: { bebe: true, pelo: "bebe", ropa: "tunica", colorRopa: "#efe6d0", colorPelo: PELO_L } as Aspecto,
  nino: { pelo: "rapado", ropa: "tunica", colorPelo: PELO_L } as Aspecto,
  joven: { pelo: "largo", ropa: "espartano", colorPelo: PELO_L, barbaCorta: true } as Aspecto,
  jovenCasco: { pelo: "largo", ropa: "espartano", colorPelo: PELO_L, barbaCorta: true, gorro: "corintio" } as Aspecto,
  rey: { pelo: "largo", ropa: "espartano", colorPelo: "#4a3426", barba: true } as Aspecto,
  reyCasco: { pelo: "largo", ropa: "espartano", colorPelo: "#5a4636", barba: true, gorro: "corintio" } as Aspecto,
  viejo: { pelo: "largo", ropa: "espartano", colorPelo: "#8f8a84", barba: true, cicatriz: true } as Aspecto,
  viejoCasco: { pelo: "largo", ropa: "espartano", colorPelo: "#8f8a84", barba: true, gorro: "corintio" } as Aspecto,
};
export const OTROS = {
  anciano: { pelo: "ninguno", barba: true, colorPelo: "#d9d4cc", ropa: "anciano" } as Aspecto,
  anciano2: { pelo: "largo", barba: true, colorPelo: "#bdb6aa", ropa: "anciano", piel: "#e7b994" } as Aspecto,
  padreRey: { pelo: "largo", barba: true, colorPelo: "#6a5644", ropa: "espartano" } as Aspecto,
  madre: { gorro: "velo", ropa: "madre", colorRopa: "#7a2a24" } as Aspecto,
  oraculo: { gorro: "velo", ropa: "anciano", colorRopa: "#e8e2d4", colorOjos: "#3a6a8a" } as Aspecto,
  jerjes: { pelo: "corto", barba: true, colorPelo: "#140e0c", ropa: "persa", gorro: "tiara", piel: "#d9a77c" } as Aspecto,
  persa: { pelo: "corto", barba: true, colorPelo: "#1c1410", ropa: "persa", colorRopa: "#2f4d6e", piel: "#c99a7a" } as Aspecto,
  traidor: { pelo: "despeinado", barba: true, colorPelo: "#3b3026", ropa: "tunica", colorRopa: "#8a7a5a", piel: "#d9a77c" } as Aspecto,
};

// parpadeo determinista: cada ~3 s un parpadeo de 5 frames
export function parpadeoEn(frame: number, semilla = 0): number {
  const periodo = 88 + (semilla % 5) * 9;
  const f = (frame + semilla * 37) % periodo;
  if (f < 2) return f / 2;
  if (f < 5) return 1 - (f - 2) / 3;
  return 0;
}
