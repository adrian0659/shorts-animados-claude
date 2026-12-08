// =====================================================================
//  "cajero2d" (flat 2D): each scene assembles the pieces of world.ts. Absolute video times on tl.
// =====================================================================
defineVisuals({
  // 1. Leo next to the ATM, a "?" over his head
  hook: {
    bg: F2.sky, ink: F2.night,
    html: () => svg(`${cj2Street()}<g id="cam">${cj2Atm('atm', 700, 1540, 1.05)}${cj2Leo('leo', 330, 1540, 1.05)}</g>
      <g id="q"><text x="330" y="830" font-size="190" font-weight="900" text-anchor="middle" fill="${F2.yellow}" font-family="Arial" stroke="${F2.night}" stroke-width="10" paint-order="stroke">?</text></g>`),
    anim(tl, s, K, $) {
      tl.fromTo($('#cam'), { scale: 0.9, svgOrigin: '540 1500' }, { scale: 1, duration: s.t1 - s.t0, ease: 'power1.out' }, s.t0);
      tl.fromTo($('#cl1'), { x: -40 }, { x: 60, duration: s.t1 - s.t0, ease: 'none' }, s.t0);
      tl.fromTo($('#cl2'), { x: 30 }, { x: -50, duration: s.t1 - s.t0, ease: 'none' }, s.t0);
      tl.to($('#leo'), { rotation: -6, svgOrigin: '330 1540', duration: 0.6, ease: 'sine.inOut' }, s.t0 + 1.4);
      cj2Face(tl, $, 'leo', 'o', s.t0 + 1.4);
      f2Pop(tl, $('#q'), s.t0 + 1.5);
      tl.to($('#q'), { y: -20, duration: 0.5, yoyo: true, repeat: 3, ease: 'sine.inOut' }, s.t0 + 2.0);
      tl.fromTo($('#atm-idle'), { scale: 1, transformOrigin: '50% 50%' }, { scale: 1.25, duration: 0.25, yoyo: true, repeat: 1 }, K('dinero'));
    },
  },
  // 2. the ATM big: its x-ray window opens on spinning gears; stars on "inteligente"
  smart: {
    bg: F2.sky, ink: F2.night,
    html: () => svg(`${cj2Street()}<g id="cam">${cj2Atm('atm', 600, 1560, 1.4, `${cj2Gear('g1', -45, -100, 32, F2.yellow)}${cj2Gear('g2', 45, -68, 24, F2.orange)}${cj2Gear('g3', 60, -146, 18, F2.green)}`)}
      ${cj2Leo('leo', 200, 1560, 0.8)}</g>
      ${[[350, 760, 40], [860, 740, 32], [900, 1050, 46], [300, 1020, 28]].map(([x, y, r], i) => cj2Star('st' + i, x, y, r)).join('')}`),
    anim(tl, s, K, $) {
      tl.fromTo($('#cam'), { scale: 1, svgOrigin: '600 1300' }, { scale: 1.08, duration: s.t1 - s.t0, ease: 'none' }, s.t0);
      cj2Face(tl, $, 'leo', 'smile', s.t0);
      tl.fromTo($('#atm-xray'), { opacity: 0, scaleY: 0, svgOrigin: '0 -105' }, { opacity: 1, scaleY: 1, duration: 0.5, ease: 'back.out(1.6)' }, s.t0 + 1.0);
      tl.fromTo($('#g1 .spin'), { rotation: 0, transformOrigin: '50% 50%' }, { rotation: 360, duration: s.t1 - s.t0, ease: 'none' }, s.t0);
      tl.fromTo($('#g2 .spin'), { rotation: 0, transformOrigin: '50% 50%' }, { rotation: -520, duration: s.t1 - s.t0, ease: 'none' }, s.t0);
      tl.fromTo($('#g3 .spin'), { rotation: 0, transformOrigin: '50% 50%' }, { rotation: 640, duration: s.t1 - s.t0, ease: 'none' }, s.t0);
      for (let i = 0; i < 4; i++) f2Pop(tl, $('#st' + i), K('inteligente') - 0.1 + i * 0.08, 0.4);
      cj2Face(tl, $, 'leo', 'grin', K('inteligente'));
    },
  },
  // 3. Leo types; blue dots fly to the bank, a check, green dots come back
  bank: {
    bg: F2.sky, ink: F2.night,
    html: () => svg(`${cj2Street()}${cj2Bank('bank', 760, 1180, 0.85)}${cj2Atm('atm', 300, 1560, 0.8)}${cj2Leo('leo', 600, 1560, 0.72)}
      <path d="M300 990 Q 420 700 700 650" stroke="#fff" stroke-width="10" stroke-dasharray="4 26" stroke-linecap="round" fill="none" opacity="0.8"/>
      ${[0, 1, 2, 3].map((i) => `<circle id="bd${i}" cx="0" cy="0" r="22" fill="${F2.blue}" stroke="#fff" stroke-width="6" opacity="0"/><circle id="gd${i}" cx="0" cy="0" r="22" fill="${F2.green}" stroke="#fff" stroke-width="6" opacity="0"/>`).join('')}`),
    anim(tl, s, K, $) {
      cj2Face(tl, $, 'leo', 'smile', s.t0);
      // Leo faces the ATM (mirror) and taps the keypad
      tl.set($('#leo'), { scaleX: -1, svgOrigin: '600 1560' }, s.t0);
      tl.fromTo($('#leo-arm'), { rotation: 0 }, { rotation: -70, transformOrigin: '50% 8%', duration: 0.18, yoyo: true, repeat: 7, ease: 'sine.inOut' }, s.t0 + 0.3);
      tl.set($('#atm-idle'), { opacity: 0 }, s.t0 + 0.6).set($('#atm-wait'), { opacity: 1 }, s.t0 + 0.6);
      for (let i = 0; i * 0.3 < s.t1 - s.t0 - 0.8; i++) for (let k = 0; k < 3; k++) tl.set($(`#atm-dot${k}`), { opacity: k === i % 3 ? 1 : 0.35 }, s.t0 + 0.6 + i * 0.3);
      // dots: x linear, y eased -> an arc
      for (let i = 0; i < 4; i++) {
        const t1 = K('banco') - 0.3 + i * 0.16, t2 = K('fondos') + 0.15 + i * 0.16;
        tl.set($('#bd' + i), { opacity: 1 }, t1).fromTo($('#bd' + i), { x: 300 }, { x: 700, duration: 0.8, ease: 'none' }, t1).fromTo($('#bd' + i), { y: 990 }, { y: 650, duration: 0.8, ease: 'power2.out' }, t1).set($('#bd' + i), { opacity: 0 }, t1 + 0.8);
        tl.set($('#gd' + i), { opacity: 1 }, t2).fromTo($('#gd' + i), { x: 700 }, { x: 300, duration: 0.7, ease: 'none' }, t2).fromTo($('#gd' + i), { y: 650 }, { y: 990, duration: 0.7, ease: 'power2.in' }, t2).set($('#gd' + i), { opacity: 0 }, t2 + 0.7);
      }
      tl.set($('#bank-ok'), { opacity: 1 }, K('fondos'));
      f2Pop(tl, $('#bank-ok'), K('fondos'), 0.4);
      cj2Face(tl, $, 'leo', 'o', K('banco'));
      cj2Face(tl, $, 'leo', 'smile', K('fondos') + 0.3);
    },
  },
  // 4. the screen turns green; zoom into the cash slot and fade to dark
  approved: {
    bg: F2.sky, ink: F2.night,
    html: () => svg(`${cj2Street()}<g id="cam">${cj2Atm('atm', 540, 1600, 1.45)}</g><rect id="dark" width="1080" height="1920" fill="${CJ2.inside}" opacity="0"/>`),
    anim(tl, s, K, $) {
      tl.set($('#atm-idle'), { opacity: 0 }, s.t0).set($('#atm-wait'), { opacity: 1 }, s.t0).set($('#atm-dot1'), { opacity: 1 }, s.t0);
      tl.set($('#atm-wait'), { opacity: 0 }, K('aprobada')).set($('#atm-ok'), { opacity: 1 }, K('aprobada'));
      tl.fromTo($('#atm-ok'), { scale: 0.6, transformOrigin: '50% 50%' }, { scale: 1, duration: 0.35, ease: 'back.out(2.5)' }, K('aprobada'));
      tl.to($('#atm-led'), { opacity: 1, duration: 0.2 }, K('aprobada') + 0.3);
      tl.to($('#cam'), { scale: 7, svgOrigin: '540 1240', duration: s.t1 - K('aprobada') - 0.6, ease: 'power3.in' }, K('aprobada') + 0.6);
      tl.to($('#dark'), { opacity: 1, duration: 0.35 }, s.t1 - 0.4);
    },
  },
  // 5. inside: the four cassettes, one per denomination
  cassettes: {
    bg: CJ2.inside,
    html: () => svg(`${cj2Inside()}${[0, 1, 2, 3].map((i) => cj2Cassette('cs' + i, 186 + i * 236, 1520, i, 200)).join('')}
      ${[0, 1, 2, 3].map((i) => cj2Bill('lb' + i, 186 + i * 236, 1000 + (i % 2) * 110, i, 190, i % 2 ? 6 : -6)).join('')}
      <rect id="dark" width="1080" height="1920" fill="${CJ2.inside}"/>`),
    anim(tl, s, K, $) {
      tl.to($('#dark'), { opacity: 0, duration: 0.4 }, s.t0);
      for (let i = 0; i < 4; i++) tl.fromTo($('#cs' + i), { y: 500 }, { y: 0, duration: 0.55, ease: 'back.out(1.4)' }, s.t0 + 0.2 + i * 0.12);
      for (let i = 0; i < 4; i++) { f2Pop(tl, $('#lb' + i), K('compartimentos') + 0.4 + i * 0.35); tl.to($('#lb' + i), { y: -16, duration: 0.6, yoyo: true, repeat: 3, ease: 'sine.inOut' }, K('compartimentos') + 1.0 + i * 0.35); }
    },
  },
  // 6. a red roller lifts bills one by one onto the belt
  pick: {
    bg: CJ2.inside,
    html: () => svg(`${cj2Inside()}${cj2Belt('belt', 40, 1040, 820)}${cj2Cassette('cs', 540, 1560, 1, 420)}
      <g id="roller"><rect x="330" y="1080" width="420" height="70" rx="35" fill="${F2.red}"/><g id="rl-lines">${[0, 1, 2, 3, 4, 5].map((k) => `<rect x="${360 + k * 66}" y="1088" width="14" height="54" rx="7" fill="#c8323a"/>`).join('')}</g></g>
      ${[0, 1, 2, 3, 4, 5].map((i) => cj2Bill('pb' + i, 0, 0, 1, 190)).join('')}`),
    anim(tl, s, K, $) {
      cj2Run(tl, $('#belt-dash'), s.t0, s.t1);
      tl.fromTo($('#rl-lines'), { x: 0 }, { x: 66, duration: 0.2, ease: 'none', repeat: Math.ceil((s.t1 - s.t0) / 0.2) }, s.t0);
      for (let i = 0; i < 6; i++) {
        const t = s.t0 + 0.25 + i * 0.42, el = $('#pb' + i);
        tl.set(el, { opacity: 0, x: 540, y: 1250 }, s.t0).set(el, { opacity: 1 }, t);
        tl.to(el, { y: 790, duration: 0.35, ease: 'power2.out' }, t).to(el, { x: 1250, duration: 1.3, ease: 'none' }, t + 0.35);
      }
    },
  },
  // 7. bills pass under the sensor; the crooked and the double ones turn it red and drop into the bin
  sensors: {
    bg: CJ2.inside,
    html: () => svg(`${cj2Inside()}${cj2Bin('bin', 740, 1170, 300)}${cj2Belt('belt', 40, 1040, 1000)}
      <rect id="gate" x="660" y="996" width="160" height="40" rx="10" fill="${F2.yellow}"/>
      ${[0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => cj2Bill('sb' + i, 0, 0, [0, 1, 2, 1, 0, 1, 2, 1, 0][i], 190)).join('')}
      ${cj2Bill('bad1', 0, 0, 1, 190, 22)}<g id="bad2">${cj2Bill('bad2a', 12, -12, 3, 190)}${cj2Bill('bad2b', -10, 6, 3, 190)}</g>
      ${cj2Sensor('sen', 400, 1000, 1.25)}
      <g id="ex"><circle cx="400" cy="660" r="56" fill="${F2.red}"/><text x="400" y="690" font-size="84" font-weight="900" text-anchor="middle" fill="#fff" font-family="Arial">!</text></g>`),
    anim(tl, s, K, $) {
      const v = 420, y = 985, x0 = -120, xs = 400, xg = 740, t0 = s.t0;
      cj2Run(tl, $('#belt-dash'), t0, s.t1, v);
      const bad = [K('mal'), K('varios')];
      // good bills every 0.62 s, skipping the bad ones' slots
      let n = 0;
      for (let t = t0 - 1.2; n < 9; t += 0.62) {
        const at = t + (xs - x0) / v; if (bad.some((b) => Math.abs(at - b) < 0.45)) continue;
        const el = $('#sb' + n++);
        tl.set(el, { x: x0, y }, t0).fromTo(el, { x: x0 + Math.max(0, t0 - t) * v }, { x: 1250, duration: (1250 - x0) / v - Math.max(0, t0 - t), ease: 'none' }, Math.max(t, t0));
      }
      bad.forEach((b, i) => {
        const el = $(i ? '#bad2' : '#bad1'), tStart = b - (xs - x0) / v, tGate = b + (xg - xs) / v;
        tl.set(el, { x: x0, y }, t0).fromTo(el, { x: x0 }, { x: xg, duration: tGate - tStart, ease: 'none' }, tStart);
        tl.to(el, { y: 1290, rotation: 30, duration: 0.4, ease: 'power2.in' }, tGate).set(el, { opacity: 0 }, tGate + 0.45);
        tl.to($('#gate'), { rotation: 60, svgOrigin: '660 1016', duration: 0.12 }, tGate - 0.08).to($('#gate'), { rotation: 0, svgOrigin: '660 1016', duration: 0.2 }, tGate + 0.35);
        cj2Alarm(tl, $, 'sen', b - 0.2, 0.75);
        tl.fromTo($('#ex'), { scale: 0, transformOrigin: '50% 50%' }, { scale: 1, duration: 0.25, ease: 'back.out(2)' }, b - 0.15).to($('#ex'), { scale: 0, duration: 0.2 }, b + 0.55);
        tl.fromTo($('#bin-x'), { scale: 1, transformOrigin: '50% 50%' }, { scale: 1.3, duration: 0.15, yoyo: true, repeat: 1 }, tGate + 0.35);
      });
      tl.fromTo($('#sen-beam'), { opacity: 0.15 }, { opacity: 0.45, duration: 0.3, yoyo: true, repeat: 3 }, K('sensores'));
    },
  },
  // 8. the counter counts to 12 and matches what you asked for
  count: {
    bg: CJ2.inside,
    html: () => svg(`${cj2Inside()}${cj2Counter('cnt', 360, 820, 420, 220)}
      <g id="rcpt"><rect x="660" y="690" width="260" height="290" rx="20" fill="#fff"/><rect x="690" y="730" width="140" height="18" rx="9" fill="${F2.gray}"/>
        ${cj2Bill('rb', 760, 840, 0, 110)}<text x="870" y="862" font-size="72" font-weight="900" text-anchor="middle" fill="${F2.night}" font-family="Arial">12</text>
        <rect x="690" y="920" width="200" height="18" rx="9" fill="${F2.gray}"/></g>
      <g id="eq"><rect x="590" y="790" width="50" height="14" rx="7" fill="#fff"/><rect x="590" y="826" width="50" height="14" rx="7" fill="#fff"/></g>
      <g id="stack">${[...Array(12)].map((_, k) => cj2Bill('st' + k, 540, 1470 - k * 26, [0, 1, 0, 2, 1, 0, 3, 1, 0, 2, 1, 0][k], 330, (k % 3 - 1) * 2)).join('')}</g>`),
    anim(tl, s, K, $) {
      for (let k = 0; k < 12; k++) tl.fromTo($('#st' + k), { y: -500, opacity: 0 }, { y: 0, opacity: 1, duration: 0.3, ease: 'power2.in' }, s.t0 + 0.05 + k * 0.08);
      cj2Count(tl, $, 'cnt', 12, K('cuenta'), K('cuenta') + 1.6);
      for (let k = 0; k < 12; k++) tl.fromTo($('#st' + (11 - k)), { x: 0 }, { x: 40, duration: 0.07, yoyo: true, repeat: 1 }, K('cuenta') + k * 1.6 / 12);
      f2Pop(tl, $('#rcpt'), K('cuenta') + 0.4);
      tl.set($('#cnt-okbg'), { opacity: 1 }, K('coincida')).set($('#cnt-ck'), { opacity: 1 }, K('coincida'));
      f2Pop(tl, $('#eq'), K('coincida'), 0.35);
      tl.fromTo($('#cnt'), { scale: 1, svgOrigin: '360 820' }, { scale: 1.1, duration: 0.2, yoyo: true, repeat: 1 }, K('coincida'));
    },
  },
  // 9. close on the sensor: a bill stops, red alarm and "!"
  error: {
    bg: CJ2.inside,
    html: () => svg(`${cj2Inside()}<g id="cam">${cj2Belt('belt', 40, 1040, 1150)}${cj2Bill('eb', 0, 1130, 2, 300, 18)}${cj2Sensor('sen', 540, 1150, 1.9)}</g>
      <g id="ex"><path d="M540 600 L650 790 L430 790Z" fill="${F2.yellow}" stroke="${F2.night}" stroke-width="10" stroke-linejoin="round"/><text x="540" y="775" font-size="130" font-weight="900" text-anchor="middle" fill="${F2.night}" font-family="Arial">!</text></g>`),
    anim(tl, s, K, $) {
      cj2Run(tl, $('#belt-dash'), s.t0, K('pasa') + 0.2, 300);
      tl.fromTo($('#eb'), { x: -300 }, { x: 540, duration: K('pasa') + 0.2 - s.t0, ease: 'power2.out' }, s.t0);
      cj2Alarm(tl, $, 'sen', K('pasa') + 0.3, s.t1 - K('pasa'));
      tl.fromTo($('#cam'), { scale: 1, svgOrigin: '540 1000' }, { scale: 1.12, duration: 0.15 }, K('pasa') + 0.3);
      for (let f = 0; f < 7; f++) tl.set($('#cam'), { x: (f % 2 ? 10 : -10) * (1 - f / 7) }, K('pasa') + 0.3 + f / 30);
      tl.set($('#cam'), { x: 0 }, K('pasa') + 0.55);
      f2Pop(tl, $('#ex'), K('pasa') + 0.35, 0.35);
    },
  },
  // 10. the gate opens and the bill falls into the reject bin; good ones keep going
  reject: {
    bg: CJ2.inside,
    html: () => svg(`${cj2Inside()}${cj2Bin('bin', 540, 1260, 400)}${cj2Belt('belt', 40, 1040, 900)}
      <rect id="gate" x="430" y="896" width="220" height="44" rx="12" fill="${F2.yellow}"/>
      ${cj2Bill('rb', 0, 0, 2, 250, 18)}${[0, 1, 2].map((i) => cj2Bill('ok' + i, 0, 0, i % 2, 230)).join('')}
      ${cj2Counter('cnt', 540, 640, 360, 170)}`),
    anim(tl, s, K, $) {
      tl.set($('#cnt-n0'), { opacity: 0 }, s.t0).set($('#cnt-n12'), { opacity: 1 }, s.t0).set($('#cnt-okbg'), { opacity: 1 }, s.t0).set($('#cnt-ck'), { opacity: 1 }, s.t0);
      tl.set($('#rb'), { x: 300, y: 880 }, s.t0).to($('#rb'), { x: 540, duration: K('desviados') - s.t0, ease: 'power1.inOut' }, s.t0);
      tl.to($('#gate'), { rotation: 70, svgOrigin: '430 918', duration: 0.2 }, K('desviados'));
      tl.to($('#rb'), { y: 1430, rotation: 50, duration: 0.6, ease: 'power2.in' }, K('desviados') + 0.1);
      tl.to($('#gate'), { rotation: 0, svgOrigin: '430 918', duration: 0.3 }, K('desviados') + 0.8);
      tl.fromTo($('#bin-x'), { scale: 1, transformOrigin: '50% 50%' }, { scale: 1.45, duration: 0.18, yoyo: true, repeat: 3 }, K('rechazo'));
      tl.fromTo($('#bin'), { x: 0 }, { x: 12, duration: 0.05, yoyo: true, repeat: 5 }, K('rechazo'));
      cj2Run(tl, $('#belt-dash'), K('rechazo') + 0.5, s.t1);
      for (let i = 0; i < 3; i++) tl.set($('#ok' + i), { x: -200, y: 880 }, s.t0).to($('#ok' + i), { x: 1300, duration: 3.0, ease: 'none' }, K('rechazo') + 0.5 + i * 0.7);
    },
  },
  // 11. golden street: the bundle comes out of the slot and Leo takes it
  next: {
    bg: '#ffb46b', ink: F2.night,
    html: () => svg(`${cj2Street(true)}<rect id="dark" width="1080" height="1920" fill="${CJ2.inside}"/><g id="cam">${cj2Atm('atm', 680, 1560, 1.05)}${cj2Leo('leo', 300, 1560, 1.05)}</g><rect id="dark2" width="1080" height="1920" fill="${CJ2.inside}"/>`),
    anim(tl, s, K, $) {
      tl.set($('#dark'), { opacity: 0 }, s.t0);
      tl.to($('#dark2'), { opacity: 0, duration: 0.5 }, s.t0);
      tl.fromTo($('#cam'), { scale: 1.6, svgOrigin: '680 1300' }, { scale: 1, duration: 1.4, ease: 'power2.out' }, s.t0);
      tl.set($('#atm-idle'), { opacity: 0 }, s.t0).set($('#atm-ok'), { opacity: 1 }, s.t0);
      tl.fromTo($('#atm-led'), { opacity: 0.35 }, { opacity: 1, duration: 0.25, yoyo: true, repeat: 5 }, s.t0);
      cj2Face(tl, $, 'leo', 'smile', s.t0);
      tl.fromTo($('#atm-cash'), { opacity: 0, y: -30 }, { opacity: 1, y: 10, duration: 0.4, ease: 'power2.out' }, K('retires') - 0.2);
      tl.to($('#leo-arm'), { rotation: -95, transformOrigin: '50% 8%', duration: 0.4, ease: 'power2.inOut' }, K('retires') + 0.3);
      tl.set($('#atm-cash'), { opacity: 0 }, K('retires') + 0.7).set($('#leo-cash'), { opacity: 1 }, K('retires') + 0.7);
      tl.to($('#leo-arm'), { rotation: -30, transformOrigin: '50% 8%', duration: 0.4, ease: 'power2.inOut' }, K('retires') + 0.75);
      cj2Face(tl, $, 'leo', 'grin', K('retires') + 0.75);
    },
  },
  // 12. x-ray of the whole system behind the slot; Leo raises the cash
  system: {
    bg: '#ffb46b', ink: F2.night,
    html: () => svg(`${cj2Street(true)}<g id="cam">${cj2Atm('atm', 640, 1560, 1.2, cj2Mini())}${cj2Leo('leo', 240, 1560, 0.95, true)}</g>
      ${[[200, 780, 40], [880, 720, 34], [940, 1080, 44], [140, 1120, 30], [560, 680, 30]].map(([x, y, r], i) => cj2Star('sp' + i, x, y, r, i % 2 ? '#fff' : F2.yellow)).join('')}`),
    anim(tl, s, K, $) {
      tl.fromTo($('#cam'), { scale: 1.08, svgOrigin: '540 1500' }, { scale: 0.96, duration: s.t1 - s.t0, ease: 'none' }, s.t0);
      tl.set($('#atm-idle'), { opacity: 0 }, s.t0).set($('#atm-ok'), { opacity: 1 }, s.t0);
      cj2Face(tl, $, 'leo', 'grin', s.t0);
      tl.set($('#leo-arm'), { rotation: -30, transformOrigin: '50% 8%' }, s.t0);
      tl.fromTo($('#atm-xray'), { opacity: 0, scaleY: 0, svgOrigin: '0 -105' }, { opacity: 1, scaleY: 1, duration: 0.5, ease: 'back.out(1.6)' }, K('sistema') - 0.3);
      tl.to($('#leo-arm'), { rotation: -160, transformOrigin: '50% 8%', duration: 0.45, ease: 'back.out(1.5)' }, K('sistema'));
      tl.to($('#leo'), { y: -30, duration: 0.3, yoyo: true, repeat: 3, ease: 'sine.inOut' }, K('exactamente'));
      for (let i = 0; i < 5; i++) { f2Pop(tl, $('#sp' + i), K('exactamente') - 0.05 + i * 0.07, 0.4); tl.to($('#sp' + i), { rotation: 90, transformOrigin: '50% 50%', duration: 1.2, ease: 'none' }, K('exactamente') + 0.4); }
    },
  },
});
