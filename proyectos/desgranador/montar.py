"""Monta el video del desgranador: cuadros + voz + efectos + textos, sin musica.  python3 montar.py <carpeta con P600/700/800.ttf> [--borrador]"""
import sys, os, re, json, wave, subprocess, difflib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from tomas import TOMAS, TOTAL, FPS
os.chdir(os.path.dirname(os.path.abspath(__file__))); FU = sys.argv[1]; BORR = '--borrador' in sys.argv; W, H, SR = 1080, 1920, 44100; DUR = TOTAL/FPS
TIT = [(0, 'DESGRANA MAÍZ', 'CON UN TUBO'), (9.5, 'HAZ TU DESGRANADOR', 'CON TUBO Y TORNILLOS'), (54.33, 'SI SE TRABA', 'REVISA ESTO'), (62.29, 'ANTES DE USARLO', 'OJO CON ESTO')]
AVISOS = [(10.7, 12.45, 'TUBO DE 3 PULGADAS'), (18.8, 20.38, 'UNA CUARTA DE LARGO'), (26.5, 28.1, 'A LA MISMA DISTANCIA'), (34.1, 35.1, 'QUE PASE EL OLOTE'), (35.7, 37.15, 'CON GRANOS, NO'), (39.95, 41.75, 'GIRA Y EMPUJA'), (52.5, 54.25, 'HERRAMIENTAS DE MANO: 8 A 15 KILOS'), (54.45, 55.3, 'TRABADO'), (57.1, 58.1, 'QUEDAN GRANOS'), (60.9, 62.25, 'MAÍZ SECO'), (63.2, 64.2, 'USA GUANTES'), (68.4, 70.35, 'LA SEMILLA, A MANO')]      # letrero verde
PASOS = [(16.44, 22.15, '1'), (22.36, 29.45, '2'), (29.64, 37.17, '3'), (37.34, 43.45, '4')]      # numero grande
# ---------- subtitulos: reparto que respeta la puntuacion ----------
g = open('guion.md').read().split('## Voz')[1].split('## Escenas')[0]; p = ' '.join(re.sub(r'^\d+\. ', '', l) for l in g.strip().splitlines() if re.match(r'\d+\. ', l)).split()
w = json.load(open('audio/palabras.json')); norm = lambda s: re.sub(r'\W', '', s.lower()); ini = [None]*len(p)
for a, b, n in difflib.SequenceMatcher(None, [norm(x) for x in p], [norm(x[0]) for x in w], autojunk=False).get_matching_blocks():
    for q in range(n): ini[a+q] = w[b+q][1]
ini[0] = 0.; ok = [j for j in range(len(p)) if ini[j] is not None]; cum = np.cumsum([0]+[len(x)+1 for x in p]); ini = np.interp(cum[:-1], np.r_[cum[ok], cum[-1]], [ini[j] for j in ok]+[w[-1][2]])
FLOJA = set('el la los las un una unos unas de del con por y que a en ese esa este esta tu tus se te le su porque hasta como al no ni o más dos sin lo mira'.split()); SUB = []; ib = 0
for j in range(len(p)):
    if j < len(p)-1 and not re.search(r'[.,:;!?]$', p[j]): continue
    idx = list(range(ib, j+1)); m = len(idx); mejor = [(0, 0)]+[(1e9, 0)]*m; ib = j+1
    for y in range(1, m+1):
        for x in range(y):
            s = re.sub(r'[.,:;]', '', ' '.join(p[q] for q in idx[x:y])); L = len(s)
            if L > 25 and y-x > 1: continue
            co = mejor[x][0]+4+((L-17)/6)**2+(9 if y < m and norm(p[idx[y-1]]) in FLOJA else 0)+(6 if y-x == 1 and m > 1 else 0)
            if co < mejor[y][0]: mejor[y] = (co, x)
    y = m; l = []
    while y: x = mejor[y][1]; l.insert(0, idx[x:y]); y = x
    for a in l: s = re.sub(r'[.,:;]+$', '', ' '.join(p[q] for q in a)); SUB.append((max(ini[a[0]]-.05, 0), re.sub(r'^(\W*)(\w)', lambda m: m[1]+m[2].upper(), s)))
print(' | '.join(f'{a:.1f} {s}' for a, s in SUB))
# ---------- sonido ----------
n = TOTAL*SR//FPS; T = np.arange(n)/SR; sfx = np.zeros(n); rng = np.random.default_rng(4)
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'audio/voz_desgranador.mp3', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16)/32768; voz = np.zeros(n); voz[:min(n, len(x))] = x[:n]; voz *= .16/np.sqrt((voz[np.abs(voz) > .02]**2).mean())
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
def clic(): u = E_(.03); return np.sin(2*np.pi*2300*u)*np.exp(-u*260)+.4*fil(rng.standard_normal(len(u)), 2500, 7000)*np.exp(-u*300)*3
def tin(f=1900): u = E_(.5); return (np.sin(2*np.pi*f*u)+.5*np.sin(2*np.pi*f*2.76*u))*np.exp(-u*11)
amb = fil(rng.standard_normal(n), 150, 900); sfx += .006*amb/amb.std()*(1+.4*np.sin(T*1.3))
for i, k in enumerate(TOMAS):
    if i and k not in ('d2', 'e2'): pon(soplo(.34, 300, 3500), TOMAS[k][0]-.17, .045)
def crac(v=1.): u = E_(.045); return v*fil(rng.standard_normal(len(u)), 1200, 6000)*np.exp(-u*110)*3
def granos(a, b, dens, v=.035):      # granos que caen sobre granos
    for t in np.arange(a, b, 1/dens): pon(crac(), t+rng.uniform(0, 1/dens), v*rng.uniform(.4, 1)); pon(pop(rng.uniform(500, 900)), t+rng.uniform(0, 1/dens), v*.5)
def desgrana(k0, ng, fin=99, v=1.):      # ng golpes de muneca de .62 s
    for i in range(ng):
        t = k0+.62*i
        if 0 <= t < fin: pon(soplo(.43, 500, 2600), t, .055*v); [pon(crac(), t+q, .06*v) for q in rng.uniform(.03, .43, 8)]; granos(t+.28, min(t+.85, fin), 22, .035*v)
def raspa(a, b, f, lo, hi, v):
    for t in np.arange(a, b, .5/f): pon(soplo(.5/f, lo, hi), t, v)
raspa(.1, 1.35, 2.4, 700, 3000, .030); granos(.3, 1.6, 7, .03)
for t in (1.42, 1.85): pon(mal(), t, .05)
pon(plin(880), 2.6, .05); desgrana(4.85, 5, 7.42); pon(guau(), 6.75, .05); pon(guau(), 6.95, .05); pon(tin(1500), 8.95, .05); pon(plin(1100), 9.0, .05)
pon(golpe(), 10.54, .30); pon(plin(988), 10.75, .05)
for i in range(8): pon(tin(2300+170*(i % 3)), 12.72+.07*i, .035); pon(clic(), 12.72+.07*i, .05)
pon(golpe(), 14.67, .32); pon(clic(), 14.70, .06); pon(soplo(.3, 900, 5000), 15.45, .06); pon(plin(740), 15.7, .05)
raspa(17.2, 19.72, 2.3, 500, 2600, .060); pon(plin(988), 18.85, .05); pon(golpe(), 19.82, .22); pon(tin(1300), 19.8, .03)
raspa(20.45, 22.15, 2.2, 1800, 7000, .045)
for i, t in enumerate(np.linspace(23.55, 26.9, 8)): pon(pop(420+35*i), t, .15); pon(clic(), t, .04)
pon(plin(988), 26.52, .06)
def motor(d): u = E_(d); f = 150+90*np.clip(u/.12, 0, 1); ph = 2*np.pi*np.cumsum(f)/SR; return sum(np.sin(k*ph)/k for k in range(1, 9))*np.clip(np.minimum(u/.05, (d-u)/.08), 0, 1)+.5*fil(rng.standard_normal(len(u)), 1500, 6000)*np.clip(np.minimum(u/.05, (d-u)/.08), 0, 1)
for t in (28.19, 28.85): pon(motor(.50), t, .050)
for i in range(8): pon(soplo(.40, 1500, 6000), 30.55+.16*i, .022); pon(clic(), 30.95+.16*i, .08); pon(tin(2100+60*i), 30.95+.16*i, .025)
pon(soplo(1.6, 300, 1800), 33.2, .050); pon(plin(988), 34.2, .06); pon(plin(1320), 34.3, .05); pon(golpe(), 36.12, .32); pon(mal(), 36.22, .09)
for t in np.arange(36.2, 37.1, .10): pon(crac(), t, .05)
pon(soplo(.5, 300, 2500), 38.5, .05); pon(golpe(), 39.05, .32); pon(tin(900), 39.05, .03); pon(coc(), 37.9, .04); pon(coc(), 38.1, .04); pon(plop(260), 41.62, .15); desgrana(41.65, 3, 43.5)
desgrana(41.41, 8, 47.0, 1.1); pon(plop(240), 46.62, .30); pon(golpe(), 46.72, .12); pon(plin(988), 46.8, .04); desgrana(47.55, 2, 48.25, 1.1)
granos(48.7, 50.4, 5, .035); granos(51.0, 53.6, 34, .045); pon(seguido(2.6, 900, 5000), 51.0, .012); pon(plin(1320), 53.0, .06); pon(plin(1760), 53.12, .05)
for t in np.arange(54.4, 55.25, .09): pon(crac(), t, .07)
pon(mal(), 54.5, .09); pon(soplo(.4, 300, 2500), 55.25, .05)
for t in np.arange(55.75, 56.3, .08): pon(clic(), t, .05)
pon(mal(), 57.25, .08); pon(soplo(.35, 300, 2500), 57.85, .05)
for t in np.arange(58.3, 59.05, .08): pon(clic(), t, .05)
pon(plin(988), 59.1, .05); pon(coc(), 60.3, .05); pon(coc(), 60.55, .05); pon(coc(), 61.7, .04); pon(plin(880), 61.0, .05)
pon(pop(420), 63.3, .15); pon(plin(988), 63.35, .06); pon(soplo(.6, 300, 1800), 64.3, .05); pon(mal(), 65.35, .10)
for i in range(3): pon(crac(), 67.03+.12*i, .16); pon(clic(), 67.03+.12*i, .06)
raspa(68.2, 70.3, 2.4, 700, 3000, .022); granos(68.4, 70.4, 7, .03)
desgrana(69.87+.62, 2, 72.1, .8); pon(guau(), 70.95, .05); pon(guau(), 71.15, .05); pon(coc(), 71.4, .05); pon(tin(1800), 71.3, .06); pon(tin(1800), 71.48, .06)
env = np.convolve(np.abs(voz), np.ones(4410)/4410, 'same'); mez = np.tanh((voz+sfx*(1-.40*np.clip(env/.06, 0, 1))*np.clip((DUR-T)/.5, 0, 1))*1.15)
os.makedirs('salida', exist_ok=True)
with wave.open('salida/mezcla.wav', 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mez, -1, 1)*32000).astype(np.int16).tobytes())
# ---------- imagen ----------
F_ = lambda p, s: ImageFont.truetype(f'{FU}/P{p}.ttf', s); VE = (120, 235, 90)
def linea(d, y, tx, fu, c): d.text((W/2+3, y+5), tx, font=fu, fill=(0, 0, 0, 150), anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0, 150)); d.text((W/2, y), tx, font=fu, fill=c, anchor='mm', stroke_width=4, stroke_fill=(20, 28, 18))
memo = {}
def capa(ti, su, av, num):
    if (ti, su, av, num) not in memo:
        im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); _, a, b = TIT[ti]; linea(d, 138, a, F_(700, 60), 'white'); linea(d, 212, b, F_(800, next(z for z in range(88 if ti == 0 else 72, 20, -1) if d.textlength(b, font=F_(800, z)) < 980)), VE); linea(d, 1540, su, F_(600, 62), 'white')
        if av: z_ = next(z for z in range(54, 20, -1) if d.textlength(av, font=F_(800, z)) < 900); fu = F_(800, z_); L = d.textlength(av, font=fu)/2+44; d.rounded_rectangle((W/2-L, 1375, W/2+L, 1467), 46, fill=(28, 120, 32, 235), outline='white', width=5); d.text((W/2, 1420), av, font=fu, fill='white', anchor='mm')
        if num and num[1] > .02: k = num[1]; r_ = int(80*k*(1+.25*np.sin(k*np.pi))); x, y = 130, 360; d.ellipse((x-r_, y-r_, x+r_, y+r_), fill=(28, 150, 40, 255), outline='white', width=8); d.text((x, y), num[0], font=F_(800, max(int(1.36*r_), 1)), fill='white', anchor='mm')
        memo.clear(); memo[ti, su, av, num] = im
    return memo[ti, su, av, num]
def cuadro(k, j):
    r = f'salida/{k}/{j:04d}.png'; return r if not BORR or os.path.exists(r) else f'salida/b_{k}/{j//2*2:04d}.png'
if '--audio' in sys.argv: sys.exit()
faltan = [cuadro(k, j) for k, (_, m) in TOMAS.items() for j in range(m) if not os.path.exists(cuadro(k, j))]; assert not faltan, f'faltan {len(faltan)}: {faltan[:3]}'
sal = 'salida/desgranador_'+('borrador' if BORR else 'final')+'.mp4'; ES = (540, 960) if BORR else (W, H)
p_ = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{ES[0]}x{ES[1]}', '-r', str(FPS), '-i', '-', '-i', 'salida/mezcla.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7', '-ar', '44100', '-c:v', 'libx264', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', sal], stdin=subprocess.PIPE)
i = 0
for k, (t0, m) in TOMAS.items():
    for j in range(m):
        t = i/FPS; im = Image.open(cuadro(k, j)).convert('RGB').resize((W, H), Image.LANCZOS)
        if not BORR: im = im.filter(ImageFilter.UnsharpMask(2, 45, 2))
        num = next(((s, float(np.clip((t-a)/.25, 0, 1))) for a, b, s in PASOS if a <= t < b), None); c = capa([q for q, z in enumerate(TIT) if z[0] <= t+1e-6][-1], [s for a, s in SUB if a <= t+1e-6][-1], next((s for a, b, s in AVISOS if a <= t < b), None), num); im.paste(c, (0, 0), c); p_.stdin.write((im.resize(ES) if BORR else im).tobytes()); i += 1
p_.stdin.close(); assert p_.wait() == 0; print(sal, i, 'cuadros')
