// SET V — a village square: cobbled plaza closed by rows of colourful plaster houses (shutters, window boxes, doors,
// awnings), a town hall with a clock tower and a balcony at the back, a round stone fountain, trees and lamp posts.
// Plaza centre at the origin; the camera usually stands on +Z looking toward the town hall (-Z).
import * as THREE from "three";
import { rng } from "../core/rng";
import { makeCanvas, noiseCanvas, toTexture } from "../tex/textures";
import { fieldFromCanvas, reliefMaterial } from "../tex/relief";
import { cobbleCanvas, gable } from "./townStreet";

export type VillagePlazaParams = {
  seed: number;
  ground: { stone: string; stoneDark: string; gap: string; repeat: number; sett: number };
  walls: string[]; roofs: string[]; shutters: string[];
  /** half-width of the square (left/right rows at -x / +x) and depth (back row at -back, front row at +front) */
  halfWidth: number; back: number; front: number;
  hall: boolean; fountain: [number, number] | null; water: boolean;
  trees: [number, number][]; lamps: [number, number][];
  /** fraction of lit windows (night) and how bright they glow */
  lit: number; windowGlow: number;
  stalls: { x: number; z: number; yaw: number; color: string }[];
  /** strings of little flags across the square: z of each string (empty = none) */
  bunting: number[];
};
export const VILLAGE_PLAZA: VillagePlazaParams = {
  seed: 7,
  ground: { stone: "#d8c4a4", stoneDark: "#b09878", gap: "#7a6450", repeat: 18, sett: 16 },
  walls: ["#e8c890", "#e89a7a", "#9ac8c0", "#f0e4c8", "#c8a0c8", "#a8c890", "#f0b8a0", "#c8d8e8"],
  roofs: ["#a8483a", "#8a3a30", "#b86a3a", "#5a6a8a"],
  shutters: ["#3a6a8a", "#4a7a4a", "#8a3a3a", "#6a4a8a", "#2a5a5a"],
  halfWidth: 26, back: 34, front: 60,
  hall: true, fountain: [0, -12], water: true,
  trees: [[-17, -22], [17, -22], [-19, 10], [19, 12]], lamps: [[-10, -4], [10, -4], [-12, 18], [12, 18]],
  lit: 0.15, windowGlow: 1.0,
  stalls: [{ x: -18, z: -6, yaw: 90, color: "#d84a4a" }, { x: 18, z: -2, yaw: -90, color: "#3a8ad8" }],
  bunting: [-26, -14, -2, 10, 22],
};

const plaster = (col: string, seed: number) => noiseCanvas({ size: 256, seed, dark: "#" + new THREE.Color(col).multiplyScalar(0.84).getHexString(), light: col, baseCells: 10, octaves: 4, contrast: 1.0, grain: 0.25 });

/** a painted facade: plaster, a stone plinth, window grid with frames, shutters and flower boxes, a door */
const facadeCanvas = (p: VillagePlazaParams, w: number, h: number, wall: string, shutter: string, r: () => number, door: boolean, shop: string | null) => {
  const PX = 26, W = Math.round(w * PX), H = Math.round(h * PX), { canvas, ctx } = makeCanvas(W, H);
  ctx.drawImage(plaster(wall, Math.floor(r() * 999)), 0, 0, W, H);
  // plinth and cornice
  ctx.fillStyle = "#8a8078"; ctx.fillRect(0, H - 1.0 * PX, W, 1.0 * PX);
  ctx.fillStyle = "rgba(0,0,0,0.25)"; ctx.fillRect(0, H - 1.05 * PX, W, 0.08 * PX);
  ctx.fillStyle = "#f4efe4"; ctx.fillRect(0, 0, W, 0.5 * PX);
  ctx.fillStyle = "rgba(0,0,0,0.18)"; ctx.fillRect(0, 0.5 * PX, W, 0.12 * PX);
  const floors = Math.max(1, Math.floor((h - 1) / 4.6)), cols = Math.max(2, Math.round(w / 5));
  for (let f = 0; f < floors; f++) {
    const y = H - (1.6 + f * 4.6 + 3.2) * PX;
    for (let c = 0; c < cols; c++) {
      const cx = ((c + 0.5) / cols) * W, ww = 1.5 * PX, wh = 2.3 * PX;
      if (f === 0 && (door && c === Math.floor(cols / 2))) {
        // the door: dark wood with a lintel
        ctx.fillStyle = "#f4efe4"; ctx.fillRect(cx - 1.1 * PX, H - 4.4 * PX, 2.2 * PX, 3.4 * PX + 2);
        ctx.fillStyle = "#5a3a26"; ctx.fillRect(cx - 0.9 * PX, H - 4.2 * PX, 1.8 * PX, 3.2 * PX);
        ctx.fillStyle = "#3a2618"; ctx.fillRect(cx - 0.05 * PX, H - 4.2 * PX, 0.1 * PX, 3.2 * PX);
        ctx.fillStyle = "#e8c23a"; ctx.fillRect(cx + 0.45 * PX, H - 2.7 * PX, 0.16 * PX, 0.16 * PX);
        continue;
      }
      if (f === 0 && shop) {
        ctx.fillStyle = "#f4efe4"; ctx.fillRect(cx - 1.6 * PX, y - 0.1 * PX, 3.2 * PX, 2.6 * PX);
        ctx.fillStyle = "#2a3038"; ctx.fillRect(cx - 1.4 * PX, y + 0.1 * PX, 2.8 * PX, 2.2 * PX);
        ctx.fillStyle = "rgba(255,255,255,0.18)"; ctx.fillRect(cx - 1.3 * PX, y + 0.2 * PX, 0.5 * PX, 2.0 * PX);
        continue;
      }
      const lit = r() < p.lit;
      ctx.fillStyle = "#f4efe4"; ctx.fillRect(cx - ww / 2 - 0.15 * PX, y - 0.15 * PX, ww + 0.3 * PX, wh + 0.3 * PX);
      ctx.fillStyle = lit ? "#ffd890" : "#2e3a48"; ctx.fillRect(cx - ww / 2, y, ww, wh);
      ctx.fillStyle = "#f4efe4"; ctx.fillRect(cx - 0.05 * PX, y, 0.1 * PX, wh); ctx.fillRect(cx - ww / 2, y + wh * 0.45, ww, 0.1 * PX);
      if (!lit) { ctx.fillStyle = "rgba(255,255,255,0.14)"; ctx.fillRect(cx - ww / 2 + 0.1 * PX, y + 0.1 * PX, 0.3 * PX, wh * 0.35); }
      // shutters with slats
      for (const s of [-1, 1]) {
        const sx = cx + s * (ww / 2 + 0.2 * PX) - (s < 0 ? 0.75 * PX : 0);
        ctx.fillStyle = shutter; ctx.fillRect(sx, y, 0.75 * PX, wh);
        ctx.fillStyle = "rgba(0,0,0,0.25)";
        for (let k = 1; k < 7; k++) ctx.fillRect(sx, y + (k / 7) * wh, 0.75 * PX, 0.06 * PX);
      }
      // window box with flowers
      ctx.fillStyle = "#7a4a2a"; ctx.fillRect(cx - ww / 2 - 0.2 * PX, y + wh + 0.1 * PX, ww + 0.4 * PX, 0.45 * PX);
      if (r() < 0.7) for (let k = 0; k < 7; k++) {
        ctx.fillStyle = ["#e84a6a", "#f0c040", "#e86a3a", "#c84ac8", "#ffffff"][Math.floor(r() * 5)];
        ctx.beginPath(); ctx.arc(cx - ww / 2 + (k + 0.5) * (ww / 7), y + wh + 0.05 * PX, 0.2 * PX, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = "#3a7a3a"; ctx.fillRect(cx - ww / 2 + (k + 0.3) * (ww / 7), y + wh + 0.1 * PX, 0.12 * PX, 0.12 * PX);
      }
    }
  }
  return canvas;
};

const hash = (a: number, b: number) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };
const mat = (color: string, o: THREE.MeshStandardMaterialParameters = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.85, ...o });
const box = (g: THREE.Object3D, w: number, h: number, d: number, m: THREE.Material, x: number, y: number, z: number, ry = 0) => {
  const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.rotation.y = ry; b.castShadow = true; b.receiveShadow = true; g.add(b); return b;
};
const cyl = (g: THREE.Object3D, rt: number, rb: number, h: number, m: THREE.Material, x: number, y: number, z: number, seg = 16) => {
  const c = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m); c.position.set(x, y, z); c.castShadow = true; c.receiveShadow = true; g.add(c); return c;
};

export const buildVillagePlaza = (scene: THREE.Scene, p: VillagePlazaParams) => {
  const r = rng(p.seed);
  const cob = cobbleCanvas(p.ground as never, p.seed), rep = p.ground.repeat * 8;
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(1600, 1600), reliefMaterial(cob, fieldFromCanvas(cob), { repeat: [rep, rep], strength: 1.4, cavity: 0.05, roughness: 0.62 }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);

  const roofMats = p.roofs.map((c, i) => new THREE.MeshStandardMaterial({ map: toTexture(noiseCanvas({ size: 256, seed: 5 + i, dark: "#" + new THREE.Color(c).multiplyScalar(0.7).getHexString(), light: c, baseCells: 24, octaves: 3, contrast: 1.4, grain: 0.3 }), [3, 2]), roughness: 0.85 }));
  const pick = <T,>(a: T[]) => a[Math.floor(r() * a.length)];
  /** one house: facade toward the plaza along local +z; placed with yaw */
  const house = (x: number, z: number, yaw: number, w: number, shop: string | null = null, door = true) => {
    const h = 9 + r() * 6, d = 12, wall = pick(p.walls), g = new THREE.Group();
    const front = new THREE.MeshStandardMaterial({ map: toTexture(facadeCanvas(p, w, h, wall, pick(p.shutters), r, door && !shop, shop)), roughness: 0.9, emissive: "#ffd890", emissiveIntensity: 0 });
    const side = new THREE.MeshStandardMaterial({ map: toTexture(plaster(wall, Math.floor(r() * 999)), [2, 2]), roughness: 0.92 });
    const body = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [side, side, side, side, front, side]);
    body.position.y = h / 2; body.castShadow = body.receiveShadow = true; g.add(body);
    const roof = new THREE.Mesh(gable(), pick(roofMats)); roof.rotation.y = Math.PI / 2; roof.scale.set(d * 1.12, 3 + r() * 3, w * 1.06); roof.position.y = h; roof.castShadow = true; g.add(roof);
    if (r() < 0.6) box(g, 1.4, 3, 1.4, mat("#8a7a6a"), (r() - 0.5) * w * 0.6, h + 2.2, -d * 0.2);
    if (shop) { // striped awning
      const aw = new THREE.Group();
      for (let k = 0; k < 8; k++) box(aw, w * 0.8 / 8, 0.12, 2.6, mat(k % 2 ? "#f4efe4" : shop), -w * 0.4 + (k + 0.5) * (w * 0.8 / 8), 0, 0);
      aw.position.set(0, 4.6, d / 2 + 1.2); aw.rotation.x = 0.28; g.add(aw);
    }
    g.position.set(x, 0, z); g.rotation.y = yaw; scene.add(g);
  };
  const W = p.halfWidth;
  // back row (facing +z), leaving the middle to the town hall
  for (let x = -W - 20; x < W + 20;) { const w = 9 + r() * 5; if (!p.hall || Math.abs(x + w / 2) > 10) house(x + w / 2, -p.back - 6, 0, w, r() < 0.2 ? pick(["#d84a4a", "#3a8ad8", "#e8a83a"]) : null); x += w + 0.3; }
  // side rows (left faces +x, right faces -x)
  for (const s of [-1, 1]) for (let z = -p.back + 2; z < p.front;) { const w = 9 + r() * 5; house(s * (W + 6), z + w / 2, s < 0 ? Math.PI / 2 : -Math.PI / 2, w, r() < 0.25 ? pick(["#d84a4a", "#3a8ad8", "#e8a83a", "#4ab86a"]) : null); z += w + 0.3; }
  // front row (facing -z), seen in reverse shots
  for (let x = -W - 20; x < W + 20;) { const w = 9 + r() * 5; house(x + w / 2, p.front + 6, Math.PI, w); x += w + 0.3; }

  if (p.hall) { // town hall: wide pale building, columns, balcony, clock tower with a bell
    const g = new THREE.Group(), stoneM = mat("#e8dcc4"), dark = mat("#7a6a58"), roofM = roofMats[0];
    box(g, 20, 14, 12, stoneM, 0, 7, 0);
    box(g, 21, 0.8, 13, mat("#cfc2a8"), 0, 14.2, 0);
    for (let k = -3; k <= 3; k++) cyl(g, 0.55, 0.6, 7, mat("#f4efe4"), k * 2.6, 3.5, 6.4, 12);
    box(g, 4, 6, 0.3, mat("#5a3a26"), 0, 3, 6.05);
    box(g, 8, 0.5, 2.4, stoneM, 0, 8.2, 7); // balcony
    for (let k = -7; k <= 7; k++) box(g, 0.18, 1.3, 0.18, mat("#f4efe4"), k * 0.53, 9.1, 8.1);
    box(g, 8, 0.25, 0.3, mat("#f4efe4"), 0, 9.8, 8.1);
    for (const sx of [-6.5, -3.2, 3.2, 6.5]) { box(g, 1.8, 2.8, 0.2, mat("#2e3a48"), sx, 10.6, 6.05); box(g, 2.2, 0.3, 0.4, mat("#f4efe4"), sx, 12.2, 6.1); }
    box(g, 2.2, 3.6, 0.2, mat("#3a2618"), 0, 10.0, 6.05);
    box(g, 7, 14, 7, stoneM, 0, 21.5, -1);
    const clock = cyl(g, 2.2, 2.2, 0.3, mat("#f8f4ea"), 0, 24, 2.6, 28); clock.rotation.x = Math.PI / 2;
    const rim = cyl(g, 2.45, 2.45, 0.2, mat("#3a3028"), 0, 24, 2.52, 28); rim.rotation.x = Math.PI / 2;
    box(g, 0.2, 1.7, 0.1, dark, 0, 24.6, 2.8); const mh = box(g, 0.2, 1.2, 0.1, dark, 0.4, 23.8, 2.8); mh.rotation.z = -0.9;
    box(g, 3, 3.4, 0.3, mat("#2a2420"), 0, 18.2, 2.55);
    cyl(g, 1.0, 1.3, 1.6, mat("#c89a3a", { metalness: 0.6, roughness: 0.35 }), 0, 18.4, 2.2);
    const spire = new THREE.Mesh(new THREE.ConeGeometry(5.4, 7, 4), roofM); spire.rotation.y = Math.PI / 4; spire.position.set(0, 31.8, -1); spire.castShadow = true; g.add(spire);
    box(g, 22, 0.6, 0.6, mat("#cfc2a8"), 0, 0.3, 6.3);
    g.position.set(0, 0, -p.back - 6); scene.add(g);
  }
  const stoneM = mat("#b8aa98"), stoneD = mat("#8a7e70");
  if (p.fountain) { // round basin, a pillar with a bowl, water
    const [fx, fz] = p.fountain, g = new THREE.Group();
    cyl(g, 5.2, 5.4, 1.4, stoneM, 0, 0.7, 0, 32); cyl(g, 5.5, 5.5, 0.3, stoneD, 0, 1.5, 0, 32);
    if (p.water) cyl(g, 4.7, 4.7, 0.1, mat("#4a9ac8", { roughness: 0.15, metalness: 0.2, emissive: "#1a4a6a", emissiveIntensity: 0.3 }), 0, 1.25, 0, 32);
    cyl(g, 0.7, 0.9, 4.2, stoneM, 0, 3.4, 0, 12); cyl(g, 2.2, 0.8, 0.9, stoneD, 0, 5.4, 0, 20);
    if (p.water) cyl(g, 1.9, 1.9, 0.08, mat("#6ab8e0", { roughness: 0.1, emissive: "#2a6a8a", emissiveIntensity: 0.3 }), 0, 5.8, 0, 20);
    cyl(g, 0.4, 0.5, 1.4, stoneM, 0, 6.4, 0, 10); const top = new THREE.Mesh(new THREE.SphereGeometry(0.55, 12, 8), stoneD); top.position.y = 7.3; g.add(top);
    g.position.set(fx, 0, fz); scene.add(g);
  }
  for (const [tx, tz] of p.trees) { // blocky tree: trunk and stacked leaf cubes, in a stone planter
    const g = new THREE.Group(), leaf = [mat("#4a8a3a"), mat("#3a7a32"), mat("#5a9a48")];
    box(g, 3.2, 1.0, 3.2, stoneD, 0, 0.5, 0); box(g, 0.9, 6, 0.9, mat("#6a4a30"), 0, 3.5, 0);
    box(g, 5, 3, 5, leaf[0], 0, 7.4, 0); box(g, 3.6, 2.4, 3.6, leaf[1], 0.6, 9.6, -0.3); box(g, 2.6, 2, 2.6, leaf[2], -0.8, 8.4, 1.6, 0.4); box(g, 2.4, 1.8, 2.4, leaf[2], 1.6, 7.6, 1.2, 0.2);
    g.rotation.y = r() * Math.PI; g.position.set(tx, 0, tz); scene.add(g);
  }
  const iron = mat("#2a2a30", { metalness: 0.4, roughness: 0.5 }), glass = new THREE.MeshStandardMaterial({ color: "#fff0c8", emissive: "#ffd890", emissiveIntensity: 0.6 + p.lit * 2, roughness: 0.4 });
  for (const [lx, lz] of p.lamps) { const g = new THREE.Group(); cyl(g, 0.18, 0.28, 7, iron, 0, 3.5, 0, 8); box(g, 0.9, 1.1, 0.9, glass, 0, 7.4, 0); const c = new THREE.Mesh(new THREE.ConeGeometry(0.8, 0.6, 4), iron); c.rotation.y = Math.PI / 4; c.position.y = 8.2; g.add(c); g.position.set(lx, 0, lz); scene.add(g); }
  for (const s of p.stalls) { // market stall with crates of fruit
    const g = new THREE.Group(), wood = mat("#8a6a4a");
    box(g, 5, 2.6, 2.4, wood, 0, 1.3, 0);
    for (const sx of [-2.3, 2.3]) box(g, 0.25, 5, 0.25, wood, sx, 2.5, 1.0);
    for (let k = 0; k < 6; k++) box(g, 5.6 / 6, 0.15, 3.2, mat(k % 2 ? "#f4efe4" : s.color), -2.8 + (k + 0.5) * (5.6 / 6), 5.0, 0.4);
    for (let k = 0; k < 3; k++) { box(g, 1.3, 0.6, 1.3, wood, -1.6 + k * 1.6, 2.9, 0.2); for (let q = 0; q < 4; q++) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.28, 8, 6), mat(["#e84a3a", "#f0a030", "#9ac83a"][k])); f.position.set(-1.6 + k * 1.6 + (q % 2 - 0.5) * 0.5, 3.35, 0.2 + (Math.floor(q / 2) - 0.5) * 0.5); g.add(f); } }
    g.rotation.y = (s.yaw * Math.PI) / 180; g.position.set(s.x, 0, s.z); scene.add(g);
  }
  // bunting: a sagging cord across the square with triangular flags
  const flagCols = ["#e84a4a", "#f0c040", "#3a9ad8", "#4ab86a", "#f4efe4", "#c84ac8"];
  const tri = new THREE.BufferGeometry(); tri.setAttribute("position", new THREE.Float32BufferAttribute([-0.4, 0, 0, 0.4, 0, 0, 0, -0.85, 0], 3)); tri.computeVertexNormals();
  p.bunting.forEach((bz, j) => {
    const x0 = -W - 6, x1 = W + 6, y = 12.5 + (j % 2) * 1.2, sag = 2.4, n = Math.floor((x1 - x0) / 1.1);
    const cord = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, 0.05, 0.05), mat("#3a3028")); 
    for (let k = 0; k < n; k++) {
      const u = (k + 0.5) / n, x = x0 + (x1 - x0) * u, yy = y - sag * 4 * u * (1 - u);
      const f = new THREE.Mesh(tri, new THREE.MeshStandardMaterial({ color: flagCols[(k + j) % flagCols.length], roughness: 0.8, side: THREE.DoubleSide }));
      f.position.set(x, yy, bz + (hash(k, j) - 0.5) * 0.2); f.rotation.y = (hash(j, k) - 0.5) * 0.6; f.castShadow = true; scene.add(f);
      if (k % 3 === 0) { const c2 = new THREE.Mesh(new THREE.BoxGeometry((x1 - x0) / n * 3 + 0.1, 0.05, 0.05), cord.material); c2.position.set(x + (x1 - x0) / n, yy + 0.02 - sag * 0.02, bz); scene.add(c2); }
    }
  });
  // benches and barrels for clutter along the side rows
  for (const s of [-1, 1]) for (let z = -24; z < 40; z += 13 + r() * 6) {
    const g = new THREE.Group();
    if (r() < 0.5) { box(g, 1.4, 0.3, 4, mat("#7a5a3a"), 0, 1.2, 0); for (const dz of [-1.6, 1.6]) box(g, 1.2, 1.1, 0.3, iron, 0, 0.55, dz); }
    else { cyl(g, 0.75, 0.65, 1.8, mat("#6a4a30"), 0, 0.9, 0, 12); cyl(g, 0.78, 0.78, 0.14, mat("#2a2420"), 0, 1.5, 0, 12); }
    g.position.set(s * (W + 1.5), 0, z); scene.add(g);
  }
};
