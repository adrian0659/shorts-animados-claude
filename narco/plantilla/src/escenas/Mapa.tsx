import React, {useEffect, useState} from 'react';
import {AbsoluteFill, continueRender, delayRender, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {geoMercator, geoPath} from 'd3-geo';
import type {FeatureCollection} from 'geojson';
import type {EscenaMapa, Punto, Ruta, Vista} from '../tipos';
import {clamp, DORADO, NARANJA, px, salida, suave} from '../util';

type Datos = {geo: FeatureCollection; ciudades: Record<string, [number, number]>};
let cache: Datos | null = null;

const useDatos = () => {
  const [datos, setDatos] = useState<Datos | null>(cache);
  const [handle] = useState(() => (cache ? null : delayRender('cargando mapa')));
  useEffect(() => {
    if (cache) return;
    Promise.all([
      fetch(staticFile('mapas/mexico.geojson')).then((r) => r.json()),
      fetch(staticFile('mapas/ciudades.json')).then((r) => r.json()),
    ]).then(([geo, ciudades]) => {
      cache = {geo, ciudades};
      setDatos(cache);
      if (handle !== null) continueRender(handle);
    });
  }, [handle]);
  return datos;
};

const C = {
  mar: '#0d1520',
  tierra: '#263447',
  tierraUSA: '#1b2533',
  borde: 'rgba(150,175,210,0.35)',
  resalte: '#9a7a52',
  ruta: 'rgba(255,255,255,0.92)',
};

const coordDe = (c: string | [number, number], ciudades: Record<string, [number, number]>) => {
  if (Array.isArray(c)) return c;
  const v = ciudades[c];
  if (!v) throw new Error(`Ciudad «${c}» no está en public/mapas/ciudades.json`);
  return v;
};

export const Mapa: React.FC<{escena: EscenaMapa; duracion: number}> = ({escena, duracion}) => {
  const datos = useDatos();
  const f = useCurrentFrame();
  const {width: W, height: H, fps} = useVideoConfig();
  const P = px(H);
  if (!datos) return <AbsoluteFill style={{backgroundColor: C.mar}} />;

  // Cámara: interpola centro y ancho (en grados) entre vista y vistaFinal.
  const v0: Vista = escena.vista;
  const v1: Vista = escena.vistaFinal ?? {centro: v0.centro, ancho: v0.ancho * 0.9};
  const t = interpolate(f, [0, Math.max(1, duracion)], [0, 1], {...clamp, easing: suave});
  const centro: [number, number] = [
    v0.centro[0] + (v1.centro[0] - v0.centro[0]) * t,
    v0.centro[1] + (v1.centro[1] - v0.centro[1]) * t,
  ];
  const ancho = Math.exp(Math.log(v0.ancho) + (Math.log(v1.ancho) - Math.log(v0.ancho)) * t);
  const proy = geoMercator()
    .center(centro)
    .scale(W / ((ancho * Math.PI) / 180))
    .translate([W / 2, H / 2]);
  const ruta = geoPath(proy);
  const resaltar = new Set(escena.resaltar ?? []);
  const oRes = interpolate(f, [Math.round(fps * 0.2), Math.round(fps * 0.7)], [0, 1], clamp);

  const sec = (s: number | undefined, def: number) => Math.round((s ?? def) * fps);

  return (
    <AbsoluteFill style={{backgroundColor: C.mar}}>
      <svg width={W} height={H}>
        <defs>
          <radialGradient id="vineta" cx="50%" cy="48%" r="70%">
            <stop offset="55%" stopColor="#000" stopOpacity={0} />
            <stop offset="100%" stopColor="#000" stopOpacity={0.7} />
          </radialGradient>
          <filter id="relieve">
            <feDropShadow dx="0" dy={P(6)} stdDeviation={P(10)} floodColor="#000" floodOpacity="0.6" />
          </filter>
        </defs>
        <g filter="url(#relieve)">
          {datos.geo.features.map((ft, i) => {
            const pais = (ft.properties as {pais: string}).pais;
            return (
              <path
                key={i}
                d={ruta(ft) ?? ''}
                fill={pais === 'MEX' ? C.tierra : C.tierraUSA}
                stroke={C.borde}
                strokeWidth={P(1.6)}
              />
            );
          })}
          {datos.geo.features
            .filter((ft) => resaltar.has((ft.properties as {nombre: string}).nombre))
            .map((ft, i) => (
              <path key={`r${i}`} d={ruta(ft) ?? ''} fill={C.resalte} opacity={oRes} stroke="#c9a679" strokeWidth={P(2)} />
            ))}
        </g>
        {(escena.rutas ?? []).map((r, i) => (
          <RutaVista key={i} ruta={r} f={f - sec(r.desde, 0.5)} dur={sec(r.duracion, 1.6)} proy={proy} ciudades={datos.ciudades} P={P} />
        ))}
        {(escena.puntos ?? []).map((p, i) => (
          <PuntoVista key={i} punto={p} f={f - sec(p.desde, 0.3)} proy={proy} ciudades={datos.ciudades} P={P} fps={fps} />
        ))}
        <rect width={W} height={H} fill="url(#vineta)" />
      </svg>
      {escena.titulo ? <TituloMapa titulo={escena.titulo} fecha={escena.fecha} f={f} P={P} /> : null}
      {escena.fuente ? (
        <div
          style={{
            position: 'absolute', left: 0, right: 0, bottom: P(330), textAlign: 'center',
            fontFamily: 'Montserrat', fontWeight: 600, fontSize: P(24), color: 'rgba(220,225,235,0.6)',
            opacity: interpolate(f, [fps * 0.4, fps * 0.8], [0, 1], clamp),
          }}
        >
          {escena.fuente}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

type Proy = ReturnType<typeof geoMercator>;

const RutaVista: React.FC<{ruta: Ruta; f: number; dur: number; proy: Proy; ciudades: Record<string, [number, number]>; P: (v: number) => number}> = ({ruta, f, dur, proy, ciudades, P}) => {
  if (f < 0) return null;
  const a = proy(coordDe(ruta.de, ciudades))!;
  const b = proy(coordDe(ruta.a, ciudades))!;
  const curva = ruta.curva ?? 0.18;
  const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2;
  const dx = b[0] - a[0], dy = b[1] - a[1];
  const cx = mx - dy * curva, cy = my + dx * curva; // punto de control
  const p = interpolate(f, [0, Math.max(1, dur)], [0, 1], {...clamp, easing: suave});
  const bez = (u: number): [number, number] => [
    (1 - u) * (1 - u) * a[0] + 2 * (1 - u) * u * cx + u * u * b[0],
    (1 - u) * (1 - u) * a[1] + 2 * (1 - u) * u * cy + u * u * b[1],
  ];
  const N = 60;
  const pts: string[] = [];
  for (let i = 0; i <= Math.ceil(N * p); i++) {
    const [x, y] = bez(Math.min(p, i / N));
    pts.push(`${x.toFixed(1)},${y.toFixed(1)}`);
  }
  const [hx, hy] = bez(p);
  const [qx, qy] = bez(Math.max(0, p - 0.01));
  const ang = (Math.atan2(hy - qy, hx - qx) * 180) / Math.PI;
  const icono = ruta.icono ?? 'avion';
  return (
    <g>
      <polyline points={pts.join(' ')} fill="none" stroke={C.ruta} strokeWidth={P(4)} strokeDasharray={`${P(3)} ${P(12)}`} strokeLinecap="round" />
      {icono !== 'ninguno' ? (
        <g transform={`translate(${hx},${hy}) rotate(${ang}) scale(${P(1)})`}>
          <Icono tipo={icono} />
        </g>
      ) : null}
    </g>
  );
};

const Icono: React.FC<{tipo: 'avion' | 'auto' | 'lancha'}> = ({tipo}) => {
  const fill = '#d8b27a';
  if (tipo === 'avion')
    return (
      <path
        fill={fill} stroke="#3a2a12" strokeWidth={1.5}
        d="M30 0 L18 -4 L4 -22 L-2 -22 L6 -4 L-12 -3 L-18 -11 L-22 -11 L-18 0 L-22 11 L-18 11 L-12 3 L6 4 L-2 22 L4 22 L18 4 Z"
      />
    );
  if (tipo === 'lancha') return <path fill={fill} stroke="#3a2a12" strokeWidth={1.5} d="M26 0 L14 -9 L-22 -9 L-22 9 L14 9 Z" />;
  return <rect x={-20} y={-10} width={40} height={20} rx={6} fill={fill} stroke="#3a2a12" strokeWidth={1.5} />;
};

const PuntoVista: React.FC<{punto: Punto; f: number; proy: Proy; ciudades: Record<string, [number, number]>; P: (v: number) => number; fps: number}> = ({punto, f, proy, ciudades, P, fps}) => {
  if (f < 0) return null;
  const [x, y] = proy(punto.coord ?? coordDe(punto.nombre, ciudades))!;
  const e = interpolate(f, [0, 8], [0, 1], {...clamp, easing: salida});
  const pulso = (f % fps) / fps;
  const col = punto.color === 'blanco' ? '#ffffff' : punto.color === 'dorado' ? DORADO : '#e0413a';
  const etiqueta = punto.etiqueta === false ? null : punto.etiqueta ?? punto.nombre;
  return (
    <g opacity={e}>
      <circle cx={x} cy={y} r={P(10 + 26 * pulso)} fill="none" stroke={col} strokeWidth={P(3)} opacity={1 - pulso} />
      <circle cx={x} cy={y} r={P(11) * e} fill="#fff" />
      <circle cx={x} cy={y} r={P(6.5) * e} fill={col} />
      {etiqueta ? (
        <text
          x={x + P(20)} y={y + P(9)} fill="#fff"
          style={{fontFamily: 'Oswald', fontWeight: 700, fontSize: P(34), letterSpacing: P(1), textTransform: 'uppercase'}}
          stroke="rgba(0,0,0,0.6)" strokeWidth={P(5)} paintOrder="stroke"
        >
          {etiqueta}
        </text>
      ) : null}
    </g>
  );
};

const TituloMapa: React.FC<{titulo: string; fecha?: string; f: number; P: (v: number) => number}> = ({titulo, fecha, f, P}) => {
  const e = interpolate(f, [2, 12], [0, 1], {...clamp, easing: salida});
  return (
    <div style={{position: 'absolute', left: P(80), top: P(250), display: 'flex', gap: P(18)}}>
      <div style={{width: P(7), background: NARANJA, transform: `scaleY(${e})`, transformOrigin: 'top'}} />
      <div style={{opacity: e, transform: `translateX(${(1 - e) * -P(30)}px)`}}>
        <div style={{fontFamily: 'Oswald', fontWeight: 700, fontSize: P(66), color: '#fff', lineHeight: 1.05, textTransform: 'uppercase', textShadow: `0 ${P(3)}px ${P(12)}px rgba(0,0,0,0.6)`}}>
          {titulo}
        </div>
        {fecha ? (
          <div style={{fontFamily: 'Courier Prime', fontWeight: 700, fontSize: P(28), color: NARANJA, letterSpacing: P(3), marginTop: P(6), textTransform: 'uppercase'}}>
            {fecha}
          </div>
        ) : null}
      </div>
    </div>
  );
};
