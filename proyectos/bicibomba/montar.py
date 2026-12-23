"""Monta el video de la bicibomba: cuadros + voz + efectos + textos, sin musica.  python3 montar.py <carpeta con P600/700/800.ttf> [--borrador]"""
import sys, os, re, json, wave, subprocess, difflib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from tomas import TOMAS, TOTAL, FPS
os.chdir(os.path.dirname(os.path.abspath(__file__))); FU = sys.argv[1]; BORR = '--borrador' in sys.argv; W, H, SR = 1080, 1920, 44100; DUR = TOTAL/FPS
TIT = [(0, 'NO TIRES ESA BICI', 'SACA AGUA'), (7.29, 'HAZ TU BOMBA DE AGUA', 'CON UNA BICICLETA'), (54.75, 'SI NO SUBE EL AGUA', 'REVISA ESTO'), (60.66, 'ANTES DE USARLA', 'OJO CON ESTO'), (67.91, 'AGUA SIN GASTAR', 'SOLO PEDALEANDO')]
AVISOS = [(3.15, 3.93, 'SIN MOTOR'), (4.10, 4.80, 'SIN LUZ'), (4.95, 6.04, 'SIN GASOLINA'), (14.3, 15.46, 'HASTA 10 METROS'), (15.9, 17.5, 'TUBO DE 1 PULGADA'), (19.8, 21.4, '1 MILÍMETRO MENOS'), (23.5, 26.38, 'UN DISCO CADA METRO'), (29.9, 32.0, 'GUÍA REDONDA'), (36.4, 38.58, 'BAJO EL AGUA'), (42.6, 44.3, 'GOMA VIEJA'), (56.4, 58.3, 'MUY FLOJO'), (58.75, 60.64, 'MUY APRETADO')]      # letrero verde
PASOS = [(17.6, 26.38, '1'), (26.54, 33.25, '2'), (33.38, 38.58, '3'), (38.72, 48.54, '4'), (48.66, 54.71, '5')]      # numero grande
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
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'audio/voz_bicibomba.mp3', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16)/32768; voz = np.zeros(n); voz[:min(n, len(x))] = x[:n]; voz *= .16/np.sqrt((voz[np.abs(voz) > .02]**2).mean())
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
    if i and k not in ('c1', 'g3'): pon(soplo(.34, 300, 3500), TOMAS[k][0]-.17, .045)
def cadena(a, b, vel, v=.020):      # vel: vueltas por segundo (f de t)
    q = 0.; t = a
    while t < b: pon(clic(), t, v); t += 1/(14*max(vel(t-a), .08))
def burb(a, b, dens, v=.04):
    for t in np.arange(a, b, 1/dens): pon(pop(rng.uniform(260, 720)), t+rng.uniform(0, .5/dens), v*rng.uniform(.5, 1))
def chorro(a, b, v=.030): pon(seguido(b-a, 350, 3200), a, v); burb(a, b, 9, .03)
pon(coc(), .30, .07); pon(coc(), .55, .07); pon(coc(), .70, .06); pon(tin(), .95, .04)
cadena(1.17, 6.04, lambda t: .85); chorro(1.17, 6.04)
for t in (3.15, 4.10, 4.95): pon(plin(880), t, .06)
for t in (2.2, 2.45): pon(guau(), t, .06)
pon(soplo(.5, 900, 5000), 4.9, .04); pon(plin(1100), 6.45, .05)
for t, v in ((8.84, .30), (10.02, .16), (11.24, .22)): pon(golpe(), t, v)
pon(tin(1500), 8.86, .05)
for i in range(6): pon(pop(300+40*i), 12.52+.09*i, .16)
pon(soplo(.5, 300, 2500), 13.75, .05); pon(plin(740), 14.3, .05); pon(plin(988), 15.95, .06)
pon(pop(420), 18.9, .15); pon(soplo(.6, 400, 3000), 19.6, .06); pon(plin(988), 20.35, .06); pon(soplo(.9, 200, 1500), 21.4, .06)
pon(soplo(.4, 300, 2500), 22.7, .04); pon(plin(740), 23.55, .05)
for t in (24.8, 24.9, 25.06, 25.16): pon(pop(500), t, .14)
for t in np.arange(27.5, 29.6, .24): pon(soplo(.22, 600, 3200), t, .030)
for t in (31.0, 31.35, 31.7): pon(coc(), t, .05)
pon(plin(880), 29.95, .05); pon(soplo(.9, 250, 1800), 31.6, .04)
for t in np.arange(34.6, 38.0, .42): pon(soplo(.35, 300, 1800), t, .035)
pon(plop(), 35.68, .45); burb(35.8, 38.0, 6); pon(plin(988), 36.45, .05)
pon(golpe(), 39.04, .40); pon(golpe(), 39.24, .15); pon(tin(1300), 39.05, .05)
for t in np.arange(39.85, 40.45, .14): pon(clic(), t, .04)
pon(soplo(.8, 250, 2200), 41.3, .08); pon(soplo(1.7, 700, 3600), 42.6, .035); pon(plin(988), 44.4, .05)
for t in np.arange(45.0, 46.0, .11): pon(clic(), t, .025)
for t in np.arange(46.2, 47.6, .20): pon(clic(), t, .02)
pon(pop(420), 47.72, .20); pon(plin(988), 47.8, .06)
vg = lambda t: float(np.interp(t, [0, .45, 1.5, 3.5, 5.0], [.05, .30, .55, .62, .66])); cadena(49.75, 54.75, vg); burb(50.2, 53.4, 7, .045); chorro(53.45, 54.75, .040); pon(plin(1320), 53.5, .05); pon(plin(1760), 53.6, .04)
pon(seguido(2.3, 500, 3500), 55.8, .032); burb(55.8, 58.0, 12, .035); pon(mal(), 57.55, .08); pon(soplo(.6, 200, 900), 58.2, .05)
for t in np.arange(58.85, 59.8, .09): pon(fil(rng.standard_normal(int(.05*SR)), 150, 700)*np.exp(-E_(.05)[:int(.05*SR)]*50), t, .9)
pon(mal(), 59.9, .09)
cadena(60.67, 61.6, lambda t: .7-.6*min(t, .9)); cadena(62.05, 64.83, lambda t: min(.4+t*1.3, 1.5), .030); pon(soplo(1.8, 250, 1500), 62.0, .06); pon(pop(300), 61.95, .10)
pon(golpe(), 65.25, .45); pon(golpe(), 65.40, .16); burb(65.9, 67.9, 13, .045); pon(seguido(2.0, 200, 900), 65.85, .014)
cadena(67.95, 70.2, lambda t: .85); chorro(67.95, 70.2, .026); pon(guau(), 68.3, .05); pon(guau(), 68.5, .05); pon(coc(), 69.0, .05); pon(tin(1800), 69.5, .06); pon(tin(1800), 69.68, .06)
env = np.convolve(np.abs(voz), np.ones(4410)/4410, 'same'); mez = np.tanh((voz+sfx*(1-.40*np.clip(env/.06, 0, 1))*np.clip((DUR-T)/.5, 0, 1))*1.15)
os.makedirs('salida', exist_ok=True)
with wave.open('salida/mezcla.wav', 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mez, -1, 1)*32000).astype(np.int16).tobytes())
# ---------- imagen ----------
F_ = lambda p, s: ImageFont.truetype(f'{FU}/P{p}.ttf', s); VE = (120, 235, 90)
def linea(d, y, tx, fu, c): d.text((W/2+3, y+5), tx, font=fu, fill=(0, 0, 0, 150), anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0, 150)); d.text((W/2, y), tx, font=fu, fill=c, anchor='mm', stroke_width=4, stroke_fill=(20, 28, 18))
memo = {}
def capa(ti, su, av, num):
    if (ti, su, av, num) not in memo:
        im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); _, a, b = TIT[ti]; linea(d, 138, a, F_(700, 60), 'white'); linea(d, 212, b, F_(800, 88 if ti == 0 else 72), VE); linea(d, 1540, su, F_(600, 62), 'white')
        if av: fu = F_(800, 54); L = d.textlength(av, font=fu)/2+44; d.rounded_rectangle((W/2-L, 1375, W/2+L, 1467), 46, fill=(28, 120, 32, 235), outline='white', width=5); d.text((W/2, 1420), av, font=fu, fill='white', anchor='mm')
        if num and num[1] > .02: k = num[1]; r_ = int(80*k*(1+.25*np.sin(k*np.pi))); x, y = 130, 360; d.ellipse((x-r_, y-r_, x+r_, y+r_), fill=(28, 150, 40, 255), outline='white', width=8); d.text((x, y), num[0], font=F_(800, max(int(1.36*r_), 1)), fill='white', anchor='mm')
        memo.clear(); memo[ti, su, av, num] = im
    return memo[ti, su, av, num]
def cuadro(k, j):
    r = f'salida/{k}/{j:04d}.png'; return r if not BORR or os.path.exists(r) else f'salida/b_{k}/{j//2*2:04d}.png'
if '--audio' in sys.argv: sys.exit()
faltan = [cuadro(k, j) for k, (_, m) in TOMAS.items() for j in range(m) if not os.path.exists(cuadro(k, j))]; assert not faltan, f'faltan {len(faltan)}: {faltan[:3]}'
sal = 'salida/bicibomba_'+('borrador' if BORR else 'final')+'.mp4'; ES = (540, 960) if BORR else (W, H)
p_ = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{ES[0]}x{ES[1]}', '-r', str(FPS), '-i', '-', '-i', 'salida/mezcla.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7', '-ar', '44100', '-c:v', 'libx264', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', sal], stdin=subprocess.PIPE)
i = 0
for k, (t0, m) in TOMAS.items():
    for j in range(m):
        t = i/FPS; im = Image.open(cuadro(k, j)).convert('RGB').resize((W, H), Image.LANCZOS)
        if not BORR: im = im.filter(ImageFilter.UnsharpMask(2, 45, 2))
        num = next(((s, float(np.clip((t-a)/.25, 0, 1))) for a, b, s in PASOS if a <= t < b), None); c = capa([q for q, z in enumerate(TIT) if z[0] <= t+1e-6][-1], [s for a, s in SUB if a <= t+1e-6][-1], next((s for a, b, s in AVISOS if a <= t < b), None), num); im.paste(c, (0, 0), c); p_.stdin.write((im.resize(ES) if BORR else im).tobytes()); i += 1
p_.stdin.close(); assert p_.wait() == 0; print(sal, i, 'cuadros')
