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
//  dedo: índice der. levantado (0..1);  pulgar: pulgar der. arriba (0..1)
export const POSE_BASE = { x: 0, y: 0, z: 0, giro: 0, salto: 0, torsoX: 0, torsoZ: 0, cabezaX: 0, cabezaY: 0, cabezaZ: 0,
  hIx: 0.1, hIz: 0.12, cI: 0.25, hDx: 0.1, hDz: 0.12, cD: 0.25, cDz: 0,
  cejas: 0, picara: 0, ojos: 1, guino: 0, pupX: 0, pupY: 0, boca: 0.7, abre: 0, dedo: 0, pulgar: 0 };

export function muneco(o = {}) {
  const c = { piel: '#b97a4e', pelo: '#1d1612', camisa: '#8fd6b4', delantal: '#f08a2c', pantalon: '#4a3326', zapato: '#f4f1ea', ...o.colores };
  const M = { piel: mat(c.piel, { rough: .6 }), pelo: mat(c.pelo, { rough: .7 }), camisa: mat(c.camisa, { rough: .75 }), delantal: mat(c.delantal, { rough: .7 }),
    pantalon: mat(c.pantalon, { rough: .8 }), zapato: mat(c.zapato, { rough: .5 }), blanco: brillo('#ffffff', { rough: .2 }), negro: brillo('#120c0a', { rough: .15 }),
    boca: mat('#6b2a22', { rough: .6 }), nariz: mat(new THREE.Color(c.piel).multiplyScalar(.9), { rough: .55 }) };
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
  const del = new THREE.Mesh(new THREE.CylinderGeometry(.228, .23, .52, 32, 1, true, -Math.PI * .38, Math.PI * .76), M.delantal);
  del.position.y = .2; del.scale.z = .87; torso.add(del);
  const peto = cajaRedonda(.2, .16, .03, .012, M.delantal); peto.position.set(0, .48, .18); peto.rotation.x = -.12; torso.add(peto);
  const tira = new THREE.Mesh(new THREE.TorusGeometry(.13, .014, 8, 32, Math.PI), M.delantal); tira.position.set(0, .56, .1); tira.rotation.x = -1.2; tira.scale.set(.9, 1, 1); torso.add(tira);
  const bolsillo = cajaRedonda(.13, .08, .02, .008, mat('#e27820')); bolsillo.position.set(0, .14, .205); torso.add(bolsillo);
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
    const b = esfera(.075 + r() * .03, M.pelo); b.position.copy(v.multiplyScalar(.245)); cab.add(b);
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
    mano.add(esfera(.07, M.piel, 1, 1.05, .85));
    const dedo = capsula(.02, .06, M.piel); dedo.position.set(0, .03, .05); mano.add(dedo);
    const pulgar = capsula(.022, .05, M.piel); pulgar.position.set(s * -.05, .05, .02); mano.add(pulgar);
    brazos[lado] = { h, codo, mano, dedo, pulgar, s };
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
      b.dedo.visible = b.pulgar.visible = l === 'D';
    }
    const bd = brazos.D; bd.dedo.scale.setScalar(.35 + .65 * P.dedo); bd.dedo.position.y = .03 + .06 * P.dedo;
    bd.pulgar.scale.setScalar(.4 + .6 * P.pulgar); bd.pulgar.rotation.z = -bd.s * (1 - P.pulgar) * 1.2; bd.pulgar.position.y = .05 + .05 * P.pulgar;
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
  const parpadeos = []; const r = azar(o.semilla ?? 4); for (let t = .8; t < 120; t += 1.8 + r() * 1.6) parpadeos.push(t);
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
    const n = new THREE.Vector3(Math.cos(a) * .5, Math.sin(a), Math.cos(a)).normalize();
    pe.position.copy(c).addScaledVector(n, R * .93); pe.lookAt(c.clone().addScaledVector(n, 2)); g.add(pe); pecas.push(pe);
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

export { THREE };
