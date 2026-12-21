// Página de render: arma el renderer, carga el proyecto (video.js), dibuja subtítulos palabra por palabra
// y devuelve cada cuadro como JPEG. La maneja motor/render.mjs con Playwright.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import * as kit from './kit.js';

const FUENTES = [[600, 'montserrat-latin-600-normal'], [800, 'montserrat-latin-800-normal'], [900, 'montserrat-latin-900-normal']];

function trozos(palabras) {           // agrupa palabras en frases cortas (máx. 3 palabras o hasta la puntuación)
  const res = []; let act = [];
  palabras.forEach((p, i) => {
    act.push(p);
    const fin = /[.,;:?!]$/.test(p.text) || act.length >= 3;
    if (fin || i === palabras.length - 1) { res.push(act); act = []; }
  });
  res.forEach((tr, i) => { tr.ini = tr[0].start - .06; tr.fin = res[i + 1] ? res[i + 1][0].start - .06 : tr[tr.length - 1].end + .5; });
  return res;
}
const norm = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-zñ0-9]/g, '');

window.iniciar = async ({ W, H, proyecto }) => {
  for (const [peso, arch] of FUENTES) {
    const f = new FontFace('Montserrat', `url(/node_modules/@fontsource/montserrat/files/${arch}.woff2)`, { weight: String(peso) });
    document.fonts.add(await f.load());
  }
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const pmrem = new THREE.PMREMGenerator(renderer);
  const ambiente = pmrem.fromScene(new RoomEnvironment(), .04).texture;

  const mod = await import(`/${proyecto}/video.js`);
  const palabras = await (await fetch(`/${proyecto}/palabras.json`)).json();
  const video = await mod.default({ ...kit, THREE, ambiente, W, H });
  const subs = video.subtitulos === false ? [] : trozos(palabras);
  const claves = new Set((video.claves ?? []).map(norm));

  const lienzo = document.createElement('canvas'); lienzo.width = W; lienzo.height = H; document.body.appendChild(lienzo);
  const g = lienzo.getContext('2d');

  function subtitulo(t) {
    const tr = subs.find(s => t >= s.ini && t < s.fin); if (!tr) return;
    const tam = Math.round(H * (video.subTam ?? .036)), y0 = H * (video.subY ?? .19);
    const vis = tr.filter(p => t >= p.start - .04);
    if (!vis.length) return;
    const piezas = vis.map((p, i) => {
      const clave = claves.has(norm(p.text)); const sig = vis[i + 1]; const activa = t >= p.start - .04 && (!sig || t < sig.start - .04);
      const pop = activa ? 1 + .14 * (1 - kit.salida(kit.tramo(t, p.start - .04, p.start + .12))) : 1;
      return { txt: p.text, peso: clave ? 900 : 700, pop, activa, clave };
    });
    const medir = pz => { g.font = `${pz.peso} ${tam}px Montserrat`; return g.measureText(pz.txt).width; };
    const esp = tam * .28; const anchos = piezas.map(medir);
    // repartir en líneas que quepan en el 86% del ancho
    const lineas = [[]]; let ancho = 0;
    piezas.forEach((pz, i) => { const w = anchos[i]; if (ancho + w > W * .86 && lineas[lineas.length - 1].length) { lineas.push([]); ancho = 0; } lineas[lineas.length - 1].push(i); ancho += w + esp; });
    lineas.forEach((ln, li) => {
      const tot = ln.reduce((s, i) => s + anchos[i], 0) + esp * (ln.length - 1); let x = (W - tot) / 2; const y = y0 + li * tam * 1.22;
      for (const i of ln) {
        const pz = piezas[i]; g.save(); g.translate(x + anchos[i] / 2, y); g.scale(pz.pop, pz.pop);
        g.font = `${pz.peso} ${tam}px Montserrat`; g.textAlign = 'center'; g.textBaseline = 'middle';
        g.lineJoin = 'round'; g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = tam * .35; g.shadowOffsetY = tam * .06;
        g.lineWidth = tam * .12; g.strokeStyle = 'rgba(20,14,10,.55)'; g.strokeText(pz.txt, 0, 0);
        g.shadowColor = 'transparent'; g.fillStyle = pz.clave && video.colorClave ? video.colorClave : '#ffffff'; g.fillText(pz.txt, 0, 0);
        g.restore(); x += anchos[i] + esp;
      }
    });
  }

  window.cuadro = (i, calidad = .93) => {
    const t = i / video.fps;
    const { escena, camara } = video.cuadro(t);
    if (!escena.environment) { escena.environment = ambiente; escena.environmentIntensity = video.ambiente ?? .35; }
    renderer.render(escena, camara);
    g.drawImage(renderer.domElement, 0, 0);
    // viñeta suave
    const v = g.createRadialGradient(W / 2, H * .48, H * .3, W / 2, H / 2, H * .75);
    v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, `rgba(20,10,0,${video.vineta ?? .28})`); g.fillStyle = v; g.fillRect(0, 0, W, H);
    if (video.sobre) video.sobre(g, t, W, H);
    subtitulo(t);
    for (const f of video.destellos ?? []) { const d = t - f; if (d >= 0 && d < .2) { g.fillStyle = `rgba(255,255,255,${.85 * (1 - d / .2)})`; g.fillRect(0, 0, W, H); } }
    return lienzo.toDataURL('image/jpeg', calidad);
  };
  return { fps: video.fps, duracion: video.duracion, sonidos: video.sonidos ?? [], musica: video.musica ?? {} };
};
window.listo = true;
