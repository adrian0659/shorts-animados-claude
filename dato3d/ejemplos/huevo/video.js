// «El huevo que flota» (32.3 s). Lugares: la cocina, la cáscara de cerca con lupa y el corte del huevo.
export default async function crear(K) {
  const { THREE, tramo, suave, salida, pulso, clamp, lerp, rebote } = K;
  const V = (...a) => new THREE.Vector3(...a);
  const A = .078, R = .06;               // medidas del huevo en la cocina
  const { escena: cocina, SUP } = K.cocina();
  const Zv = -.2;                        // profundidad de los vasos

  // ---------- vasos: uno solo (inicio y final) y tres para la prueba
  const solo = K.vasoAgua(); solo.grupo.position.set(-.27, SUP, Zv); cocina.add(solo.grupo);
  const XS = [-.27, 0, .27];
  const vasos = XS.map(x => { const v = K.vasoAgua(); v.grupo.position.set(x, SUP, Zv); cocina.add(v.grupo); return v; });
  const TONOS = ['#f0c79d', '#dfa877', '#cf9562'];
  const hSolo = K.huevo({ color: TONOS[2] }); cocina.add(hSolo.grupo);
  const hTres = TONOS.map(c => { const h = K.huevo({ color: c }); cocina.add(h.grupo); return h; });
  const hMano = K.huevo({ color: TONOS[0] }); cocina.add(hMano.grupo);
  const chSolo = K.salpicadura({ semilla: 2 }); cocina.add(chSolo.grupo); chSolo.grupo.position.set(-.27, SUP + solo.nivel, Zv);
  const chTres = XS.map((x, i) => { const c = K.salpicadura({ semilla: 5 + i }); c.grupo.position.set(x, SUP + solo.nivel, Zv); cocina.add(c.grupo); return c; });

  // ---------- cartón de huevos
  const carton = new THREE.Group(); carton.position.set(.34, SUP, -.25); cocina.add(carton);
  const cj = K.cajaRedonda(.33, .07, .22, .02, K.mat('#9fb0a8', { rough: .95 })); cj.position.y = .036; carton.add(cj);
  for (let i = 0; i < 6; i++) { const h = K.huevo({ color: TONOS[i % 2], a: .058, b: .045 }); h.grupo.position.set(-.1 + (i % 3) * .1, .085, i < 3 ? -.05 : .055); carton.add(h.grupo); }
  K.sombra(carton);

  // ---------- tazón, huevo que se rompe y su contenido
  const tazon = new THREE.Group(); tazon.position.set(0, SUP, -.2); cocina.add(tazon);
  const pt = [[.001, .012], [.06, .012], [.12, .05], [.15, .11], [.158, .11], [.13, .045], [.07, 0], [.001, 0]].map(p => new THREE.Vector2(...p));
  const mt = K.brillo('#6dbb6a', { rough: .3 }); mt.side = THREE.DoubleSide; tazon.add(new THREE.Mesh(new THREE.LatheGeometry(pt, 48), mt)); K.sombra(tazon);
  const mitI = K.huevo({ color: TONOS[2], desde: 0, hasta: Math.PI / 2 }), mitD = K.huevo({ color: TONOS[2], desde: Math.PI / 2, hasta: Math.PI });
  mitI.grupo.rotation.z = mitD.grupo.rotation.z = Math.PI / 2; cocina.add(mitI.grupo, mitD.grupo);
  const yema = K.esfera(.042, K.brillo('#ffab1f', { rough: .2 })); cocina.add(yema);
  const clara = K.esfera(.06, new THREE.MeshPhysicalMaterial({ color: '#fff6d8', transparent: true, opacity: .6, roughness: .1, depthWrite: false })); cocina.add(clara);
  const olor = K.nubeGas({ n: 16, color: '#fff3c4', semilla: 5 }); cocina.add(olor.grupo);

  // ---------- Nico
  const nico = K.muneco({ ropa: 'camisa', colores: { camisa: '#2f6fb3', pantalon: '#c9ad7f' } }); cocina.add(nico.grupo);
  const quieto = { hIx: .1, hIz: .12, cI: .25, hDx: .1, hDz: .12, cD: .25, cDz: 0, dedo: 0, pulgar: 0, torsoX: 0, torsoZ: 0, cabezaX: 0, cabezaY: 0, cabezaZ: 0, pupX: 0, pupY: 0, picara: 0, guino: 0, abre: 0, ojos: 1 };
  const pNico = K.pista([
    [0, { ...quieto, x: 0, z: -.72, hIx: 1.95, hIz: .14, cI: .05, cabezaY: -.2, cabezaX: .12, pupX: -.6, pupY: -.5, boca: .8, cejas: .4 }],
    [.45, {}], [.85, { cejas: 1, abre: 1, hIx: 1.2, cI: 1.4, hIz: .35, hDx: 1.1, hDz: .3, cD: 1.6 }],
    [1.85, { abre: 1 }], [2.3, { ...quieto, abre: 0, boca: -.6, cejas: -.2, pupX: -.6, pupY: -.7, cabezaX: .15, cabezaZ: .1 }],
    [3.05, {}],
    // huevo en la mano, lo mira de cerca
    [3.12, { ...quieto, hDx: 1.2, hDz: .1, cD: 1.35, cabezaY: .3, cabezaX: .1, pupX: .8, pupY: -.4, boca: 0, cejas: -.4, picara: .8 }],
    [4.5, { torsoX: .08, cabezaZ: -.12, cD: 1.5, ojos: .6 }], [5.4, { ojos: .5, cabezaY: .4 }],
    // prueba de los tres vasos
    [15.7, { ...quieto, x: 0, boca: .6, cejas: .3, pupY: -.7, pupX: -.6, cabezaX: .1, cabezaY: -.15 }],
    [17.4, { cejas: .6, pupY: -.9 }], [18.3, {}], [18.7, { pupX: 0, cabezaY: 0, cejas: .5 }], [19.6, { cejas: .9, boca: .9 }], [20.4, {}],
    [20.8, { pupX: .7, cabezaY: .15 }], [21.4, { cejas: 1, abre: 1 }], [22.0, {}],
    // «no siempre está podrido»
    [22.08, { ...quieto, x: 0, cejas: 1, abre: .8, pupX: -.5, pupY: -.5, cabezaY: -.2 }], [22.8, {}],
    [23.1, { abre: 0, boca: .5, cejas: .1, picara: .9, hDx: 1.15, hDz: .25, cD: 1.65, dedo: 1, cDz: .25, cabezaY: .15, pupX: 0, pupY: 0 }],
    [23.35, { cDz: -.25, cabezaY: -.15 }], [23.6, { cDz: .25, cabezaY: .15 }], [23.85, { cDz: -.25, cabezaY: -.15 }], [24.1, { cDz: .2, cabezaY: 0 }], [24.65, { cDz: 0 }],
    // romper y oler
    [24.7, { ...quieto, hIx: 1.15, cI: .5, hIz: -.3, hDx: 1.15, cD: .5, hDz: -.3, torsoX: .05, cabezaX: .25, pupY: -.8, boca: .5, cejas: .2 }],
    [25.0, { punoI: .5, punoD: .5 }], [25.2, { hIz: .02, hDz: .02 }], [25.5, {}],
    [25.8, { punoI: .22, punoD: .22, torsoX: .4, cabezaX: .05, hIz: .3, hDz: .3, ojos: 0, boca: .3, cejas: .4 }], [26.1, { torsoX: .34, cabezaX: -.08, boca: 1 }], [26.45, { torsoX: .4, cabezaX: .05 }],
    // remate
    [26.52, { ...quieto, x: 0, hDx: 1.2, hDz: .1, cD: 1.35, cabezaY: .25, pupX: .7, pupY: -.4, boca: .1, cejas: .4 }], [27.4, { cabezaZ: .1 }], [28.2, {}],
    [28.7, { cabezaY: -.2, cabezaZ: 0, pupX: -.7, pupY: -.6, hIx: 1.0, hIz: -.05, cI: .5, boca: .8 }], [29.05, {}],
    [29.3, { cabezaY: 0, pupX: 0, pupY: 0, guino: 1, picara: 1, boca: 1 }], [29.75, {}], [29.95, { guino: 0 }],
    // despedida
    [30.02, { ...quieto, x: 0, hDx: .3, hDz: 2.45, cD: .4, cejas: .6, boca: 1 }], [30.2, { salto: .09 }], [30.42, { salto: 0, cDz: .4 }], [30.65, { cDz: -.4 }], [30.9, { cDz: .4 }], [31.15, { cDz: -.4 }], [31.4, { cDz: .4 }], [31.65, { cDz: -.3 }], [32.0, { cDz: 0 }],
  ], { parpadeo: 1.7, semilla: 12 });

  // ============================================================ CÁSCARA CON LUPA
  const L = K.escena({ fondo: '#7fc4bd', sol: '#fff0d6', solFuerza: 2.3, solDir: [-2, 2.5, 4], hemi: .9, sombraTam: 3 }); const macro = L.escena;
  const gA = 1.95, gR = 1.5;
  const grande = K.huevo({ a: gA, b: gR, color: '#e6b182' }); macro.add(grande.grupo);
  const poros = [], rp = K.azar(77), geoP = new THREE.CircleGeometry(1, 14), mP = new THREE.MeshBasicMaterial({ color: '#7d4c2c' });
  const N = 1500, inst = new THREE.InstancedMesh(geoP, mP, N); inst.frustumCulled = false; macro.add(inst);
  for (let i = 0; i < N; i++) {
    const f = Math.acos(lerp(.8, -.8, rp())), th = (rp() - .5) * 2.4, rr = gR * Math.sin(f) * (1 + .1 * Math.cos(f));
    const p = V(rr * Math.sin(th), gA * Math.cos(f), rr * Math.cos(th)); const n = V(p.x / gR ** 2, p.y / gA ** 2, p.z / gR ** 2).normalize();
    poros.push({ p: p.addScaledVector(n, .006), q: new THREE.Quaternion().setFromUnitVectors(V(0, 0, 1), n), s: .006 + rp() * .007 });
  }
  const lupa = new THREE.Group(); macro.add(lupa);
  const aro = new THREE.Mesh(new THREE.TorusGeometry(.62, .06, 20, 64), K.brillo('#c8452f', { rough: .3 })); lupa.add(aro);
  const vid = new THREE.Mesh(new THREE.CircleGeometry(.6, 48), new THREE.MeshBasicMaterial({ color: '#dff6ff', transparent: true, opacity: .16, depthWrite: false })); lupa.add(vid);
  const mango = K.capsula(.075, .7, K.mat('#6b4226')); mango.position.set(.72, -.88, 0); mango.rotation.z = .68; lupa.add(mango);
  const mm = new THREE.Matrix4();

  // ============================================================ CORTE DEL HUEVO
  const X = K.escena({ fondo: '#7fc4bd', sol: '#fff4e0', solFuerza: 2.0, solDir: [1.5, 2.5, 5], hemi: 1.0, sombraTam: 3 }); const corte = X.escena;
  const a = 1.35, b = 1.04, IN = .935;
  const borde = (esc, n = 64) => { const d = K.perfilHuevo(a * esc, b * esc, n); return [...d.map(p => V(p.x, p.y, 0)), ...d.slice(1, -1).reverse().map(p => V(-p.x, p.y, 0))].map(p => new THREE.Vector2(p.x, p.y)); };
  const forma = new THREE.Shape(borde(1)); forma.holes.push(new THREE.Path(borde(IN)));
  const cas = new THREE.Mesh(new THREE.ExtrudeGeometry(forma, { depth: .1, bevelEnabled: false }), K.mat('#d99f6c', { rough: .6 })); corte.add(cas);
  const atras = new THREE.Mesh(new THREE.LatheGeometry(K.perfilHuevo(a, b).reverse(), 48, Math.PI / 2, Math.PI), K.mat('#f3e3cb', { rough: .8 })); atras.material.side = THREE.DoubleSide; corte.add(atras);
  const mClara = K.brillo('#fff0bf', { rough: .25 }); const claraX = new THREE.Mesh(new THREE.BufferGeometry(), mClara); claraX.position.z = .02; corte.add(claraX);
  const airX = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ color: '#8fd6ff', transparent: true, opacity: .75, depthWrite: false })); airX.position.z = .03; corte.add(airX);
  const membrana = new THREE.Mesh(new THREE.BufferGeometry(), K.mat('#ffffff')); corte.add(membrana);
  const yemaX = K.esfera(.43, K.brillo('#ffa51c', { rough: .22 }), 1, 1, .55); corte.add(yemaX);
  const interior = borde(IN - .004, 90);
  function camaraDeAire(nivel) {      // nivel: altura (y) del centro de la membrana; se curva hacia abajo
    const menis = x => nivel + .16 * x * x; const abajo = [], arriba = [];
    for (const p of interior) (p.y <= menis(p.x) ? abajo : arriba).push(p);
    const xm = Math.max(...arriba.map(p => Math.abs(p.x)));
    const arco = Array.from({ length: 25 }, (_, i) => { const x = lerp(-xm, xm, i / 24); return new THREE.Vector2(x, menis(x)); });
    // clara: contorno de abajo (derecha → izquierda) y se cierra por la membrana
    const der = abajo.filter(p => p.x >= 0).sort((p, q) => q.y - p.y), izq = abajo.filter(p => p.x < 0).sort((p, q) => p.y - q.y);
    const der2 = arriba.filter(p => p.x >= 0).sort((p, q) => p.y - q.y), izq2 = arriba.filter(p => p.x < 0).sort((p, q) => q.y - p.y);
    for (const m of [claraX, airX, membrana]) m.geometry.dispose();
    claraX.geometry = new THREE.ShapeGeometry(new THREE.Shape([...der, ...izq, ...arco]));
    airX.geometry = new THREE.ShapeGeometry(new THREE.Shape([...arco, ...der2, ...izq2]));
    membrana.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(arco.map(p => V(p.x, p.y, .04))), 40, .016, 8);
  }
  // poros en el corte: ranuritas oscuras; por ahí salen gotas y entran burbujas
  const angs = [.5, .85, 1.2, 1.55, 1.9, 2.3].flatMap(f => [[f, 1], [f, -1]]);
  const enBorde = (f, s, e) => V(s * b * e * Math.sin(f) * (1 + .1 * Math.cos(f)), a * e * Math.cos(f), .12);
  for (const [f, s] of angs) { const p0 = enBorde(f, s, .93), p1 = enBorde(f, s, 1.01); const c = K.capsula(.017, .075, K.mat('#7d4c2c')); c.position.copy(p0.clone().lerp(p1, .5)); c.position.z = .1; c.quaternion.setFromUnitVectors(V(0, 1, 0), p1.clone().sub(p0).normalize()); corte.add(c); }
  const mG = K.brillo('#2f9be6', { rough: .1 }), mB = new THREE.MeshPhysicalMaterial({ color: '#ffffff', roughness: .1, transparent: true, opacity: .85 });
  const gotas = angs.map(([f, s], i) => { const g = K.esfera(.055, mG); corte.add(g); return { g, f, s, d: (i * 5 % 12) / 12 }; });
  const burb = angs.map(([f, s], i) => { const g = K.esfera(.05, mB); corte.add(g); return { g, f, s, d: (i * 7 % 12) / 12 }; });

  // ============================================================ TOMAS
  const cam = K.camara();
  const T = (a, b, esc, p0, m0, p1, m1, fov = 36) => ({ a, b, esc, de: { pos: p0, mira: m0, fov }, a_: { pos: p1, mira: m1, fov } });
  const TOMAS = [
    T(0, 1.85, 'cocina', [-.08, 1.42, 2.1], [-.1, 1.36, -.5], [-.1, 1.42, 1.9], [-.12, 1.36, -.5]),
    T(1.85, 3.1, 'cocina', [-.14, 1.4, 1.75], [-.14, 1.38, -.5], [-.17, 1.38, 1.5], [-.17, 1.4, -.5]),
    T(3.1, 5.46, 'cocina', [.14, 1.5, 1.45], [.14, 1.5, -.6], [.16, 1.5, 1.25], [.16, 1.5, -.6]),
    T(5.46, 7.98, 'macro', [.2, .2, 7.4], [.05, .15, 0], [.1, .1, 6.3], [.05, .1, 0], 38),
    T(7.98, 12.0, 'corte', [.3, .25, 7.2], [0, .2, 0], [.1, .2, 6.4], [0, .2, 0], 38),
    T(12.0, 15.7, 'corte', [0, .6, 5.8], [0, .55, 0], [0, .65, 4.7], [0, .6, 0], 38),
    T(15.7, 18.05, 'cocina', [0, 1.4, 2.2], [0, 1.36, -.4], [-.03, 1.38, 2.05], [-.03, 1.36, -.4]),
    T(18.05, 20.3, 'cocina', [0, 1.36, 1.8], [0, 1.36, -.4], [0, 1.35, 1.65], [0, 1.37, -.4]),
    T(20.3, 22.05, 'cocina', [.03, 1.4, 2.1], [.02, 1.36, -.4], [.03, 1.38, 1.95], [.02, 1.37, -.4]),
    T(22.05, 24.68, 'cocina', [.1, 1.5, 1.95], [.1, 1.5, -.6], [.1, 1.5, 1.8], [.1, 1.51, -.6]),
    T(24.68, 26.5, 'cocina', [0, 1.6, 1.9], [0, 1.38, -.4], [0, 1.6, 1.75], [0, 1.38, -.4]),
    T(26.5, 30.0, 'cocina', [0, 1.44, 2.0], [0, 1.41, -.5], [-.01, 1.43, 1.8], [-.01, 1.41, -.5]),
    T(30.0, 32.4, 'cocina', [.08, 1.44, 2.35], [.08, 1.41, -.5], [.08, 1.44, 2.2], [.08, 1.41, -.5]),
  ];

  const flotaY = SUP + solo.nivel - A * .35;
  const flotar = (h, x, t, t0) => { const d = t - t0; h.position.set(x + Math.sin(t * 1.3) * .008, flotaY - .09 * Math.exp(-d * 2.6) * Math.cos(d * 9) + Math.sin(t * 2.4) * .004, Zv); h.rotation.set(0, 0, .12 * Math.sin(t * 1.7) + .5 * Math.exp(-d * 2) * Math.sin(d * 8)); };

  function enCocina(t) {
    nico.poner(pNico(t));
    const tres = t >= 15.7 && t < 22.05, romper = t >= 24.68 && t < 26.5, conSolo = !tres && !romper;
    solo.grupo.visible = conSolo; hSolo.grupo.visible = conSolo; vasos.forEach(v => { v.grupo.visible = tres; });
    carton.visible = conSolo;
    // inicio: el huevo cae de la mano al vaso
    const suelta = .4, toca = .62;
    if (t < suelta) { hSolo.grupo.position.copy(nico.mano('I')).add(V(0, -.1, .03)); hSolo.grupo.rotation.set(0, 0, 0); }
    else if (t < toca) { const k = tramo(t, suelta, toca); hSolo.grupo.position.set(-.27, lerp(SUP + .42, SUP + solo.nivel - .05, k * k), Zv); hSolo.grupo.rotation.set(0, 0, 0); }
    else flotar(hSolo.grupo, -.27, t, toca);
    chSolo.actualizar(t, toca - .04);
    // huevo en la mano derecha
    hMano.grupo.visible = (t >= 3.1 && t < 5.46) || (t >= 26.5 && t < 30);
    if (hMano.grupo.visible) { hMano.grupo.position.copy(nico.mano('D')).add(V(0, .115, .03)); hMano.grupo.rotation.set(0, t * 1.2, .15); }
    // los tres vasos
    const caidas = [16.75, 18.45, 20.6];
    hTres.forEach((h, i) => {
      const t0 = caidas[i], g = h.grupo, x = XS[i], entra = t0 + .28; g.visible = tres && t >= t0; chTres[i].actualizar(tres ? t : -1, entra); if (!tres) chTres[i].grupo.visible = false; if (!g.visible) return;
      const ySup = SUP + solo.nivel;
      if (t < entra) { const k = tramo(t, t0, entra); g.position.set(x, lerp(ySup + .5, ySup, k * k), Zv); g.rotation.set(0, 0, i === 0 ? .5 : .1); return; }
      const k = tramo(t, entra, entra + (i === 0 ? .4 : .6));
      if (i === 0) { g.position.set(x, lerp(ySup, SUP + .016 + R, k) + .02 * pulso(t, entra + .4, entra + .62), Zv); g.rotation.set(0, 0, lerp(.5, Math.PI / 2, suave(k))); }
      else if (i === 1) { const d = Math.max(0, t - entra - .5); g.position.set(x, lerp(ySup, SUP + .016 + A, suave(k)), Zv); g.rotation.set(0, 0, lerp(1.1, .08, suave(tramo(t, entra + .3, entra + .85))) + .16 * Math.sin(d * 5) * Math.exp(-d * .7)); }
      else flotar(g, x, t, entra);
    });
    // romper el huevo en el tazón
    tazon.visible = romper; mitI.grupo.visible = mitD.grupo.visible = romper && t < 25.62; yema.visible = clara.visible = romper && t > 25.06; olor.grupo.visible = romper && t > 25.4;
    if (romper) {
      const mi = nico.mano('I'), md = nico.mano('D'); const c = mi.clone().add(md).multiplyScalar(.5).add(V(0, .0, .12)); const ab = suave(tramo(t, 25.0, 25.2));
      mitI.grupo.position.copy(c).lerp(mi.clone().add(V(.075, .0, .13)), ab); mitD.grupo.position.copy(c).lerp(md.clone().add(V(-.075, .0, .13)), ab);
      mitI.grupo.rotation.z = Math.PI / 2 + .5 * ab; mitD.grupo.rotation.z = Math.PI / 2 - .5 * ab;
      const k = tramo(t, 25.06, 25.32), y = lerp(c.y - .03, SUP + .055, k * k), pl = salida(tramo(t, 25.32, 25.5));
      yema.position.set(0, y, -.17); yema.scale.set(1 + .15 * pl, 1 - .35 * pl, 1 + .15 * pl); clara.position.set(0, y - .01, -.17); clara.scale.set(1 + .9 * pl, 1.1 - .75 * pl, 1 + .9 * pl);
      olor.actualizar(t, tramo(t, 25.45, 26.4), V(0, SUP + .1, -.17), V(0, SUP + .34, -.25), { tam: .06, dispersion: .1, opacidad: .5 });
    }
    return cocina;
  }

  function enMacro(t) {
    const k = rebote(tramo(t, 5.5, 6.05)); lupa.position.set(lerp(2.6, -.05, k) + Math.sin((t - 6) * 1.5) * .18 * tramo(t, 6, 6.6), lerp(-1.6, .25, k) - .35 * suave(tramo(t, 6.3, 7.8)), 2.1);
    // solo se ven los poros dentro de la lupa (alineados con la cámara) y al final, en todo el huevo
    const c = cam.cam.position; const todos = suave(tramo(t, 7.0, 7.7));
    poros.forEach((q, i) => {
      const f = (2.1 - c.z) / (q.p.z - c.z); const dx = c.x + (q.p.x - c.x) * f - lupa.position.x, dy = c.y + (q.p.y - c.y) * f - lupa.position.y;
      const dentro = Math.hypot(dx, dy) < .58 ? 1.9 : 0; const s = q.s * Math.max(dentro, todos * 1.0) + 1e-5; mm.compose(q.p, q.q, V(s, s, s)); inst.setMatrixAt(i, mm);
    }); inst.instanceMatrix.needsUpdate = true;
    return macro;
  }

  function enCorte(t) {
    const paso = suave(tramo(t, 11.6, 12.6)) * .1 + suave(tramo(t, 14.2, 14.7)) * .2 + suave(tramo(t, 14.92, 15.4)) * .24;
    const nivel = 1.08 - paso; camaraDeAire(nivel);
    yemaX.position.set(.0, -.2 - paso * .35 + Math.sin(t * 1.5) * .015, .1);
    for (const u of gotas) {        // agua que sale: 9.1 → 12
      const c = (t - 9.0) / 1.3 - u.d, f = c - Math.floor(c), on = c >= 0 && t - f * 1.3 < 11.0; u.g.visible = on; if (!on) continue;
      const e = lerp(.78, 1.42, f); u.g.position.copy(enBorde(u.f, u.s, e)); u.g.position.y -= .25 * Math.max(0, f - .4) ** 2; u.g.position.z = .16; u.g.scale.setScalar(Math.max(.01, Math.min(1, f * 5) * (1 - tramo(f, .75, 1))));
    }
    for (const u of burb) {         // aire que entra: 10.8 → 15.2 y sube a la bolsita
      const c = (t - 10.8) / 1.5 - u.d, f = c - Math.floor(c), on = c >= 0 && t - f * 1.5 < 14.4; u.g.visible = on; if (!on) continue;
      const p = f < .45 ? enBorde(u.f, u.s, lerp(1.5, .86, f / .45)) : enBorde(u.f, u.s, .86).lerp(V(u.s * .12, nivel + .12, .12), suave((f - .45) / .55));
      p.z = .3; u.g.position.copy(p); u.g.scale.setScalar(Math.max(.01, Math.min(1, f * 6) * (1 - tramo(f, .88, 1))));
    }
    return corte;
  }

  function cuadro(t) {
    const toma = TOMAS.find(s => t >= s.a && t < s.b) ?? TOMAS[TOMAS.length - 1];
    const c = cam.poner(toma.de, toma.a_, tramo(t, toma.a, toma.b), { t, vaiven: .006 });
    if (toma.a > 0) { c.fov *= 1 + .05 * (1 - salida(tramo(t, toma.a, toma.a + .35))); c.updateProjectionMatrix(); }
    const escena = toma.esc === 'cocina' ? enCocina(t) : toma.esc === 'macro' ? enMacro(t) : enCorte(t);
    return { escena, camara: c };
  }

  return {
    fps: 30, duracion: 32.4, cuadro, subY: .15,
    claves: ['huevo', 'flota', 'viejo', 'ves', 'cáscara', 'miles', 'poros', 'agua', 'aire', 'bolsita', 'crece', 'fresco', 'hunde', 'semanas', 'puntitas', 'Flotó', 'podrido', 'rómpelo', 'huélelo', 'fecha', 'dice', 'datos'],
    destellos: [5.46, 15.7],
    sonidos: [
      { t: .58, tipo: 'agua', vol: .9 }, { t: .95, tipo: 'boing', vol: .35 }, { t: 1.82, tipo: 'whoosh', vol: .35 }, { t: 3.05, tipo: 'whoosh', vol: .4 }, { t: 3.15, tipo: 'pop', vol: .5 },
      { t: 5.4, tipo: 'whoosh', vol: .6 }, { t: 6.5, tipo: 'brillo', vol: .5 }, { t: 7.94, tipo: 'whoosh', vol: .4 },
      { t: 9.3, tipo: 'gota', vol: .6 }, { t: 9.6, tipo: 'gota', vol: .5 }, { t: 9.95, tipo: 'gota', vol: .55 }, { t: 10.4, tipo: 'gota', vol: .5 }, { t: 11.0, tipo: 'soplo', vol: .6 },
      { t: 11.95, tipo: 'whoosh', vol: .4 }, { t: 14.25, tipo: 'boing', vol: .5 }, { t: 14.95, tipo: 'boing', vol: .65 },
      { t: 15.65, tipo: 'whoosh', vol: .6 }, { t: 17.0, tipo: 'agua', vol: .8 }, { t: 17.42, tipo: 'toc', vol: .7 }, { t: 18.0, tipo: 'whoosh', vol: .3 }, { t: 18.72, tipo: 'agua', vol: .8 }, { t: 19.4, tipo: 'ting', vol: .4 }, { t: 20.87, tipo: 'agua', vol: .8 }, { t: 21.3, tipo: 'brillo', vol: .4 },
      { t: 22.0, tipo: 'whoosh', vol: .4 }, { t: 23.1, tipo: 'swish', vol: .4 }, { t: 23.6, tipo: 'swish', vol: .35 },
      { t: 24.65, tipo: 'whoosh', vol: .3 }, { t: 24.98, tipo: 'crac', vol: .9 }, { t: 25.3, tipo: 'squish', vol: .7 }, { t: 25.75, tipo: 'soplo', vol: .6 },
      { t: 26.56, tipo: 'grave', vol: .8 }, { t: 29.3, tipo: 'ting', vol: .5 }, { t: 30.0, tipo: 'whoosh', vol: .4 }, { t: 30.2, tipo: 'boing', vol: .35 },
    ],
    musica: { bpm: 104, corte: 26.56, semilla: 5 },
  };
}
