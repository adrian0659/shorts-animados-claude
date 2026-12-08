// =====================================================================
//  "nfc" (flat 2D): contactless payment. Each scene assembles the pieces of world.ts. Absolute video times on tl.
// =====================================================================
/** pulse the terminal's rings from t0 to t1 */
function nfPulse(tl: gsap.core.Timeline, $: (s: string) => string, id: string, t0: number, t1: number) {
  tl.set($(`#${id}-w`), { opacity: 1 }, t0).set($(`#${id}-w`), { opacity: 0 }, t1);
  tl.fromTo($(`#${id}-w .ring`), { scale: 0.6, opacity: 0.9, transformOrigin: '50% 50%' }, { scale: 1.15, opacity: 0, duration: 0.8, ease: 'power1.out', stagger: 0.2, repeat: Math.max(0, Math.ceil((t1 - t0) / 1.2) - 1) }, t0);
}
/** cycle the terminal's waiting dots */
function nfDots(tl: gsap.core.Timeline, $: (s: string) => string, id: string, t0: number, t1: number) {
  tl.set($(`#${id}-idle`), { opacity: 0 }, t0).set($(`#${id}-wait`), { opacity: 1 }, t0);
  for (let i = 0; t0 + i * 0.3 < t1; i++) for (let k = 0; k < 3; k++) tl.set($(`#${id}-dot${k}`), { opacity: k === i % 3 ? 1 : 0.35 }, t0 + i * 0.3);
}
defineVisuals({
  // 1. Leo brings his card to the terminal: no slot, no swipe... how?
  hook: {
    bg: '#ffe9c7', ink: NF.dark,
    html: () => svg(`${nfShop()}<g id="cam">${nfDesk()}${nfTerminal('term', 790, 1250, 1.05)}${nfLeo('leo', 250, 1580, 1.05)}${nfCard('card', 0, 0, 250, -14)}</g>
      <g id="q"><text x="560" y="760" font-size="190" font-weight="900" text-anchor="middle" fill="${F2.yellow}" font-family="Arial" stroke="${NF.dark}" stroke-width="10" paint-order="stroke">?</text></g>
      <g id="no"><g transform="translate(250 760)"><rect x="-120" y="-70" width="240" height="140" rx="26" fill="#fff"/>
        <rect x="-80" y="-12" width="160" height="24" rx="12" fill="${NF.dark}"/><path d="M-60 -46 L60 46 M60 -46 L-60 46" stroke="${NF.red}" stroke-width="20" stroke-linecap="round"/></g></g>`),
    anim(tl, s, K, $) {
      tl.fromTo($('#cam'), { scale: 1.08, svgOrigin: '540 1300' }, { scale: 1, duration: s.t1 - s.t0, ease: 'none' }, s.t0);
      tl.set($('#leo-arm'), { rotation: -55, transformOrigin: '50% 8%' }, s.t0);
      tl.fromTo($('#card'), { x: 430, y: 1150 }, { x: 640, y: 880, duration: 0.8, ease: 'power2.inOut' }, K('tarjeta') - 0.6);
      nfPulse(tl, $, 'term', K('tarjeta') + 0.2, s.t1);
      tl.to($('#card'), { y: 900, duration: 0.5, yoyo: true, repeat: 3, ease: 'sine.inOut' }, K('tarjeta') + 0.2);
      nfFace(tl, $, 'leo', 'o', K('tarjeta') + 0.3);
      f2Pop(tl, $('#no'), s.t0 + 5.0);   // "sin introducirla ni deslizarla"
      f2Pop(tl, $('#q'), s.t0 + 5.6, 0.4);
    },
  },
  // 2. it's called NFC
  nfc: {
    bg: '#4c7dff',
    html: () => svg(`<rect width="1080" height="1920" fill="#4c7dff"/><circle cx="540" cy="1040" r="420" fill="#5b8bff"/><circle cx="540" cy="1040" r="300" fill="#6c98ff"/>
      ${nfCard('card', 230, 1420, 260, -10)}${nfTerminal('term', 850, 1600, 0.75)}
      <g id="badge"><rect x="260" y="860" width="560" height="300" rx="60" fill="#fff"/>${nfWaves(350, 1010, 90, '#4c7dff', 14)}
        <text x="620" y="1050" font-size="140" font-weight="900" text-anchor="middle" fill="#14213d" font-family="Arial">NFC</text></g>
      <text id="full" x="540" y="1250" font-size="44" font-weight="800" text-anchor="middle" fill="#fff" font-family="Arial">Near Field Communication</text>`),
    anim(tl, s, K, $) {
      f2Pop(tl, $('#card'), s.t0 + 0.1); f2Pop(tl, $('#term'), s.t0 + 0.25);
      f2Pop(tl, $('#badge'), K('nfc') - 0.15, 0.5);
      tl.fromTo($('#full'), { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.4 }, K('nfc') + 0.3);
      tl.to($('#card'), { y: -20, duration: 0.8, yoyo: true, repeat: 3, ease: 'sine.inOut' }, s.t0 + 0.6);
    },
  },
  // 3. two devices trade data without cables, very close (stat card at the bottom)
  distance: {
    bg: '#14213d',
    html: () => svg(`${nfNet()}${nfTerminal('term', 330, 1300, 1.05)}${nfCard('card', 790, 820, 260, 90)}
      ${[0, 1, 2, 3].map((i) => nfPacket('p' + i, 0, 0, i % 2 ? '#3ccf91' : '#4c7dff', 0.8)).join('')}
      <g id="gap"><path d="M560 640 L560 1000" stroke="#ffc83d" stroke-width="10" stroke-dasharray="20 14"/><path d="M500 640 h120 M500 1000 h120" stroke="#ffc83d" stroke-width="10" stroke-linecap="round"/></g>
      <g id="cut"><path d="M640 1180 q40 -60 80 0 t80 0" stroke="#c9d3ea" stroke-width="12" fill="none" stroke-linecap="round"/><path d="M640 1130 L800 1240" stroke="${NF.red}" stroke-width="16" stroke-linecap="round"/></g>`),
    anim(tl, s, K, $) {
      f2Pop(tl, $('#term'), s.t0 + 0.05); f2Pop(tl, $('#card'), s.t0 + 0.2);
      f2Pop(tl, $('#cut'), s.t0 + 1.4);   // "inalámbrica": no cables
      for (let i = 0; i < 4; i++) {
        const t = K('dos') + 0.2 + i * 0.55, toCard = i % 2 === 0;
        tl.set($('#p' + i), { opacity: 1 }, t).fromTo($('#p' + i), { x: toCard ? 420 : 760, y: toCard ? 960 : 860 }, { x: toCard ? 760 : 420, y: toCard ? 860 : 960, duration: 0.5, ease: 'power1.inOut' }, t).set($('#p' + i), { opacity: 0 }, t + 0.5);
        tl.set($('#p' + i), { opacity: 0 }, s.t0);
      }
      tl.to($('#card'), { x: -120, duration: 0.6, ease: 'power2.inOut' }, K('stat') - 0.6);
      tl.fromTo($('#gap'), { scaleY: 0, svgOrigin: '560 820', opacity: 1 }, { scaleY: 1, duration: 0.4, ease: 'back.out(2)' }, K('stat'));
    },
  },
  // 4. the card comes close; an electromagnetic field powers its antenna
  field: {
    bg: '#14213d',
    html: () => svg(`${nfNet()}${nfTerminal('term', 540, 1560, 1.5)}${nfCard('card', 0, 0, 380, -8)}
      ${[[300, 700], [800, 760], [250, 1040], [860, 1080]].map(([x, y], i) => `<path id="z${i}" transform="translate(${x} ${y})" d="M10 -50 L-24 6 L2 6 L-10 50 L26 -8 L0 -8Z" fill="#ffe36b"/>`).join('')}`),
    anim(tl, s, K, $) {
      tl.fromTo($('#card'), { x: 820, y: 600, rotation: 20 }, { x: 540, y: 820, rotation: 0, duration: 0.9, ease: 'power2.out' }, K('acercas') - 0.3);
      nfPulse(tl, $, 'term', K('acercas') + 0.4, s.t1);
      tl.to($('#card'), { y: 840, duration: 0.6, yoyo: true, repeat: Math.ceil((s.t1 - K('acercas')) / 0.6), ease: 'sine.inOut' }, K('acercas') + 0.6);
      tl.fromTo($('#card-coil'), { opacity: 0 }, { opacity: 1, duration: 0.25, yoyo: true, repeat: 1 }, K('campo') - 0.6).set($('#card-coil'), { opacity: 1 }, K('campo') - 0.1);
      for (let i = 0; i < 4; i++) { tl.set($('#z' + i), { opacity: 0 }, s.t0); f2Pop(tl, $('#z' + i), K('campo') + i * 0.08, 0.3); tl.set($('#z' + i), { opacity: 1 }, K('campo') + i * 0.08); }
    },
  },
  // 5. the terminal reads the payment data; the card adds security data (padlock)
  data: {
    bg: '#14213d',
    html: () => svg(`${nfNet()}${nfTerminal('term', 320, 1560, 1.15)}${nfCard('card', 790, 860, 300, 6)}
      ${[0, 1, 2, 3, 4].map((i) => nfPacket('d' + i, 0, 0, '#4c7dff', 0.9)).join('')}
      ${nfLock('lock', 560, 1030, 1.2)}
      <g id="code"><rect x="620" y="1180" width="360" height="110" rx="24" fill="#2a3a66"/><text x="800" y="1255" font-size="58" font-weight="900" text-anchor="middle" fill="#3ccf91" font-family="monospace">#7f$a9&amp;</text></g>`),
    anim(tl, s, K, $) {
      nfPulse(tl, $, 'term', s.t0, s.t1);
      for (let i = 0; i < 5; i++) {
        const t = K('informacion') + i * 0.45, el = $('#d' + i);
        tl.set(el, { opacity: 0 }, s.t0).set(el, { opacity: 1 }, t).fromTo(el, { x: 760, y: 900 }, { x: 340, y: 1180, duration: 0.6, ease: 'power1.in' }, t).set(el, { opacity: 0 }, t + 0.6);
      }
      f2Pop(tl, $('#code'), K('seguridad') - 0.9);
      f2Pop(tl, $('#lock'), K('seguridad'), 0.4);
      tl.fromTo($('#lock'), { rotation: 0, transformOrigin: '50% 50%' }, { rotation: 10, duration: 0.1, yoyo: true, repeat: 3 }, K('seguridad') + 0.45);
    },
  },
  // 6. twist: the terminal doesn't decide on its own whether you have money
  decide: {
    bg: '#ffc83d', ink: NF.dark,
    html: () => svg(`<rect width="1080" height="1920" fill="#ffc83d"/><circle cx="540" cy="1150" r="430" fill="#ffd56b"/>
      <g id="cam">${nfTerminal('term', 540, 1560, 1.6)}</g>
      <g id="bubble"><circle cx="300" cy="740" r="18" fill="#fff"/><circle cx="350" cy="680" r="28" fill="#fff"/><rect x="360" y="560" width="420" height="220" rx="60" fill="#fff"/>
        ${nfBill('bill', 500, 670, 0, 150)}<text x="690" y="705" font-size="110" font-weight="900" text-anchor="middle" fill="${NF.red}" font-family="Arial">?</text></g>`),
    anim(tl, s, K, $) {
      tl.set($('#term-idle'), { opacity: 0 }, s.t0).set($('#term-q'), { opacity: 1 }, s.t0);
      tl.fromTo($('#cam'), { scale: 1.06, svgOrigin: '540 1400' }, { scale: 1, duration: 0.5, ease: 'back.out(2)' }, K('interesante') - 0.1);
      f2Pop(tl, $('#bubble'), s.t0 + 1.9);
      tl.fromTo($('#cam'), { x: 0 }, { x: 22, duration: 0.08, yoyo: true, repeat: 7, ease: 'sine.inOut' }, K('decide'));
      tl.set($('#cam'), { x: 0 }, K('decide') + 0.7);
    },
  },
  // 7. the request travels through the payment network to your bank
  network: {
    bg: '#14213d',
    html: () => svg(`${nfNet()}
      <path d="M260 1450 L330 1230 L640 1250 L560 1010 L800 900" stroke="#4c7dff" stroke-width="12" stroke-dasharray="6 22" stroke-linecap="round" fill="none"/>
      ${nfTerminal('term', 250, 1620, 0.65)}${nfNode('n1', 330, 1230)}${nfNode('n2', 640, 1250)}${nfNode('n3', 560, 1010)}
      ${nfBank('bank', 800, 900, 0.62)}${nfEnvelope('env', 0, 0, 0.8)}`),
    anim(tl, s, K, $) {
      ['#n1', '#n2', '#n3'].forEach((n, i) => f2Pop(tl, $(n), s.t0 + 0.1 + i * 0.12));
      f2Pop(tl, $('#bank'), s.t0 + 0.4);
      const P = [[260, 1400], [330, 1230], [640, 1250], [560, 1010], [780, 830]], t0 = K('solicitud') - 0.2, dt = (K('banco') - t0) / 4;
      tl.set($('#env'), { x: P[0][0], y: P[0][1], opacity: 0 }, s.t0).set($('#env'), { opacity: 1 }, t0);
      for (let i = 1; i < 5; i++) {
        tl.to($('#env'), { x: P[i][0], y: P[i][1], duration: dt * 0.85, ease: 'power1.inOut' }, t0 + (i - 1) * dt);
        if (i < 4) tl.fromTo($('#n' + i), { scale: 1, transformOrigin: '50% 50%' }, { scale: 1.35, duration: 0.15, yoyo: true, repeat: 1 }, t0 + i * dt - dt * 0.15);
      }
      tl.to($('#env'), { scale: 0, duration: 0.25 }, K('banco') + 0.1);
      tl.fromTo($('#bank'), { scale: 1, svgOrigin: '800 900' }, { scale: 1.1, duration: 0.15, yoyo: true, repeat: 1 }, K('banco') + 0.1);
    },
  },
  // 8. the bank checks it and answers: authorise or decline
  verify: {
    bg: '#14213d',
    html: () => svg(`${nfNet()}${nfBank('bank', 540, 1180, 1.05)}${nfEnvelope('env', 540, 1340, 1.1)}
      <g id="mag"><circle cx="0" cy="0" r="80" fill="#bfe3ff" opacity="0.5" stroke="#c9d3ea" stroke-width="18"/><rect x="50" y="50" width="34" height="120" rx="14" fill="#c9d3ea" transform="rotate(-45 50 50)"/></g>
      <g id="yes"><circle cx="330" cy="1500" r="90" fill="${NF.green}"/>${nfCheck(330, 1500, 70)}</g>
      <g id="no"><circle cx="750" cy="1500" r="90" fill="${NF.red}"/><path d="M710 1460 L790 1540 M790 1460 L710 1540" stroke="#fff" stroke-width="22" stroke-linecap="round"/></g>`),
    anim(tl, s, K, $) {
      f2Pop(tl, $('#env'), s.t0 + 0.1);
      tl.set($('#mag'), { opacity: 0 }, s.t0).set($('#mag'), { opacity: 1 }, K('verifica') - 0.1);
      tl.fromTo($('#mag'), { x: 400, y: 1300 }, { x: 680, y: 1320, duration: 0.6, ease: 'sine.inOut', yoyo: true, repeat: 1 }, K('verifica') - 0.1);
      tl.to($('#mag'), { opacity: 0, duration: 0.2 }, K('autoriza') - 0.3);
      f2Pop(tl, $('#yes'), K('autoriza')); f2Pop(tl, $('#no'), K('rechaza'));
      tl.to($('#no'), { opacity: 0.35, duration: 0.3 }, K('rechaza') + 0.6);
      tl.to($('#yes'), { scale: 1.2, transformOrigin: '50% 50%', duration: 0.3, ease: 'back.out(3)' }, K('rechaza') + 0.6);
    },
  },
  // 9. the answer comes back: payment approved
  approved: {
    bg: '#ffe9c7', ink: NF.dark,
    html: () => svg(`${nfShop()}${nfDesk()}${nfTerminal('term', 780, 1250, 1.1)}${nfLeo('leo', 250, 1580, 1.05)}
      ${nfEnvelope('env', 0, 0, 0.9, '#3ccf91', nfCheck(0, 6, 32))}
      ${[[620, 640, 34], [960, 760, 28], [600, 1000, 26], [1000, 1080, 32]].map(([x, y, r], i) => nfStar('sp' + i, x, y, r)).join('')}`),
    anim(tl, s, K, $) {
      nfDots(tl, $, 'term', s.t0, K('pago'));
      tl.set($('#env'), { opacity: 0 }, s.t0).set($('#env'), { opacity: 1 }, K('correcto') - 0.3);
      tl.fromTo($('#env'), { x: 1000, y: 500 }, { x: 780, y: 880, duration: 0.8, ease: 'power2.in' }, K('correcto') - 0.3);
      tl.to($('#env'), { scale: 0, duration: 0.2 }, K('correcto') + 0.55);
      tl.set($('#term-wait'), { opacity: 0 }, K('pago')).set($('#term-ok'), { opacity: 1 }, K('pago'));
      tl.fromTo($('#term-ok'), { scale: 0.6, transformOrigin: '50% 50%' }, { scale: 1, duration: 0.3, ease: 'back.out(2.5)' }, K('pago'));
      for (let i = 0; i < 4; i++) f2Pop(tl, $('#sp' + i), K('pago') + 0.05 + i * 0.06, 0.35);
      nfFace(tl, $, 'leo', 'smile', s.t0); nfFace(tl, $, 'leo', 'grin', K('pago'));
      tl.to($('#leo-arm'), { rotation: -150, transformOrigin: '50% 8%', duration: 0.35, ease: 'back.out(1.5)' }, K('pago') + 0.05);
    },
  },
  // 10. all of it in seconds
  seconds: {
    bg: '#ff5a5f',
    html: () => svg(`<rect width="1080" height="1920" fill="#ff5a5f"/><circle cx="540" cy="1080" r="460" fill="#ff7276"/>
      ${nfWatch('w', 540, 1100, 260)}<g id="orbit">${nfCard('oc', 540, 640, 170, 0)}${nfBank('ob', 160, 1260, 0.32)}${nfTerminal('ot', 920, 1290, 0.42)}</g>`),
    anim(tl, s, K, $) {
      f2Pop(tl, $('#w'), s.t0 + 0.05, 0.4);
      tl.fromTo($('#w-hand'), { rotation: 0, svgOrigin: '540 1100' }, { rotation: 1080, duration: s.t1 - s.t0, ease: 'none' }, s.t0);
      tl.fromTo($('#orbit'), { rotation: 0, svgOrigin: '540 1100' }, { rotation: 120, duration: s.t1 - s.t0, ease: 'none' }, s.t0);
      tl.fromTo($('#w'), { scale: 1, svgOrigin: '540 1100' }, { scale: 1.08, duration: 0.12, yoyo: true, repeat: 3 }, K('cuestion'));
    },
  },
  // 11. next time you pay just by tapping
  pay: {
    bg: '#ffe9c7', ink: NF.dark,
    html: () => svg(`${nfShop()}${nfDesk()}${nfTerminal('term', 790, 1250, 1.05)}${nfLeo('leo', 250, 1580, 1.05)}${nfCard('card', 0, 0, 250, -14)}
      ${[[620, 640, 34], [980, 700, 28], [1000, 1060, 30]].map(([x, y, r], i) => nfStar('sp' + i, x, y, r)).join('')}`),
    anim(tl, s, K, $) {
      tl.set($('#leo-arm'), { rotation: -55, transformOrigin: '50% 8%' }, s.t0);
      nfFace(tl, $, 'leo', 'smile', s.t0);
      tl.fromTo($('#card'), { x: 430, y: 1150 }, { x: 680, y: 880, duration: 0.7, ease: 'power2.inOut' }, K('acercando') - 0.6);
      nfPulse(tl, $, 'term', K('acercando') + 0.1, s.t1);
      tl.set($('#term-idle'), { opacity: 0 }, K('acercando') + 0.4).set($('#term-ok'), { opacity: 1 }, K('acercando') + 0.4);
      for (let i = 0; i < 3; i++) f2Pop(tl, $('#sp' + i), K('acercando') + 0.45 + i * 0.07, 0.35);
      nfFace(tl, $, 'leo', 'grin', K('acercando') + 0.45);
    },
  },
  // 12. your card talks to a whole banking system
  system: {
    bg: '#14213d',
    html: () => svg(`${nfNet()}
      <g id="links" stroke="#4c7dff" stroke-width="10" stroke-dasharray="6 20" stroke-linecap="round">
        <line x1="540" y1="1080" x2="240" y2="1420"/><line x1="540" y1="1080" x2="320" y2="760"/><line x1="540" y1="1080" x2="820" y2="800"/><line x1="540" y1="1080" x2="860" y2="1420"/></g>
      ${nfTerminal('t', 240, 1560, 0.55)}${nfNode('n1', 320, 760, 40)}${nfBank('bank', 830, 900, 0.5)}${nfLeo('leo', 860, 1580, 0.45, false)}
      ${nfCard('card', 540, 1080, 300, -6)}<circle id="halo" cx="540" cy="1080" r="230" fill="none" stroke="#ffe36b" stroke-width="14"/>`),
    anim(tl, s, K, $) {
      f2Pop(tl, $('#card'), s.t0 + 0.1, 0.5);
      tl.fromTo($('#links'), { opacity: 0 }, { opacity: 1, duration: 0.6 }, K('tecnologia') - 0.2);
      ['#t', '#n1', '#bank', '#leo'].forEach((n, i) => f2Pop(tl, $(n), K('tecnologia') + 0.2 + i * 0.25));
      tl.fromTo($('#links line'), { strokeDashoffset: 0 }, { strokeDashoffset: -260, duration: s.t1 - s.t0, ease: 'none' }, s.t0);
      tl.set($('#halo'), { opacity: 0 }, s.t0).set($('#halo'), { opacity: 1 }, K('sistema'));
      tl.fromTo($('#halo'), { scale: 0.6, transformOrigin: '50% 50%' }, { scale: 1.3, opacity: 0, duration: 0.8, ease: 'power2.out' }, K('sistema'));
      tl.set($('#card-coil'), { opacity: 1 }, K('sistema'));
      nfFace(tl, $, 'leo', 'grin', s.t0);
      tl.fromTo($('#card'), { scale: 1, svgOrigin: '540 1080' }, { scale: 1.08, duration: s.t1 - s.t0, ease: 'none' }, s.t0);
    },
  },
});
