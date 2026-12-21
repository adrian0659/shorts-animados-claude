// Uso:
//   node motor/render.mjs ejemplos/manzana                 → salida/imagen.mp4 (sin audio) + salida/sonidos.json
//   node motor/render.mjs ejemplos/manzana --fotos 1,5.5,12  → fotos sueltas en salida/fotos/ (para revisar)
//   opciones: --escala 0.6667 (720x1280, más rápido)  --desde 10 --hasta 20 (solo un tramo)
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const RAIZ = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const proyecto = args[0]?.replace(/\/$/, '');
if (!proyecto || !fs.existsSync(path.join(RAIZ, proyecto, 'video.js'))) {
  console.error('Uso: node motor/render.mjs <carpeta-del-proyecto> [--fotos 1,2.5] [--escala 0.6667]');
  console.error('La carpeta debe estar dentro de dato3d/ y tener video.js y palabras.json'); process.exit(1);
}
const op = k => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : undefined; };
const escala = parseFloat(op('escala') ?? '1');
const W = Math.round(1080 * escala / 2) * 2, H = Math.round(1920 * escala / 2) * 2;
const salida = path.join(RAIZ, proyecto, 'salida'); fs.mkdirSync(salida, { recursive: true });

const TIPOS = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.png': 'image/png', '.jpg': 'image/jpeg' };
const servidor = http.createServer((req, res) => {
  const p = path.join(RAIZ, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(RAIZ) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TIPOS[path.extname(p)] ?? 'application/octet-stream' }); fs.createReadStream(p).pipe(res);
}).listen(0);
const puerto = servidor.address().port;

const opcionesNavegador = { args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] };
let navegador;
try { navegador = await chromium.launch(opcionesNavegador); }
catch { navegador = await chromium.launch({ ...opcionesNavegador, executablePath: process.env.CHROMIUM_PATH ?? '/opt/pw-browsers/chromium' }); }
const pagina = await navegador.newPage({ viewport: { width: 400, height: 700 } });
pagina.on('console', m => { if ((m.type() === 'error' || m.type() === 'warning') && !m.text().includes('GL Driver Message') && !m.text().includes('404')) console.log('[página]', m.text()); });
pagina.on('pageerror', e => console.log('[error en página]', e.message));
await pagina.goto(`http://localhost:${puerto}/motor/pagina.html`);
await pagina.waitForFunction(() => window.listo === true);
const info = await pagina.evaluate(o => window.iniciar(o), { W, H, proyecto });
fs.writeFileSync(path.join(salida, 'sonidos.json'), JSON.stringify({ sonidos: info.sonidos, musica: info.musica, duracion: info.duracion }, null, 1));

const fotos = op('fotos');
const aJpg = d => Buffer.from(d.split(',')[1], 'base64');
if (fotos) {
  const dir = path.join(salida, 'fotos'); fs.mkdirSync(dir, { recursive: true });
  for (const s of fotos.split(',').map(Number)) {
    const f = Math.round(s * info.fps); const d = await pagina.evaluate(([i]) => window.cuadro(i), [f]);
    const nombre = path.join(dir, `t${s.toFixed(2).padStart(5, '0')}.jpg`); fs.writeFileSync(nombre, aJpg(d)); console.log('foto', nombre);
  }
} else {
  const f0 = Math.round(parseFloat(op('desde') ?? '0') * info.fps);
  const f1 = Math.round(parseFloat(op('hasta') ?? String(info.duracion)) * info.fps);
  const archivo = path.join(salida, op('salida') ?? 'imagen.mp4');
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(info.fps), '-c:v', 'mjpeg', '-i', '-',
    '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'medium', archivo], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let i = f0; i < f1; i++) {
    const d = await pagina.evaluate(([k]) => window.cuadro(k), [i]);
    if (!ff.stdin.write(aJpg(d))) await new Promise(r => ff.stdin.once('drain', r));
    if ((i - f0) % 30 === 0) { const hechos = i - f0 + 1, seg = (Date.now() - t0) / 1000; process.stdout.write(`\rcuadro ${i + 1}/${f1}  (${(seg / hechos).toFixed(2)} s por cuadro, faltan ~${Math.round(seg / hechos * (f1 - i) / 60)} min)   `); }
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  console.log(`\nListo: ${archivo}`);
}
await navegador.close(); servidor.close();
