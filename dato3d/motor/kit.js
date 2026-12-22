// Kit del estilo "dato curioso 3D": materiales, texturas pintadas, personaje 3D de caricatura,
// frutas, escenarios, partículas y ayudas de cámara/tiempo. Todo determinista (mismo cuadro = misma imagen).
import * as THREE from 'three';

// ---------------------------------------------------------------- tiempo y curvas
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const suave = k => { k = clamp(k); return k * k * k * (k * (k * 6 - 15) + 10); };   // smootherstep
export const salida = k => { k = clamp(k); return 1 - Math.pow(1 - k, 3); };
export const rebote = k => { k = clamp(k); const s = 1.70158 * 1.4; return 1 + (s + 1) * Math.pow(k - 1, 3) + s * Math.pow(k - 1, 2); };
export const tramo = (t, a, b) => clamp((t - a) / (b - a));          // 0..1 dentro de [a,b]
export const pulso = (t, a, b) => Math.sin(Math.PI * tramo(t, a, b)); // 0→1→0

export function azar(semilla = 1) {   // mulberry32
  let s = semilla >>> 0;
  return () => { s = (s + 0x6D2B79F5) >>> 0; let r = Math.imul(s ^ (s >>> 15), 1 | s); r ^= r + Math.imul(r ^ (r >>> 7), 61 | r); return ((r ^ (r >>> 14)) >>> 0) / 4294967296; };
}
const col = c => new THREE.Color(c);

// ---------------------------------------------------------------- materiales
export function mat(color, o = {}) {
  return new THREE.MeshStandardMaterial({ color: col(color), roughness: o.rough ?? 0.55, metalness: 0, ...o.extra, ...(o.map ? { map: o.map } : {}) });
}
export function brillo(color, o = {}) {           // plástico suave y brillante (frutas, ojos)
  return new THREE.MeshPhysicalMaterial({ color: col(color), roughness: o.rough ?? 0.32, clearcoat: o.coat ?? 0.6, clearcoatRoughness: 0.35, ...(o.map ? { map: o.map } : {}) });
}
export function sombra(o) { o.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } }); return o; }

// ---------------------------------------------------------------- texturas pintadas (Canvas2D)
function lienzo(w, h, pintar) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  pintar(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
export const tex = {
  madera(base = '#d9a66b', veta = '#b97f45', semilla = 3) {
    const r = azar(semilla);
    return lienzo(512, 512, (g, w, h) => {
      g.fillStyle = base; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 70; i++) {
        g.strokeStyle = veta; g.globalAlpha = 0.12 + r() * 0.25; g.lineWidth = 1 + r() * 4;
        const y = r() * h; g.beginPath(); g.moveTo(0, y);
        for (let x = 0; x <= w; x += 32) g.lineTo(x, y + Math.sin(x / 70 + i) * 6 + (r() - .5) * 3);
        g.stroke();
      }
      g.globalAlpha = 1;
    });
  },
  azulejo(a = '#c8643c', b = '#b5532f', junta = '#efe0c8', n = 8, semilla = 5) {
    const r = azar(semilla);
    return lienzo(512, 512, (g, w, h) => {
      g.fillStyle = junta; g.fillRect(0, 0, w, h); const s = w / n;
      for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
        g.fillStyle = r() < .5 ? a : b; g.globalAlpha = 0.85 + r() * 0.15;
        g.beginPath(); g.roundRect(i * s + 3, j * s + 3, s - 6, s - 6, 6); g.fill();
        g.globalAlpha = 0.18; g.fillStyle = '#fff'; g.fillRect(i * s + 8, j * s + 8, s * 0.35, 4);
      }
      g.globalAlpha = 1;
    });
  },
  kraft(base = '#c49563', semilla = 7) {
    const r = azar(semilla);
    return lienzo(512, 512, (g, w, h) => {
      g.fillStyle = base; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 2500; i++) { g.fillStyle = r() < .5 ? 'rgba(90,55,20,.10)' : 'rgba(255,235,200,.10)'; g.fillRect(r() * w, r() * h, 1 + r() * 3, 1 + r() * 2); }
      for (let i = 0; i < 9; i++) {           // arrugas
        g.strokeStyle = 'rgba(90,55,25,.25)'; g.lineWidth = 2;
        g.beginPath(); let x = r() * w, y = r() * h; g.moveTo(x, y);
        for (let k = 0; k < 5; k++) { x += (r() - .5) * 140; y += (r() - .2) * 90; g.lineTo(x, y); }
        g.stroke();
      }
    });
  },
  mueble(base = '#f3e6cf', linea = '#d8c4a2') {
    return lienzo(512, 256, (g, w, h) => {
      g.fillStyle = base; g.fillRect(0, 0, w, h);
      g.strokeStyle = linea; g.lineWidth = 6;
      for (let i = 0; i < 4; i++) { g.strokeRect(i * w / 4 + 14, 18, w / 4 - 28, h - 36); }
      g.fillStyle = '#b08a58'; for (let i = 0; i < 4; i++) g.fillRect(i * w / 4 + w / 8 - 14, 40, 28, 8);
    });
  },
  cielo() {
    return lienzo(256, 512, (g, w, h) => {
      const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#4f93dc'); gr.addColorStop(.62, '#a9d1f2'); gr.addColorStop(.63, '#7cbf5a'); gr.addColorStop(1, '#4f9a3c');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
      g.fillStyle = 'rgba(255,255,255,.9)';
      for (const [x, y, s] of [[60, 120, 30], [95, 112, 38], [130, 124, 28], [180, 220, 22], [205, 214, 28]]) { g.beginPath(); g.arc(x, y, s, 0, 7); g.fill(); }
      g.fillStyle = '#5fa847'; g.beginPath(); g.ellipse(70, 330, 120, 40, 0, 0, 7); g.fill();
    });
  },
  mimbre(base = '#b07a3e') {
    return lienzo(256, 256, (g, w, h) => {
      g.fillStyle = base; g.fillRect(0, 0, w, h);
      for (let y = 0; y < h; y += 16) for (let x = 0; x < w; x += 32) {
        g.fillStyle = 'rgba(255,220,160,.35)'; g.beginPath(); g.ellipse(x + ((y / 16) % 2) * 16 + 8, y + 8, 13, 6, 0, 0, 7); g.fill();
        g.fillStyle = 'rgba(70,40,10,.3)'; g.fillRect(x, y + 14, 32, 2);
      }
    });
  },
  palma(base = '#e8c987') {      // tejido de palma para sombreros
    return lienzo(512, 512, (g, w, h) => {
      g.fillStyle = base; g.fillRect(0, 0, w, h);
      for (let y = 0; y < h; y += 32) for (let x = 0; x < w; x += 16) { g.fillStyle = ((x / 16 + y / 32) % 2) ? 'rgba(150,100,40,.28)' : 'rgba(255,245,205,.35)'; g.fillRect(x + 1, y + 2, 14, 28); }
    });
  },
  tierra(base = '#6b4327', semilla = 9) {      // tierra en corte: grumos, piedritas y capas
    const r = azar(semilla);
    return lienzo(1024, 1024, (g, w, h) => {
      g.fillStyle = base; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 1500; i++) { g.fillStyle = r() < .55 ? `rgba(45,24,12,${.08 + r() * .16})` : `rgba(190,135,85,${.06 + r() * .13})`; g.beginPath(); g.ellipse(r() * w, r() * h, 3 + r() * 17, 2 + r() * 10, r() * 3, 0, 7); g.fill(); }
      for (let i = 0; i < 60; i++) { g.fillStyle = r() < .5 ? '#9c7a5c' : '#4a2e1b'; g.globalAlpha = .7; g.beginPath(); g.ellipse(r() * w, r() * h, 3 + r() * 8, 3 + r() * 5, r() * 3, 0, 7); g.fill(); } g.globalAlpha = 1;
    });
  },
  mancha(color = '#ffffff') {   // sprite redondo suave (gas, brillos, bokeh)
    const t = lienzo(128, 128, (g, w) => {
      const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2);
      gr.addColorStop(0, color); gr.addColorStop(.45, color + 'aa'); gr.addColorStop(1, color + '00');
      g.fillStyle = gr; g.fillRect(0, 0, w, w);
    }); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; return t;
  },
  estrella() {
    const t = lienzo(128, 128, (g, w) => {
      g.translate(w / 2, w / 2);
      const gr = g.createRadialGradient(0, 0, 0, 0, 0, w / 2); gr.addColorStop(0, '#fffbe6'); gr.addColorStop(.25, '#ffe27a88'); gr.addColorStop(1, '#ffd00000');
      g.fillStyle = gr; g.fillRect(-w / 2, -w / 2, w, w);
      g.fillStyle = '#fffdf0';
      for (const a of [0, Math.PI / 2]) { g.save(); g.rotate(a); g.beginPath(); g.ellipse(0, 0, w * .48, w * .045, 0, 0, 7); g.fill(); g.restore(); }
    }); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; return t;
  },
};

// ---------------------------------------------------------------- formas básicas
export const esfera = (r, m, sx = 1, sy = 1, sz = 1) => { const o = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 24), m); o.scale.set(sx, sy, sz); return o; };
export const capsula = (r, largo, m) => new THREE.Mesh(new THREE.CapsuleGeometry(r, largo, 8, 20), m);
export const caja = (w, h, d, m) => new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
export const cilindro = (r1, r2, h, m, seg = 32) => new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, seg), m);
export function cajaRedonda(w, h, d, r, m) {   // caja con esquinas redondeadas (look de juguete)
  const s = new THREE.Shape(); const x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r);
  s.quadraticCurveTo(x + w, y + h, x + w - r, y + h); s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
  const g = new THREE.ExtrudeGeometry(s, { depth: d - 2 * r, bevelEnabled: true, bevelSize: r * .9, bevelThickness: r, bevelSegments: 4, curveSegments: 8 });
  g.translate(0, 0, -(d - 2 * r) / 2); return new THREE.Mesh(g, m);
}

// ---------------------------------------------------------------- personaje 3D de caricatura
// Pose: todos los valores numéricos se mezclan entre llaves. Ángulos en radianes.
//  x,y,z, giro (rotación Y), salto, torsoX (inclinar adelante), torsoZ, cabezaX (asentir), cabezaY (voltear), cabezaZ (ladear)
//  hIx/hDx: brazo izq./der. (de pantalla) hacia adelante; hIz/hDz: hacia afuera; cI/cD: doblar codo; cDz: girar antebrazo der.
//  cejas: -1 enojo · 0 normal · 1 sorpresa;  picara: una ceja arriba (0..1);  ojos: 1 abiertos · 0 cerrados;  guino: ojo der. cerrado
//  pupX/pupY: hacia dónde mira;  boca: -1 triste · 0 recta · 1 sonrisa;  abre: boca en "o" (0..1)
//  punoI/punoD: mano abierta 0 · relajada .22 · agarrando .5 · puño 1;  palmaI/palmaD: girar la muñeca
//  dedo: índice der. levantado (0..1);  pulgar: pulgar der. arriba (0..1)
export const POSE_BASE = { x: 0, y: 0, z: 0, giro: 0, salto: 0, torsoX: 0, torsoZ: 0, cabezaX: 0, cabezaY: 0, cabezaZ: 0,
  hIx: 0.1, hIz: 0.12, cI: 0.25, hDx: 0.1, hDz: 0.12, cD: 0.25, cDz: 0,
  cejas: 0, picara: 0, ojos: 1, guino: 0, pupX: 0, pupY: 0, boca: 0.7, abre: 0, dedo: 0, pulgar: 0, punoI: .22, punoD: .22, palmaI: 0, palmaD: 0 };

// Mano con palma, cuatro dedos, pulgar y uñas. Los dedos salen hacia -y (siguen al antebrazo) y se cierran hacia -z (la palma).
function crearMano(mano, s, M) {
  const g = new THREE.Group(); g.scale.setScalar(1.16); mano.add(g);
  const palma = esfera(.07, M.piel, .98, 1, .55); palma.position.y = -.012; g.add(palma);
  const mun = esfera(.052, M.piel, 1, .9, .85); mun.position.y = .035; g.add(mun);
  const segmento = (gr, l) => { const j = new THREE.Group(); const c = capsula(gr, l, M.piel); c.position.y = -l / 2; j.add(c); return j; };
  const una = (gr) => { const u = esfera(gr * .72, M.una, 1, 1.25, .4); return u; };
  const dedos = [[-.052, .044, .0182], [-.018, .050, .0190], [.017, .046, .0184], [.049, .035, .0165]].map(([x, l, gr], i) => {   // índice, medio, anular, meñique
    const a = segmento(gr, l); a.position.set(s * x, -.055 + Math.abs(x) * .28, 0); const b = segmento(gr * .95, l * .9); b.position.y = -l; a.add(b);
    const u = una(gr); u.position.set(0, -l * .95, gr * .74); b.add(u); g.add(a); return { a, b, abre: s * x * 3.2, i };
  });
  const pa = segmento(.0225, .034); pa.position.set(-s * .052, .004, -.008); const pb = segmento(.021, .03); pb.position.y = -.034; pa.add(pb);
  const pu = una(.021); pu.position.set(0, -.028, .0155); pb.add(pu); g.add(pa);
  return { gMano: g, dedos, pulgarA: pa, pulgarB: pb };
}

export function muneco(o = {}) {
  const c = { piel: '#b97a4e', pelo: '#1d1612', camisa: '#8fd6b4', delantal: '#f08a2c', pantalon: '#4a3326', zapato: '#f4f1ea', ...o.colores };
  const M = { piel: mat(c.piel, { rough: .6 }), pelo: mat(c.pelo, { rough: .7 }), camisa: mat(c.camisa, { rough: .75 }), delantal: mat(c.delantal, { rough: .7 }),
    pantalon: mat(c.pantalon, { rough: .8 }), zapato: mat(c.zapato, { rough: .5 }), blanco: brillo('#ffffff', { rough: .2 }), negro: brillo('#120c0a', { rough: .15 }),
    boca: mat('#6b2a22', { rough: .6 }), nariz: mat(new THREE.Color(c.piel).multiplyScalar(.9), { rough: .55 }), una: mat(new THREE.Color(c.piel).lerp(new THREE.Color('#ffd2bd'), .38), { rough: .35 }) };
  const raiz = new THREE.Group(); const cuerpo = new THREE.Group(); raiz.add(cuerpo);
  // piernas
  const piernas = [];
  for (const s of [-1, 1]) {
    const p = new THREE.Group(); p.position.set(s * .1, .72, 0); cuerpo.add(p);
    const pi = capsula(.085, .5, M.pantalon); pi.position.y = -.32; p.add(pi);
    const za = esfera(.1, M.zapato, 1, .6, 1.5); za.position.set(0, -.68, .05); p.add(za); piernas.push(p);
  }
  // torso
  const torso = new THREE.Group(); torso.position.y = .72; cuerpo.add(torso);
  const pecho = capsula(.22, .3, M.camisa); pecho.position.y = .32; pecho.scale.set(1.05, 1, .85); torso.add(pecho);
  const cadera = esfera(.215, M.pantalon, 1.05, .55, .85); cadera.position.y = .05; torso.add(cadera);
  if ((o.ropa ?? 'delantal') === 'delantal') {
    const del = new THREE.Mesh(new THREE.CylinderGeometry(.228, .23, .52, 32, 1, true, -Math.PI * .38, Math.PI * .76), M.delantal);
    del.position.y = .2; del.scale.z = .87; torso.add(del);
    const peto = cajaRedonda(.2, .16, .03, .012, M.delantal); peto.position.set(0, .48, .18); peto.rotation.x = -.12; torso.add(peto);
    const tira = new THREE.Mesh(new THREE.TorusGeometry(.13, .014, 8, 32, Math.PI), M.delantal); tira.position.set(0, .56, .1); tira.rotation.x = -1.2; tira.scale.set(.9, 1, 1); torso.add(tira);
    const bolsillo = cajaRedonda(.13, .08, .02, .008, mat('#e27820')); bolsillo.position.set(0, .14, .205); torso.add(bolsillo);
  } else if (o.ropa === 'campo') {      // camisa de manta con paliacate al cuello y cinturón
    const mP = mat(c.paliacate ?? '#c8322b', { rough: .7 });
    const pa = new THREE.Mesh(new THREE.TorusGeometry(.172, .036, 14, 48), mP); pa.rotation.x = Math.PI / 2 + .1; pa.scale.y = .9; pa.position.set(0, .59, .012); torso.add(pa);
    const nudo = esfera(.034, mP); nudo.position.set(0, .56, .19); torso.add(nudo);
    for (const s of [-1, 1]) { const pu = new THREE.Mesh(new THREE.ConeGeometry(.036, .13, 16), mP); pu.scale.z = .45; pu.position.set(s * .036, .49, .2); pu.rotation.set(-.1, 0, s * .42); torso.add(pu); }
    for (const y of [.2, .3]) { const bo = esfera(.012, mat('#8a6a45'), 1, 1, .5); bo.position.set(0, y, .189); torso.add(bo); }
    const cin = new THREE.Mesh(new THREE.TorusGeometry(.212, .024, 12, 48), mat('#5b3a22')); cin.rotation.x = Math.PI / 2; cin.scale.set(1.06, .87, 1); cin.position.y = .1; torso.add(cin);
    const heb = cajaRedonda(.07, .055, .02, .008, brillo('#d9b45a')); heb.position.set(0, .1, .205); torso.add(heb);
  } else {      // ropa: 'camisa' → camisa de vestir con cuello, botones y bolsillo
    const sup = (x, y) => { const e = Math.max(0, Math.abs(y - .32) - .15); const r = Math.sqrt(Math.max(0, .22 * .22 - e * e)); return .85 * Math.sqrt(Math.max(0, r * r - (x / 1.05) ** 2)); };  // z de la superficie del pecho
    const mD = mat(c.detalle ?? '#f4efe4', { rough: .6 }), mOsc = mat(new THREE.Color(c.camisa).multiplyScalar(.72), { rough: .8 });
    const linea = tuboCurvo(Array.from({ length: 9 }, (_, i) => { const y = .1 + i * .052; return new THREE.Vector3(0, y, sup(0, y)); }), () => .006, 24, 8, mOsc); linea.scale.x = 3; torso.add(linea);
    for (const y of [.16, .26, .36, .455]) { const bo = esfera(.013, mD, 1, 1, .5); bo.position.set(0, y, sup(0, y) + .008); torso.add(bo); }
    for (const s of [-1, 1]) { const cu = cajaRedonda(.12, .06, .024, .01, mD); cu.position.set(s * .062, .535, .15); cu.rotation.set(-.6, s * .35, s * -.5); torso.add(cu); }
    const bol = cajaRedonda(.085, .09, .014, .006, mOsc); bol.position.set(.105, .37, sup(.105, .37) + .002); bol.rotation.y = .5; torso.add(bol);
  }
  // cabeza
  const cuello = new THREE.Group(); cuello.position.y = .6; torso.add(cuello);
  const cab = new THREE.Group(); cab.position.y = .25; cuello.add(cab);
  cab.add(esfera(.26, M.piel, 1, .97, .95));
  for (const s of [-1, 1]) { const ore = esfera(.06, M.piel, .6, 1, .8); ore.position.set(s * .25, 0, -.01); cab.add(ore); }
  const r = azar(11);
  for (let i = 0; i < 26; i++) {      // pelo rizado: bolitas sobre la parte de arriba y de atrás
    const a = r() * Math.PI * 2, e = .25 + r() * .95;
    const v = new THREE.Vector3(Math.cos(a) * Math.sin(e), Math.cos(e), Math.sin(a) * Math.sin(e));
    if (v.z > .55 && v.y < .8) continue;
    if (o.sombrero && v.y > .5) continue;
    const b = esfera(.075 + r() * .03, M.pelo); b.position.copy(v.multiplyScalar(.245)); cab.add(b);
  }
  if (o.sombrero) {                    // sombrero de palma
    const so = new THREE.Group(); so.position.set(0, .165, -.02); so.rotation.x = -.13; cab.add(so);
    const tp = tex.palma(); const mS = mat('#ffffff', { rough: .85, map: tp }); mS.side = THREE.DoubleSide;
    const ala = [[.2, .0], [.3, .005], [.4, .025], [.46, .062], [.468, .072], [.455, .074], [.4, .042], [.3, .022], [.2, .02]], copa = [[.262, 0], [.255, .1], [.235, .19], [.19, .235], [.1, .245], [.001, .235]];
    for (const l of [ala, copa]) so.add(new THREE.Mesh(new THREE.LatheGeometry(l.map(p => new THREE.Vector2(...p)), 56), mS));
    const cinta = new THREE.Mesh(new THREE.CylinderGeometry(.262, .268, .05, 48, 1, true), mat(c.paliacate ?? '#c8322b')); cinta.position.y = .045; so.add(cinta);
  }
  const ojos = [], pupilas = [];
  for (const s of [-1, 1]) {
    const g = new THREE.Group(); g.position.set(s * .095, .045, .215); cab.add(g);
    const bl = esfera(.062, M.blanco, 1, 1.15, .6); g.add(bl);
    const pu = new THREE.Group(); pu.position.z = .03; g.add(pu);
    pu.add(esfera(.036, M.negro, 1, 1.1, .5));
    const luz = esfera(.011, M.blanco); luz.position.set(.012, .016, .018); pu.add(luz);
    ojos.push(g); pupilas.push(pu);
  }
  const cejas = [];
  for (const s of [-1, 1]) { const ce = capsula(.017, .07, M.pelo); ce.rotation.z = Math.PI / 2; ce.position.set(s * .095, .14, .232); cab.add(ce); cejas.push(ce); }
  const nariz = esfera(.055, M.nariz, 1.1, .9, 1); nariz.position.set(0, -.035, .25); cab.add(nariz);
  const bigote = new THREE.Group(); bigote.position.set(0, -.085, .245); cab.add(bigote);
  for (const s of [-1, 1]) { const bi = capsula(.03, .07, M.pelo); bi.rotation.z = s * 1.2; bi.position.set(s * .05, -.004, 0); bigote.add(bi); }
  const boca = new THREE.Group(); boca.position.set(0, -.14, .225); cab.add(boca);
  const sonr = new THREE.Mesh(new THREE.TorusGeometry(.045, .011, 8, 24, Math.PI), M.boca); sonr.rotation.z = Math.PI; boca.add(sonr);
  const oval = esfera(.03, M.boca, 1, 1.2, .5); boca.add(oval);
  // brazos
  const brazos = {};
  for (const [lado, s] of [['I', -1], ['D', 1]]) {
    const h = new THREE.Group(); h.position.set(s * .27, .5, 0); torso.add(h);
    const manga = capsula(.085, .08, M.camisa); manga.position.y = -.06; h.add(manga);
    const sup = capsula(.058, .16, M.piel); sup.position.y = -.15; h.add(sup);
    const codo = new THREE.Group(); codo.position.y = -.25; h.add(codo);
    const ant = capsula(.055, .16, M.piel); ant.position.y = -.1; codo.add(ant);
    const mano = new THREE.Group(); mano.position.y = -.24; codo.add(mano);
    brazos[lado] = { h, codo, mano, s, ...crearMano(mano, s, M) };
  }
  sombra(raiz);
  for (const o of [...ojos, ...cejas]) o.traverse(m => { if (m.isMesh) m.castShadow = false; });

  const P = { ...POSE_BASE };
  function poner(p) {
    Object.assign(P, POSE_BASE, p);
    raiz.position.set(P.x, P.y + P.salto, P.z); raiz.rotation.y = P.giro;
    torso.rotation.set(P.torsoX, 0, P.torsoZ);
    cuello.rotation.set(P.cabezaX, P.cabezaY, P.cabezaZ);
    for (const [l, b] of Object.entries(brazos)) {
      const fx = l === 'I' ? P.hIx : P.hDx, fz = l === 'I' ? P.hIz : P.hDz, cc = l === 'I' ? P.cI : P.cD;
      b.h.rotation.set(-fx, 0, b.s * fz); b.codo.rotation.set(-cc, 0, l === 'D' ? P.cDz : 0);
      // manos: puño 0 abierta · .3 relajada · 1 cerrada; `dedo` deja solo el índice y `pulgar` hace 👍 (mano derecha de pantalla)
      const de = l === 'D' ? P.dedo : 0, pg = l === 'D' ? P.pulgar : 0, pu = Math.max(l === 'I' ? P.punoI : P.punoD, de, pg);
      // al levantar el brazo de lado, la palma gira hacia la cámara; con el pulgar arriba, los nudillos ven al frente
      b.gMano.rotation.y = (l === 'I' ? P.palmaI : P.palmaD) + Math.PI * b.s * suave(tramo(fz, 1.1, 1.9)) + b.s * pg * Math.PI / 2;
      for (const d of b.dedos) { const c = d.i === 0 ? pu * (1 - de) : pu; d.a.rotation.set(c * 1.5, 0, d.abre * (1 - c) * (1 - .75 * de)); d.b.rotation.x = c * 1.75; }
      const cp = Math.max(pu * (1 - pg), 0); b.pulgarA.rotation.set(cp * .9, 0, -b.s * lerp(lerp(.85, .25, cp), 1.75, pg)); b.pulgarB.rotation.set(cp * .5, 0, b.s * lerp(.25, .5, cp) * (1 - pg));
    }
    const ab = P.ojos;
    ojos[0].scale.y = Math.max(.08, ab); ojos[1].scale.y = Math.max(.08, ab * (1 - P.guino));
    for (const p of pupilas) p.position.set(P.pupX * .022, P.pupY * .022, .03);
    cejas.forEach((ce, i) => {
      const s = i === 0 ? -1 : 1; const up = P.cejas * .045 + (i === 1 ? P.picara * .05 : 0) - P.guino * (i === 1 ? .03 : 0);
      ce.position.y = .14 + up; ce.rotation.z = Math.PI / 2 + s * (-P.cejas * .25 + (P.cejas < 0 ? .1 : 0)) * -1 + (i === 1 ? -P.picara * .3 : 0);
    });
    sonr.visible = P.abre < .5; oval.visible = P.abre >= .5;
    sonr.scale.set(1, Math.max(.05, Math.abs(P.boca)), 1); sonr.rotation.z = P.boca >= 0 ? Math.PI : 0;
    sonr.position.y = P.boca >= 0 ? .02 : -.02;
    oval.scale.set(.8 + P.abre * .4, .9 + P.abre * .5, .5);
  }
  poner({});
  const mundo = new THREE.Vector3();
  return {
    grupo: raiz, poner, pose: P, brazos,
    mano(l = 'D') { raiz.updateMatrixWorld(true); return brazos[l].mano.getWorldPosition(mundo.clone()); },
  };
}

// Pistas de animación: llaves [t, {cambios}]. Cada llave hereda lo anterior; entre llaves se mezcla con smootherstep.
// Extras automáticos: parpadeo cada ~2-3 s y respiración.
export function pista(llaves, o = {}) {
  const res = []; let acc = { ...POSE_BASE };
  for (const [t, p, dur] of llaves) { acc = { ...acc, ...p }; res.push({ t, p: { ...acc }, dur }); }
  const parpadeos = []; const r = azar(o.semilla ?? 4); for (let t = o.parpadeo ?? .8; t < 120; t += 1.8 + r() * 1.6) parpadeos.push(t);
  return t => {
    let i = res.findIndex(k => k.t > t); if (i === -1) i = res.length; const a = res[Math.max(0, i - 1)], b = res[i];
    let p;
    if (!b || i === 0) p = { ...(i === 0 ? res[0].p : a.p) };
    else {
      const ini = b.dur ? b.t - b.dur : a.t; const k = suave(tramo(t, Math.max(a.t, ini), b.t));
      p = {}; for (const key in a.p) p[key] = lerp(a.p[key], b.p[key], k);
    }
    for (const pt of parpadeos) { const d = t - pt; if (d >= 0 && d < .16) p.ojos *= 1 - Math.sin(Math.PI * d / .16) * .95; }
    p.torsoX += Math.sin(t * 2.1) * .012; p.cabezaZ += Math.sin(t * 1.3) * .02;
    return p;
  };
}

// ---------------------------------------------------------------- frutas y objetos
function tuboCurvo(puntos, radio, segs, rad, m) {   // tubo con grosor variable: radio(u) 0..1
  const curva = new THREE.CatmullRomCurve3(puntos);
  const g = new THREE.TubeGeometry(curva, segs, 1, rad, false);
  const pos = g.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i <= segs; i++) {
    const u = i / segs, c = curva.getPointAt(u), rr = radio(u);
    for (let j = 0; j <= rad; j++) { const k = i * (rad + 1) + j; v.fromBufferAttribute(pos, k).sub(c).multiplyScalar(rr).add(c); pos.setXYZ(k, v.x, v.y, v.z); }
  }
  g.computeVertexNormals(); return new THREE.Mesh(g, m);
}

export function platano(o = {}) {
  const L = o.largo ?? .3, R = L * .14;
  const m = brillo('#6db33a', { rough: .45, coat: .3 });
  const g = new THREE.Group();
  const pts = []; for (let i = 0; i <= 8; i++) { const u = i / 8, a = (u - .5) * 1.5; pts.push(new THREE.Vector3(Math.sin(a) * L * .62 + Math.sin(.75) * L * .62, -Math.cos(a) * L * .62 + Math.cos(.75) * L * .62, 0)); }
  const cuerpo = tuboCurvo(pts, u => R * Math.pow(Math.sin(Math.PI * clamp(u * .92 + .04)), .55) + R * .08, 40, 5, m);
  g.add(cuerpo);
  const tallo = cilindro(R * .3, R * .36, L * .14, mat('#4f7a2a', { rough: .7 }), 8); tallo.position.set(-L * .05, L * .025, 0); tallo.rotation.z = 1.2; g.add(tallo);
  const punta = esfera(R * .22, mat('#3b2a1a')); punta.position.copy(pts[8]); g.add(punta);
  // pecas (aparecen al madurar)
  const pecas = []; const r = azar(o.semilla ?? 9); const curva = new THREE.CatmullRomCurve3(pts);
  for (let i = 0; i < 14; i++) {
    const u = .15 + r() * .7, c = curva.getPointAt(u), a = r() * Math.PI * 2;
    const pe = esfera(R * (.08 + r() * .07), mat('#5a3a1c', { rough: .6 }), 1, 1, .4);
    const tg = curva.getTangentAt(u), n = new THREE.Vector3(-tg.y, tg.x, 0).multiplyScalar(Math.sin(a)).add(new THREE.Vector3(0, 0, Math.cos(a))).normalize();
    pe.position.copy(c).addScaledVector(n, (R * Math.pow(Math.sin(Math.PI * clamp(u * .92 + .04)), .55) + R * .08) * .83); pe.lookAt(c.clone().addScaledVector(n, 2)); g.add(pe); pecas.push(pe);
  }
  const verde = col('#6db33a'), amarillo = col('#f3cb3f');
  const yo = { grupo: sombra(g), madurar(k) { m.color.copy(verde).lerp(amarillo, suave(k)); const kk = clamp((k - .55) / .45); pecas.forEach((p, i) => p.scale.setScalar(clamp(kk * 1.6 - i * .05) + 1e-3)); } };
  yo.madurar(o.madurez ?? 0); return yo;
}

export function racimo(o = {}) {   // racimo de n plátanos unidos por la corona
  const n = o.n ?? 4, g = new THREE.Group(); const lista = [];
  for (let i = 0; i < n; i++) {
    const p = platano({ largo: o.largo ?? .3, semilla: 20 + i, madurez: o.madurez ?? 0 });
    const k = i - (n - 1) / 2; p.grupo.rotation.set(0, k * .3, k * .1); p.grupo.position.set(0, Math.abs(k) * .01 * (o.largo ?? .3), 0); g.add(p.grupo); lista.push(p);
  }
  const corona = esfera((o.largo ?? .3) * .07, mat('#4f6e2a', { rough: .8 }), 1, 1.4, 1); corona.position.set(-(o.largo ?? .3) * .1, (o.largo ?? .3) * .03, 0); g.add(corona);
  return { grupo: g, platanos: lista, madurar(k) { lista.forEach(p => p.madurar(k)); } };
}

export function manzana(o = {}) {
  const R = o.radio ?? .055;
  const perfil = []; for (let i = 0; i <= 24; i++) {
    const a = -Math.PI / 2 + Math.PI * i / 24; let x = Math.cos(a) * R, y = Math.sin(a) * R * .92;
    const top = Math.exp(-Math.pow((a - Math.PI / 2) / .35, 2)), bot = Math.exp(-Math.pow((a + Math.PI / 2) / .3, 2));
    y -= top * R * .22 - bot * R * .12; x *= 1 + .06 * Math.sin(a + .4);
    perfil.push(new THREE.Vector2(Math.max(0.0001, x), y));
  }
  perfil[0].x = perfil[24].x = 0.0001;
  const t = lienzo(256, 128, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#f1d35a'); gr.addColorStop(.25, '#d9342b'); gr.addColorStop(.7, '#c3201f'); gr.addColorStop(1, '#8e1a17');
    g.fillStyle = gr; g.fillRect(0, 0, w, h); const r = azar(2);
    for (let i = 0; i < 160; i++) { g.strokeStyle = 'rgba(255,200,120,.18)'; g.lineWidth = 1; const x = r() * w; g.beginPath(); g.moveTo(x, r() * h * .3); g.lineTo(x + (r() - .5) * 6, h * (.4 + r() * .5)); g.stroke(); }
  });
  t.wrapS = THREE.RepeatWrapping; t.flipY = true;
  const g = new THREE.Group();
  const cuerpo = new THREE.Mesh(new THREE.LatheGeometry(perfil, 40), brillo('#ffffff', { map: t, rough: .28, coat: .8 }));
  cuerpo.geometry.computeVertexNormals();
  // la textura de lathe va de abajo (v=0) a arriba (v=1): volteamos el degradado
  t.repeat.set(1, -1); t.offset.set(0, 1); g.add(cuerpo);
  const tallo = cilindro(R * .06, R * .08, R * .45, mat('#5b3b1f', { rough: .8 }), 8); tallo.position.y = R * .8; tallo.rotation.z = .25; g.add(tallo);
  const hoja = esfera(R * .22, mat('#4e9a3a', { rough: .5 }), 1.6, .18, .7); hoja.position.set(R * .22, R * .9, 0); hoja.rotation.z = -.5; g.add(hoja);
  return { grupo: sombra(g) };
}

export function naranja(o = {}) {
  const R = o.radio ?? .05;
  const bump = lienzo(256, 256, (g, w, h) => { g.fillStyle = '#808080'; g.fillRect(0, 0, w, h); const r = azar(8); for (let i = 0; i < 3000; i++) { g.fillStyle = r() < .5 ? '#6a6a6a' : '#9a9a9a'; g.beginPath(); g.arc(r() * w, r() * h, 1 + r() * 1.5, 0, 7); g.fill(); } });
  const m = brillo('#f28a1c', { rough: .5, coat: .25 }); m.bumpMap = bump; m.bumpScale = 1.2;
  const g = new THREE.Group(); g.add(esfera(R, m, 1, .95, 1));
  const ho = esfera(R * .12, mat('#3f6e25')); ho.position.y = R * .95; g.add(ho);
  return { grupo: sombra(g) };
}

export function bolsaPapel(o = {}) {
  const w = o.ancho ?? .3, d = o.fondo ?? .2, h = o.alto ?? .4;
  const t = tex.kraft(); const m = mat('#ffffff', { rough: .9, map: t }); m.side = THREE.DoubleSide;
  const g = new THREE.Group(); const lados = new THREE.Group(); g.add(lados);
  const lado = (ww, x, z, ry) => { const p = new THREE.Mesh(new THREE.PlaneGeometry(ww, h, 6, 8), m); p.position.set(x, h / 2, z); p.rotation.y = ry;
    const pos = p.geometry.attributes.position; const r = azar(Math.round(x * 100 + z * 1000 + 7));
    for (let i = 0; i < pos.count; i++) pos.setZ(i, pos.getZ(i) + (r() - .5) * .008); p.geometry.computeVertexNormals(); lados.add(p); };
  lado(w, 0, d / 2, 0); lado(w, 0, -d / 2, Math.PI); lado(d, w / 2, 0, Math.PI / 2); lado(d, -w / 2, 0, -Math.PI / 2);
  const fondo = new THREE.Mesh(new THREE.PlaneGeometry(w, d), m); fondo.rotation.x = -Math.PI / 2; fondo.position.y = .002; g.add(fondo);
  // borde enrollado (aparece al cerrar)
  const rollo = cajaRedonda(w * 1.04, .055, d * 1.06, .02, mat('#ffffff', { rough: .9, map: t })); rollo.position.y = h * .86; g.add(rollo);
  const yo = { grupo: sombra(g), alto: h,
    cerrar(k) { k = clamp(k); lados.scale.y = 1 - .1 * k; rollo.visible = k > .02; rollo.scale.set(1, k, 1); rollo.position.y = h * (.9 - .04 * k) + .02; } };
  yo.cerrar(0); return yo;
}

export function frutero(o = {}) {
  const perfil = [[0.001, 0], [.12, 0], [.17, .03], [.2, .08], [.215, .1], [.2, .1], [.185, .08], [.155, .035], [.001, .02]].map(([x, y]) => new THREE.Vector2(x, y));
  const t = tex.mimbre(); t.repeat.set(4, 1);
  const m = mat('#ffffff', { rough: .85, map: t }); m.side = THREE.DoubleSide;
  const g = new THREE.Group(); g.add(new THREE.Mesh(new THREE.LatheGeometry(perfil, 40), m));
  return { grupo: sombra(g) };
}

// ---------------------------------------------------------------- partículas
export function nubeGas(o = {}) {   // bolitas de gas suaves y brillantes que flotan de un punto a otro
  const n = o.n ?? 40, r = azar(o.semilla ?? 13), sp = [];
  const map = tex.mancha(o.color ?? '#c9ffb8'); const g = new THREE.Group();
  for (let i = 0; i < n; i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map, transparent: true, depthWrite: false, opacity: 0 }));
    s.userData = { d: r(), fase: r() * 6.28, ox: (r() - .5) * 2, oy: (r() - .5) * 2, oz: (r() - .5) * 2, tam: .6 + r() * .8 }; g.add(s); sp.push(s);
  }
  // k: avance 0..1; desde/hasta: Vector3; dispersion: tamaño de la nube al final
  return { grupo: g, actualizar(t, k, desde, hasta, o2 = {}) {
    const esc = o2.tam ?? .06, disp = o2.dispersion ?? .3, op = o2.opacidad ?? .7;
    for (const s of sp) {
      const u = s.userData; const kk = clamp(k * 1.25 - u.d * .25);
      const p = desde.clone().lerp(hasta, suave(kk));
      const ab = disp * (.15 + kk) ; p.x += u.ox * ab + Math.sin(t * 1.7 + u.fase) * ab * .25; p.y += u.oy * ab * .6 + Math.sin(t * 2.3 + u.fase) * ab * .2 + kk * (o2.sube ?? 0); p.z += u.oz * ab * .5;
      s.position.copy(p); s.scale.setScalar(esc * u.tam * (.4 + kk * .9));
      s.material.opacity = op * clamp(kk * 6) * (o2.apagar != null ? 1 - clamp(o2.apagar) : 1) * (.7 + .3 * Math.sin(t * 3 + u.fase));
    }
  } };
}

export function anillos(o = {}) {    // ondas de "alarma" que se expanden
  const g = new THREE.Group(), n = o.n ?? 3, lst = [];
  for (let i = 0; i < n; i++) { const m = new THREE.MeshBasicMaterial({ color: o.color ?? '#ff4b3e', transparent: true, depthWrite: false, opacity: 0 });
    const a = new THREE.Mesh(new THREE.TorusGeometry(1, .035, 12, 64), m); g.add(a); lst.push(a); }
  return { grupo: g, actualizar(t, t0, t1, radio = 1) {
    lst.forEach((a, i) => { const per = .6, k = ((t - t0 - i * per / n) / per); const act = t >= t0 && t <= t1 + per;
      const f = ((k % 1) + 1) % 1; a.visible = act && k >= 0; a.scale.setScalar(radio * (.3 + f * 1.1)); a.material.opacity = (1 - f) * .85 * (t > t1 ? 1 - tramo(t, t1, t1 + per) : 1); });
  } };
}

export function destellos(o = {}) {   // estrellitas que titilan alrededor de un punto
  const g = new THREE.Group(), r = azar(o.semilla ?? 31), map = tex.estrella(), lst = [];
  for (let i = 0; i < (o.n ?? 12); i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0 }));
    s.userData = { p: new THREE.Vector3((r() - .5) * 2, (r() - .5) * 2, (r() - .5) * 2), f: r() * 6.28, v: 3 + r() * 4 }; g.add(s); lst.push(s); }
  return { grupo: g, actualizar(t, fuerza, radio = 1, tam = .2) {
    for (const s of lst) { const u = s.userData; s.position.copy(u.p).multiplyScalar(radio); const tw = Math.max(0, Math.sin(t * u.v + u.f));
      s.material.opacity = fuerza * tw; s.scale.setScalar(tam * (.5 + tw)); s.material.rotation = t * .5 + u.f; }
  } };
}

// ---------------------------------------------------------------- escena, luz y cámara
export function escena(o = {}) {
  const s = new THREE.Scene(); s.background = col(o.fondo ?? '#a9d1f2');
  if (o.niebla) s.fog = new THREE.Fog(col(o.niebla[0]), o.niebla[1], o.niebla[2]);
  const hemi = new THREE.HemisphereLight(col(o.cielo ?? '#cfe6ff'), col(o.suelo ?? '#a07850'), o.hemi ?? .9); s.add(hemi);
  const sol = new THREE.DirectionalLight(col(o.sol ?? '#fff1d6'), o.solFuerza ?? 2.4); sol.position.set(...(o.solDir ?? [2.5, 4, 3]));
  sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); sol.shadow.radius = 6; sol.shadow.bias = -0.0004; sol.shadow.normalBias = .02;
  const sc = o.sombraTam ?? 2.5; Object.assign(sol.shadow.camera, { left: -sc, right: sc, top: sc, bottom: -sc, near: .1, far: 20 });
  s.add(sol); s.add(sol.target);
  const relleno = new THREE.DirectionalLight(col(o.relleno ?? '#bcd4ff'), o.rellenoFuerza ?? .5); relleno.position.set(-3, 2, 2); s.add(relleno);
  return { escena: s, sol, hemi };
}

// Cámara con llaves {pos, mira, fov}. mover(t, a, b, desde, hasta, {sacudir}) → THREE.PerspectiveCamera lista.
export function camara() {
  const c = new THREE.PerspectiveCamera(35, 9 / 16, .02, 80);
  const p = new THREE.Vector3(), m = new THREE.Vector3();
  return { cam: c, poner(desde, hasta, k, o = {}) {
    k = (o.curva ?? suave)(k);
    p.fromArray(desde.pos).lerp(new THREE.Vector3(...hasta.pos), k); m.fromArray(desde.mira).lerp(new THREE.Vector3(...hasta.mira), k);
    if (o.vaiven) { p.x += Math.sin((o.t ?? 0) * .9) * o.vaiven; p.y += Math.sin((o.t ?? 0) * .7 + 1) * o.vaiven * .6; }
    if (o.sacudir) { const a = o.sacudir; p.x += Math.sin((o.t ?? 0) * 63) * a; p.y += Math.cos((o.t ?? 0) * 71) * a; }
    c.position.copy(p); c.lookAt(m); c.fov = lerp(desde.fov ?? 35, hasta.fov ?? desde.fov ?? 35, k); c.updateProjectionMatrix(); return c;
  } };
}

// Cocina lista para usar: devuelve { escena, sol, SUP } (SUP = altura de la cubierta; el personaje va en z = -.72)
export function cocina() {
  const C = escena({ fondo: '#f5e6cc', sol: '#ffe9c4', solFuerza: 2.6, solDir: [-2.2, 3.6, 2.6], hemi: .8, cielo: '#ffeedd', suelo: '#c08a5a', sombraTam: 1.6 });
  const s = C.escena;
  const pared = new THREE.Mesh(new THREE.PlaneGeometry(6, 4), mat('#f6e7cf', { rough: .95 })); pared.position.set(0, 1.5, -1.1); s.add(pared);
  const tAz = tex.azulejo(); tAz.repeat.set(6, 1.6);
  const salpicadero = new THREE.Mesh(new THREE.PlaneGeometry(6, .8), mat('#ffffff', { rough: .35, map: tAz })); salpicadero.position.set(0, 1.3, -1.09); s.add(salpicadero);
  // ventana con cielo y una planta de albahaca
  const ventana = new THREE.Group(); ventana.position.set(-.42, 1.98, -1.08); s.add(ventana);
  const vidrio = new THREE.Mesh(new THREE.PlaneGeometry(.62, .56), new THREE.MeshBasicMaterial({ map: tex.cielo() })); vidrio.position.z = .005; ventana.add(vidrio);
  const mBlanco = mat('#fbf7f0', { rough: .5 });
  for (const [w, h, x, y] of [[.72, .06, 0, .31], [.72, .06, 0, -.31], [.06, .68, -.34, 0], [.06, .68, .34, 0], [.03, .56, 0, 0], [.62, .03, 0, 0]]) { const b = caja(w, h, .05, mBlanco); b.position.set(x, y, .02); ventana.add(b); }
  const repisa = caja(.84, .04, .16, mBlanco); repisa.position.set(0, -.35, .07); ventana.add(repisa);
  const maceta = cilindro(.06, .045, .1, mat('#c8643c', { rough: .7 })); maceta.position.set(.18, -.28, .08); ventana.add(maceta);
  const rH = azar(5); for (let i = 0; i < 16; i++) { const h = esfera(.035, mat(i % 2 ? '#4f9e3a' : '#5fb345', { rough: .6 }), 1.3, .6, 1); h.position.set(.18 + (rH() - .5) * .12, -.2 + rH() * .1, .08 + (rH() - .5) * .08); h.rotation.set(rH(), rH() * 3, rH()); ventana.add(h); }
  // repisa con frascos a la derecha
  const estante = caja(.7, .035, .18, mat('#c9925a', { rough: .6, map: tex.madera() })); estante.position.set(.48, 1.92, -1.0); s.add(estante);
  [['#e9c46a', .07, .16, .25], ['#9ad1d4', .06, .2, .42], ['#f4a261', .065, .14, .6], ['#bde0a8', .055, .18, .74]].forEach(([c, r, h, x]) => {
    const f = cilindro(r, r, h, brillo(c, { rough: .25 })); f.position.set(x, 1.94 + h / 2, -1.0); s.add(f);
    const tapa = cilindro(r * 1.05, r * 1.05, .03, mat('#8a5a33')); tapa.position.set(x, 1.94 + h + .015, -1.0); s.add(tapa);
  });
  // barra de madera
  const barra = new THREE.Group(); s.add(barra);
  const tMad = tex.madera('#e0b07a', '#bf8550'); tMad.repeat.set(2, 1);
  const cubierta = cajaRedonda(3.2, .06, .7, .02, mat('#ffffff', { rough: .45, map: tMad })); cubierta.position.set(0, .87, -.25); barra.add(cubierta);
  const tMu = tex.mueble(); tMu.repeat.set(2, 1);
  const frente = caja(3.1, .84, .62, mat('#ffffff', { rough: .7, map: tMu })); frente.position.set(0, .42, -.27); barra.add(frente);
  sombra(barra); const piso = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), mat('#d7b48a')); piso.rotation.x = -Math.PI / 2; piso.receiveShadow = true; s.add(piso);
  return { escena: s, sol: C.sol, SUP: .9 };
}

// Huevo: punta redonda arriba (+y), punta fina abajo. a = medio alto, b = radio. desde/hasta: ángulo de la rebanada (0 arriba, PI abajo)
export const perfilHuevo = (a, b, n = 40, desde = 0, hasta = Math.PI) => Array.from({ length: n + 1 }, (_, i) => { const f = lerp(desde, hasta, i / n); return new THREE.Vector2(Math.max(1e-4, b * Math.sin(f) * (1 + .1 * Math.cos(f))), a * Math.cos(f)); });
export function huevo(o = {}) {
  const m = o.material ?? brillo(o.color ?? '#e6b88c', { rough: .5, coat: .25 }); m.side = THREE.DoubleSide;
  const g = new THREE.Group(); g.add(new THREE.Mesh(new THREE.LatheGeometry(perfilHuevo(o.a ?? .078, o.b ?? .06, 40, o.desde, o.hasta).reverse(), 48), m));
  return { grupo: sombra(g), material: m };
}

// Vaso de vidrio con agua. Usa .nivel (altura del agua desde la base) para colocar lo que flota.
export function vasoAgua(o = {}) {
  const r = o.radio ?? .11, h = o.alto ?? .3, n = o.nivel ?? .22, g = new THREE.Group();
  const tr = (c, op, x = {}) => new THREE.MeshPhysicalMaterial({ color: c, transparent: true, opacity: op, roughness: .08, depthWrite: false, side: THREE.DoubleSide, ...x });
  const pared = new THREE.Mesh(new THREE.CylinderGeometry(r, r * .94, h, 48, 1, true), tr('#e8f7ff', .1)); pared.position.y = h / 2; g.add(pared);
  const base = new THREE.Mesh(new THREE.CylinderGeometry(r * .94, r * .94, .014, 48), tr('#d5eefb', .5)); base.position.y = .007; g.add(base);
  const agua = new THREE.Mesh(new THREE.CylinderGeometry(r * .96, r * .92, n, 48, 1, true), tr('#38a9ee', .15)); agua.position.y = n / 2 + .012; g.add(agua);
  const sup = new THREE.Mesh(new THREE.CircleGeometry(r * .96, 48), tr('#a5e0ff', .4)); sup.rotation.x = -Math.PI / 2; sup.position.y = n + .012; g.add(sup);
  const aro = new THREE.Mesh(new THREE.TorusGeometry(r, .004, 8, 48), tr('#ffffff', .75)); aro.rotation.x = Math.PI / 2; aro.position.y = h; g.add(aro);
  const reflejo = new THREE.Mesh(new THREE.PlaneGeometry(.012, h * .7), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: .45, depthWrite: false })); reflejo.position.set(-r * .62, h * .5, r * .8); reflejo.rotation.y = -.6; g.add(reflejo);
  return { grupo: g, nivel: n + .012, superficie: sup };
}

// Salpicadura: gotas que saltan en t0 desde un punto
export function salpicadura(o = {}) {
  const g = new THREE.Group(), r = azar(o.semilla ?? 6), l = [], m = brillo('#8fd6fb', { rough: .1 });
  for (let i = 0; i < (o.n ?? 16); i++) { const e = esfera(.006 + r() * .008, m); const a = r() * 6.28, v = .12 + r() * .25; e.userData = { x: Math.cos(a) * v, z: Math.sin(a) * v, y: .8 + r() * .8 }; g.add(e); l.push(e); }
  return { grupo: g, actualizar(t, t0) { const d = t - t0; g.visible = d > 0 && d < .45; for (const e of l) { const u = e.userData; e.position.set(u.x * d, u.y * d - 3.4 * d * d, u.z * d); e.scale.setScalar(Math.max(.01, 1 - d / .45)); } } };
}

// ---------------------------------------------------------------- campo, plantas y vida bajo la tierra
// Campo con la tierra en corte: suelo en y = 0, cara del corte en z = CORTE. El personaje va en z = -.55.
export function campo(o = {}) {
  const CORTE = .32;
  const C = escena({ fondo: '#a6d4f5', niebla: ['#cfe6ee', 9, 26], sol: '#ffeec8', solFuerza: 2.7, solDir: [-2.4, 4, 3.4], hemi: 1.0, cielo: '#d8ecff', suelo: '#9c7a4c', sombraTam: 2.3 }); const s = C.escena;
  const cielo = new THREE.Mesh(new THREE.PlaneGeometry(60, 22), new THREE.ShaderMaterial({ depthWrite: false, vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'varying vec2 v; void main(){ gl_FragColor = vec4(mix(vec3(.62,.83,.95), vec3(.16,.47,.80), smoothstep(.35,.85,v.y)), 1.); }' })); cielo.position.set(0, 3, -20); s.add(cielo);
  const mN = new THREE.MeshBasicMaterial({ color: '#ffffff', fog: false, toneMapped: false }), nubes = [];
  for (const [x, y, e] of [[-2.6, 6.1, 1], [2.4, 7.2, 1.2], [-2.7, 3.7, .6]]) { const n = new THREE.Group(); for (const [a, b, c2] of [[-.8, 0, .5], [-.2, .2, .7], [.5, .1, .6], [1, -.05, .4]]) { const e2 = esfera(c2, mN, 1, .75, .4); e2.position.set(a, b, 0); n.add(e2); } n.position.set(x, y, -18); n.scale.setScalar(e); s.add(n); nubes.push(n); }
  for (const [x, z, R, c2] of [[-5, -15, 5, '#7fb36a'], [4.5, -16, 6, '#74a964'], [0, -12, 4, '#8fc06f']]) { const c3 = esfera(R, mat(c2, { rough: 1 }), 1.5, .42, .6); c3.position.set(x, -.2, z); s.add(c3); }
  const tT = tex.tierra('#7d5232', 4); tT.repeat.set(5, 5);
  const suelo = new THREE.Mesh(new THREE.PlaneGeometry(16, 14), mat('#ffffff', { rough: 1, map: tT })); suelo.rotation.x = -Math.PI / 2; suelo.position.set(0, 0, CORTE - 7); suelo.receiveShadow = true; s.add(suelo);
  // surcos con milpitas al fondo
  const geoS = new THREE.CapsuleGeometry(.16, 14, 6, 14), mS = mat('#8a5b38', { rough: 1 }), mV = mat('#5fa83f', { rough: .7 });
  const hojas = new THREE.InstancedMesh(new THREE.SphereGeometry(.12, 10, 8), mV, 9 * 26 * 3), M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), r = azar(21); let k = 0;
  for (let i = 0; i < 9; i++) { const z = -1.7 - i * .75; const b = new THREE.Mesh(geoS, mS); b.rotation.z = Math.PI / 2; b.position.set(0, -.03, z); b.receiveShadow = true; s.add(b);
    for (let j = 0; j < 26; j++) for (let h = 0; h < 3; h++) { Q.setFromEuler(new THREE.Euler(r() * .6, r() * 6, .7 - h * .7)); M4.compose(new THREE.Vector3(-5 + j * .4 + (r() - .5) * .08, .2 + r() * .07, z), Q, new THREE.Vector3(.35, 1.5 + r() * .5, .6)); hojas.setMatrixAt(k++, M4); } }
  hojas.castShadow = true; s.add(hojas);
  // corte: capa oscura arriba y tierra más clara abajo, con piedras
  const t1 = tex.tierra('#5a371f', 9), t2 = tex.tierra('#805432', 12); t1.repeat.set(4, .5); t2.repeat.set(4, 1);
  const c1 = new THREE.Mesh(new THREE.PlaneGeometry(8, .95), mat('#ffffff', { rough: 1, map: t1 })); c1.position.set(0, -.475, CORTE); c1.receiveShadow = true; s.add(c1);
  const c2 = new THREE.Mesh(new THREE.PlaneGeometry(8, 2), mat('#ffffff', { rough: 1, map: t2 })); c2.position.set(0, -1.95, CORTE); c2.receiveShadow = true; s.add(c2);
  for (let i = 0; i < 60; i++) { const e = esfera(.035 + r() * .03, mS, 1.3, .7, 1); e.position.set(-2.4 + i * .082, 0, CORTE - .02); e.receiveShadow = true; s.add(e); }
  for (let i = 0; i < 26; i++) { const e = esfera(.02 + r() * .05, mat(['#a08a74', '#8a7460', '#b9a48c'][i % 3], { rough: .9 }), 1.3, .8, .5); e.position.set((r() - .5) * 2.6, -.3 - r() * 1.5, CORTE); e.rotation.z = r() * 3; e.receiveShadow = true; s.add(e); }
  return { escena: s, sol: C.sol, hemi: C.hemi, CORTE, nubes };
}

function hojaPlanta(m, largo = .16, ancho = .5) { const g = new THREE.Group(); const h = esfera(largo / 2, m, ancho, 1, .14); h.position.y = largo / 2; g.add(h); return g; }

// Jitomatera. actualizar(crece 0..1, mal 0..1): mal = amarilla, marchita y sin frutos
export function jitomatera(o = {}) {
  const g = new THREE.Group(), r = azar(o.semilla ?? 2), H = o.alto ?? .62;
  const mT = mat('#5f9a3c'), mH = mat('#3f9438', { rough: .6 }), mF = brillo('#e2321f', { rough: .22 }), mC = mat('#3f8a2e');
  g.add(tuboCurvo([0, .3, .65, 1].map((k, i) => new THREE.Vector3((i % 2 ? .02 : -.012), k * H, 0)), k => .021 * (1 - k * .55), 20, 10, mT));
  const ramas = [], frutos = [];
  for (let i = 0; i < 8; i++) {
    const ra = new THREE.Group(); ra.position.y = H * (.24 + i * .095); ra.rotation.y = i * 2.4 + .4; g.add(ra); const b = new THREE.Group(); ra.add(b); const L = .2 - i * .011;
    const ta = capsula(.007, L, mT); ta.position.y = L / 2; b.add(ta);
    for (const [y, z, l] of [[.4, 1.05, .11], [.4, -1.05, .11], [.75, .85, .13], [.75, -.85, .13], [1, 0, .16]]) { const h = hojaPlanta(mH, l, .55); h.position.y = L * y; h.rotation.z = z; b.add(h); }
    ramas.push({ b, base: .95 + r() * .25 - i * .06 });
  }
  for (const [x, y, z, e] of [[.09, .33, .1, 1], [-.1, .43, .09, .9], [.05, .55, .1, .8], [-.05, .25, .11, 1], [.12, .47, .07, .85]]) { const f = new THREE.Group(); f.position.set(x, y * H / .62, z); f.add(esfera(.047 * e, mF, 1, .9, 1)); for (let j = 0; j < 5; j++) { const c = esfera(.018, mC, .35, .2, 1.1); c.position.set(Math.sin(j * 1.257) * .016, .041 * e, Math.cos(j * 1.257) * .016); c.rotation.y = j * 1.257; f.add(c); } g.add(f); frutos.push(f); }
  sombra(g); const V1 = new THREE.Color('#3f9438'), V2 = new THREE.Color('#d9b22e'), T1 = new THREE.Color('#5f9a3c'), T2 = new THREE.Color('#a58a3a');
  return { grupo: g, actualizar(crece = 1, mal = 0, t = 0) { const k = clamp(crece); g.visible = k > .01; g.scale.setScalar(Math.max(.01, k) * (1 - .12 * mal));
    mH.color.copy(V1).lerp(V2, mal); mT.color.copy(T1).lerp(T2, mal);
    ramas.forEach((q, i) => { q.b.rotation.x = q.base + mal * (1.05 - i * .03) + Math.sin(t * 1.6 + i) * .025; });
    frutos.forEach((f, i) => f.scale.setScalar(Math.max(.01, rebote(tramo(k, .6 + i * .05, .8 + i * .05)) * (1 - mal)))); } };
}

// Flor de cempasúchil: pompón de pétalos en capas
export function florCempasuchil(R = .085, semilla = 3) {
  const g = new THREE.Group(), r = azar(semilla), N = 130; g.add(esfera(R * .72, mat('#d04c00', { rough: .8 }), 1, .8, 1));
  const inst = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 7), mat('#ffffff', { rough: .65 }), N), m = new THREE.Matrix4(), q = new THREE.Quaternion(), c = new THREE.Color();
  for (let i = 0; i < N; i++) { const y = 1 - i / N * 1.35, a = i * 2.39996, rr = Math.sqrt(Math.max(0, 1 - y * y)); const n = new THREE.Vector3(Math.cos(a) * rr, y, Math.sin(a) * rr);
    q.setFromUnitVectors(new THREE.Vector3(0, 0, 1), n); q.multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), .55 + r() * .4));
    m.compose(n.clone().multiplyScalar(R * .8).multiply(new THREE.Vector3(1.05, .82, 1.05)), q, new THREE.Vector3(R * .3, R * .1, R * .3)); inst.setMatrixAt(i, m); inst.setColorAt(i, c.set(['#ff6a00', '#ff7d05', '#f05a00', '#ff9010'][Math.floor(r() * 4)])); }
  inst.castShadow = true; g.add(inst); return g;
}

// Mata de cempasúchil con varias flores. actualizar(crece 0..1, t)
export function cempasuchil(o = {}) {
  const g = new THREE.Group(), r = azar(o.semilla ?? 5), H = o.alto ?? .5, mT = mat('#4c8f3a'), mH = mat('#3a8a3e', { rough: .65 }), flores = [];
  const tallos = o.tallos ?? [[0, 1, 0], [-.13, .8, .05], [.13, .84, .04], [.03, .66, .13]];
  for (const [x, h, z] of tallos) {
    g.add(tuboCurvo([new THREE.Vector3(0, 0, 0), new THREE.Vector3(x * .35, H * h * .4, z * .4), new THREE.Vector3(x, H * h, z)], k => .015 * (1 - k * .3), 16, 8, mT));
    for (let i = 0; i < 6; i++) { const k = .2 + i * .115, ra = new THREE.Group(); ra.position.set(x * k, H * h * k, z * k); ra.rotation.set(0, i * 2.4 + r(), 0); const b = new THREE.Group(); b.rotation.x = 1.0; ra.add(b); g.add(ra);
      for (let j = 0; j < 4; j++) for (const sg of [-1, 1]) { const ho = hojaPlanta(mH, .055, .32); ho.position.y = .02 + j * .024; ho.rotation.z = sg * .9; b.add(ho); } const pu = hojaPlanta(mH, .06, .32); pu.position.y = .11; b.add(pu); }
    const f = florCempasuchil(.092 * (.85 + r() * .25), 3 + flores.length); f.position.set(x, H * h + .02, z); f.rotation.set(.45, 0, -x * 1.2); g.add(f); flores.push(f);
  }
  sombra(g);
  return { grupo: g, flores, actualizar(crece = 1, t = 0) { const k = clamp(crece, 0, 1.3); g.visible = k > .01; g.scale.setScalar(Math.max(.01, k)); g.rotation.z = Math.sin(t * 1.4 + (o.semilla ?? 5)) * .02;
    flores.forEach((f, i) => f.scale.setScalar(Math.max(.01, rebote(tramo(k, .55 + i * .08, .8 + i * .08))))); } };
}

// Raíces en un plano (cara del corte). actualizar(k 0..1) las hace crecer. ramas: curvas, para poner cosas encima
export function raices(o = {}) {
  const g = new THREE.Group(), r = azar(o.semilla ?? 8), L = o.largo ?? .75, G = o.grueso ?? .024, m = o.material ?? mat(o.color ?? '#e0c39a', { rough: .7 }), ramas = [];
  const hacer = (p, a, l, gr, ini, nivel) => {
    const pts = [p.clone()]; let q = p.clone(), an = a; for (let i = 0; i < 6; i++) { an += (r() - .5) * .5; an = lerp(an, a, .3); q = q.clone().add(new THREE.Vector3(Math.sin(an) * l / 6, -Math.cos(an) * l / 6, 0)); pts.push(q); }
    const curva = new THREE.CatmullRomCurve3(pts), malla = tuboCurvo(pts, k => gr * (1 - k * .8), 30, 10, m); malla.castShadow = true; g.add(malla); const total = malla.geometry.index.count; ramas.push({ curva, malla, total, ini, dur: .45, gr, nivel });
    if (nivel < 2) for (let i = 0, n = nivel === 0 ? (o.n ?? 8) : 3; i < n; i++) { const k = .1 + (i + r() * .5) / n * .82; hacer(curva.getPointAt(k), a + (i % 2 ? 1 : -1) * (.75 + r() * .45), l * (nivel === 0 ? .62 - k * .25 : .42), gr * (1 - k * .8) * .62, ini + k * .4, nivel + 1); }
  };
  hacer(new THREE.Vector3(0, .02, 0), 0, L, G, 0, 0);
  return { grupo: g, ramas, material: m, actualizar(k = 1) { for (const q of ramas) { const f = clamp((k * 1.3 - q.ini) / q.dur); q.malla.visible = f > .02; q.malla.geometry.setDrawRange(0, Math.floor(q.total * f / 60) * 60); } } };
}

// Gusanito (nematodo) de caricatura; largo ≈ 1. actualizar(t, {x, y, z, giro, muerto 0..1, entra 0..1: cuánto cuerpo ya se metió en la raíz})
export function gusano(o = {}) {
  const g = new THREE.Group(), n = 26, v = [], vivo = new THREE.Color(o.color ?? '#f3b9a8'), gris = new THREE.Color('#8f8a80'), m = brillo(vivo, { rough: .3 }), fase = o.fase ?? 0;
  for (let i = 0; i < n; i++) { const k = i / (n - 1), e = esfera(.085 * (k < .12 ? .8 + k * 1.6 : 1 - Math.pow((k - .12) / .88, 2.2) * .8), m); e.castShadow = true; g.add(e); v.push(e); }
  const cara = new THREE.Group(); g.add(cara); const ojos = [], cruces = []; const mB = brillo('#ffffff'), mN2 = brillo('#1a1210');
  for (const s of [-1, 1]) { const oj = new THREE.Group(); oj.position.set(.012, s * .036, .068); oj.add(esfera(.034, mB, 1, 1, .6)); const p = esfera(.017, mN2); p.position.set(.012, 0, .018); oj.add(p); const ce = capsula(.007, .045, mN2); ce.position.set(-.004, s * .006, .03); cara.add(oj); ojos.push(oj);
    const x = new THREE.Group(); x.position.set(.012, s * .036, .088); for (const a of [.8, -.8]) { const c = capsula(.007, .045, mN2); c.rotation.z = a; x.add(c); } cara.add(x); cruces.push(x); }
  return { grupo: g, actualizar(t, p) { const mu = p.muerto ?? 0; g.position.set(p.x, p.y, p.z ?? 0); g.rotation.z = p.giro ?? 0; m.color.copy(vivo).lerp(gris, mu); const am = lerp(.075, .02, mu);
    v.forEach((e, i) => { const k = i / (n - 1); const y = Math.sin(t * 9 * (1 - mu) + fase - k * 7) * am * (.35 + k); e.position.set(-k * .95, y, 0); e.visible = k >= (p.entra ?? 0); }); cara.position.set(v[0].position.x, v[0].position.y, 0); cara.visible = !(p.entra > 0);
    ojos.forEach(e => { e.visible = mu < .5; }); cruces.forEach(e => { e.visible = mu >= .5; }); } };
}

export { THREE };
