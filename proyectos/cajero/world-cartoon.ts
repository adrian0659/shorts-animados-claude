// The world of "cajero": a painted street with an ATM, the bank at the end of the street, and the inside of the
// machine as a giant open-top model (placed far away at x + CJ_IX). The whole video is ONE camera rail: cjFrame(t)
// poses everything from the video time t, and every scene (and every world test shot) just calls it.
type CjV = [number, number, number];
const CJ_IX = 200;   // interior offset on x
// moments of the narration (word times from words.json)
const CJ_T = {
  dinero: 3.16, inteligente: 8.08, press: 9.6, banco: 12.14, fondos: 13.4, aprobada: 15.24, dive: 17.0,
  denom: 20.28, recoge: 22.04, mal: 26.04, varios: 27.72, cuenta: 30.04, coincida: 32.0, error: 35.7,
  desviados: 37.14, rechazo: 38.92, exit: 42.8, sistema: 46.58, exact: 48.12,
};
const cjC = (x: number) => Math.min(1, Math.max(0, x));
const cjE = (x: number) => { const u = cjC(x); return u * u * (3 - 2 * u); };
const cjL = (a: number, b: number, u: number) => a + (b - a) * u;
const cjL3 = (a: CjV, b: CjV, u: number): CjV => [cjL(a[0], b[0], u), cjL(a[1], b[1], u), cjL(a[2], b[2], u)];
const cjI = (v: CjV): CjV => [v[0] + CJ_IX, v[1], v[2]];

const CJ_LEO = { jacket: '#2aa198', pants: '#34405a', boots: '#f4f1ea', hat: 'hair', hair: '#3a2618', skin: CT.SKINS[1] };
const CJ_DEN = ['#3fae6a', '#3f7fd6', '#8e5ad0', '#e8913a'];          // the 4 denominations by colour
const CJ_CASX = [-5.4, -1.8, 1.8, 5.4];                                 // cassette centres (interior x)
const CJ_BELT = { y: 2.64, z: 1.2, sensor: 1.5, gate: 3.6, stack: 6.3, v: 3 };

// ---------------- painted textures ----------------
const cjTex = (key: string, w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => CT.paint.ctex('cj-' + key, w, h, (g) => draw(g));
const cjBillIcon = (g: CanvasRenderingContext2D, cx: number, cy: number, w: number, h: number, col: string) => {
  g.fillStyle = col; g.strokeStyle = '#241726'; g.lineWidth = Math.max(3, w * 0.05);
  g.beginPath(); g.roundRect(cx - w / 2, cy - h / 2, w, h, h * 0.12); g.fill(); g.stroke();
  g.strokeStyle = 'rgba(255,255,255,0.7)'; g.lineWidth = Math.max(2, w * 0.025);
  g.strokeRect(cx - w * 0.4, cy - h * 0.34, w * 0.8, h * 0.68);
  g.fillStyle = 'rgba(255,255,255,0.85)'; g.beginPath(); g.arc(cx, cy, h * 0.24, 0, Math.PI * 2); g.fill();
};
const cjBillTex = (i: number) => cjTex('bill' + i, 256, 512, (g) => {   // portrait: the long side runs along the belt's z
  const c = CJ_DEN[i]; g.fillStyle = c; g.fillRect(0, 0, 256, 512);
  g.strokeStyle = 'rgba(255,255,255,0.75)'; g.lineWidth = 10; g.strokeRect(22, 22, 212, 468);
  g.fillStyle = 'rgba(255,255,255,0.8)'; g.beginPath(); g.ellipse(128, 256, 62, 80, 0, 0, Math.PI * 2); g.fill();
  g.fillStyle = c; g.beginPath(); g.ellipse(128, 256, 40, 56, 0, 0, Math.PI * 2); g.fill();
  for (let k = 0; k <= i; k++) { g.fillStyle = 'rgba(255,255,255,0.9)'; g.beginPath(); g.arc(70 + k * 38, 70, 13, 0, Math.PI * 2); g.fill(); g.beginPath(); g.arc(186 - k * 38, 442, 13, 0, Math.PI * 2); g.fill(); }
});
const cjCheck = (g: CanvasRenderingContext2D, cx: number, cy: number, r: number, col = '#ffffff') => {
  g.strokeStyle = col; g.lineWidth = r * 0.28; g.lineCap = 'round'; g.lineJoin = 'round';
  g.beginPath(); g.moveTo(cx - r * 0.55, cy + r * 0.02); g.lineTo(cx - r * 0.12, cy + r * 0.45); g.lineTo(cx + r * 0.6, cy - r * 0.45); g.stroke();
};
/** the ATM screen: idle (a bill), wait (dots, frame k), ok (check), cash (bills coming out) */
const cjScreenTex = (s: string, k = 0) => cjTex('scr-' + s + k, 512, 256, (g) => {
  const bg = s === 'ok' || s === 'cash' ? '#2fb36a' : '#2f6fd6';
  const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, bg); gr.addColorStop(1, '#16305e'); g.fillStyle = gr; g.fillRect(0, 0, 512, 256);
  if (s === 'idle') { cjBillIcon(g, 256, 128, 200, 110, '#7fd39b'); }
  if (s === 'wait') for (let i = 0; i < 3; i++) { g.fillStyle = i === k ? '#ffffff' : 'rgba(255,255,255,0.35)'; g.beginPath(); g.arc(186 + i * 70, 128, 24, 0, Math.PI * 2); g.fill(); }
  if (s === 'ok') { g.fillStyle = 'rgba(255,255,255,0.18)'; g.beginPath(); g.arc(256, 128, 92, 0, Math.PI * 2); g.fill(); cjCheck(g, 256, 128, 90); }
  if (s === 'cash') { cjBillIcon(g, 220, 140, 170, 95, '#7fd39b'); cjBillIcon(g, 290, 112, 170, 95, '#9be3b2'); }
});
/** the counter on the interior's back wall: a number, the match check, or the error mark */
const cjCountTex = (n: number, s: string) => cjTex(`cnt-${n}-${s}`, 512, 256, (g) => {
  g.fillStyle = s === 'ok' ? '#1f8a52' : s === 'err' ? '#b8323a' : '#18243d'; g.fillRect(0, 0, 512, 256);
  g.strokeStyle = 'rgba(255,255,255,0.25)'; g.lineWidth = 8; g.strokeRect(14, 14, 484, 228);
  g.fillStyle = '#ffffff'; g.textAlign = 'center'; g.textBaseline = 'middle';
  if (s === 'err') { g.font = 'bold 190px sans-serif'; g.fillText('!', 256, 136); return; }
  cjBillIcon(g, 110, 128, 120, 70, '#7fd39b');
  g.font = 'bold 150px sans-serif'; g.fillText(String(n), s === 'ok' ? 280 : 320, 136);
  if (s === 'ok') cjCheck(g, 432, 128, 60);
});
const cjSignTex = () => cjTex('sign', 512, 256, (g) => {
  g.fillStyle = '#2f6fd6'; g.fillRect(0, 0, 512, 256);
  cjBillIcon(g, 256, 128, 230, 130, '#7fd39b');
});
const cjCoinTex = () => cjTex('coin', 512, 512, (g) => {
  g.fillStyle = '#f2c14e'; g.strokeStyle = '#241726'; g.lineWidth = 18; g.beginPath(); g.arc(256, 256, 230, 0, Math.PI * 2); g.fill(); g.stroke();
  g.strokeStyle = '#c8952c'; g.lineWidth = 14; g.beginPath(); g.arc(256, 256, 175, 0, Math.PI * 2); g.stroke();
  g.fillStyle = '#c8952c'; g.font = 'bold 230px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('$', 256, 266);
});
const cjBeltTex = () => cjTex('belt', 128, 128, (g) => {
  g.fillStyle = '#2b2f36'; g.fillRect(0, 0, 128, 128); g.fillStyle = '#3a404a'; for (let i = 0; i < 4; i++) g.fillRect(i * 32, 0, 12, 128);
});
const cjXTex = () => cjTex('xmark', 256, 256, (g) => {
  g.fillStyle = '#e0414a'; g.strokeStyle = '#241726'; g.lineWidth = 12; g.beginPath(); g.arc(128, 128, 110, 0, Math.PI * 2); g.fill(); g.stroke();
  g.strokeStyle = '#fff'; g.lineWidth = 26; g.lineCap = 'round'; g.beginPath(); g.moveTo(80, 80); g.lineTo(176, 176); g.moveTo(176, 80); g.lineTo(80, 176); g.stroke();
});

// ---------------- the world ----------------
interface CjMeshes {
  screen: THREE.Mesh; scr: Record<string, THREE.MeshBasicMaterial>; led: THREE.Mesh; bundle: THREE.Mesh;
  bills: THREE.Mesh[]; billMats: THREE.Material[][]; rollers: THREE.Mesh[]; flap: THREE.Group; sensorLight: THREE.Mesh; beam: THREE.Mesh;
  counter: THREE.Mesh; beltMat: THREE.MeshLambertMaterial; binX: THREE.Mesh;
}
const CJ: { st?: ReturnType<typeof CT.stage>; m?: CjMeshes } = {};
const cjBasic = (map: THREE.Texture) => new THREE.MeshBasicMaterial({ map, toneMapped: false });
const cjPlane = (w: number, h: number, mat: THREE.Material, at: CjV, rotY = 0, rotX = 0) => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); m.position.set(...at); m.rotation.set(rotX, rotY, 0); return m;
};
const cjBox = (mat: THREE.Material | THREE.Material[], min: CjV, max: CjV) => {
  const m = new THREE.Mesh(new THREE.BoxGeometry(max[0] - min[0], max[1] - min[1], max[2] - min[2]), mat);
  m.position.set((min[0] + max[0]) / 2, (min[1] + max[1]) / 2, (min[2] + max[2]) / 2); m.castShadow = true; m.receiveShadow = true; return m;
};

const cjInit = (w: World) => {
  if (CJ.st) return CJ.st;
  const st = CJ.st = CT.stage(w, { light: 'day' });
  // ---- outside: street ----
  CT.ground(st, { kind: 'grass', size: 400, tile: 8 });
  const road = new THREE.Mesh(new THREE.PlaneGeometry(140, 7).rotateX(-Math.PI / 2), CT.mat('cj-road', { map: CT.paint.rep(CT.paint.cobbleHD(), 46, 2.3) }));
  road.position.set(-20, 0.01, 6.5); road.receiveShadow = true; st.add(road);
  const walk = new THREE.Mesh(new THREE.PlaneGeometry(140, 3.2).rotateX(-Math.PI / 2), CT.mat('cj-walk', { map: CT.paint.rep(CT.paint.stoneHD(), 40, 1) }));
  walk.position.set(-20, 0.012, 1.4); walk.receiveShadow = true; st.add(walk);
  const b = CT.batch();
  const stoneM = CT.mat('cj-bankwall', { map: CT.paint.rep(CT.paint.stoneHD('cjstone', ['#e9dcc6', '#e2d3bb', '#efe3cf', '#dccdb4']), 3, 3) });
  const trim = CT.mat('cj-trim', '#efe3c8');
  // the ATM's building (front at z = 0)
  CT.box(b, stoneM, [-4.5, 0, -7], [4.5, 6.6, 0], 2);
  CT.box(b, trim, [-4.7, 6.4, -7.2], [4.7, 6.9, 0.25]);
  CT.box(b, trim, [-4.6, 0, -7.1], [4.6, 0.4, 0.1]);
  CT.box(b, CT.mat('cj-blue', '#2f6fd6'), [-2.2, 3.3, 0], [2.2, 4.1, 0.15]);     // blue bank band
  // houses on the same side and across the street
  CT.house(b, -10.5, -3.5, { yaw: 0, w: 8, d: 7, h: 8.4, style: 1 });
  CT.house(b, -19.5, -3.5, { yaw: 0, w: 8, d: 7, h: 7, style: 2 });
  CT.house(b, 10, -3.5, { yaw: 0, w: 8, d: 7, h: 9.8, style: 3 });
  CT.house(b, 19, -3.5, { yaw: 0, w: 8, d: 7, h: 7, style: 0 });
  [-14, -4, 6, 16].forEach((x, i) => CT.house(b, x, 16, { yaw: Math.PI, w: 8, d: 7, h: [8.4, 7, 9.8, 8.4][i], style: i + 4 }));
  [-6.2, -15, 24, -24].forEach((x, i) => CT.tree(b, x, 2.3, { kind: i % 2 ? 'round' : 'fat', h: 4.6 + (i % 3) * 0.6, seed: i + 3 }));
  // the bank at the end of the street: tall stone hall with columns
  CT.box(b, stoneM, [-47, 0, -9], [-34.5, 12, 11], 2);                  // facing +x, down the street
  CT.box(b, trim, [-47.4, 11.6, -9.4], [-33.6, 12.6, 11.4]);
  CT.box(b, trim, [-35, 0, -9.2], [-32.8, 0.6, 11.2]);
  for (let i = 0; i < 6; i++) { const z = -7 + i * 3.4; CT.box(b, trim, [-34.1, 0.6, z - 0.4], [-33.3, 11.6, z + 0.4]); }
  CT.build(b, st);
  st.add(cjPlane(4.2, 4.2, cjBasic(cjCoinTex()), [-33.0, 8.4, 1.7], Math.PI / 2));
  st.add(cjPlane(1.7, 0.85, cjBasic(cjSignTex()), [0, 3.7, 0.16]));
  // ---- the ATM (x 0, front at z 0.45) ----
  const atmM = CT.mat('cj-atm', '#d6dce4'), dark = CT.mat('cj-dark', '#1b1d24'), blue = CT.mat('cj-blue', '#2f6fd6');
  st.add(cjBox(atmM, [-0.68, 0, -0.05], [0.68, 2.35, 0.45]));
  st.add(cjBox(blue, [-0.72, 2.35, -0.05], [0.72, 2.75, 0.52]));
  st.add(cjBox(dark, [-0.5, 1.5, 0.42], [0.5, 2.1, 0.47]));                          // screen bezel
  st.add(cjBox(CT.mat('cj-keys', '#9aa4b2'), [-0.32, 1.18, 0.45], [0.32, 1.42, 0.66]));   // keypad shelf
  for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) st.add(cjBox(CT.mat('cj-key', '#f2f4f7'), [-0.22 + c * 0.16, 1.425, 0.49 + r * 0.055], [-0.12 + c * 0.16, 1.45, 0.53 + r * 0.055]));
  st.add(cjBox(dark, [-0.38, 0.94, 0.44], [0.38, 1.04, 0.48]));                        // cash slot
  const scr = { idle: cjBasic(cjScreenTex('idle')), w0: cjBasic(cjScreenTex('wait', 0)), w1: cjBasic(cjScreenTex('wait', 1)), w2: cjBasic(cjScreenTex('wait', 2)), ok: cjBasic(cjScreenTex('ok')), cash: cjBasic(cjScreenTex('cash')) };
  const screen = st.add(cjPlane(0.92, 0.5, scr.idle, [0, 1.8, 0.475]));
  const led = st.add(cjBox(new THREE.MeshBasicMaterial({ color: '#3cff8a', toneMapped: false }), [-0.38, 0.9, 0.445], [0.38, 0.925, 0.47]));
  const bundle = st.add(cjBox([0, 1, 2, 3, 4, 5].map((k) => k === 2 ? CT.mat('cj-btop0', { map: cjBillTex(0) }) : CT.mat('cj-bedge0', '#2f8f55')), [-0.3, -0.03, -0.14], [0.3, 0.03, 0.14]));
  bundle.rotation.y = Math.PI / 2;
  // ---- inside: a giant open-top model of the machine ----
  const I = (v: CjV): CjV => cjI(v);
  const metal = CT.mat('cj-metal', '#5d6b82'), metalD = CT.mat('cj-metalD', '#465266'), floorM = CT.mat('cj-floor', { map: CT.paint.rep(CT.paint.planksHD(), 3, 3) });
  st.add(cjBox(floorM, I([-9, -0.3, -7]), I([9, 0.03, 7])));
  st.add(cjBox(metal, I([-9, 0, -7]), I([9, 5.4, -6])));            // back wall
  st.add(cjBox(metal, I([-9, 0, -7]), I([-8, 5.4, 4])));            // left wall
  st.add(cjBox(metal, I([8, 0, -7]), I([9, 5.4, 0.3])));            // right wall, with the exit slot
  st.add(cjBox(metal, I([8, 0, 2.1]), I([9, 5.4, 4])));
  st.add(cjBox(metal, I([8, 0, 0.3]), I([9, 2.45, 2.1])));
  st.add(cjBox(metal, I([8, 3.05, 0.3]), I([9, 5.4, 2.1])));
  st.add(cjBox(dark, I([8.6, 2.45, 0.3]), I([9.2, 3.05, 2.1])));
  // cassettes, their stacks and their pick rollers
  const rollers: THREE.Mesh[] = [];
  CJ_CASX.forEach((x, i) => {
    st.add(cjBox(metalD, I([x - 1.3, 0, -3.8]), I([x + 1.3, 0.2, -1.2])));
    st.add(cjBox(metalD, I([x - 1.3, 0, -3.8]), I([x - 1.2, 1.5, -1.2])));
    st.add(cjBox(metalD, I([x + 1.2, 0, -3.8]), I([x + 1.3, 1.5, -1.2])));
    st.add(cjBox(metalD, I([x - 1.3, 0, -3.8]), I([x + 1.3, 1.5, -3.7])));
    st.add(cjBox(metalD, I([x - 1.3, 0, -1.3]), I([x + 1.3, 1.1, -1.2])));
    const edge = CT.mat('cj-stack' + i, CT.shade(CJ_DEN[i], 0.8));
    st.add(cjBox([edge, edge, CT.mat('cj-stacktop' + i, { map: cjBillTex(i) }), edge, edge, edge], I([x - 0.8, 0.2, -3.3]), I([x + 0.8, 1.35, -1.7])));
    st.add(cjPlane(1.3, 0.65, cjBasic(cjTex('lab' + i, 256, 128, (g) => { g.fillStyle = '#e9edf2'; g.fillRect(0, 0, 256, 128); cjBillIcon(g, 128, 64, 170, 90, CJ_DEN[i]); })), I([x, 0.62, -1.18])));
    const r = st.add(new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.22, 1.7, 16).rotateX(Math.PI / 2).rotateY(Math.PI / 2), CT.mat('cj-roller', '#d24a3a')));
    r.position.set(...I([x, 1.75, -1.5])); rollers.push(r);
    st.add(cjBox(metalD, I([x - 1.0, 1.4, -1.6]), I([x - 0.9, 1.95, -1.4])));
    st.add(cjBox(metalD, I([x + 0.9, 1.4, -1.6]), I([x + 1.0, 1.95, -1.4])));
  });
  // belt (two parts around the gate), legs, rollers at the ends
  const beltMat = CT.mat('cj-beltM', { map: CT.paint.rep(cjBeltTex(), 6, 1) }) as THREE.MeshLambertMaterial;
  const bY = CJ_BELT.y, bz0 = 0.35, bz1 = 2.05;
  st.add(cjBox([dark, dark, beltMat, dark, dark, dark], I([-6.5, bY - 0.2, bz0]), I([3.1, bY, bz1])));
  st.add(cjBox([dark, dark, beltMat, dark, dark, dark], I([4.1, bY - 0.2, bz0]), I([7.2, bY, bz1])));
  for (const x of [-6, -2, 2, 5, 7]) { st.add(cjBox(metalD, I([x - 0.1, 0, bz0 + 0.1]), I([x + 0.1, bY - 0.2, bz0 + 0.3]))); st.add(cjBox(metalD, I([x - 0.1, 0, bz1 - 0.3]), I([x + 0.1, bY - 0.2, bz1 - 0.1]))); }
  // the sensor arch
  const sx = CJ_BELT.sensor;
  st.add(cjBox(metalD, I([sx - 0.15, bY - 0.2, bz0 - 0.25]), I([sx + 0.15, 3.7, bz0 - 0.05])));
  st.add(cjBox(metalD, I([sx - 0.15, bY - 0.2, bz1 + 0.05]), I([sx + 0.15, 3.7, bz1 + 0.25])));
  st.add(cjBox(metalD, I([sx - 0.25, 3.6, bz0 - 0.25]), I([sx + 0.25, 3.95, bz1 + 0.25])));
  const sensorLight = st.add(cjBox(new THREE.MeshBasicMaterial({ color: '#3cff8a', toneMapped: false }), I([sx - 0.12, 3.5, bz0 - 0.05]), I([sx + 0.12, 3.6, bz1 + 0.05])));
  const beam = st.add(new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.8, bz1 - bz0), new THREE.MeshBasicMaterial({ color: '#7dffb0', transparent: true, opacity: 0.35, depthWrite: false, toneMapped: false })));
  beam.position.set(...I([sx, bY + 0.45, CJ_BELT.z])); beam.layers.set(CT.NOINK);
  // gate flap (hinged on its left edge) and the red reject bin under it
  const flap = new THREE.Group(); flap.position.set(...I([3.1, bY - 0.02, CJ_BELT.z])); st.add(flap);
  const fl = cjBox(CT.mat('cj-flap', '#f2b233'), [0, -0.06, -0.85], [1.0, 0.02, 0.85]); flap.add(fl);
  const red = CT.mat('cj-bin', '#d8434b'), redD = CT.mat('cj-binD', '#a83038');
  st.add(cjBox(redD, I([2.7, 0, 0.2]), I([4.5, 0.15, 2.2])));
  st.add(cjBox(red, I([2.7, 0, 0.2]), I([2.8, 1.3, 2.2])));
  st.add(cjBox(red, I([4.4, 0, 0.2]), I([4.5, 1.3, 2.2])));
  st.add(cjBox(red, I([2.7, 0, 0.2]), I([4.5, 1.3, 0.3])));
  st.add(cjBox(red, I([2.7, 0, 2.1]), I([4.5, 0.8, 2.2])));
  const binX = st.add(cjPlane(0.8, 0.8, cjBasic(cjXTex()), I([3.6, 0.42, 2.23])));
  // presenter tray at the end of the belt
  st.add(cjBox(metalD, I([5.7, 0, 0.5]), I([6.9, bY - 0.2, 1.9])));
  // counter screen on the back wall
  const counter = st.add(cjPlane(3.4, 1.7, cjBasic(cjCountTex(0, 'n')), I([4.6, 4.0, -5.98])));
  st.add(cjBox(dark, I([2.75, 3.0, -6.05]), I([6.45, 5.0, -5.99])));
  // bills: a pool of meshes posed every frame
  const billMats = CJ_DEN.map((c, i) => { const e = CT.mat('cj-be' + i, CT.shade(c, 0.75)), tp = CT.mat('cj-bt' + i, { map: cjBillTex(i) }); return [e, e, tp, e, e, e]; });
  const bills: THREE.Mesh[] = [];
  for (let i = 0; i < 40; i++) { const m = st.add(new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.03, 1.55), billMats[0])); m.castShadow = true; m.visible = false; bills.push(m); }
  CJ.m = { screen, scr, led, bundle, bills, billMats, rollers, flap, sensorLight, beam, counter, beltMat, binX };
  return st;
};

// ---------------- the bills' timeline ----------------
// pick time p, cassette c, kind: good | crooked | double | error (the one the narration's "error" follows)
interface CjBill { p: number; c: number; kind: 'good' | 'crooked' | 'double' | 'error' }
const CJ_BILLS: CjBill[] = [
  ...[21.7, 22.1, 22.5, 22.9, 23.3, 23.7, 24.6, 25.0, 25.4, 26.3, 26.7, 27.1].map((p, i) => ({ p, c: [1, 1, 0, 1, 2, 1, 0, 1, 2, 1, 0, 1][i], kind: 'good' as const })),
  { p: CJ_T.mal - 0.65 - (CJ_BELT.sensor - CJ_CASX[1]) / CJ_BELT.v, c: 1, kind: 'crooked' },
  { p: CJ_T.varios - 0.65 - (CJ_BELT.sensor - CJ_CASX[1]) / CJ_BELT.v, c: 1, kind: 'double' },
  { p: 33.6, c: 1, kind: 'error' },
];
const CJ_GOOD = CJ_BILLS.filter((b) => b.kind === 'good').length;
const CJ_HOLD = { at: 35.35, until: 36.44 };   // the error bill waits under the sensor, then goes to the gate
/** where a bill's centre is along the belt (x) at time t, after it reached the belt */
const cjBeltX = (b: CjBill, t: number) => {
  const xc = CJ_CASX[b.c], t0 = b.p + 0.65;
  if (b.kind !== 'error') return xc + (t - t0) * CJ_BELT.v;
  const xs = xc + (CJ_HOLD.at - t0) * CJ_BELT.v;   // x when it stops
  if (t < CJ_HOLD.at) return xc + (t - t0) * CJ_BELT.v;
  if (t < CJ_HOLD.until) return xs;
  return xs + (t - CJ_HOLD.until) * CJ_BELT.v;
};
const cjStackY = (k: number) => CJ_BELT.y + 0.02 + k * 0.035;
/** time a bill reaches x on the belt (good ones: the stack; bad ones: the gate) */
const cjReach = (b: CjBill, x: number) => {
  const xc = CJ_CASX[b.c], t0 = b.p + 0.65;
  if (b.kind !== 'error') return t0 + (x - xc) / CJ_BELT.v;
  const xs = xc + (CJ_HOLD.at - t0) * CJ_BELT.v;
  return x <= xs ? t0 + (x - xc) / CJ_BELT.v : CJ_HOLD.until + (x - xs) / CJ_BELT.v;
};
/** pose one bill mesh; returns false when it's not on screen yet */
const cjPoseBill = (m: THREE.Mesh, b: CjBill, t: number, order: number, binK: number, mats: THREE.Material[][], dy = 0, dx = 0) => {
  const xc = CJ_CASX[b.c], zc = -2.5, top = 1.37, bz = CJ_BELT.z, bY = CJ_BELT.y + 0.02;
  m.material = mats[b.c]; m.rotation.set(0, 0, 0); m.visible = true;
  const u = t - b.p;
  if (u < 0) { m.visible = false; return false; }
  let x: number, y: number, z: number, ry = b.kind === 'crooked' ? 0.45 : 0;
  if (u < 0.3) { const k = cjE(u / 0.3); x = xc; y = cjL(top, 2.9, k); z = zc; ry *= k; }
  else if (u < 0.65) { const k = cjE((u - 0.3) / 0.35); x = xc; y = cjL(2.9, bY, k); z = cjL(zc, bz, k); }
  else {
    const good = b.kind === 'good', end = good ? CJ_BELT.stack : CJ_BELT.gate, tEnd = cjReach(b, end);
    z = bz;
    if (t < tEnd) { x = cjBeltX(b, t); y = bY; }
    else if (good) {   // dropped on the stack; later the whole stack slides out of the exit slot
      x = end; y = cjStackY(order);
      const out = cjE((t - 41.9) / 0.8); x += out * 2.6;
    } else {           // through the gate into the reject bin
      const k = cjC((t - tEnd) / 0.45);
      x = cjL(end, 3.6, k); y = cjL(bY, 0.2 + binK * 0.04, k * k); m.rotation.z = -0.5 * Math.sin(Math.PI * k);
    }
  }
  m.position.set(x + CJ_IX + dx, y + dy, z); m.rotation.y = ry;
  return true;
};

// ---------------- the camera rail ----------------
// [time, position, target, fov, roll, how it goes to the next key: e = eased glide, l = slow creep, c = cut]
type CjKey = [number, CjV, CjV, number, number, 'e' | 'l' | 'c'];
const CJ_RAIL: CjKey[] = [
  [0.0, [9, 17, 26], [-0.4, 1.3, 0.5], 40, 0, 'e'],                       // crane down onto Leo at the ATM
  [3.9, [-0.9, 1.75, 6.4], [-0.35, 1.25, 0.5], 38, 3, 'l'],
  [4.6, [-0.9, 1.75, 6.0], [-0.35, 1.25, 0.5], 38, 3, 'e'],
  [6.4, [-0.2, 1.9, 6.4], [-0.45, 1.35, 0.5], 36, -2, 'l'],                // push in on Leo and the machine
  [11.6, [-0.25, 1.85, 5.7], [-0.45, 1.35, 0.5], 36, -2, 'e'],
  [12.7, [30, 9, 9], [-16, 4.5, 0.3], 42, 0, 'l'],                        // pull back along the street: ATM -> bank
  [14.45, [28.5, 8.6, 8.8], [-16, 4.5, 0.3], 42, 0, 'e'],
  [15.25, [0.25, 1.85, 2.0], [0, 1.78, 0.45], 36, 2, 'l'],               // back to the screen
  [15.9, [0.22, 1.82, 1.85], [0, 1.78, 0.45], 36, 2, 'e'],
  [17.0, [0, 1.0, 0.68], [0, 0.99, 0.3], 34, 0, 'c'],                     // dive into the cash slot
  [17.0, cjI([0, 15, 10]), cjI([0, 1.3, -1.5]), 40, 0, 'e'],             // inside: crane over the cassettes
  [19.6, cjI([-0.3, 9.5, 3.4]), cjI([0, 1.0, -2.6]), 42, 2, 'l'],
  [21.12, cjI([-0.3, 9.0, 3.2]), cjI([0, 1.0, -2.6]), 42, 2, 'e'],
  [22.0, cjI([0.4, 5.8, 4.6]), cjI([-1.8, 1.9, -1.6]), 40, 3, 'l'],       // the pick rollers
  [23.72, cjI([0.5, 5.6, 4.3]), cjI([-1.8, 1.9, -1.6]), 40, 3, 'e'],
  [24.6, cjI([3.6, 5.4, 6.8]), cjI([1.8, 2.9, 1.2]), 40, -2, 'l'],        // sensor and gate
  [28.78, cjI([3.5, 5.2, 6.4]), cjI([1.8, 2.9, 1.2]), 40, -2, 'e'],
  [29.6, cjI([5.4, 4.0, 6.9]), cjI([5.0, 3.1, -1.4]), 40, 2, 'l'],        // the stack and the counter
  [34.18, cjI([5.2, 3.9, 6.3]), cjI([5.0, 3.1, -1.4]), 40, 2, 'e'],
  [34.9, cjI([3.4, 4.7, 5.4]), cjI([1.6, 3.0, 1.2]), 38, 0, 'l'],      // the sensor, before the error
  [36.2, cjI([3.3, 4.6, 5.1]), cjI([1.6, 3.0, 1.2]), 38, 0, 'e'],
  [37.0, cjI([2.3, 5.0, 6.6]), cjI([3.6, 1.4, 1.2]), 40, -2, 'l'],       // follow it into the reject bin
  [41.74, cjI([2.5, 4.8, 6.0]), cjI([3.6, 1.4, 1.2]), 40, -2, 'e'],
  [42.8, cjI([7.3, 2.85, 2.3]), cjI([8.8, 2.75, 1.2]), 36, 0, 'c'],       // follow the stack out of the slot
  [42.8, [0.3, 1.3, 2.2], [0, 1.05, 0.4], 36, 0, 'e'],                  // outside again, golden hour
  [44.1, [-0.6, 1.65, 5.2], [-0.6, 1.35, 0.6], 38, 3, 'e'],
  [49.8, [3.0, 6.0, 13], [-0.5, 1.9, 0.4], 40, 0, 'l'],
];
const cjCam = (t: number) => {
  let i = 0;
  while (i < CJ_RAIL.length - 1 && CJ_RAIL[i + 1][0] <= t) i++;
  const a = CJ_RAIL[i], b = CJ_RAIL[Math.min(i + 1, CJ_RAIL.length - 1)];
  const u = b[0] > a[0] ? cjC((t - a[0]) / (b[0] - a[0])) : 0, k = a[5] === 'e' ? cjE(u) : a[5] === 'l' ? u : 0;
  let pos = cjL3(a[1], b[1], k); const tgt = cjL3(a[2], b[2], k); let fov = cjL(a[3], b[3], k); const roll = cjL(a[4], b[4], k);
  // snap zoom + shake on "error"
  if (t >= CJ_T.error && t < 36.2) {
    fov *= cjL(1, 0.8, cjE((t - CJ_T.error) / 0.15));
    const f = Math.round((t - CJ_T.error) * 30);
    if (f < 7) pos = [pos[0] + (f % 2 ? 0.04 : -0.04) * (1 - f / 7), pos[1], pos[2]];
  }
  return { pos, tgt, fov, roll };
};
/** dark wipes: into the cash slot, and out of the exit slot */
const cjDark = (t: number) => Math.max(cjC((t - 16.55) / 0.45) * (t < 17 ? 1 : 0), t >= 17 ? 1 - cjC((t - 17) / 0.4) : 0,
  t < 42.8 ? cjC((t - 42.35) / 0.45) : 1 - cjC((t - 42.8) / 0.4));

// ---------------- one frame of the video ----------------
const cjFrame = (t: number) => {
  const st = CJ.st!, M = CJ.m!;
  const inside = t >= 17 && t < 42.8, golden = t >= 42.8;
  const c = cjCam(t);
  st.look(c.pos, c.tgt, c.fov, c.roll);
  if (golden) st.light('golden', { view: [0.25, -1], az: 20, el: 9 });
  else st.light('day', { view: inside ? [0.1, -1] : [0.3, -1] });
  // lens blur on the close shots
  if (!inside && ((t > 5 && t < 11.8) || (t > 15 && t < 17))) st.dof(10, c.tgt);
  if (inside && ((t > 22 && t < 23.72) || (t > 34.6 && t < 36.2))) st.dof(9, c.tgt);
  if (golden && t < 44.6) st.dof(11, [-0.6, 1.7, 0.8]);

  // ---- the ATM screen, slot light and the bundle ----
  const wk = Math.floor(t * 4) % 3;
  M.screen.material = golden ? M.scr.cash : t >= CJ_T.aprobada ? M.scr.ok : t >= CJ_T.press ? (M.scr as Record<string, THREE.MeshBasicMaterial>)['w' + wk] : M.scr.idle;
  M.led.visible = golden ? Math.floor(t * 4) % 2 === 0 : t >= CJ_T.aprobada;
  const out = cjE((t - 42.85) / 0.5);
  M.bundle.visible = golden && t < 43.45;
  M.bundle.position.set(0, 0.99, cjL(0.3, 0.62, out));

  // ---- Leo (outside only) ----
  if (!inside) {
    let expr = 'neutral', wave: number | undefined, prop: ['box', string, number] | undefined, look = 1, headTilt = 0;
    if (t < 1.8) expr = 'neutral';
    else if (t < 4.44) { expr = 'nervous'; headTilt = 6; }
    else if (t < CJ_T.inteligente) expr = 'smile';
    else if (t < CJ_T.press) expr = 'grin';
    else if (t < 11.2) { expr = 'smile_closed'; wave = 0.25 + 0.2 * Math.abs(Math.sin((t - CJ_T.press) * 7)); }
    else if (t < CJ_T.fondos) { expr = 'whistle'; look = 0; }
    else if (t < CJ_T.aprobada) expr = 'smile';
    else if (!golden) expr = 'grin';
    else {
      const k = cjE((t - 43.35) / 0.6), up = cjE((t - CJ_T.sistema) / 0.5);
      expr = t < CJ_T.sistema ? 'grin' : 'laugh'; look = t < 44.3 ? 1 : 0;
      if (t >= 43.35) prop = ['box', '#3fae6a', 0.2 + 0.8 * Math.max(k * 0.4, up)];
    }
    st.person({ id: 7, who: CJ_LEO, at: [-1.05, 0, 1.0], front: { mode: 'stand', expr: expr as 'neutral', look, wave, prop, headTilt } });
    // the "?" over Leo's head in the hook
    if (t > 1.6 && t < 4.44) st.card({ key: 'cj-q' + Math.round(cjE((t - 1.6) / 0.35) * 10), cw: 256, ch: 256, at: [-1.0, 2.75, 1.0], w: 0.55 * cjE((t - 1.6) / 0.35) + 0.01, h: 0.55 * cjE((t - 1.6) / 0.35) + 0.01,
      draw: (p) => { const g = p.g; g.font = 'bold 220px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 16; g.strokeStyle = '#241726'; g.strokeText('?', 128, 136); g.fillStyle = '#ffd23f'; g.fillText('?', 128, 136); } });
    if (t > CJ_T.inteligente && t < CJ_T.inteligente + 0.9) st.effect('stars', [0, 2.9, 0.6], 1.1, cjC((t - CJ_T.inteligente) / 0.9));
    if (t > CJ_T.aprobada && t < CJ_T.aprobada + 0.5) st.effect('burst', [0.45, 2.05, 0.6], 0.5, cjC((t - CJ_T.aprobada) / 0.5));
    if (golden && t > CJ_T.exact && t < CJ_T.exact + 0.5) st.effect('burst', [-0.3, 2.3, 1.2], 1.6, cjC((t - CJ_T.exact) / 0.5));
    // pulses: ATM -> bank (blue), bank -> ATM (green), and the bank's check
    const A: CjV = [0, 2.8, 0.4], B: CjV = [-32.6, 8.4, 1.7];
    const pulse = (from: CjV, to: CjV, s: number, col: string, n: number) => {
      const p = cjL3(from, to, s); p[1] += Math.sin(Math.PI * s) * 7;
      st.card({ key: 'cj-dot' + col, cw: 128, ch: 128, at: p, w: 1.1, h: 1.1, draw: (pn) => { const g = pn.g; g.fillStyle = col; g.strokeStyle = '#241726'; g.lineWidth = 10; g.beginPath(); g.arc(64, 64, 50, 0, Math.PI * 2); g.fill(); g.stroke(); g.fillStyle = 'rgba(255,255,255,0.8)'; g.beginPath(); g.arc(50, 50, 16, 0, Math.PI * 2); g.fill(); } });
      return n;
    };
    for (let i = 0; i < 4; i++) {
      const s1 = (t - (CJ_T.banco - 0.4) - i * 0.18) / 0.9; if (s1 > 0 && s1 < 1) pulse(A, B, s1, '#5fb0ff', i);
      const s2 = (t - (CJ_T.fondos + 0.1) - i * 0.18) / 0.8; if (s2 > 0 && s2 < 1) pulse(B, A, s2, '#4fe08a', i);
    }
    if (t > CJ_T.fondos && t < 15) { const k = cjE((t - CJ_T.fondos) / 0.3);
      st.card({ key: 'cj-bankok' + Math.round(k * 10), cw: 256, ch: 256, at: [-32.4, 10.4, -1.6], w: 3.2 * k + 0.01, h: 3.2 * k + 0.01,
        draw: (p) => { const g = p.g; g.fillStyle = '#2fb36a'; g.strokeStyle = '#241726'; g.lineWidth = 12; g.beginPath(); g.arc(128, 128, 110, 0, Math.PI * 2); g.fill(); g.stroke(); cjCheck(g, 128, 128, 100); } }); }
  }

  // ---- inside the machine ----
  const picking = t > 21.3 && t < 34.5;
  M.rollers.forEach((r, i) => { r.rotation.x = picking && CJ_BILLS.some((b) => b.c === i && t > b.p - 0.3 && t < b.p + 0.4) ? -t * 14 : 0; });
  const beltRun = t > 21.6 && !(t > CJ_HOLD.at && t < CJ_HOLD.until) && t < 41.9;
  M.beltMat.map!.offset.x = beltRun ? -((t * CJ_BELT.v) / 1.6) % 1 : 0;
  // bills
  let mi = 0, order = 0, binK = 0, badUnder = false, gateOpen = 0;
  for (const b of CJ_BILLS) {
    const layers = b.kind === 'double' ? 2 : 1;
    for (let L = 0; L < layers; L++) {
      const m = M.bills[mi++];
      cjPoseBill(m, b, t, order, binK + L, M.billMats, L * 0.035, L * 0.18);
    }
    if (b.kind === 'good') order++;
    else {
      binK += layers;
      if (t > b.p + 0.65) { const x = cjBeltX(b, t), tg = cjReach(b, CJ_BELT.gate);
        if (t < tg && Math.abs(x - CJ_BELT.sensor) < 0.75) badUnder = true;
        if (t > tg - 0.15 && t < tg + 0.6) gateOpen = Math.max(gateOpen, cjE((t - tg + 0.15) / 0.2) * (1 - cjE((t - tg - 0.4) / 0.2))); }
    }
  }
  for (let i = mi; i < M.bills.length; i++) M.bills[i].visible = false;
  // the stack's bills before they've arrived are hidden by cjPoseBill; the bin's bills rest at the bottom
  M.flap.rotation.z = -0.9 * gateOpen;
  const alarm = badUnder || (t > CJ_T.error && t < CJ_HOLD.until);
  const red = alarm && Math.floor(t * 8) % 2 === 0;
  (M.sensorLight.material as THREE.MeshBasicMaterial).color.set(alarm ? (red ? '#ff3b3b' : '#ff9a9a') : '#3cff8a');
  (M.beam.material as THREE.MeshBasicMaterial).color.set(alarm ? '#ff6b6b' : '#7dffb0');
  M.beam.visible = t > 21.6 && t < 41.9;
  if (inside && t > CJ_T.rechazo && t < CJ_T.rechazo + 0.5) st.effect('burst', cjI([3.6, 1.8, 2.3]), 1.6, cjC((t - CJ_T.rechazo) / 0.5));
  if (inside && alarm && t > CJ_T.error) st.effect('creak', cjI([1.5, 4.3, 1.2]), 1.0, (t * 2) % 1);
  M.binX.scale.setScalar(t > CJ_T.rechazo ? 1 + 0.25 * Math.sin(cjC((t - CJ_T.rechazo) / 0.4) * Math.PI) : 1);
  // the counter: counts from "cuenta", matches at "coincida", warns on the error, back to the match after it
  const n = Math.min(CJ_GOOD, Math.max(0, Math.floor(((t - CJ_T.cuenta) / 1.5) * CJ_GOOD) + 1));
  const cs = t > CJ_T.error && t < CJ_HOLD.until + 0.8 ? 'err' : t >= CJ_T.coincida ? 'ok' : 'n';
  const cn = t < CJ_T.cuenta ? 0 : n;
  (M.counter.material as THREE.MeshBasicMaterial).map = cjCountTex(cn, cs);

  // ---- dark wipe in front of the lens ----
  const d = Math.round(cjDark(t) * 20) / 20;
  if (d > 0) {
    const f = new THREE.Vector3(); st.cam.getWorldDirection(f);
    const p = st.cam.position.clone().addScaledVector(f, 0.3);
    st.card({ key: 'cj-dark' + d, cw: 16, ch: 16, at: [p.x, p.y, p.z], w: 1.2, h: 1.2, draw: (pn) => { pn.g.fillStyle = `rgba(12,10,20,${d})`; pn.g.fillRect(0, 0, 16, 16); } });
  }
};

// ---------------- world test shots: moments of the rail, played around a video time ----------------
const CJ_TESTS: [string, number][] = [
  ['test-hook', 3.0], ['test-atm', 8.4], ['test-press', 10.4], ['test-bank', 13.7], ['test-ok', 15.6], ['test-dive', 16.8],
  ['test-inside', 19.0], ['test-pick', 22.6], ['test-sensor', 26.05], ['test-double', 27.75], ['test-count', 32.4],
  ['test-error', 35.9], ['test-reject', 37.5], ['test-exit', 42.5], ['test-out', 43.6], ['test-golden', 47.0],
];
CT.shots(CJ_TESTS.map(([id, at]) => ({ id, at })), cjInit, (t, _u, shot, s) => cjFrame(shot.at + (t - s.t0) - 0.5));
