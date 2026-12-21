// Ejemplo: «La manzana que hace madurar a los plátanos» (29.7 s, voz en voz.mp3, tiempos en palabras.json)
// Tres lugares: la cocina, dentro de la bolsa y el corte del plátano. Cada toma dura 2-4 s, como en el formato de referencia.
export default async function crear(K) {
  const { THREE, tramo, suave, salida, pulso, clamp, lerp } = K;
  const V = (...a) => new THREE.Vector3(...a);

  // ============================================================ COCINA
  const C = K.escena({ fondo: '#f5e6cc', sol: '#ffe9c4', solFuerza: 2.6, solDir: [-2.2, 3.6, 2.6], hemi: .8, cielo: '#ffeedd', suelo: '#c08a5a', sombraTam: 1.6 });
  const cocina = C.escena;
  const pared = new THREE.Mesh(new THREE.PlaneGeometry(6, 4), K.mat('#f6e7cf', { rough: .95 })); pared.position.set(0, 1.5, -1.1); cocina.add(pared);
  const tAz = K.tex.azulejo(); tAz.repeat.set(6, 1.6);
  const salpicadero = new THREE.Mesh(new THREE.PlaneGeometry(6, .8), K.mat('#ffffff', { rough: .35, map: tAz })); salpicadero.position.set(0, 1.3, -1.09); cocina.add(salpicadero);
  // ventana con cielo y una planta de albahaca
  const ventana = new THREE.Group(); ventana.position.set(-.42, 1.98, -1.08); cocina.add(ventana);
  const vidrio = new THREE.Mesh(new THREE.PlaneGeometry(.62, .56), new THREE.MeshBasicMaterial({ map: K.tex.cielo() })); vidrio.position.z = .005; ventana.add(vidrio);
  const mBlanco = K.mat('#fbf7f0', { rough: .5 });
  for (const [w, h, x, y] of [[.72, .06, 0, .31], [.72, .06, 0, -.31], [.06, .68, -.34, 0], [.06, .68, .34, 0], [.03, .56, 0, 0], [.62, .03, 0, 0]]) { const b = K.caja(w, h, .05, mBlanco); b.position.set(x, y, .02); ventana.add(b); }
  const repisa = K.caja(.84, .04, .16, mBlanco); repisa.position.set(0, -.35, .07); ventana.add(repisa);
  const maceta = K.cilindro(.06, .045, .1, K.mat('#c8643c', { rough: .7 })); maceta.position.set(.18, -.28, .08); ventana.add(maceta);
  const rH = K.azar(5); for (let i = 0; i < 16; i++) { const h = K.esfera(.035, K.mat(i % 2 ? '#4f9e3a' : '#5fb345', { rough: .6 }), 1.3, .6, 1); h.position.set(.18 + (rH() - .5) * .12, -.2 + rH() * .1, .08 + (rH() - .5) * .08); h.rotation.set(rH(), rH() * 3, rH()); ventana.add(h); }
  // repisa con frascos a la derecha
  const estante = K.caja(.7, .035, .18, K.mat('#c9925a', { rough: .6, map: K.tex.madera() })); estante.position.set(.48, 1.92, -1.0); cocina.add(estante);
  [['#e9c46a', .07, .16, .25], ['#9ad1d4', .06, .2, .42], ['#f4a261', .065, .14, .6], ['#bde0a8', .055, .18, .74]].forEach(([c, r, h, x]) => {
    const f = K.cilindro(r, r, h, K.brillo(c, { rough: .25 })); f.position.set(x, 1.94 + h / 2, -1.0); cocina.add(f);
    const tapa = K.cilindro(r * 1.05, r * 1.05, .03, K.mat('#8a5a33')); tapa.position.set(x, 1.94 + h + .015, -1.0); cocina.add(tapa);
  });
  // barra de madera
  const barra = new THREE.Group(); cocina.add(barra);
  const tMad = K.tex.madera('#e0b07a', '#bf8550'); tMad.repeat.set(2, 1);
  const cubierta = K.cajaRedonda(3.2, .06, .7, .02, K.mat('#ffffff', { rough: .45, map: tMad })); cubierta.position.set(0, .87, -.25); barra.add(cubierta);
  const tMu = K.tex.mueble(); tMu.repeat.set(2, 1);
  const frente = K.caja(3.1, .84, .62, K.mat('#ffffff', { rough: .7, map: tMu })); frente.position.set(0, .42, -.27); barra.add(frente);
  K.sombra(barra); const piso = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), K.mat('#d7b48a')); piso.rotation.x = -Math.PI / 2; piso.receiveShadow = true; cocina.add(piso);
  const SUP = .9;   // altura de la cubierta

  // bolsa con plátanos verdes (izquierda) y frutero (derecha)
  const bolsa = K.bolsaPapel({ ancho: .26, fondo: .18, alto: .34 }); bolsa.grupo.position.set(-.34, SUP, -.22); bolsa.grupo.rotation.y = .15; cocina.add(bolsa.grupo);
  const verdes = K.racimo({ largo: .26 }); verdes.grupo.rotation.set(0, .5, Math.PI / 2 - .1); verdes.grupo.position.set(-.36, SUP + .16, -.22); cocina.add(verdes.grupo); K.sombra(verdes.grupo);
  const fru = K.frutero(); fru.grupo.position.set(.37, SUP, -.2); fru.grupo.scale.setScalar(.95); cocina.add(fru.grupo);
  const amarillos = K.racimo({ largo: .22, madurez: .85 }); amarillos.grupo.position.set(.27, SUP + .075, -.25); amarillos.grupo.rotation.set(0, .5, .05); cocina.add(amarillos.grupo); K.sombra(amarillos.grupo);
  for (const [x, z] of [[.3, -.12], [.45, -.14]]) { const n = K.naranja({ radio: .045 }); n.grupo.position.set(x, SUP + .07, z); cocina.add(n.grupo); }
  const manzBowl = [K.manzana({ radio: .045 }), K.manzana({ radio: .045 })];
  const manzBowlPos = [V(.32, SUP + .12, -.27), V(.45, SUP + .11, -.25)];
  manzBowl.forEach((m, i) => { m.grupo.position.copy(manzBowlPos[i]); cocina.add(m.grupo); });
  const plato = K.cilindro(.13, .1, .02, K.brillo('#ffffff', { rough: .2 })); plato.position.set(.95, SUP + .01, -.2); cocina.add(plato); K.sombra(plato);
  const manzPlato = [V(.9, SUP + .06, -.2), V(1.0, SUP + .06, -.17)];
  // la manzana que Nico mete en la bolsa
  const manzA = K.manzana({ radio: .05 }); cocina.add(manzA.grupo);
  const gasBolsa = K.nubeGas({ n: 46, color: '#c9ffb8', semilla: 3 }); cocina.add(gasBolsa.grupo);

  // Nico
  const nico = K.muneco(); nico.grupo.position.set(0, 0, -.72); cocina.add(nico.grupo);
  const Z = -.72;
  const pNico = K.pista([
    // ---- escena 1
    [0, { x: .05, z: Z, hIx: 1.7, hIz: .3, cI: .5, cabezaY: -.15, pupX: -.6, pupY: .3, boca: .9, cejas: .5 }],
    [1.1, { x: -.02, hIx: 1.55, cabezaY: -.25, pupX: -.8, pupY: .5 }],
    [1.9, { x: -.12, torsoZ: .12, torsoX: .12, hIx: .95, hIz: .45, cI: .35, pupY: -.6, cabezaX: .15, cejas: .6 }, .7],
    [2.25, { hIx: .9, cI: .4 }],
    [2.7, { torsoZ: .05, torsoX: .22, hIx: .95, hIz: .5, cI: .5, hDx: .85, hDz: -.35, cD: .6, pupY: -.8, cabezaX: .25, boca: .8 }],
    [3.6, { hIx: .9, cI: .6, hDx: .85, cD: .7 }],
    [3.95, { hDx: .95, cD: .45 }], [4.1, { hDx: .85, cD: .7 }], [4.35, { hDx: .95, cD: .45 }], [4.5, { hDx: .85, cD: .7 }],
    [5.2, { torsoX: .05, torsoZ: 0, hIx: .1, hIz: .12, cI: .25, hDx: .1, hDz: .12, cD: .25, cabezaX: 0, cabezaY: 0, pupX: 0, pupY: 0, cejas: .3 }, .5],
    [5.6, { x: .0, hDx: .9, hDz: .5, cD: 1.9, dedo: 1, picara: 1, cejas: 0, boca: .6 }],
    [7.2, { hDx: .9, cD: 1.9 }],
    [7.6, { hDx: .1, hDz: .12, cD: .25, dedo: 0, picara: 0, x: -.1, torsoX: .3, torsoZ: .14, hIx: .9, hIz: .4, cI: .7, pupX: -.4, pupY: -.6, cabezaX: .2, cejas: .4 }],
    [8.1, { cejas: 1, abre: 1, boca: 0, pupY: -.2, cabezaX: .05, torsoX: .2 }],
    [9.4, { cejas: 1, abre: .8, pupX: -.6, pupY: .5, cabezaX: -.1 }],
    // ---- escena 3 (cocina otra vez)
    [20.6, { x: .12, torsoX: 0, torsoZ: 0, hIx: .1, hIz: .12, cI: .25, abre: 0, boca: .3, cejas: -.3, pupX: .8, pupY: -.4, cabezaY: .25, cabezaX: .15, hDx: .5, hDz: 1.0, cD: 2.3 }],
    [21.0, { hDz: 1.1 }], [21.3, { hDz: .95 }], [21.6, { hDz: 1.1 }], [21.9, { hDz: .95 }],
    [22.5, { x: .2, hDx: .2, hDz: .12, cD: .25, cejas: .4, boca: .8 }],
    [23.0, { torsoX: .25, hIx: .95, hIz: .1, cI: .35, hDx: .95, hDz: .1, cD: .35, pupY: -.7, cabezaX: .2 }],
    [23.25, { torsoX: .15, hIx: .8, cI: .7, hDx: .8, cD: .7 }],
    [24.0, { x: .62, torsoX: .25, hIx: .95, cI: .4, hDx: .95, cD: .4 }],
    [24.5, { torsoX: 0, hIx: .1, hIz: .12, cI: .25, hDx: .1, hDz: .12, cD: .25, pupX: 0, pupY: 0, cabezaY: 0, cabezaX: 0 }],
    [25.1, { hIx: .9, hIz: -.25, cI: 1.5, hDx: .85, hDz: -.55, cD: 1.1, dedo: 1, boca: .9, picara: .6, pupX: -.3, pupY: -.5 }],
    [26.3, { pupX: 0, pupY: 0 }],
    [26.85, { guino: 1, picara: 1, boca: 1 }],
    [27.6, { guino: 0, picara: 0, hIx: .1, hIz: .12, cI: .25 }],
    [27.95, { hDx: .3, hDz: 2.5, cD: .6, dedo: 0, cejas: .6 }],
    [28.15, { salto: .1 }, .2], [28.4, { salto: 0 }, .25],
    [28.5, { cDz: .4 }], [28.75, { cDz: -.4 }],
    [29.0, { hDx: 1.2, hDz: .3, cD: 1.4, cDz: 0, pulgar: 1, boca: 1, cejas: .8 }],
  ]);

  // ============================================================ DENTRO DE LA BOLSA
  const B = K.escena({ fondo: '#d79a55', sol: '#ffd9a0', solFuerza: 1.6, solDir: [1, 5, 3], hemi: 1.1, cielo: '#ffd59a', suelo: '#8a5a2a', sombraTam: 4, relleno: '#ffc98a', rellenoFuerza: .6 });
  const bolsaDentro = B.escena;
  const tK = K.tex.kraft('#c8965e', 17); tK.repeat.set(3, 2);
  const caja = new THREE.Mesh(new THREE.BoxGeometry(12, 7, 14, 8, 6, 8), new THREE.MeshStandardMaterial({ map: tK, side: THREE.BackSide, roughness: .95, emissive: new THREE.Color('#b8722c'), emissiveIntensity: .35 }));
  { const p = caja.geometry.attributes.position, r = K.azar(9); for (let i = 0; i < p.count; i++) { p.setXYZ(i, p.getX(i) * (1 + (r() - .5) * .03), p.getY(i), p.getZ(i) * (1 + (r() - .5) * .03)); } caja.geometry.computeVertexNormals(); }
  caja.position.set(0, 3.5, -2); caja.receiveShadow = true; bolsaDentro.add(caja);
  const luzB = new THREE.PointLight('#ffcf8a', 18, 12, 1.5); luzB.position.set(0, 4.5, 2); bolsaDentro.add(luzB);
  const manzB = K.manzana({ radio: .55 }); manzB.grupo.position.set(-.75, .5, -1.6); bolsaDentro.add(manzB.grupo);
  const platB = K.racimo({ largo: 1.5 }); platB.grupo.rotation.set(0, .35, 0); platB.grupo.position.set(-.55, .02, .55); bolsaDentro.add(platB.grupo); K.sombra(platB.grupo);
  const gasB = K.nubeGas({ n: 70, color: '#c9ffb8', semilla: 8 }); bolsaDentro.add(gasB.grupo);
  const alarma = K.anillos({ n: 3, color: '#ff5340' }); alarma.grupo.position.set(.1, .4, .35); alarma.grupo.rotation.x = -Math.PI / 2 + .25; bolsaDentro.add(alarma.grupo);
  const motasB = K.destellos({ n: 18, semilla: 4 }); motasB.grupo.position.set(0, 1.6, 0); bolsaDentro.add(motasB.grupo);

  // ============================================================ CORTE DEL PLÁTANO
  const X = K.escena({ fondo: '#f4cf8e', sol: '#fff2d8', solFuerza: 2.2, solDir: [1.5, 2.5, 4], hemi: 1, cielo: '#fff1d9', suelo: '#c98a40' });
  const corte = X.escena;
  const rodaja = new THREE.Group(); corte.add(rodaja); rodaja.rotation.set(.18, -.42, 0);
  const cascara = K.brillo('#6db33a', { rough: .45, coat: .3 });
  const piel = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.12, 2.2, 5), cascara); piel.rotation.x = Math.PI / 2; piel.position.z = -1.12; rodaja.add(piel);
  const pulpa = new THREE.Mesh(new THREE.CylinderGeometry(.98, .98, .05, 48), K.mat('#fbf0c8', { rough: .55 })); pulpa.rotation.x = Math.PI / 2; pulpa.position.z = -.002; rodaja.add(pulpa);
  const centro = K.esfera(.16, K.mat('#e9d99a'), 1, 1, .15); centro.position.z = .03; rodaja.add(centro);
  const rB = K.azar(21), granos = [];
  const mAlm = K.brillo('#ffffff', { rough: .35 }); const mAz = new THREE.MeshPhysicalMaterial({ color: '#ffc93c', emissive: '#ffae00', emissiveIntensity: .35, roughness: .15, clearcoat: 1 });
  for (let i = 0; i < 26; i++) {
    const a = rB() * Math.PI * 2, d = .25 + Math.sqrt(rB()) * .62; const p = V(Math.cos(a) * d, Math.sin(a) * d, .06);
    const al = K.esfera(.06, mAlm); al.position.copy(p); rodaja.add(al);
    const az = new THREE.Mesh(new THREE.OctahedronGeometry(.085), mAz); az.position.copy(p); az.rotation.set(rB() * 3, rB() * 3, 0); rodaja.add(az);
    granos.push({ al, az, d: d / .87, f: rB() * 6 });
  }
  const brillosX = K.destellos({ n: 22, semilla: 9 }); corte.add(brillosX.grupo);
  const motasX = K.destellos({ n: 10, semilla: 12 }); motasX.grupo.position.z = -3; corte.add(motasX.grupo);

  // ============================================================ TOMAS
  const cam = K.camara();
  const TOMAS = [
    { a: 0, b: 2.45, esc: 'cocina', de: { pos: [.02, 1.36, 2.75], mira: [-.08, 1.12, -.35], fov: 36 }, a_: { pos: [-.04, 1.33, 2.45], mira: [-.12, 1.12, -.35], fov: 36 } },
    { a: 2.45, b: 5.5, esc: 'cocina', de: { pos: [-.22, 1.42, .78], mira: [-.36, 1.08, -.25], fov: 40 }, a_: { pos: [-.26, 1.36, .62], mira: [-.36, 1.07, -.25], fov: 40 } },
    { a: 5.5, b: 7.35, esc: 'cocina', de: { pos: [.06, 1.45, 1.75], mira: [-.02, 1.34, -.6], fov: 36 }, a_: { pos: [.04, 1.44, 1.5], mira: [-.02, 1.34, -.6], fov: 36 } },
    { a: 7.35, b: 10.2, esc: 'cocina', de: { pos: [-.12, 1.42, 1.15], mira: [-.3, 1.25, -.4], fov: 38 }, a_: { pos: [-.16, 1.4, .9], mira: [-.3, 1.24, -.4], fov: 38 } },
    { a: 10.2, b: 12.0, esc: 'bolsa', de: { pos: [-.1, 2.1, 4.9], mira: [-.25, .4, -.5], fov: 44 }, a_: { pos: [-.1, 1.95, 4.4], mira: [-.25, .4, -.45], fov: 44 } },
    { a: 12.0, b: 14.0, esc: 'bolsa', de: { pos: [.25, 1.7, 3.6], mira: [.1, .25, .25], fov: 42 }, a_: { pos: [.22, 1.55, 3.2], mira: [.1, .25, .25], fov: 42 } },
    { a: 14.0, b: 16.85, esc: 'corte', de: { pos: [.35, .2, 4.6], mira: [0, -.05, 0], fov: 38 }, a_: { pos: [.05, .1, 4.0], mira: [0, -.05, 0], fov: 38 } },
    { a: 16.85, b: 20.6, esc: 'bolsa', de: { pos: [.15, 1.9, 3.9], mira: [.1, .2, .2], fov: 42 }, a_: { pos: [.15, 1.65, 3.3], mira: [.1, .2, .25], fov: 42 } },
    { a: 20.6, b: 22.5, esc: 'cocina', de: { pos: [.2, 1.36, 2.6], mira: [.15, 1.12, -.35], fov: 36 }, a_: { pos: [.22, 1.36, 2.35], mira: [.18, 1.12, -.35], fov: 36 } },
    { a: 22.5, b: 24.7, esc: 'cocina', de: { pos: [.3, 1.36, 2.4], mira: [.3, 1.12, -.35], fov: 36 }, a_: { pos: [.68, 1.36, 2.35], mira: [.7, 1.12, -.35], fov: 36 } },
    { a: 24.7, b: 27.9, esc: 'cocina', de: { pos: [.66, 1.5, 1.45], mira: [.64, 1.42, -.6], fov: 36 }, a_: { pos: [.65, 1.5, 1.2], mira: [.64, 1.43, -.6], fov: 36 } },
    { a: 27.9, b: 30.0, esc: 'cocina', de: { pos: [.66, 1.36, 2.3], mira: [.64, 1.2, -.5], fov: 36 }, a_: { pos: [.66, 1.36, 2.15], mira: [.64, 1.2, -.5], fov: 36 } },
  ];
  const ESC = { cocina, bolsa: bolsaDentro, corte };
  const dentroBolsa = V(-.36, SUP + .05, -.2);

  function cuadro(t) {
    const toma = TOMAS.find(s => t >= s.a && t < s.b) ?? TOMAS[TOMAS.length - 1];
    const k = tramo(t, toma.a, toma.b);
    // golpe de zoom al entrar a cada toma (como un corte con «punch-in»)
    const entra = 1 - salida(tramo(t, toma.a, toma.a + .35));
    const c = cam.poner(toma.de, toma.a_, k, { t, vaiven: .006 });
    c.fov = c.fov * (1 + .05 * entra); c.updateProjectionMatrix();

    if (toma.esc === 'cocina') {
      nico.poner(pNico(t));
      // bolsa: se cierra 2.7→3.6, se abre 7.45→7.9
      bolsa.cerrar(t < 7.45 ? suave(tramo(t, 2.7, 3.5)) : 1 - suave(tramo(t, 7.45, 7.9)));
      verdes.grupo.position.y = SUP + .16 - .13 * suave(tramo(t, 2.6, 3.3)) + .13 * suave(tramo(t, 7.5, 8.0));
      verdes.madurar(0);
      // manzana A: en la mano izq. hasta 2.25, luego cae dentro de la bolsa
      if (t < 2.25) { manzA.grupo.visible = true; manzA.grupo.position.copy(nico.mano('I')).add(V(0, .06, .04)); manzA.grupo.rotation.set(0, t, 0); }
      else if (t < 2.55) { const kk = tramo(t, 2.25, 2.55); manzA.grupo.position.copy(V(-.33, SUP + .36, -.18).lerp(dentroBolsa, kk * kk)); manzA.grupo.visible = true; }
      else manzA.grupo.visible = false;
      // gas que sale de la bolsa
      gasBolsa.grupo.visible = t > 7.7 && t < 10.3;
      if (gasBolsa.grupo.visible) gasBolsa.actualizar(t, tramo(t, 7.75, 10.0), V(-.34, SUP + .3, -.22), V(-.32, SUP + .6, -.12), { tam: .07, dispersion: .16, opacidad: .45 + .25 * pulso(t, 9.1, 10.2) });
      // manzanas del frutero: se van al plato
      const ir = [[23.15, 24.05, 'I'], [23.15, 24.15, 'D']];
      manzBowl.forEach((m, i) => {
        const [t0, t1, l] = ir[i];
        if (t < t0) m.grupo.position.copy(manzBowlPos[i]);
        else if (t < t1) m.grupo.position.copy(nico.mano(l)).add(V(0, -.02, .05));
        else if (t < t1 + .25) m.grupo.position.copy(nico.mano(l).add(V(0, -.02, .05)).lerp(manzPlato[i], salida(tramo(t, t1, t1 + .25))));
        else m.grupo.position.copy(manzPlato[i]);
      });
      return { escena: cocina, camara: c };
    }
    if (toma.esc === 'bolsa') {
      const kG = tramo(t, 10.25, 12.6);
      gasB.actualizar(t, kG, V(-.75, .9, -1.6), V(.1, .5, .35), { tam: .42, dispersion: 1.0, opacidad: .38, apagar: tramo(t, 17.2, 18.6) * .85 });
      alarma.actualizar(t, 12.55, 13.95, 1.35);
      const salto = Math.max(0, Math.sin(Math.PI * tramo(t, 12.85, 13.15))) * .18 + Math.max(0, Math.sin(Math.PI * tramo(t, 13.2, 13.5))) * .12;
      platB.grupo.position.y = .02 + salto; platB.grupo.rotation.z = Math.sin(t * 40) * .03 * pulso(t, 12.8, 13.6);
      const mad = suave(tramo(t, 17.1, 19.0)); platB.madurar(mad);
      const blando = suave(tramo(t, 19.3, 20.1)); platB.grupo.scale.set(1 + .03 * blando, 1 - .12 * blando, 1 + .03 * blando);
      motasB.actualizar(t, .35, 2.2, .12);
      return { escena: bolsaDentro, camara: c };
    }
    // corte del plátano
    rodaja.rotation.y = -.42 + (t - 14) * .05;
    cascara.color.set('#6db33a');
    for (const g of granos) {
      const kk = suave(tramo(t, 15.05 + g.d * .9, 15.5 + g.d * .9));
      g.al.scale.setScalar(Math.max(1e-3, 1 - kk)); g.az.scale.setScalar(Math.max(1e-3, kk * (1 + .15 * Math.sin(t * 6 + g.f))));
      g.az.rotation.z = t * 1.5 + g.f;
    }
    brillosX.actualizar(t, clamp(tramo(t, 15.3, 16.1) * .8), 1.15, .22);
    motasX.actualizar(t, .25, 3, .25);
    return { escena: corte, camara: c };
  }

  return {
    fps: 30, duracion: 30.0, cuadro,
    claves: ['manzana', 'plátanos', 'verdes', 'rápido', 'magia', 'gas', 'invisible', 'etileno', 'bolsa', 'plátano', 'alarma', 'almidón', 'azúcar', 'amarillo', 'ablanda', 'fruta', 'manzanas', 'frutero', 'hora', 'datos'],
    destellos: [10.2, 20.6],
    ambiente: .35,
    sonidos: [
      { t: .1, tipo: 'pop', vol: .5 }, { t: 2.3, tipo: 'papel', vol: .8 }, { t: 2.5, tipo: 'toc', vol: .5 }, { t: 2.45, tipo: 'whoosh', vol: .4 },
      { t: 2.8, tipo: 'papel', vol: .9 }, { t: 3.95, tipo: 'toc', vol: .7 }, { t: 4.35, tipo: 'toc', vol: .7 },
      { t: 5.5, tipo: 'whoosh', vol: .4 }, { t: 5.7, tipo: 'swish', vol: .5 }, { t: 6.1, tipo: 'swish', vol: .45 },
      { t: 7.35, tipo: 'whoosh', vol: .4 }, { t: 7.5, tipo: 'papel', vol: .7 }, { t: 7.9, tipo: 'soplo', vol: .8 }, { t: 9.2, tipo: 'brillo', vol: .7 },
      { t: 10.15, tipo: 'whoosh', vol: .7 }, { t: 10.4, tipo: 'soplo', vol: .7 },
      { t: 12.6, tipo: 'bip', vol: .55 }, { t: 13.0, tipo: 'boing', vol: .6 }, { t: 13.1, tipo: 'bip', vol: .55 }, { t: 13.35, tipo: 'boing', vol: .45 }, { t: 13.6, tipo: 'bip', vol: .5 },
      { t: 14.0, tipo: 'whoosh', vol: .5 }, { t: 15.3, tipo: 'brillo', vol: .8 }, { t: 16.0, tipo: 'ting', vol: .6 },
      { t: 16.85, tipo: 'whoosh', vol: .5 }, { t: 18.3, tipo: 'ting', vol: .55 }, { t: 19.6, tipo: 'squish', vol: .7 },
      { t: 20.55, tipo: 'whoosh', vol: .7 }, { t: 22.5, tipo: 'whoosh', vol: .3 }, { t: 23.15, tipo: 'pop', vol: .5 }, { t: 24.2, tipo: 'toc', vol: .7 }, { t: 24.35, tipo: 'toc', vol: .6 },
      { t: 24.72, tipo: 'grave', vol: .9 }, { t: 26.9, tipo: 'ting', vol: .5 }, { t: 27.9, tipo: 'whoosh', vol: .4 }, { t: 28.2, tipo: 'boing', vol: .4 }, { t: 29.0, tipo: 'pop', vol: .6 },
    ],
    musica: { bpm: 104, corte: 24.72, semilla: 3 },
  };
}
