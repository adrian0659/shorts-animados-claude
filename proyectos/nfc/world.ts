// =====================================================================
//  World of "nfc" (flat 2D): every piece is a function that returns SVG with ids for its states.
//  Prefix nf. All poses are set on the timeline (no randomness, no clocks).
// =====================================================================
const NF = {
  teal: '#2aa198', tealD: '#1f7f78', navy: '#34405a', skin: '#f2c29b', skinD: '#dba57c', hair: '#3a2618',
  atm: '#dfe5ee', atmD: '#b9c3d1', blue: '#2f6fd6', blueD: '#2556ad', dark: '#1b1d24', key: '#f4f6f9',
  stone: '#efe3cf', stoneD: '#d9c8ac', gold: '#ffc83d', goldD: '#e0a526', inside: '#1c2945', panel: '#243556', metal: '#3a4a6e', metalD: '#2b3854',
  belt: '#2b2f36', beltL: '#40464f', red: '#ff5a5f', redD: '#d8434b', green: '#3ccf91', greenD: '#24a872',
};
const NF_DEN = ['#3ccf91', '#4c7dff', '#8b6cff', '#ff8a3d'];
const NF_DEND = ['#24a872', '#2f55c9', '#6a4fd6', '#e06b22'];
const nfCheck = (x: number, y: number, r: number, c = '#fff') =>
  `<path d="M${x - r * 0.55} ${y + r * 0.02} L${x - r * 0.12} ${y + r * 0.45} L${x + r * 0.6} ${y - r * 0.45}" stroke="${c}" stroke-width="${r * 0.28}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`;
/** a bill centred at (x, y): w wide; colour i = denomination */
function nfBill(id: string, x: number, y: number, i: number, w = 220, rot = 0) {
  const h = w * 0.48, c = NF_DEN[i], d = NF_DEND[i];
  let dots = ''; for (let k = 0; k <= i; k++) dots += `<circle cx="${-w * 0.36 + k * w * 0.07}" cy="${-h * 0.3}" r="${w * 0.025}" fill="#fff" opacity="0.9"/>`;
  return `<g id="${id}"><g transform="translate(${x} ${y}) rotate(${rot})"><rect x="${-w / 2}" y="${-h / 2 + w * 0.035}" width="${w}" height="${h}" rx="${w * 0.06}" fill="${d}"/>
    <rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="${w * 0.06}" fill="${c}"/>
    <rect x="${-w * 0.42}" y="${-h * 0.38}" width="${w * 0.84}" height="${h * 0.76}" rx="${w * 0.04}" fill="none" stroke="#fff" stroke-opacity="0.65" stroke-width="${w * 0.025}"/>
    <ellipse cx="0" cy="0" rx="${w * 0.14}" ry="${h * 0.3}" fill="#fff" opacity="0.85"/><ellipse cx="0" cy="0" rx="${w * 0.08}" ry="${h * 0.18}" fill="${c}"/>${dots}</g></g>`;
}
/** Leo, original character: feet at (x, y), ~560 px tall at s = 1. Arm `${id}-arm` turns at the shoulder; faces `${id}-m-*`. */
function nfLeo(id: string, x: number, y: number, s = 1, cash = false) {
  return `<g id="${id}"><g transform="translate(${x} ${y}) scale(${s})">
    <ellipse cx="0" cy="4" rx="110" ry="18" fill="#000" opacity="0.12"/>
    <rect x="-44" y="-190" width="36" height="180" rx="16" fill="${NF.navy}"/><rect x="8" y="-190" width="36" height="180" rx="16" fill="${NF.navy}"/>
    <rect x="-56" y="-22" width="52" height="26" rx="13" fill="#fff"/><rect x="4" y="-22" width="52" height="26" rx="13" fill="#fff"/>
    <rect x="-80" y="-400" width="160" height="240" rx="56" fill="${NF.teal}"/><rect x="20" y="-400" width="60" height="240" rx="30" fill="${NF.tealD}" opacity="0.6"/>
    <rect x="-46" y="-250" width="92" height="50" rx="20" fill="${NF.tealD}"/>
    <g id="${id}-armL"><rect x="-112" y="-385" width="38" height="170" rx="19" fill="${NF.tealD}" transform="rotate(8 -93 -385)"/><circle cx="-112" cy="-208" r="22" fill="${NF.skin}"/></g>
    <g id="${id}-arm"><g transform="translate(92 -380)"><rect x="-19" y="0" width="38" height="170" rx="19" fill="${NF.teal}"/><circle cx="0" cy="176" r="22" fill="${NF.skin}"/>
      <g id="${id}-cash" opacity="${cash ? 1 : 0}">${nfBill(id + '-c1', 10, 200, 0, 120, 70)}${nfBill(id + '-c2', -6, 196, 0, 120, 82)}</g></g></g>
    <rect x="-24" y="-430" width="48" height="40" rx="14" fill="${NF.skinD}"/>
    <circle cx="-74" cy="-488" r="18" fill="${NF.skinD}"/><circle cx="74" cy="-488" r="18" fill="${NF.skinD}"/>
    <circle cx="0" cy="-492" r="80" fill="${NF.skin}"/>
    <path d="M-82 -500 Q-80 -596 0 -594 Q84 -596 82 -500 Q60 -548 20 -548 Q-10 -530 -40 -546 Q-70 -540 -82 -500Z" fill="${NF.hair}"/>
    <g id="${id}-eyes"><ellipse cx="-28" cy="-494" rx="9" ry="13" fill="${NF.dark}"/><ellipse cx="28" cy="-494" rx="9" ry="13" fill="${NF.dark}"/></g>
    <circle cx="-48" cy="-462" r="12" fill="#ff8f8f" opacity="0.35"/><circle cx="48" cy="-462" r="12" fill="#ff8f8f" opacity="0.35"/>
    <path id="${id}-m-flat" d="M-16 -452 L16 -452" stroke="${NF.dark}" stroke-width="6" stroke-linecap="round"/>
    <ellipse id="${id}-m-o" cx="0" cy="-450" rx="11" ry="14" fill="${NF.dark}" opacity="0"/>
    <path id="${id}-m-smile" d="M-22 -458 Q0 -436 22 -458" stroke="${NF.dark}" stroke-width="6" fill="none" stroke-linecap="round" opacity="0"/>
    <path id="${id}-m-grin" d="M-28 -460 Q0 -460 28 -460 Q24 -426 0 -424 Q-24 -426 -28 -460Z" fill="${NF.dark}" opacity="0"/>
  </g></g>`;
}
/** switch Leo's face at time t */
function nfFace(tl: gsap.core.Timeline, $: (s: string) => string, id: string, face: 'flat' | 'o' | 'smile' | 'grin', t: number) {
  for (const f of ['flat', 'o', 'smile', 'grin']) tl.set($(`#${id}-m-${f}`), { opacity: f === face ? 1 : 0 }, t);
}
/** the ATM: feet at (x, y), 330 x 690 px at s = 1. States: screens `${id}-idle|-dot0..2|-ok`, `${id}-led`, `${id}-cash`, `${id}-xray` */
function nfAtm(id: string, x: number, y: number, s = 1, xray = '') {
  let keys = ''; for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) keys += `<rect x="${-62 + c * 44}" y="${-358 + r * 24}" width="36" height="17" rx="5" fill="${NF.key}"/>`;
  return `<g id="${id}"><g transform="translate(${x} ${y}) scale(${s})">
    <ellipse cx="0" cy="4" rx="190" ry="20" fill="#000" opacity="0.12"/>
    <rect x="-150" y="-600" width="300" height="600" rx="18" fill="${NF.atm}"/><rect x="110" y="-600" width="40" height="600" rx="12" fill="${NF.atmD}"/>
    <rect x="-166" y="-690" width="332" height="100" rx="20" fill="${NF.blue}"/><rect x="-166" y="-612" width="332" height="22" fill="${NF.blueD}"/>
    ${nfBill(id + '-logo', 0, -645, 0, 100)}
    <rect x="-118" y="-560" width="236" height="160" rx="14" fill="${NF.dark}"/>
    <rect id="${id}-scr" x="-104" y="-546" width="208" height="132" rx="8" fill="${NF.blue}"/>
    <g id="${id}-idle">${nfBill(id + '-ib', 0, -480, 0, 110)}</g>
    <g id="${id}-wait" opacity="0">${[0, 1, 2].map((k) => `<circle id="${id}-dot${k}" cx="${-50 + k * 50}" cy="-480" r="15" fill="#fff" opacity="0.35"/>`).join('')}</g>
    <g id="${id}-ok" opacity="0"><rect x="-104" y="-546" width="208" height="132" rx="8" fill="${NF.green}"/><circle cx="0" cy="-480" r="46" fill="#fff" opacity="0.2"/>${nfCheck(0, -480, 44)}</g>
    <rect x="-84" y="-372" width="168" height="96" rx="12" fill="${NF.atmD}"/>${keys}
    <rect x="70" y="-300" width="50" height="10" rx="5" fill="${NF.dark}"/>
    <g id="${id}-cash" opacity="0">${nfBill(id + '-k1', -10, -212, 0, 150, -4)}${nfBill(id + '-k2', 10, -206, 0, 150, 3)}</g>
    <rect x="-100" y="-252" width="200" height="22" rx="8" fill="${NF.dark}"/>
    <rect id="${id}-led" x="-100" y="-224" width="200" height="8" rx="4" fill="${NF.green}" opacity="0.35"/>
    <g id="${id}-xray" opacity="0"><rect x="-118" y="-190" width="236" height="170" rx="16" fill="${NF.inside}"/>${xray}</g>
  </g></g>`;
}
/** gear (for the x-ray): centred at (x, y) */
function nfGear(id: string, x: number, y: number, r: number, c: string) {
  let teeth = ''; for (let i = 0; i < 8; i++) teeth += `<rect x="${-r * 0.18}" y="${-r * 1.25}" width="${r * 0.36}" height="${r * 0.5}" rx="${r * 0.08}" fill="${c}" transform="rotate(${i * 45})"/>`;
  return `<g id="${id}"><g transform="translate(${x} ${y})"><g class="spin">${teeth}<circle r="${r}" fill="${c}"/><circle r="${r * 0.38}" fill="${NF.inside}"/></g></g></g>`;
}
/** the bank: feet at (x, y), ~420 x 560 at s = 1; check `${id}-ok` */
function nfBank(id: string, x: number, y: number, s = 1) {
  let cols = ''; for (let i = 0; i < 4; i++) cols += `<rect x="${-150 + i * 88}" y="-330" width="40" height="300" rx="8" fill="#fff8ea"/><rect x="${-126 + i * 88}" y="-330" width="16" height="300" fill="${NF.stoneD}" opacity="0.6"/>`;
  return `<g id="${id}"><g transform="translate(${x} ${y}) scale(${s})">
    <ellipse cx="0" cy="4" rx="240" ry="22" fill="#000" opacity="0.12"/>
    <rect x="-200" y="-360" width="400" height="360" fill="${NF.stone}"/><rect x="-220" y="-40" width="440" height="40" rx="6" fill="${NF.stoneD}"/>
    ${cols}<rect x="-220" y="-392" width="440" height="40" rx="6" fill="${NF.stoneD}"/>
    <path d="M-230 -392 L0 -540 L230 -392Z" fill="${NF.stone}"/><path d="M-230 -392 L0 -540 L0 -392Z" fill="${NF.stoneD}" opacity="0.35"/>
    <circle cx="0" cy="-448" r="44" fill="${NF.gold}"/><circle cx="0" cy="-448" r="32" fill="none" stroke="${NF.goldD}" stroke-width="7"/>
    <text x="0" y="-432" font-size="46" font-weight="900" text-anchor="middle" fill="${NF.goldD}" font-family="Arial">$</text>
    <g id="${id}-ok" opacity="0"><circle cx="150" cy="-520" r="64" fill="${NF.green}"/>${nfCheck(150, -520, 56)}</g>
  </g></g>`;
}
/** a cassette with its stack of bills (colour i), centred at x, bottom at y, w wide */
function nfCassette(id: string, x: number, y: number, i: number, w = 190) {
  const h = w * 1.05; let edges = '';
  for (let k = 0; k < 7; k++) edges += `<rect x="${-w * 0.38}" y="${-h * 0.92 + k * h * 0.08}" width="${w * 0.76}" height="${h * 0.05}" rx="4" fill="${k % 2 ? NF_DEND[i] : NF_DEN[i]}"/>`;
  return `<g id="${id}"><g transform="translate(${x} ${y})">
    <rect x="${-w / 2}" y="${-h}" width="${w}" height="${h}" rx="${w * 0.08}" fill="${NF.metal}"/>${edges}
    <rect x="${-w / 2}" y="${-h * 0.36}" width="${w}" height="${h * 0.36}" rx="${w * 0.08}" fill="${NF.metalD}"/>
    ${nfBill(id + '-lab', 0, -h * 0.18, i, w * 0.5)}</g></g>`;
}
/** a belt from x0 to x1 at y (top); its stripes `${id}-dash` scroll with nfRun */
function nfBelt(id: string, x0: number, x1: number, y: number) {
  let dash = ''; for (let x = x0 - 120; x < x1 + 60; x += 60) dash += `<rect x="${x}" y="${y + 6}" width="22" height="22" rx="4" fill="${NF.beltL}"/>`;
  return `<g id="${id}"><defs><clipPath id="${id}-clip"><rect x="${x0}" y="${y}" width="${x1 - x0}" height="34" rx="17"/></clipPath></defs>
    <rect x="${x0 + 30}" y="${y + 30}" width="24" height="${1700 - y}" fill="${NF.metalD}"/><rect x="${x1 - 54}" y="${y + 30}" width="24" height="${1700 - y}" fill="${NF.metalD}"/>
    <rect x="${x0}" y="${y}" width="${x1 - x0}" height="34" rx="17" fill="${NF.belt}"/><g clip-path="url(#${id}-clip)"><g id="${id}-dash">${dash}</g></g></g>`;
}
const nfRun = (tl: gsap.core.Timeline, sel: string, t0: number, t1: number, speed = 400) =>
  tl.fromTo(sel, { x: 0 }, { x: 60, duration: 60 / speed, ease: 'none', repeat: Math.max(0, Math.ceil((t1 - t0) * speed / 60) - 1) }, t0);
/** the sensor arch over a belt: centred at x, belt top at y; light `${id}-g` / `${id}-r`, beam `${id}-beam` */
function nfSensor(id: string, x: number, y: number, s = 1) {
  return `<g id="${id}"><g transform="translate(${x} ${y}) scale(${s})">
    <path id="${id}-beam" d="M-34 -176 L34 -176 L70 0 L-70 0Z" fill="${NF.green}" opacity="0.28"/>
    <rect x="-130" y="-220" width="34" height="260" rx="10" fill="#6d80aa"/><rect x="96" y="-220" width="34" height="260" rx="10" fill="#6d80aa"/>
    <rect x="-140" y="-236" width="280" height="62" rx="16" fill="#7f92bd"/>
    <rect id="${id}-g" x="-90" y="-190" width="180" height="16" rx="8" fill="${NF.green}"/>
    <rect id="${id}-r" x="-90" y="-190" width="180" height="16" rx="8" fill="${NF.red}" opacity="0"/>
  </g></g>`;
}
/** turn the sensor red (blinking) from t for d seconds */
function nfAlarm(tl: gsap.core.Timeline, $: (s: string) => string, id: string, t: number, d: number) {
  const n = Math.max(1, Math.round(d / 0.25));
  tl.set($(`#${id}-beam`), { fill: NF.red }, t).set($(`#${id}-beam`), { fill: NF.green }, t + d);
  for (let i = 0; i < n; i++) tl.set($(`#${id}-r`), { opacity: i % 2 ? 0.45 : 1 }, t + i * 0.25);
  tl.set($(`#${id}-r`), { opacity: 0 }, t + d);
}
/** the counter screen: centred at (x, y); numbers `${id}-n0..12`, `${id}-okbg`, `${id}-ck`, `${id}-err` */
function nfCounter(id: string, x: number, y: number, w = 440, h = 230) {
  let nums = ''; for (let k = 0; k <= 12; k++) nums += `<text id="${id}-n${k}" x="${w * 0.12}" y="${h * 0.2}" font-size="${h * 0.56}" font-weight="900" fill="#fff" text-anchor="middle" font-family="Arial" opacity="${k ? 0 : 1}">${k}</text>`;
  return `<g id="${id}"><g transform="translate(${x} ${y})">
    <rect x="${-w / 2 - 16}" y="${-h / 2 - 16}" width="${w + 32}" height="${h + 32}" rx="26" fill="${NF.dark}"/>
    <rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="16" fill="#18243d"/>
    <rect id="${id}-okbg" x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="16" fill="${NF.greenD}" opacity="0"/>
    <rect id="${id}-errbg" x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="16" fill="${NF.redD}" opacity="0"/>
    ${nfBill(id + '-ic', -w * 0.3, 0, 0, w * 0.26)}${nums}
    <g id="${id}-ck" opacity="0">${nfCheck(w * 0.36, 0, h * 0.22)}</g>
    <text id="${id}-err" x="0" y="${h * 0.24}" font-size="${h * 0.7}" font-weight="900" fill="#fff" text-anchor="middle" font-family="Arial" opacity="0">!</text>
  </g></g>`;
}
/** count from 0 to n between t0 and t1 */
function nfCount(tl: gsap.core.Timeline, $: (s: string) => string, id: string, n: number, t0: number, t1: number) {
  for (let k = 1; k <= n; k++) { const t = t0 + (k - 1) * (t1 - t0) / n; tl.set($(`#${id}-n${k - 1}`), { opacity: 0 }, t).set($(`#${id}-n${k}`), { opacity: 1 }, t); }
}
/** the red reject bin: centred at x, top at y; X `${id}-x` */
function nfBin(id: string, x: number, y: number, w = 300) {
  return `<g id="${id}"><g transform="translate(${x} ${y})">
    <path d="M${-w / 2} 0 L${w / 2} 0 L${w * 0.42} ${w * 0.8} L${-w * 0.42} ${w * 0.8}Z" fill="${NF.red}"/>
    <path d="M${w * 0.15} 0 L${w / 2} 0 L${w * 0.42} ${w * 0.8} L${w * 0.15} ${w * 0.8}Z" fill="${NF.redD}"/>
    <rect x="${-w / 2 - 12}" y="-14" width="${w + 24}" height="28" rx="12" fill="${NF.redD}"/>
    <g id="${id}-x"><g transform="translate(0 ${w * 0.45})"><circle r="${w * 0.2}" fill="#fff"/>
      <path d="M${-w * 0.09} ${-w * 0.09} L${w * 0.09} ${w * 0.09} M${w * 0.09} ${-w * 0.09} L${-w * 0.09} ${w * 0.09}" stroke="${NF.red}" stroke-width="${w * 0.06}" stroke-linecap="round"/></g></g>
  </g></g>`;
}
/** backgrounds: the street (day or golden) and the inside of the machine */
function nfStreet(golden = false) {
  const sky = golden ? '#ffb46b' : F2.sky, skyD = golden ? '#ff8a65' : F2.skyD, far = golden ? '#c8746a' : '#8fc3ea', far2 = golden ? '#a95f66' : '#7ab0dc';
  return `<rect width="1080" height="1920" fill="${sky}"/><rect width="1080" height="760" fill="${skyD}" opacity="0.35"/>
    ${golden ? `<circle cx="800" cy="760" r="120" fill="#ffe08a"/><circle cx="800" cy="760" r="160" fill="#ffe08a" opacity="0.3"/>` : f2Cloud('cl1', 250, 720, 0.8) + f2Cloud('cl2', 820, 640, 0.6)}
    <g id="far">${[[-20, 820, 220], [190, 900, 170], [350, 780, 200], [560, 860, 190], [760, 800, 210], [960, 880, 180]].map(([x, y, w]) => `<rect x="${x}" y="${y}" width="${w}" height="${1500 - y}" fill="${far}"/>${[0, 1, 2].map((k) => `<rect x="${x + 30 + k * (w - 60) / 3}" y="${y + 40}" width="${(w - 60) / 3 - 20}" height="40" rx="6" fill="${far2}"/>`).join('')}`).join('')}</g>
    <rect x="0" y="1480" width="1080" height="440" fill="${golden ? '#e7b48f' : '#e3d5c0'}"/><rect x="0" y="1480" width="1080" height="18" fill="${golden ? '#c98d6c' : '#cbb89d'}"/>
    ${[0, 1, 2, 3, 4, 5].map((k) => `<rect x="${k * 200 - 20}" y="1560" width="8" height="360" fill="${golden ? '#c98d6c' : '#cbb89d'}" opacity="0.6"/>`).join('')}`;
}
function nfInside() {
  let rivets = ''; for (let y = 640; y < 1900; y += 220) for (let x = 60; x < 1080; x += 240) rivets += `<circle cx="${x}" cy="${y}" r="7" fill="${NF.metalD}"/>`;
  return `<rect width="1080" height="1920" fill="${NF.inside}"/>${[0, 1, 2, 3].map((k) => `<rect x="${30 + k * 260}" y="600" width="240" height="1300" rx="20" fill="${NF.panel}"/>`).join('')}${rivets}`;
}
/** sparkle star at (x, y) */
function nfStar(id: string, x: number, y: number, r: number, c = F2.yellow) {
  return `<g id="${id}"><path transform="translate(${x} ${y})" d="M0 ${-r} Q${r * 0.18} ${-r * 0.18} ${r} 0 Q${r * 0.18} ${r * 0.18} 0 ${r} Q${-r * 0.18} ${r * 0.18} ${-r} 0 Q${-r * 0.18} ${-r * 0.18} 0 ${-r}Z" fill="${c}"/></g>`;
}
/** the x-ray contents of the ATM: a tiny machine (cassettes, belt, sensor, counter) */
const nfMini = () => `${[0, 1, 2, 3].map((i) => `<rect x="${-100 + i * 52}" y="-80" width="40" height="52" rx="6" fill="${NF_DEN[i]}"/>`).join('')}
  <rect x="-104" y="-130" width="208" height="12" rx="6" fill="${NF.belt}"/><rect x="-14" y="-170" width="28" height="44" rx="6" fill="${NF.green}"/>
  <rect x="-100" y="-182" width="70" height="40" rx="6" fill="${NF.greenD}"/>${nfCheck(-65, -162, 14)}`;

// ---------------- pieces of the NFC video ----------------
/** contactless symbol: 4 arcs opening to the right, centred at (x, y), size r */
const nfWaves = (x: number, y: number, r: number, c = '#fff', w = 0) => [0, 1, 2, 3].map((k) => {
  const R = r * (0.25 + k * 0.25);
  return `<path d="M${x + R * 0.5} ${y - R * 0.87} A ${R} ${R} 0 0 1 ${x + R * 0.5} ${y + R * 0.87}" stroke="${c}" stroke-width="${w || r * 0.12}" fill="none" stroke-linecap="round"/>`;
}).join('');
/** payment terminal: feet at (x, y), ~250 x 430 at s = 1. Screens `${id}-idle|-wait|-dot0..2|-ok|-q`, waves `${id}-w` */
function nfTerminal(id: string, x: number, y: number, s = 1) {
  let keys = ''; for (let r = 0; r < 4; r++) for (let c = 0; c < 3; c++) keys += `<rect x="${-78 + c * 56}" y="${-170 + r * 36}" width="44" height="26" rx="8" fill="${r === 3 ? [NF.red, '#ffc83d', NF.green][c] : '#4a5675'}"/>`;
  return `<g id="${id}"><g transform="translate(${x} ${y}) scale(${s})">
    <ellipse cx="0" cy="4" rx="150" ry="16" fill="#000" opacity="0.14"/>
    <rect x="-125" y="-430" width="250" height="430" rx="40" fill="#2d3550"/><rect x="60" y="-430" width="65" height="430" rx="30" fill="#232a40"/>
    <rect x="-100" y="-400" width="200" height="190" rx="18" fill="${NF.dark}"/>
    <rect x="-88" y="-388" width="176" height="166" rx="12" fill="${NF.blue}"/>
    <g id="${id}-idle">${nfWaves(-40, -305, 70, '#fff')}</g>
    <g id="${id}-wait" opacity="0">${[0, 1, 2].map((k) => `<circle id="${id}-dot${k}" cx="${-44 + k * 44}" cy="-305" r="14" fill="#fff" opacity="0.35"/>`).join('')}</g>
    <g id="${id}-ok" opacity="0"><rect x="-88" y="-388" width="176" height="166" rx="12" fill="${NF.green}"/>${nfCheck(0, -305, 50)}</g>
    <g id="${id}-q" opacity="0"><rect x="-88" y="-388" width="176" height="166" rx="12" fill="#ffc83d"/><text x="0" y="-262" font-size="130" font-weight="900" text-anchor="middle" fill="${NF.dark}" font-family="Arial">?</text></g>
    ${keys}
    <g id="${id}-w" opacity="0">${[0, 1, 2].map((k) => `<circle class="ring" cx="0" cy="-300" r="${140 + k * 70}" fill="none" stroke="#7fd8ff" stroke-width="12" opacity="${0.8 - k * 0.22}"/>`).join('')}</g>
  </g></g>`;
}
/** bank card centred at (x, y), w wide; antenna coil `${id}-coil` (x-ray) */
function nfCard(id: string, x: number, y: number, w = 300, rot = 0, c = '#6a4fd6') {
  const h = w * 0.63;
  return `<g id="${id}"><g transform="translate(${x} ${y}) rotate(${rot})">
    <rect x="${-w / 2}" y="${-h / 2 + w * 0.03}" width="${w}" height="${h}" rx="${w * 0.07}" fill="#000" opacity="0.18"/>
    <rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="${w * 0.07}" fill="${c}"/>
    <path d="M${-w / 2} ${h * 0.1} Q 0 ${-h * 0.25} ${w / 2} ${h * 0.2} L${w / 2} ${h / 2 - w * 0.07} Q${w / 2} ${h / 2} ${w / 2 - w * 0.07} ${h / 2} L${-w / 2 + w * 0.07} ${h / 2} Q${-w / 2} ${h / 2} ${-w / 2} ${h / 2 - w * 0.07}Z" fill="#fff" opacity="0.1"/>
    <rect x="${-w * 0.36}" y="${-h * 0.18}" width="${w * 0.17}" height="${h * 0.28}" rx="${w * 0.025}" fill="#ffc83d"/>
    <path d="M${-w * 0.36} ${-h * 0.04} h${w * 0.17} M${-w * 0.275} ${-h * 0.18} v${h * 0.28}" stroke="#e0a526" stroke-width="${w * 0.012}"/>
    <g opacity="0.9">${nfWaves(w * 0.28, -h * 0.22, w * 0.12, '#fff')}</g>
    ${[0, 1, 2, 3].map((k) => `<rect x="${-w * 0.38 + k * w * 0.2}" y="${h * 0.2}" width="${w * 0.15}" height="${h * 0.07}" rx="${h * 0.035}" fill="#fff" opacity="0.75"/>`).join('')}
    <g id="${id}-coil" opacity="0">${[0, 1, 2].map((k) => `<rect x="${-w * 0.44 + k * w * 0.035}" y="${-h * 0.4 + k * w * 0.035}" width="${w * 0.88 - k * w * 0.07}" height="${h * 0.8 - k * w * 0.07}" rx="${w * 0.05}" fill="none" stroke="#ffe36b" stroke-width="${w * 0.014}"/>`).join('')}</g>
  </g></g>`;
}
/** data packet (a little card with lines), centred */
function nfPacket(id: string, x: number, y: number, c = '#4c7dff', s = 1) {
  return `<g id="${id}"><g transform="translate(${x} ${y}) scale(${s})"><rect x="-44" y="-32" width="88" height="64" rx="14" fill="${c}"/>
    <rect x="-28" y="-14" width="56" height="9" rx="4" fill="#fff" opacity="0.85"/><rect x="-28" y="4" width="36" height="9" rx="4" fill="#fff" opacity="0.85"/></g></g>`;
}
/** padlock centred at (x, y) */
function nfLock(id: string, x: number, y: number, s = 1, c = '#ffc83d') {
  return `<g id="${id}"><g transform="translate(${x} ${y}) scale(${s})"><path d="M-40 -20 V-52 A40 40 0 0 1 40 -52 V-20" stroke="#c9d3ea" stroke-width="18" fill="none"/>
    <rect x="-62" y="-24" width="124" height="100" rx="20" fill="${c}"/><circle cx="0" cy="18" r="14" fill="${NF.dark}"/><rect x="-6" y="18" width="12" height="30" rx="6" fill="${NF.dark}"/></g></g>`;
}
/** envelope (the request) centred */
function nfEnvelope(id: string, x: number, y: number, s = 1, c = '#fff', mark = '') {
  return `<g id="${id}"><g transform="translate(${x} ${y}) scale(${s})"><rect x="-70" y="-46" width="140" height="92" rx="12" fill="${c}"/>
    <path d="M-70 -40 L0 10 L70 -40" stroke="#c9d3ea" stroke-width="8" fill="none" stroke-linejoin="round"/>${mark}</g></g>`;
}
/** network node */
const nfNode = (id: string, x: number, y: number, r = 34) => `<g id="${id}"><circle cx="${x}" cy="${y}" r="${r + 16}" fill="#4c7dff" opacity="0.25"/><circle cx="${x}" cy="${y}" r="${r}" fill="#4c7dff"/><circle cx="${x}" cy="${y}" r="${r * 0.4}" fill="#fff"/></g>`;
/** stopwatch: hand `${id}-hand` turns about the centre */
function nfWatch(id: string, x: number, y: number, r = 220) {
  let ticks = ''; for (let i = 0; i < 12; i++) ticks += `<rect x="-6" y="${-r * 0.88}" width="12" height="${r * 0.12}" rx="6" fill="${NF.dark}" transform="rotate(${i * 30})"/>`;
  return `<g id="${id}"><g transform="translate(${x} ${y})"><rect x="-34" y="${-r - 70}" width="68" height="60" rx="14" fill="#c9d3ea"/><rect x="-60" y="${-r - 96}" width="120" height="40" rx="16" fill="${NF.red}"/>
    <circle r="${r + 26}" fill="${NF.red}"/><circle r="${r}" fill="#fff"/>${ticks}
    <g id="${id}-hand"><rect x="-9" y="${-r * 0.78}" width="18" height="${r * 0.86}" rx="9" fill="${NF.dark}"/></g><circle r="18" fill="${NF.red}"/></g></g>`;
}
/** backgrounds: a shop with a counter; the payment network at night */
function nfShop(golden = false) {
  const wall = golden ? '#ffcf9e' : '#ffe9c7', wall2 = golden ? '#f6b88a' : '#f9dcae';
  let shelves = ''; for (let r = 0; r < 3; r++) { shelves += `<rect x="560" y="${640 + r * 170}" width="440" height="16" rx="8" fill="#b88158"/>`;
    for (let k = 0; k < 5; k++) shelves += `<rect x="${580 + k * 84}" y="${560 + r * 170 + (k % 2) * 20}" width="56" height="${80 - (k % 2) * 20}" rx="10" fill="${['#ff8a3d', '#3ccf91', '#4c7dff', '#ff7eb6', '#ffc83d'][(k + r) % 5]}"/>`; }
  return `<rect width="1080" height="1920" fill="${wall}"/><rect y="1100" width="1080" height="820" fill="${wall2}"/>${shelves}
    <rect x="0" y="1560" width="1080" height="360" fill="${golden ? '#c98d6c' : '#d9b48f'}"/>`;
}
const nfDesk = () => `<rect x="470" y="1250" width="640" height="700" fill="#b88158"/><rect x="450" y="1230" width="680" height="44" rx="14" fill="#8f5f3e"/>`;
function nfNet() {
  let dots = ''; for (let y = 620; y < 1700; y += 90) for (let x = 60; x < 1080; x += 90) dots += `<circle cx="${x}" cy="${y}" r="4" fill="#2a3a66"/>`;
  return `<rect width="1080" height="1920" fill="#14213d"/>${dots}`;
}

// ---------------- world test ----------------
defineVisuals({
  'test-shop': {
    bg: '#ffe9c7', ink: NF.dark,
    html: () => svg(`${nfShop()}${nfDesk()}${nfTerminal('term', 780, 1250, 1)}${nfLeo('leo', 260, 1580, 1)}${nfCard('card', 560, 1000, 260, -12)}`),
    anim(tl, s, K, $) {
      tl.set($('#term-w'), { opacity: 1 }, s.t0 + 0.4).set($('#card-coil'), { opacity: 1 }, s.t0 + 0.4);
      tl.set($('#term-idle'), { opacity: 0 }, s.t0 + 0.4).set($('#term-ok'), { opacity: 1 }, s.t0 + 0.4);
      tl.set($('#term-ok'), { opacity: 0 }, s.t0 + 0.8).set($('#term-q'), { opacity: 1 }, s.t0 + 0.8);
    },
  },
  'test-net': {
    bg: '#14213d',
    html: () => svg(`${nfNet()}${nfBank('bank', 760, 1000, 0.7)}${nfNode('n1', 300, 1200)}${nfNode('n2', 540, 1100)}${nfEnvelope('env', 420, 1300, 1, '#fff', nfCheck(0, 6, 30, NF.green))}
      ${nfPacket('pk', 200, 800)}${nfLock('lk', 400, 820)}${nfWatch('w', 700, 1450, 150)}`),
  },
});
