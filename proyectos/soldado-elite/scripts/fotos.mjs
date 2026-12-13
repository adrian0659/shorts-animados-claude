// Renderiza fotogramas sueltos para revisar: node scripts/fotos.mjs 30 200 400 ...
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
const browserExecutable = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts") });
const composition = await selectComposition({ serveUrl, id: "SoldadoElite", browserExecutable });
for (const a of process.argv.slice(2)) {
  const frame = Number(a);
  await renderStill({ serveUrl, composition, frame, output: `out/fotos/f${String(frame).padStart(4, "0")}.png`, browserExecutable, scale: 0.4 });
  console.log("ok", frame);
}
