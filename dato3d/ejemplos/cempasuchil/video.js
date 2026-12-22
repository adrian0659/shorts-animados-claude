// «El cempasúchil pelea bajo la tierra». Lugares: el campo con la tierra en corte y el subsuelo de cerca.
export default async function crear(K) {
  const { THREE, tramo, suave, salida, pulso, clamp, lerp, rebote } = K;
  const V = (...a) => new THREE.Vector3(...a);
  // Inicio de cada toma (sale de palabras.json) y duración total
  const B = [0, 3.06, 5.6, 9.7, 12.48, 15.52, 19.42, 23.42, 27.06, 29.46, 31.04], FIN = 33.4;
  const [b0, b1, b2, b3, b4, b5, b6, b7, b8, b9, b10] = B;

  // ============================================================ CAMPO
  const C = K.campo(), campo = C.escena, ZP = .22, ZR = C.CORTE + .012;
  const poner3 = (o, x, z = ZP) => { o.position.set(x, 0, z); campo.add(o); };
  const XC = [-.46, 0, .46];
  const flores = XC.map((x, i) => { const c = K.cempasuchil({ semilla: 5 + i, alto: [.5, .42, .53][i] }); poner3(c.grupo, x); return c; });
  const mNar = new THREE.MeshStandardMaterial({ color: '#e0761a', roughness: .6, emissive: '#ff6a00', emissiveIntensity: 0 });
  const rFlor = XC.map((x, i) => { const r = K.raices({ semilla: 8 + i * 3, largo: .62, material: mNar }); poner3(r.grupo, x, ZR); return r; });
  const XJ = [-.4, .4];
  const jit = XJ.map((x, i) => { const j = K.jitomatera({ semilla: 2 + i }); poner3(j.grupo, x); return j; });
  const rJit = XJ.map((x, i) => { const r = K.raices({ semilla: 20 + i, largo: .6 }); poner3(r.grupo, x, ZR); return r; });
  const mBola = K.mat('#b98a58', { rough: .8 });
  rJit.forEach(r => r.ramas.filter(q => q.nivel > 0).forEach((q, i) => { if (i % 3 === 2) return; const b = K.esfera(.02 + (i % 4) * .004, mBola); b.position.copy(q.curva.getPointAt(.45)); r.grupo.add(b); }));
  // la planta del truco: primero la flor y después el jitomate, en el mismo hoyo
  const cT = K.cempasuchil({ semilla: 9, alto: .45 }); poner3(cT.grupo, 0);
  const rT = K.raices({ semilla: 14, largo: .66, material: mNar }); poner3(rT.grupo, 0, ZR);
  const jT = K.jitomatera({ semilla: 6, alto: .5 }); poner3(jT.grupo, 0);
  const rJT = K.raices({ semilla: 31, largo: .62 }); poner3(rJT.grupo, 0, ZR + .006);
  // jitomates sanos del final, detrás de las flores
  const jF = [-.23, .23].map((x, i) => { const j = K.jitomatera({ semilla: 12 + i, alto: .6 }); poner3(j.grupo, x, .02); return j; });
  const mini = Array.from({ length: 7 }, (_, i) => { const g = K.gusano({ fase: i * 1.7 }); g.grupo.scale.setScalar(.15); campo.add(g.grupo); return { g, x: [-.68, -.22, .24, .7, -.45, .1, .5][i], y: [-.35, -.5, -.3, -.45, -.72, -.78, -.7][i] }; });
  const brilloR = K.destellos({ n: 14, semilla: 4 }); campo.add(brilloR.grupo);

  const nico = K.muneco({ ropa: 'campo', sombrero: true, colores: { camisa: '#f1e6d0', pantalon: '#4d6c8f', zapato: '#6b4426' } }); campo.add(nico.grupo);
  const q0 = { hIx: .1, hIz: .12, cI: .25, hDx: .1, hDz: .12, cD: .25, cDz: 0, dedo: 0, pulgar: 0, torsoX: 0, torsoZ: 0, cabezaX: 0, cabezaY: 0, cabezaZ: 0, pupX: 0, pupY: 0, picara: 0, guino: 0, abre: 0, ojos: 1, salto: 0, x: 0, z: -.5 };
  const pNico = K.pista([
    [0, { ...q0, hIx: .9, cI: .5, hDx: .9, cD: .5, torsoX: .12, cabezaX: .1, pupY: -.7, pupX: -.5, boca: .8, cejas: .3 }],
    [.35, { pupX: -.6, cabezaY: -.2 }], [.8, { pupX: .5, cabezaY: .2, hIz: .4, hDz: .4 }], [1.3, { pupX: 0, cabezaY: 0, torsoX: 0, cabezaX: 0, pupY: 0, cejas: .8, boca: 1, hIz: .9, hDz: .9, hIx: .7, hDx: .7 }], [b1, { pupY: -.6 }],
    [b1 + .5, { cabezaX: .2, pupY: -.9 }],
    // planta enferma
    [b4, { ...q0, boca: .2, cejas: .2, pupY: -.8, pupX: -.5, cabezaY: -.2, cabezaX: .12 }], [b4 + .8, { boca: -.5, cejas: -.1 }],
    [b4 + 1.3, { hIx: 2.3, hIz: -.15, cI: 1.2, hDx: 2.3, hDz: -.15, cD: 1.2, boca: -.9, cejas: .9, cabezaY: 0, pupX: .4 }], [b4 + 1.9, { cabezaZ: .12 }], [b5, { cabezaZ: -.12 }],
    // no acaba con todas
    [b7, { ...q0, x: 0, cejas: .1, picara: .9, boca: .3, hDx: 1.15, hDz: .25, cD: 1.65, dedo: 1, cDz: .25, cabezaY: .12 }],
    [b7 + .3, { cDz: -.25, cabezaY: -.12 }], [b7 + .6, { cDz: .25, cabezaY: .12 }], [b7 + .9, { cDz: -.25, cabezaY: -.12 }], [b7 + 1.2, { cDz: .2, cabezaY: 0 }], [b7 + 1.7, { cDz: 0 }],
    [b7 + 2.1, { picara: 0, dedo: 0, pulgar: 1, hDx: .55, hDz: .2, cD: 1.3, cDz: 0, cejas: .7, boca: 1, cabezaX: .1 }], [b7 + 2.4, { cabezaX: -.05 }], [b8 - .1, { cabezaX: .04 }],
    // remate
    [b8, { ...q0, hIx: .75, hIz: .55, cI: .5, hDx: .75, hDz: .55, cD: .5, boca: 1, cejas: .6, pupY: -.4 }], [b8 + .8, { pupY: 0 }], [b8 + 1.1, { guino: 1, picara: 1, cabezaZ: .1 }], [b8 + 1.6, {}], [b9, { guino: 0, pupY: -.8 }],
    // despedida
    [b10, { ...q0, hDx: .3, hDz: 2.15, cD: .5, cejas: .6, boca: 1 }], [b10 + .2, { salto: .09 }], [b10 + .42, { salto: 0, cDz: .4 }], [b10 + .65, { cDz: -.4 }], [b10 + .9, { cDz: .4 }], [b10 + 1.15, { cDz: -.4 }], [b10 + 1.4, { cDz: .4 }], [b10 + 1.7, { cDz: -.3 }], [b10 + 2.1, { cDz: 0 }],
  ], { parpadeo: 2.0, semilla: 6 });

  // ============================================================ SUBSUELO DE CERCA
  const S = K.escena({ fondo: '#3a2315', sol: '#ffe6c0', solFuerza: 2.8, solDir: [-2, 3.5, 5], hemi: 1.0, cielo: '#ffe9cf', suelo: '#5a3820', sombraTam: 3.4 }), sub = S.escena;
  const tt = K.tex.tierra('#6a4125', 17); tt.repeat.set(1.3, 1.3);
  const fondo = new THREE.Mesh(new THREE.PlaneGeometry(9, 9), K.mat('#ffffff', { rough: 1, map: tt })); fondo.position.z = -.7; fondo.receiveShadow = true; sub.add(fondo);
  const rp = K.azar(41);
  for (let i = 0; i < 46; i++) { const e = K.esfera(.07 + rp() * .16, K.mat(['#8a6a4e', '#54331e', '#a3876b', '#47290f'][i % 4], { rough: .95 }), 1.2, .85, .6); e.position.set((rp() - .5) * 4.4, (rp() - .5) * 6, -.62); e.rotation.z = rp() * 3; e.castShadow = e.receiveShadow = true; sub.add(e); }
  const rA = K.raices({ semilla: 25, largo: 5.6, grueso: .27, n: 7, color: '#e6cda6' }), mN2 = new THREE.MeshStandardMaterial({ color: '#e8812a', roughness: .55, emissive: '#ff6a00', emissiveIntensity: .1 });
  const rB = K.raices({ semilla: 33, largo: 5.6, grueso: .27, n: 7, material: mN2 });
  for (const r of [rA, rB]) { r.grupo.position.set(.45, 2.75, 0); sub.add(r.grupo); r.actualizar(1); }
  // bolas (agallas) sobre las raíces del jitomate
  const mAg = K.mat('#cf9f6a', { rough: .65 }), bolas = [];
  rA.ramas.forEach((q, i) => { if (q.nivel === 2) return; for (const k of q.nivel === 0 ? [.3, .47, .62] : [.28, .6]) { const b = K.esfera(q.nivel === 0 ? .29 : .13 + rp() * .08, mAg, 1, 1.12, .95); b.castShadow = true; b.position.copy(q.curva.getPointAt(k)); b.position.z += .05; rA.grupo.add(b); bolas.push({ b, d: rp() }); } });
  const gus = Array.from({ length: 6 }, (_, i) => { const g = K.gusano({ fase: i * 1.3, color: ['#f5b7a6', '#f0a9b0', '#f3c3a0'][i % 3] }); g.grupo.scale.setScalar([1, .85, .95, .8, .9, .75][i]); sub.add(g.grupo); return g; });
  const INI = [[-1.75, .95], [-1.95, .2], [-1.75, -.6], [-2.05, 1.55], [-1.85, -1.4], [-2.0, -.95]];
  // cada gusanito apunta al borde izquierdo de la raíz principal, a su altura
  const metas = ra => [.75, .1, -.6, 1.35, -1.35, -.95].map(y => { let m = null; for (let k = 0; k <= 1; k += .01) { const p = ra.ramas[0].curva.getPointAt(k).add(ra.grupo.position); if (!m || Math.abs(p.y - y) < Math.abs(m.y - y)) m = { x: p.x, y: p.y, k }; } return [m.x - .27 * (1 - m.k * .8) * .55, y]; });
  const MA = metas(rA), MB = metas(rB);
  const gotas = Array.from({ length: 34 }, (_, i) => { const e = K.esfera(.055 + rp() * .04, K.brillo('#ffc02e', { rough: .15 })); sub.add(e); return { e, y: lerp(1.9, -1.9, rp()), a: (rp() - .5) * 1.1, lado: i % 4 ? -1 : 1, d: rp(), v: .8 + rp() * .5 }; });
  const gas = K.nubeGas({ n: 60, color: '#ffb52e', semilla: 9 }); sub.add(gas.grupo);
  const golpes = K.destellos({ n: 12, semilla: 8 }); sub.add(golpes.grupo);

  // ============================================================ TOMAS
  const cam = K.camara();
  const T = (a, b, esc, p0, m0, p1, m1, fov = 36, curva) => ({ a, b, esc, de: { pos: p0, mira: m0, fov }, a_: { pos: p1, mira: m1, fov }, curva });
  const TOMAS = [
    T(b0, b1, 'campo', [0, 1.35, 4.0], [0, 1.08, 0], [0, 1.3, 3.7], [0, 1.1, 0]),
    T(b1, b2, 'campo', [0, 1.0, 3.3], [0, .85, 0], [0, .05, 2.9], [0, -.3, .3]),
    T(b2, b3, 'sub', [-.2, .15, 6.9], [-.15, .1, 0], [-.3, .05, 5.9], [-.2, 0, 0], 38),
    T(b3, b4, 'sub', [0, .2, 5.9], [.1, .1, 0], [.25, .1, 5.2], [.2, .05, 0], 38),
    T(b4, b5, 'campo', [0, 1.25, 4.15], [0, 1.06, 0], [0, 1.2, 4.0], [0, 1.08, 0]),
    T(b5, b6, 'sub', [0, .1, 6.7], [.05, .05, 0], [-.15, .05, 5.9], [0, 0, 0], 38),
    T(b6, b7, 'campo', [.15, .6, 3.0], [0, .27, .2], [-.1, .55, 2.8], [0, .27, .2]),
    T(b7, b8, 'campo', [0, 1.5, 2.7], [0, 1.42, -.5], [0, 1.5, 2.5], [0, 1.42, -.5]),
    T(b8, b9, 'campo', [0, 1.3, 3.9], [0, 1.1, 0], [0, 1.25, 3.65], [0, 1.1, 0]),
    T(b9, b10, 'campo', [0, .7, 3.5], [0, .5, 0], [0, -.05, 2.9], [0, -.32, .3]),
    T(b10, FIN + .1, 'campo', [0, 1.35, 4.0], [0, 1.08, 0], [0, 1.3, 3.8], [0, 1.1, 0]),
  ];

  const solBase = C.sol.position.clone(), fuerza = C.sol.intensity, hemi0 = C.hemi.intensity;
  function enCampo(t) {
    nico.poner(pNico(t));
    const enfermo = t >= b4 && t < b5, truco = t >= b6 && t < b7, fin = t >= b7, inicio = t < b2;
    nico.grupo.visible = !truco;
    flores.forEach((c, i) => { const k = t < b1 ? rebote(tramo(t, .2 + i * .32, .75 + i * .32)) : 1; c.actualizar(inicio || fin ? k : 0, t); });
    // raíces de la flor: brillan cuando «defienden» y cuando «pelean»
    const pelea = inicio ? tramo(t, b1 + .5, b1 + 1.2) : fin ? tramo(t, b9 + .2, b9 + .6) : truco ? .5 * tramo(t, b6 + 1, b6 + 2) : 0;
    mNar.emissiveIntensity = pelea * (.55 + .25 * Math.sin(t * 9));
    rFlor.forEach((r, i) => { r.grupo.visible = inicio || fin; if (r.grupo.visible) r.actualizar(inicio ? tramo(t, .6 + i * .32, b1 + 1.0) : 1); });
    // jitomates enfermos
    const mal = suave(tramo(t, b4 + .3, b4 + 1.7));
    jit.forEach((j, i) => { j.actualizar(enfermo ? 1 : 0, mal * (i ? .92 : 1), t); rJit[i].grupo.visible = enfermo; });
    jF.forEach(j => j.actualizar(fin ? 1 : 0, 0, t));
    // truco: dos meses de flor, se quita y ahí mismo crece el jitomate
    const D = b7 - b6, cre = tramo(t, b6 + .1, b6 + D * .5), quita = tramo(t, b6 + D * .56, b6 + D * .64), jk = tramo(t, b6 + D * .64, b6 + D * .92);
    cT.actualizar(truco ? salida(cre) * (1 - suave(quita)) : 0, t); jT.actualizar(truco ? rebote(jk) : 0, 0, t);
    rT.grupo.visible = truco; rJT.grupo.visible = truco && jk > 0; if (truco) { rT.actualizar(cre); rJT.actualizar(jk); }
    if (truco && cre < 1) { const w = cre * Math.PI * 4; C.sol.position.set(-3.6 * Math.cos(w), 3.9, 3.0); const luz = .5 + .5 * Math.abs(Math.sin(w / 2 + .6)); C.sol.intensity = fuerza * lerp(.55, 1, luz); C.hemi.intensity = hemi0 * lerp(.75, 1, luz); }
    else { C.sol.position.copy(solBase); C.sol.intensity = fuerza; C.hemi.intensity = hemi0; }
    // gusanitos en el corte: llegan y se rinden
    const t0 = inicio ? b1 + .3 : b9 - .1;
    mini.forEach((m, i) => { const on = (inicio && t > b1) || (fin && t >= b9 && t < b10); m.g.grupo.visible = on; if (!on) return; const mu = suave(tramo(t, t0 + .75 + i * .06, t0 + 1.0 + i * .06)), s = i % 2 ? -1 : 1;
      m.g.actualizar(t, { x: m.x + s * .07 * Math.min(1, t - t0), y: m.y - mu * .05, z: ZR + .03, giro: (s < 0 ? Math.PI : 0) + mu * .5, muerto: mu }); });
    brilloR.grupo.position.set(0, -.3, ZR + .1); brilloR.actualizar(t, pelea * (truco ? 0 : .7), .6, .1);
    C.nubes.forEach((n, i) => { n.position.x = [-2.6, 2.4, -2.7][i] + t * .03; });
    return campo;
  }

  function enSub(t) {
    const flor = t >= b5; rA.grupo.visible = !flor; rB.grupo.visible = flor;
    const D4 = b4 - b3;
    bolas.forEach((q, i) => { const a = b3 + D4 * (.42 + q.d * .32); const k = flor ? 0 : rebote(tramo(t, a, a + .4)); q.b.visible = k > .01; q.b.scale.set(k, 1.12 * k, .95 * k); if (k > 0) q.b.scale.multiplyScalar(1 + .03 * Math.sin(t * 8 + i)); });
    gus.forEach((g, i) => {
      const [x0, y0] = INI[i], [x1, y1] = (flor ? MB : MA)[i]; let p;
      if (t < b3) { const k = salida(tramo(t, b2 - .3 + i * .12, b3 + .4)); const x = lerp(x0 + .5, x1 - .3, k * .75) + Math.sin(t * 2 + i) * .04; p = { x, y: y0 + (y1 - y0) * k * .5 + Math.sin(t * 1.7 + i * 2) * .05, z: .35, giro: Math.sin(t * 1.5 + i) * .15 }; }
      else if (!flor) { const a = lerp(x0 + .5, x1 - .3, .75), e = tramo(t, b3 + i * .1, b3 + .55 + i * .1), en = suave(tramo(t, b3 + .5 + i * .1, b3 + 1.3 + i * .1)); const esc = g.grupo.scale.x; p = { x: lerp(a, x1 - .05, suave(e)) + en * .95 * esc, y: lerp(y0, y1, .5 + .5 * suave(e)), z: .3 * (1 - en * .5), giro: 0, entra: en }; g.grupo.visible = en < .98; }
      else { g.grupo.visible = true; const D = b6 - b5, k = suave(tramo(t, b5 - .2, b5 + D * .42)), tm = b5 + D * (.55 + i * .045), mu = suave(tramo(t, tm, tm + .25)), ca = tramo(t, tm + .1, b6 + .3); const tiembla = pulso(t, tm - .4, tm + .1) * .05 * Math.sin(t * 60);
        p = { x: lerp(x0 + .3, x1 - .42, k) - salida(tramo(t, tm, tm + .5)) * .35 + tiembla, y: lerp(y0, y1, k) - ca * ca * .7, z: .4, giro: mu * (i % 2 ? 1.1 : -.9), muerto: mu }; }
      g.actualizar(t, p);
    });
    // la sustancia dorada sale de la raíz
    const s0 = b5 + (b6 - b5) * .42; mN2.emissiveIntensity = .08 + (flor ? .3 * tramo(t, s0 - .3, s0 + .3) * (1 + .3 * Math.sin(t * 8)) : 0);
    for (const q of gotas) { const c = (t - s0) / q.v - q.d * .8, f = c - Math.floor(c), on = flor && c >= 0; q.e.visible = on; if (!on) continue; q.e.position.set(.55 + q.lado * (.25 + f * 1.75), q.y + q.a * f, .35 + .2 * Math.sin(f * 3)); q.e.scale.setScalar(Math.max(.01, Math.min(1, f * 6) * (1 - tramo(f, .7, 1)))); }
    gas.grupo.visible = flor && t > s0; if (gas.grupo.visible) gas.actualizar(t, tramo(t, s0, s0 + 1.3), V(.5, 0, .3), V(-.7, 0, .45), { tam: .75, dispersion: 1.5, opacidad: .28 });
    golpes.grupo.position.set(-.5, 0, .6); golpes.actualizar(t, flor ? pulso(t, s0 + .3, b6) * .9 : 0, 1.0, .4);
    return sub;
  }

  function cuadro(t) {
    const toma = TOMAS.find(s => t >= s.a && t < s.b) ?? TOMAS[TOMAS.length - 1];
    const c = cam.poner(toma.de, toma.a_, tramo(t, toma.a, toma.b), { t, vaiven: .008 });
    if (toma.a > 0) { c.fov *= 1 + .05 * (1 - salida(tramo(t, toma.a, toma.a + .35))); c.updateProjectionMatrix(); }
    return { escena: toma.esc === 'campo' ? enCampo(t) : enSub(t), camara: c };
  }

  // tarjeta de calendario: MES 1 → MES 2 → ¡AHORA SÍ!
  function sobre(g, t, W, H) {
    if (t < b6 + .1 || t >= b7) return; const D = b7 - b6, et = [[b6 + .1, 'MES 1'], [b6 + D * .36, 'MES 2'], [b6 + D * .6, 'JITOMATE']]; const i = et.filter(e => t >= e[0]).length - 1, [ta, tx] = et[i];
    const k = rebote(tramo(t, ta, ta + .3)), w = W * (i === 2 ? .46 : .34), h = H * .075; g.save(); g.translate(W / 2, H * .245); g.scale(.7 + .3 * k, .7 + .3 * k); g.rotate((1 - k) * -.12);
    g.shadowColor = 'rgba(40,20,0,.35)'; g.shadowBlur = W * .02; g.shadowOffsetY = W * .008; g.fillStyle = '#fffaf0'; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, W * .025); g.fill(); g.shadowColor = 'transparent';
    g.fillStyle = i === 2 ? '#d8362a' : '#f08a1c'; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h * .2, [W * .025, W * .025, 0, 0]); g.fill();
    g.fillStyle = '#4a2e1b'; g.font = `900 ${Math.round(H * .032)}px Montserrat`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(tx, 0, h * .12); g.restore();
  }

  return {
    fps: 30, duracion: FIN, cuadro, sobre, subY: .15,
    claves: ['cempasúchil', 'jitomates', 'defiende', 'tierra', 'gusanitos', 'raíces', 'bolas', 'amarilla', 'sustancia', 'mata', 'dos', 'meses', 'mismo', 'lugar', 'plagas', 'adorna', 'pelea', 'datos'],
    destellos: [b2, b5], sonidos: [
      ...[.3, .62, .94].map(t => ({ t, tipo: 'pop', vol: .6 })), { t: 1.7, tipo: 'brillo', vol: .4 },
      { t: b1 - .05, tipo: 'whoosh', vol: .5 }, { t: b1 + .8, tipo: 'brillo', vol: .55 }, { t: b1 + 1.2, tipo: 'squish', vol: .35 },
      { t: b2 - .06, tipo: 'whoosh', vol: .6 }, { t: b2 + .7, tipo: 'squish', vol: .4 }, { t: b2 + 1.5, tipo: 'squish', vol: .35 }, { t: b2 + 2.6, tipo: 'squish', vol: .3 },
      { t: b3, tipo: 'whoosh', vol: .3 }, { t: b3 + .6, tipo: 'squish', vol: .6 }, { t: b3 + .85, tipo: 'squish', vol: .5 }, { t: b3 + 1.4, tipo: 'boing', vol: .5 }, { t: b3 + 1.7, tipo: 'boing', vol: .45 }, { t: b3 + 1.95, tipo: 'pop', vol: .5 },
      { t: b4 - .05, tipo: 'whoosh', vol: .5 }, { t: b4 + 1.3, tipo: 'papel', vol: .45 },
      { t: b5 - .06, tipo: 'whoosh', vol: .6 }, { t: b5 + 1.6, tipo: 'soplo', vol: .6 }, { t: b5 + 1.75, tipo: 'brillo', vol: .5 }, ...[2.15, 2.35, 2.6, 2.85].map((d, i) => ({ t: b5 + d, tipo: i % 2 ? 'toc' : 'pop', vol: .5 })),
      { t: b6 - .05, tipo: 'whoosh', vol: .5 }, { t: b6 + .12, tipo: 'ting', vol: .4 }, { t: b6 + 1.44, tipo: 'ting', vol: .45 }, { t: b6 + 2.3, tipo: 'swish', vol: .5 }, { t: b6 + 2.6, tipo: 'pop', vol: .6 }, { t: b6 + 3.3, tipo: 'brillo', vol: .45 },
      { t: b7 - .05, tipo: 'whoosh', vol: .4 }, { t: b7 + .3, tipo: 'swish', vol: .4 }, { t: b7 + .9, tipo: 'swish', vol: .35 }, { t: b7 + 2.1, tipo: 'ting', vol: .45 },
      { t: b8, tipo: 'grave', vol: .7 }, { t: b8 + 1.2, tipo: 'ting', vol: .5 }, { t: b9, tipo: 'whoosh', vol: .5 }, { t: b9 + .7, tipo: 'grave', vol: .7 }, { t: b9 + .75, tipo: 'squish', vol: .4 },
      { t: b10 - .04, tipo: 'whoosh', vol: .4 }, { t: b10 + .2, tipo: 'boing', vol: .35 },
    ], musica: { bpm: 104, corte: b8, semilla: 7 },
  };
}
