// personajes2.js · personajes de dibujo con cara completa, volumen y animación de reposo
// persona2(id, opciones) → SVG con los pies en (0,0) y ~540 de alto.
// animaPersonas(t) → parpadeo, respiración, balanceo de cabeza, mirada que se mueve y cejas que se alzan.
// cambiaGesto(id, gestos, t, tCambio) → cambia de cara (los gestos van en «exprs»).
(function () {
  const LINEA = '#1B1820';
  const hex = (h) => { h = h.replace('#', ''); if (h.length === 3) h = h.split('').map((c) => c + c).join(''); return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)); };
  const tono = (h, k) => { const c = hex(h).map((v) => Math.round(k < 0 ? v * (1 + k) : v + (255 - v) * k)); return '#' + c.map((v) => Math.max(0, Math.min(255, v)).toString(16).padStart(2, '0')).join(''); };
  window.tono = tono;

  // ---------------- cara
  function cara(id, ex, p) {
    const os = tono(p.piel, -0.22), pelo = p.pelo === '#E9E2D8' ? '#A8A096' : tono(p.pelo, -0.1);
    // cejas: forma rellena con grosor variable (izq, der): [dx, dy, ángulo]
    const C = { triste: [[0, 4, -16], [0, 4, 16]], preocupado: [[0, 2, -22], [0, 2, 22]], neutral: [[0, 0, 0], [0, 0, 0]], feliz: [[0, -6, 6], [0, -6, -6]],
      orgulloso: [[0, -4, 4], [0, -10, -10]], asombro: [[0, -14, 4], [0, -14, -4]], enfado: [[0, 4, 20], [0, 4, -20]], guino: [[0, -4, 4], [0, 4, -2]], pensativo: [[0, -2, -8], [0, -10, 10]] }[ex] || [[0, 0, 0], [0, 0, 0]];
    const ceja = (lado, [dx, dy, a]) => { const x = lado * 28; return `<g transform="translate(${x + dx} ${-468 + dy}) rotate(${a * lado})"><path d="M${-20 * lado} 4 Q0 -10 ${20 * lado} -2 Q${22 * lado} 4 ${18 * lado} 6 Q0 -2 ${-20 * lado} 10 Z" fill="${pelo}"/></g>`; };
    const ojo = (lado) => {
      const x = lado * 28, cerrado = ex === 'guino' && lado === 1, feliz = ex === 'feliz';
      if (cerrado) return `<path d="M${x - 16} -428 Q${x} -416 ${x + 16} -428" fill="none" stroke="${LINEA}" stroke-width="5" stroke-linecap="round"/>`;
      const ry = ex === 'asombro' ? 24 : feliz ? 18 : 21;
      return `<g class="ojo"><ellipse cx="${x}" cy="-428" rx="17" ry="${ry}" fill="#fff" stroke="${LINEA}" stroke-width="3"/>
        <g class="pupila"><circle cx="${x + 1}" cy="-425" r="11.5" fill="${p.ojosColor}"/><circle cx="${x + 1}" cy="-425" r="6.5" fill="#120F16"/>
        <circle cx="${x + 5}" cy="-431" r="4.2" fill="#fff"/><circle cx="${x - 3}" cy="-420" r="2" fill="#fff" opacity=".8"/></g>
        ${feliz ? `<path d="M${x - 19} -414 Q${x} -426 ${x + 19} -414 L${x + 19} -404 L${x - 19} -404Z" fill="${p.piel}"/>` : ''}
        <path d="M${x - 17} -432 Q${x} ${-452} ${x + 17} -432" fill="none" stroke="${LINEA}" stroke-width="4.5" stroke-linecap="round"/>
        ${p.pestanas ? `<path d="M${x + lado * 14} -440 l${lado * 8} -7 M${x + lado * 6} -446 l${lado * 5} -8" stroke="${LINEA}" stroke-width="3.5" stroke-linecap="round"/>` : ''}</g>`;
    };
    const labio = tono(p.piel, -0.38);
    const boca = {
      triste: `<path d="M-22 -360 Q0 -378 22 -360" fill="none" stroke="${LINEA}" stroke-width="6" stroke-linecap="round"/>`,
      preocupado: `<path d="M-24 -366 Q-12 -374 0 -366 Q12 -358 24 -366" fill="none" stroke="${LINEA}" stroke-width="6" stroke-linecap="round"/>`,
      neutral: `<path d="M-18 -366 Q0 -360 18 -366" fill="none" stroke="${LINEA}" stroke-width="6" stroke-linecap="round"/>`,
      feliz: `<path d="M-32 -378 Q0 -330 32 -378 Q0 -370 -32 -378Z" fill="#6E1E2A" stroke="${LINEA}" stroke-width="4" stroke-linejoin="round"/><path d="M-26 -376 Q0 -370 26 -376 L23 -368 Q0 -363 -23 -368Z" fill="#fff"/><path d="M-14 -348 Q0 -356 14 -348 Q0 -340 -14 -348Z" fill="#E86B78"/>`,
      orgulloso: `<path d="M-26 -372 Q6 -350 30 -380" fill="none" stroke="${LINEA}" stroke-width="6" stroke-linecap="round"/><path d="M26 -382 Q34 -380 32 -372" fill="none" stroke="${LINEA}" stroke-width="4" stroke-linecap="round"/>`,
      asombro: `<ellipse cx="0" cy="-360" rx="15" ry="20" fill="#6E1E2A" stroke="${LINEA}" stroke-width="4"/><ellipse cx="0" cy="-352" rx="9" ry="7" fill="#E86B78"/>`,
      enfado: `<path d="M-22 -360 Q0 -372 22 -360 L22 -356 Q0 -366 -22 -356Z" fill="${LINEA}"/>`,
      guino: `<path d="M-26 -374 Q4 -346 30 -378" fill="none" stroke="${LINEA}" stroke-width="6" stroke-linecap="round"/>`,
      pensativo: `<path d="M-14 -364 Q4 -370 20 -360" fill="none" stroke="${LINEA}" stroke-width="6" stroke-linecap="round"/>`,
    }[ex] || '';
    const sudor = ex === 'preocupado' ? `<path d="M64 -478 Q74 -456 64 -446 Q54 -456 64 -478Z" fill="#8FD3FF" stroke="#4FA3D9" stroke-width="2"/>` : '';
    const rubor = `<ellipse cx="-50" cy="-392" rx="15" ry="9" fill="#FF7B7B" opacity="${ex === 'feliz' || ex === 'orgulloso' || ex === 'guino' ? 0.42 : 0.18}"/><ellipse cx="50" cy="-392" rx="15" ry="9" fill="#FF7B7B" opacity="${ex === 'feliz' || ex === 'orgulloso' || ex === 'guino' ? 0.42 : 0.18}"/>`;
    return `<g id="${id}-cara-${ex}">${rubor}${ojo(-1)}${ojo(1)}<g class="cejas">${ceja(-1, C[0])}${ceja(1, C[1])}</g>
      <path d="M2 -418 Q16 -398 4 -388 Q-6 -384 -12 -390" fill="${os}" opacity=".55"/><path d="M-2 -404 Q4 -398 0 -394" stroke="#fff" stroke-width="3" opacity=".35" fill="none" stroke-linecap="round"/>
      ${p.labios ? `<path d="M-16 -366 Q0 -372 16 -366" stroke="${labio}" stroke-width="5" fill="none" opacity=".6"/>` : ''}${boca}${sudor}</g>`;
  }

  // ---------------- pelo (detrás y delante de la cabeza)
  function pelo(p) {
    const c = p.pelo, b = tono(c, 0.28), o = tono(c, -0.25), L = `stroke="${LINEA}" stroke-width="4" stroke-linejoin="round"`;
    const brillo = (d) => `<path d="${d}" fill="none" stroke="${b}" stroke-width="7" stroke-linecap="round" opacity=".7"/>`;
    switch (p.peloTipo) {
      case 'largo': return [`<path d="M-84 -330 Q-104 -540 0 -528 Q104 -540 84 -330 Q60 -300 40 -330 L-40 -330 Q-60 -300 -84 -330Z" fill="${o}" ${L}/>`,
        `<path d="M-82 -420 Q-92 -532 4 -526 Q96 -524 82 -420 Q70 -486 22 -490 Q-10 -468 -40 -486 Q-72 -476 -82 -420Z" fill="${c}" ${L}/>${brillo('M-40 -508 Q0 -520 40 -506')}`];
      case 'coleta': return [`<path d="M60 -470 Q130 -460 120 -380 Q110 -320 86 -300 Q100 -380 70 -430Z" fill="${o}" ${L}/>`,
        `<path d="M-82 -424 Q-92 -532 4 -528 Q96 -526 82 -424 Q70 -486 10 -488 Q-50 -490 -82 -424Z" fill="${c}" ${L}/><circle cx="70" cy="-470" r="12" fill="${p.acento || '#E5484D'}" stroke="${LINEA}" stroke-width="3"/>${brillo('M-36 -508 Q0 -520 36 -508')}`];
      case 'rizado': return ['', `${[[-70, -470, 30], [-40, -506, 32], [0, -518, 34], [40, -506, 32], [70, -470, 30], [-82, -430, 22], [82, -430, 22]].map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" ${L}/>`).join('')}${[[-36, -514], [10, -528]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="7" fill="${b}" opacity=".7"/>`).join('')}`];
      case 'despeinado': return ['', `<path d="M-82 -418 L-98 -472 L-66 -478 L-72 -516 L-34 -504 L-16 -538 L10 -508 L42 -532 L50 -498 L90 -494 L80 -446 L82 -418 Q66 -470 0 -472 Q-64 -470 -82 -418Z" fill="${c}" ${L}/>${brillo('M-30 -500 L-10 -514 M20 -504 L40 -514')}`];
      case 'peinado': return ['', `<path d="M-80 -426 Q-86 -524 8 -520 Q92 -516 80 -426 Q76 -480 -14 -484 Q-58 -486 -80 -426Z" fill="${c}" ${L}/>${brillo('M-30 -510 Q20 -508 62 -486')}`];
      case 'moño': return [`<circle cx="0" cy="-532" r="36" fill="${c}" ${L}/>`, `<path d="M-80 -420 Q-88 -516 0 -514 Q88 -516 80 -420 Q70 -484 0 -482 Q-70 -484 -80 -420Z" fill="${c}" ${L}/>${brillo('M-34 -504 Q0 -512 34 -504')}`];
      case 'calvo': return ['', `<path d="M-84 -420 Q-90 -460 -76 -470 L-72 -430Z M84 -420 Q90 -460 76 -470 L72 -430Z" fill="${c}"/><path d="M-30 -496 Q0 -508 26 -500" stroke="#fff" stroke-width="8" opacity=".25" fill="none" stroke-linecap="round"/>`];
      default: return ['', `<path d="M-80 -422 Q-90 -520 0 -520 Q90 -520 80 -422 Q70 -476 24 -480 Q-4 -462 -32 -480 Q-68 -476 -80 -422Z" fill="${c}" ${L}/>${brillo('M-36 -504 Q0 -514 36 -504')}`];
    }
  }

  // ---------------- cuerpo
  window.persona2 = function (id, o) {
    const p = Object.assign({ piel: '#E8B48F', pelo: '#2E2320', peloTipo: 'corto', camisa: '#4C9BF5', pantalon: '#2F3445', zapatos: '#1C1A20', ojosColor: '#5A3A22', exprs: ['neutral'], pose: 'abajo' }, o);
    const L = `stroke="${LINEA}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"`;
    const ps = tono(p.piel, -0.18), ropa = p.saco || p.camisa, ropaS = tono(ropa, -0.22), panS = tono(p.pantalon, -0.25);
    const B = {
      abajo: ['M-66 -312 Q-96 -250 -90 -176', 'M66 -312 Q96 -250 90 -176'],
      cadera: ['M-66 -312 Q-124 -256 -80 -212', 'M66 -312 Q124 -256 80 -212'],
      arriba: ['M-66 -312 Q-96 -250 -90 -176', 'M66 -312 Q116 -370 126 -448'],
      arriba2: ['M-66 -312 Q-116 -370 -126 -448', 'M66 -312 Q116 -370 126 -448'],
      mano: ['M-66 -312 Q-96 -250 -90 -176', 'M66 -312 Q124 -276 156 -306'],
      senala: ['M-66 -312 Q-96 -250 -90 -176', 'M66 -312 Q130 -330 186 -356'],
      piensa: ['M-66 -312 Q-96 -250 -90 -176', 'M66 -312 Q100 -240 36 -366'],
      cruzados: ['M-66 -312 Q-90 -240 40 -246', 'M66 -312 Q90 -240 -40 -236'],
    }[p.pose] || ['M-66 -312 Q-96 -250 -90 -176', 'M66 -312 Q96 -250 90 -176'];
    const fin = (d) => d.split(' ').slice(-2).map(Number);
    const mano = (d) => { const [x, y] = fin(d); return `<g transform="translate(${x} ${y})"><circle r="20" fill="${p.piel}" ${L}/><ellipse cx="${x > 0 ? -14 : 14}" cy="-8" rx="8" ry="11" fill="${p.piel}" stroke="${LINEA}" stroke-width="3"/></g>`; };
    const brazo = (d) => `<path d="${d}" fill="none" stroke="${LINEA}" stroke-width="42" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${ropa}" stroke-width="34" stroke-linecap="round"/>`;
    const [pd, pf] = pelo(p);
    const ex = [];
    if (p.parche) ex.push(`<rect x="12" y="-262" width="36" height="32" rx="5" fill="${p.parche}" ${L} transform="rotate(8 30 -246)"/><path d="M18 -256 l24 20 M42 -258 l-20 22" stroke="rgba(0,0,0,.35)" stroke-width="3"/>`);
    if (p.saco) ex.push(`<path d="M-74 -306 Q-82 -340 -42 -344 L-12 -344 L-4 -204 L-22 -166 L-70 -168 Z" fill="${p.saco}" ${L}/><path d="M74 -306 Q82 -340 42 -344 L12 -344 L4 -204 L22 -166 L70 -168 Z" fill="${p.saco}" ${L}/><path d="M-12 -344 L-30 -300 L-6 -290 M12 -344 L30 -300 L6 -290" fill="none" stroke="${tono(p.saco, -0.3)}" stroke-width="4"/>`);
    if (p.corbata) ex.push(`<path d="M-10 -338 L10 -338 L14 -250 L0 -230 L-14 -250 Z" fill="${p.corbata}" ${L}/><path d="M-8 -338 L8 -338 L6 -322 L-6 -322Z" fill="${tono(p.corbata, -0.25)}"/>`);
    if (p.chaleco) ex.push(`<path d="M-70 -304 L-32 -340 L-22 -170 L-66 -172 Z M70 -304 L32 -340 L22 -170 L66 -172 Z" fill="${p.chaleco}" ${L}/><rect x="-64" y="-240" width="42" height="10" fill="#E8F06A"/><rect x="22" y="-240" width="42" height="10" fill="#E8F06A"/>`);
    if (p.bata) ex.push(`<path d="M-76 -306 Q-84 -340 -42 -344 L-14 -344 L-10 -82 L-82 -88 Z M76 -306 Q84 -340 42 -344 L14 -344 L10 -82 L82 -88 Z" fill="${p.bata}" ${L}/><rect x="32" y="-252" width="32" height="34" rx="4" fill="rgba(0,0,0,.07)" stroke="${LINEA}" stroke-width="2"/>`);
    if (p.esteto) ex.push(`<path d="M-30 -340 Q-46 -264 -10 -240 Q26 -254 30 -340" fill="none" stroke="#3A3F4C" stroke-width="6"/><circle cx="-10" cy="-236" r="12" fill="#B7BDC7" ${L}/>`);
    if (p.collar) ex.push(`<path d="M-30 -336 Q0 -300 30 -336" fill="none" stroke="#FFD86B" stroke-width="6"/><circle cx="0" cy="-308" r="9" fill="#FFE9A6" ${L}/>`);
    if (p.galones) ex.push(`<g fill="#FFC94D"><rect x="-110" y="-206" width="40" height="7"/><rect x="-110" y="-194" width="40" height="7"/><rect x="70" y="-206" width="40" height="7"/><rect x="70" y="-194" width="40" height="7"/></g>`);
    let gorro = '';
    if (p.gorra) gorro = `<path d="M-80 -458 Q-78 -534 0 -534 Q78 -534 80 -458 Z" fill="${p.gorra}" ${L}/><path d="M44 -464 Q106 -468 128 -452 Q96 -438 44 -448Z" fill="${tono(p.gorra, -0.2)}" ${L}/>`;
    if (p.casco) gorro = `<path d="M-86 -454 Q-84 -540 0 -542 Q84 -540 86 -454 Z" fill="${p.casco}" ${L}/><rect x="-100" y="-468" width="200" height="20" rx="10" fill="${tono(p.casco, -0.12)}" ${L}/><path d="M-30 -530 Q-10 -540 20 -536" stroke="#fff" stroke-width="8" opacity=".35" fill="none" stroke-linecap="round"/>`;
    if (p.gorroPiloto) gorro = `<path d="M-80 -472 L-76 -516 Q0 -552 76 -516 L80 -472 Z" fill="#1F2A44" ${L}/><rect x="-90" y="-482" width="180" height="22" rx="9" fill="#121826" ${L}/><circle cx="0" cy="-506" r="13" fill="#FFC94D" ${L}/>`;
    if (p.gorroQx) gorro = `<path d="M-84 -440 Q-88 -534 0 -534 Q88 -534 84 -440 Q40 -468 0 -466 Q-40 -468 -84 -440Z" fill="${p.gorroQx}" ${L}/>`;
    if (p.corona) gorro = `<path d="M-58 -506 L-62 -568 L-30 -534 L0 -582 L30 -534 L62 -568 L58 -506 Z" fill="#FFC94D" ${L}/><circle cx="0" cy="-550" r="8" fill="#E5484D"/>`;
    if (p.gorroInvierno) gorro = `<path d="M-84 -446 Q-88 -540 0 -540 Q88 -540 84 -446 Z" fill="${p.gorroInvierno}" ${L}/><rect x="-90" y="-462" width="180" height="26" rx="12" fill="${tono(p.gorroInvierno, 0.3)}" ${L}/><circle cx="0" cy="-546" r="20" fill="#F3EEE6" ${L}/>`;
    const lentes = p.lentes ? `<g fill="rgba(190,227,255,.18)" stroke="${LINEA}" stroke-width="6"><rect x="-54" y="-450" width="50" height="44" rx="14"/><rect x="4" y="-450" width="50" height="44" rx="14"/><path d="M-4 -432 L4 -432" fill="none"/></g>` : '';
    const barba = p.barba ? `<path d="M-74 -410 Q-76 -320 0 -310 Q76 -320 74 -410 Q60 -360 0 -350 Q-60 -360 -74 -410Z" fill="${p.barba}" ${L}/>` : '';
    const caras = p.exprs.map((e, i) => `<g ${i ? 'opacity="0"' : ''}>${cara(id, e, p)}</g>`).join('');
    // ---- complexión: ecto (delgado), meso (atlético), endo (robusto); sin «cuerpo», el dibujo de siempre
    let cuerpo = `
      <path d="M-50 -186 L-50 -12 Q-50 -2 -40 -2 L-14 -2 Q-6 -2 -6 -12 L-2 -186 Z" fill="${p.pantalon}" ${L}/><path d="M50 -186 L50 -12 Q50 -2 40 -2 L14 -2 Q6 -2 6 -12 L2 -186 Z" fill="${p.pantalon}" ${L}/>
      <path d="M-28 -150 L-28 -30 M28 -150 L28 -30" stroke="${panS}" stroke-width="3" opacity=".7"/>
      <path d="M-70 -14 Q-70 -32 -40 -32 L-6 -30 Q4 -28 4 -12 L4 4 L-66 4 Q-74 2 -70 -14Z" fill="${p.zapatos}" ${L}/><path d="M70 -14 Q70 -32 40 -32 L6 -30 Q-4 -28 -4 -12 L-4 4 L66 4 Q74 2 70 -14Z" fill="${p.zapatos}" ${L}/>
      <path d="M-58 -24 Q-44 -30 -30 -26 M58 -24 Q44 -30 30 -26" stroke="#fff" stroke-width="4" opacity=".3" fill="none" stroke-linecap="round"/>
      ${brazo(B[0])}
      <path d="M-74 -306 Q-82 -342 -42 -346 L42 -346 Q82 -342 74 -306 L70 -168 Q0 -150 -70 -168 Z" fill="${p.camisa}" ${L}/>
      <path d="M20 -344 L42 -346 Q82 -342 74 -306 L70 -168 Q46 -160 24 -158 Q40 -250 20 -344Z" fill="${tono(p.camisa, -0.18)}" opacity=".55"/>
      <path d="M-22 -346 L0 -318 L22 -346" fill="${tono(p.camisa, 0.25)}" ${L}/>
      <rect x="-70" y="-182" width="140" height="16" rx="4" fill="${tono(p.pantalon, -0.3)}" ${L}/><rect x="-10" y="-182" width="20" height="16" rx="3" fill="#C9A24A" stroke="${LINEA}" stroke-width="3"/>
      ${ex.join('')}
      <g class="brazoD">${brazo(B[1])}${mano(B[1])}</g>${mano(B[0])}`, abre = '', cierra = '';
    if (p.cuerpo) {
      const K = { ecto: { sw: 58, ww: 50, ar: 24, lw: 30, ll: 222, al: 1.16, be: 0, gap: 6 }, meso: { sw: 100, ww: 64, ar: 46, lw: 48, ll: 190, al: 1, be: 0, gap: 4, mu: 1 },
        endo: { sw: 90, ww: 110, ar: 46, lw: 58, ll: 168, al: 0.94, be: 36, gap: 4 } }[p.cuerpo];
      const dy = -(K.ll - 186), sh = K.sw - 6;
      const ajusta = (d) => { const n = d.match(/-?\d+(\.\d+)?/g).map(Number), side = Math.sign(n[0]) || 1; let k = 0, out = '';
        return d.replace(/-?\d+(\.\d+)?\s+-?\d+(\.\d+)?/g, (m) => { const [x, y] = m.split(/\s+/).map(Number); const i = k++;
          const nx = x + side * (sh - 66) + (i ? side * K.be * 0.7 : 0), ny = -312 + (y + 312) * K.al; return nx.toFixed(1) + ' ' + ny.toFixed(1); }); };
      const BB = B.map(ajusta);
      const brazoK = (d) => { const n = d.match(/-?\d+(\.\d+)?/g).map(Number); const bx = (n[0] + n[2]) / 2, by = (n[1] + n[3]) / 2;
        return `<path d="${d}" fill="none" stroke="${LINEA}" stroke-width="${K.ar + 8}" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${ropa}" stroke-width="${K.ar}" stroke-linecap="round"/>${K.mu ? `<ellipse cx="${bx.toFixed(1)}" cy="${by.toFixed(1)}" rx="${K.ar * 0.62}" ry="${K.ar * 0.5}" fill="${ropa}" stroke="${LINEA}" stroke-width="3"/><path d="M${(bx - 8).toFixed(1)} ${(by - 6).toFixed(1)} q8 -6 16 0" stroke="#fff" stroke-width="3" opacity=".35" fill="none"/>` : ''}`; };
      const manoK = (d) => { const n = d.match(/-?\d+(\.\d+)?/g).map(Number), x = n[n.length - 2], y = n[n.length - 1], r = 14 + K.ar * 0.18; return `<g transform="translate(${x} ${y})"><circle r="${r.toFixed(1)}" fill="${p.piel}" ${L}/><ellipse cx="${x > 0 ? -r * 0.7 : r * 0.7}" cy="-8" rx="${(r * 0.4).toFixed(1)}" ry="${(r * 0.55).toFixed(1)}" fill="${p.piel}" stroke="${LINEA}" stroke-width="3"/></g>`; };
      const g0 = K.gap, w = K.lw, sx = w / 44;
      const torso = `M${-K.sw} -306 Q${-K.sw - 8} -342 ${-K.sw + 32} -346 L${K.sw - 32} -346 Q${K.sw + 8} -342 ${K.sw} -306 Q${K.ww + K.be} -240 ${K.ww} -168 Q0 ${-150 + K.be * 0.6} ${-K.ww} -168 Q${-K.ww - K.be} -240 ${-K.sw} -306 Z`;
      cuerpo = `
      <path d="M${-g0 - w} ${-K.ll} L${-g0 - w} -12 Q${-g0 - w} -2 ${-g0 - w + 10} -2 L${-g0 - 8} -2 Q${-g0} -2 ${-g0} -12 L${-g0} ${-K.ll} Z" fill="${p.pantalon}" ${L}/><path d="M${g0 + w} ${-K.ll} L${g0 + w} -12 Q${g0 + w} -2 ${g0 + w - 10} -2 L${g0 + 8} -2 Q${g0} -2 ${g0} -12 L${g0} ${-K.ll} Z" fill="${p.pantalon}" ${L}/>
      <g transform="translate(${-g0 - w / 2 + 28} 0) scale(${sx.toFixed(3)} 1) translate(-28 0)"><path d="M-70 -14 Q-70 -32 -40 -32 L-6 -30 Q4 -28 4 -12 L4 4 L-66 4 Q-74 2 -70 -14Z" fill="${p.zapatos}" ${L}/></g>
      <g transform="translate(${g0 + w / 2 - 28} 0) scale(${sx.toFixed(3)} 1) translate(28 0)"><path d="M70 -14 Q70 -32 40 -32 L6 -30 Q-4 -28 -4 -12 L-4 4 L66 4 Q74 2 70 -14Z" fill="${p.zapatos}" ${L}/></g>
      <g transform="translate(0 ${dy})">
      ${brazoK(BB[0])}
      <path d="${torso}" fill="${p.camisa}" ${L}/>
      <path d="M${K.sw * 0.3} -344 L${K.sw - 32} -346 Q${K.sw + 8} -342 ${K.sw} -306 Q${K.ww + K.be} -240 ${K.ww} -168 Q${K.ww * 0.6} -160 ${K.ww * 0.35} -158 Q${K.sw * 0.5} -250 ${K.sw * 0.3} -344Z" fill="${tono(p.camisa, -0.18)}" opacity=".55"/>
      ${K.mu ? `<path d="M-46 -302 Q-22 -276 0 -296 Q22 -276 46 -302 M0 -290 L0 -200 M-22 -250 L22 -250 M-20 -222 L20 -222" stroke="${tono(p.camisa, -0.3)}" stroke-width="4" fill="none" stroke-linecap="round"/>` : ''}
      ${K.be ? `<ellipse cx="-20" cy="-250" rx="${K.ww * 0.45}" ry="40" fill="#fff" opacity=".08"/><path d="M-14 -214 Q0 -208 14 -214" stroke="${tono(p.camisa, -0.3)}" stroke-width="4" fill="none" stroke-linecap="round"/>` : ''}
      <path d="M-22 -346 L0 -318 L22 -346" fill="${tono(p.camisa, 0.25)}" ${L}/>
      <rect x="${-K.ww - 2}" y="-182" width="${2 * K.ww + 4}" height="16" rx="4" fill="${tono(p.pantalon, -0.3)}" ${L}/><rect x="-10" y="-182" width="20" height="16" rx="3" fill="#C9A24A" stroke="${LINEA}" stroke-width="3"/>
      <g class="brazoD">${brazoK(BB[1])}${manoK(BB[1])}</g>${manoK(BB[0])}
      `;
      cierra = '</g>';
    }
    return `<g id="${id}" class="persona2"><ellipse cx="0" cy="4" rx="${p.cuerpo === 'endo' ? 124 : 104}" ry="18" fill="#000" opacity=".4"/><g class="resp">${cuerpo}
      <g class="cabeza">
        <rect x="-19" y="-372" width="38" height="40" fill="${p.piel}" ${L}/><path d="M-19 -350 Q0 -338 19 -350 L19 -340 Q0 -330 -19 -340Z" fill="${ps}"/>
        ${pd}
        <ellipse cx="-78" cy="-420" rx="17" ry="20" fill="${p.piel}" ${L}/><ellipse cx="78" cy="-420" rx="17" ry="20" fill="${p.piel}" ${L}/>
        <path d="M-82 -428 Q-74 -420 -80 -410 M82 -428 Q74 -420 80 -410" stroke="${ps}" stroke-width="4" fill="none"/>
        <ellipse cx="0" cy="-424" rx="80" ry="86" fill="${p.piel}" ${L}/>
        <path d="M60 -470 Q84 -420 58 -362 Q30 -340 0 -338 Q50 -356 60 -470Z" fill="${ps}" opacity=".45"/>
        <ellipse cx="-30" cy="-470" rx="30" ry="16" fill="#fff" opacity=".16"/>
        ${barba}${caras}${pf}${lentes}${gorro}
      </g>${cierra}
    </g></g>`;
  };

  // ---------------- animación de reposo (llamar en cada fotograma)
  let cache = null;
  window.animaPersonas = function (t, { mirada = null } = {}) {
    if (!cache) {
      cache = [...document.querySelectorAll('.persona2')].map((el, k) => {
        const q = (s) => [...el.querySelectorAll(s)];
        [...q('.ojo'), ...q('.cabeza'), ...q('.resp'), ...q('.brazoD')].forEach((n) => { n.style.transformBox = 'fill-box'; });
        q('.ojo').forEach((n) => (n.style.transformOrigin = 'center'));
        q('.cabeza').forEach((n) => (n.style.transformOrigin = '50% 90%'));
        q('.resp').forEach((n) => (n.style.transformOrigin = '50% 100%'));
        q('.brazoD').forEach((n) => (n.style.transformOrigin = '0% 0%'));
        return { el, f: k * 1.37, ojos: q('.ojo'), pupilas: q('.pupila'), cabeza: q('.cabeza')[0], resp: q('.resp')[0], brazo: q('.brazoD')[0] };
      });
    }
    cache.forEach((c) => {
      const b = (t + c.f) % 4.1, parp = b < 0.14 ? 0.1 + Math.abs(b - 0.07) * 12.8 : 1;
      c.ojos.forEach((o) => (o.style.transform = parp < 1 ? `scaleY(${parp.toFixed(3)})` : ''));
      // la mirada salta cada ~1,6 s a un punto distinto (movimientos sacádicos)
      const s = Math.floor((t + c.f) / 1.6), r = (n) => { const x = Math.sin((s + 1) * 12.9898 + n * 78.233 + c.f) * 43758.5453; return x - Math.floor(x); };
      const dx = (r(1) - 0.5) * 9, dy = (r(2) - 0.5) * 6;
      c.pupilas.forEach((pu) => pu.setAttribute('transform', `translate(${dx.toFixed(2)} ${dy.toFixed(2)})`));
      if (c.cabeza) c.cabeza.style.transform = `rotate(${(2.2 * Math.sin(t * 1.3 + c.f) + 1.2 * X.ruido(t * 0.8, c.f)).toFixed(3)}deg)`;
      if (c.resp) c.resp.style.transform = `scaleY(${(1 + 0.013 * Math.sin(t * 2.4 + c.f)).toFixed(4)})`;
      if (c.brazo) c.brazo.style.transform = `rotate(${(3 * Math.sin(t * 1.7 + c.f * 2)).toFixed(3)}deg)`;
    });
  };
  window.cambiaGesto = (id, exprs, t, tc) => exprs.forEach((ex, k) => { const el = document.getElementById(`${id}-cara-${ex}`); if (el) el.parentNode.setAttribute('opacity', (k === (t >= tc ? 1 : 0)) ? 1 : 0); });
})();
