"""Monta el video de biogas: cuadros + voz + efectos + textos, sin musica.  python3 montar.py <carpeta con P600/700/800.ttf> [--borrador]"""
import sys, os, re, json, wave, subprocess, difflib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from tomas import TOMAS, TOTAL, FPS
os.chdir(os.path.dirname(os.path.abspath(__file__))); FU = sys.argv[1]; BORR = '--borrador' in sys.argv; W, H, SR = 1080, 1920, 44100; DUR = TOTAL/FPS
TIT = [(0, 'NO LO BOTES', 'ESTO ES GAS'), (9.55, 'GAS PARA COCINAR', 'CON ESTIÉRCOL DE VACA'), (41.1, 'LA TAPA TE DICE', 'CUÁNTO GAS QUEDA')]
AVISOS = [(15.45, 17.42, '2 HORAS DE ESTUFA'), (18.45, 19.80, '1 BALDE + 1 BALDE'), (34.2, 37.5, 'LAS 2 PRIMERAS VECES')]      # letrero verde
# ---------- subtitulos: reparto que respeta la puntuacion ----------
g = open('guion.md').read().split('## Voz')[1].split('## Escenas')[0]; p = ' '.join(re.sub(r'^\d+\. ', '', l) for l in g.strip().splitlines() if re.match(r'\d+\. ', l)).split()
w = json.load(open('audio/palabras.json')); norm = lambda s: re.sub(r'\W', '', s.lower()); ini = [None]*len(p)
for a, b, n in difflib.SequenceMatcher(None, [norm(x) for x in p], [norm(x[0]) for x in w], autojunk=False).get_matching_blocks():
    for q in range(n): ini[a+q] = w[b+q][1]
ini[0] = 0.; ok = [j for j in range(len(p)) if ini[j] is not None]; cum = np.cumsum([0]+[len(x)+1 for x in p]); ini = np.interp(cum[:-1], np.r_[cum[ok], cum[-1]], [ini[j] for j in ok]+[w[-1][2]])
FLOJA = set('el la los las un una unos unas de del con por y que a en ese esa este esta tu tus se te le su porque hasta como al no ni más dos sin lo mira'.split()); SUB = []; ib = 0
for j in range(len(p)):
    if j < len(p)-1 and not re.search(r'[.,:;]$', p[j]): continue
    idx = list(range(ib, j+1)); m = len(idx); mejor = [(0, 0)]+[(1e9, 0)]*m; ib = j+1
    for y in range(1, m+1):
        for x in range(y):
            s = re.sub(r'[.,:;]', '', ' '.join(p[q] for q in idx[x:y])); L = len(s)
            if L > 25 and y-x > 1: continue
            co = mejor[x][0]+4+((L-17)/6)**2+(9 if y < m and norm(p[idx[y-1]]) in FLOJA else 0)+(6 if y-x == 1 and m > 1 else 0)
            if co < mejor[y][0]: mejor[y] = (co, x)
    y = m; l = []
    while y: x = mejor[y][1]; l.insert(0, idx[x:y]); y = x
    for a in l: s = re.sub(r'[.,:;]+$', '', ' '.join(p[q] for q in a)); SUB.append((max(ini[a[0]]-.05, 0), s[0].upper()+s[1:]))
print(' | '.join(f'{a:.1f} {s}' for a, s in SUB))
# ---------- sonido ----------
n = TOTAL*SR//FPS; T = np.arange(n)/SR; sfx = np.zeros(n); rng = np.random.default_rng(4)
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'audio/voz_biogas.mp3', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16)/32768; voz = np.zeros(n); voz[:min(n, len(x))] = x[:n]; voz *= .16/np.sqrt((voz[np.abs(voz) > .02]**2).mean())
def fil(s, lo, hi): F = np.fft.rfft(s); f = np.fft.rfftfreq(len(s), 1/SR); return np.fft.irfft(F*np.clip((f/lo)**2, 0, 1)/(1+(f/hi)**4), len(s))
def pon(s, t, v):
    a = int(t*SR); s = s[-a:] if a < 0 else s; a = max(a, 0); m = min(len(s), n-a)
    if m > 0: sfx[a:a+m] += v*s[:m]
E_ = lambda d: np.arange(int(d*SR))/SR
def soplo(d, lo, hi, forma=1.): m = int(d*SR); s = fil(rng.standard_normal(m), lo, hi); return s/s.std()*np.sin(np.pi*np.linspace(0, 1, m)**forma)**2
def seguido(d, lo, hi): m = int(d*SR); s = fil(rng.standard_normal(m), lo, hi); u = np.arange(m)/SR; return s/s.std()*np.clip(np.minimum(u/.15, (d-u)/.2), 0, 1)
def plop(f=150): u = E_(.30); return np.sin(2*np.pi*(f*u-1.4*f*u*u))*np.exp(-u*17)+.25*fil(rng.standard_normal(len(u)), 300, 1500)*np.exp(-u*25)
def plin(f): u = E_(.35); return (np.sin(2*np.pi*f*u)+.4*np.sin(4*np.pi*f*u))*np.exp(-u*14)
def pop(f): u = E_(.07); return np.sin(2*np.pi*(f*u+f*6*u*u))*np.exp(-u*45)
def golpe(): u = E_(.3); return np.sin(2*np.pi*75*u)*np.exp(-u*18)+.3*np.sin(2*np.pi*410*u)*np.exp(-u*38)
def mal(): u = E_(.32); return (np.sign(np.sin(2*np.pi*150*u))*.4+np.sin(2*np.pi*150*u))*np.exp(-u*9)
def mu(d=1.0): u = E_(d); f = 118+34*np.sin(np.pi*np.clip(u/d, 0, 1)); ph = 2*np.pi*np.cumsum(f)/SR; s = sum(np.sin(k*ph)/k**.8*np.exp(-((k*f-420)/420)**2) for k in range(1, 12)); return s*np.sin(np.pi*np.clip(u/d, 0, 1))**.6/2.2
def guau(): u = E_(.16); f = 420-900*u; ph = 2*np.pi*np.cumsum(f)/SR; return sum(np.sin(k*ph)/k for k in range(1, 7))*np.exp(-u*16)*np.clip(u/.01, 0, 1)
def coc(): u = E_(.10); return sum(np.sin(2*np.pi*(620+500*u)*k*u)/k for k in range(1, 6))*np.exp(-u*30)
def en(k, t): return TOMAS[k][0]+t
amb = fil(rng.standard_normal(n), 150, 900); sfx += .006*amb/amb.std()*(1+.4*np.sin(T*1.3))
for i, k in enumerate(TOMAS):
    if i and k not in ('c2', 'g2'): pon(soplo(.34, 300, 3500), TOMAS[k][0]-.17, .05)
pon(plop(), en('a1', .66), .60); pon(plop(190), en('a1', .90), .40)
pon(soplo(.5, 200, 1500, .5), en('a2', .22), .14); pon(seguido(1.0, 300, 1400), en('a2', .3), .018)
for k, a, b, v in (('a3', .5, 1.7, .05), ('c1', .85, 2.05, .055), ('h2', 0, 1.9, .05), ('c3', .3, 2.4, .035)): pon(seguido(b-a, 350, 2600), en(k, a), v)
def burb(k, a, b, dens, v=.05):
    for t in np.arange(a, b, 1/dens): pon(pop(rng.uniform(260, 720)), en(k, t+rng.uniform(0, .5/dens)), v*rng.uniform(.5, 1))
burb('a3', 1.8, 4.3, 12); burb('d', .2, 3, 4); burb('d', 3, 8.6, 13); burb('c3', 1.6, 2.7, 7); burb('a4', .1, 2, 5, .03); burb('g1', .5, 2, 9, .03); burb('g1', 2.4, 4.3, 5, .07)
pon(mu(1.1), en('a3', .1), .0); pon(plin(880), en('a3', 4.0), .06); pon(mal(), en('a4', 1.27), .07)
pon(soplo(.4, 500, 3800, .7), 9.55+.25, .05); pon(plop(), 9.55+(3.68-24/24), .35)
pon(golpe(), en('b2', .52), .30); pon(plin(740), en('b2', .75), .07); pon(plin(988), 15.45, .06); pon(plin(740), 18.45, .05)
for t in np.arange(.1, 1.7, .5): pon(soplo(.4, 200, 1300), en('c2', t), .035)
pon(coc(), en('c2', .7), .05); pon(coc(), en('c2', .9), .05)
for t in (6.1, 6.3, 6.6, 6.75): pon(coc(), en('d', t), .06)
pon(plin(660), en('e', 2.6), .05); pon(seguido(3.9, 1500, 7000), en('e', 2.7), .030); pon(mal(), en('e', 4.78), .08)
for t in (.7, .95): pon(guau(), en('f', t), .05)
pon(plin(990), en('f', 1.05), .06); pon(plin(740), en('f', 3.5), .05); pon(plin(392), en('f', 4.3), .06); pon(seguido(2.7, 600, 2200), en('f', 6.1), .018)
for t in np.arange(.15, 2.0, .45): pon(soplo(.35, 900, 5000), en('g1', t), .025)
pon(soplo(.35, 1200, 6000, .4), en('g1', 3.95), .05); pon(mal(), en('g1', 5.33), .09); pon(soplo(.5, 250, 1000), en('g2', .35), .04); pon(golpe(), en('g2', 1.1), .10)
pon(plin(520), en('h1', .7), .05); pon(soplo(.5, 200, 1500, .5), en('h1', 1.17), .14); pon(soplo(.4, 200, 1500, .5), en('h1', 1.57), .08); pon(seguido(2.7, 300, 1400), en('h1', 1.3), .016)
for i, t in enumerate(np.arange(1.2, 1.9, .14)): pon(plin(660*2**(i*2/12)), en('h2', t), .035)
pon(mu(1.2), en('h3', 2.3), .10); pon(guau(), en('h3', .6), .04); pon(plin(1320), en('h3', 1.8), .04)
env = np.convolve(np.abs(voz), np.ones(4410)/4410, 'same'); mez = np.tanh((voz+sfx*(1-.40*np.clip(env/.06, 0, 1))*np.clip((DUR-T)/.5, 0, 1))*1.15)
os.makedirs('salida', exist_ok=True)
with wave.open('salida/mezcla.wav', 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mez, -1, 1)*32000).astype(np.int16).tobytes())
# ---------- imagen ----------
F_ = lambda p, s: ImageFont.truetype(f'{FU}/P{p}.ttf', s); VE = (120, 235, 90)
def linea(d, y, tx, fu, c): d.text((W/2+3, y+5), tx, font=fu, fill=(0, 0, 0, 150), anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0, 150)); d.text((W/2, y), tx, font=fu, fill=c, anchor='mm', stroke_width=4, stroke_fill=(20, 28, 18))
memo = {}
def capa(ti, su, av):
    if (ti, su, av) not in memo:
        im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); _, a, b = TIT[ti]; linea(d, 138, a, F_(700, 60), 'white'); linea(d, 212, b, F_(800, 88 if ti == 0 else 72), VE); linea(d, 1540, su, F_(600, 62), 'white')
        if av: fu = F_(800, 54); L = d.textlength(av, font=fu)/2+44; d.rounded_rectangle((W/2-L, 1375, W/2+L, 1467), 46, fill=(28, 120, 32, 235), outline='white', width=5); d.text((W/2, 1420), av, font=fu, fill='white', anchor='mm')
        memo.clear(); memo[ti, su, av] = im
    return memo[ti, su, av]
def cuadro(k, j):
    if k == 'b1': return f'salida/prueba/{j+24:04d}.png'
    r = f'salida/{k}/{j:04d}.png'; return r if not BORR or os.path.exists(r) else f'salida/b_{k}/{j//2*2:04d}.png'
if '--audio' in sys.argv: sys.exit()
faltan = [cuadro(k, j) for k, (_, m) in TOMAS.items() for j in range(m) if not os.path.exists(cuadro(k, j))]; assert not faltan, f'faltan {len(faltan)}: {faltan[:3]}'
sal = 'salida/biogas_'+('borrador' if BORR else 'final')+'.mp4'; ES = (540, 960) if BORR else (W, H)
p_ = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{ES[0]}x{ES[1]}', '-r', str(FPS), '-i', '-', '-i', 'salida/mezcla.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7', '-ar', '44100', '-c:v', 'libx264', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', sal], stdin=subprocess.PIPE)
i = 0
for k, (t0, m) in TOMAS.items():
    for j in range(m):
        t = i/FPS; im = Image.open(cuadro(k, j)).convert('RGB').resize((W, H), Image.LANCZOS)
        if not BORR: im = im.filter(ImageFilter.UnsharpMask(2, 45, 2))
        c = capa([q for q, z in enumerate(TIT) if z[0] <= t+1e-6][-1], [s for a, s in SUB if a <= t+1e-6][-1], next((s for a, b, s in AVISOS if a <= t < b), None)); im.paste(c, (0, 0), c); p_.stdin.write((im.resize(ES) if BORR else im).tobytes()); i += 1
p_.stdin.close(); assert p_.wait() == 0; print(sal, i, 'cuadros')
