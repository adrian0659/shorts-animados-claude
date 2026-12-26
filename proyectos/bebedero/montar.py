"""Monta el video del bebedero: cuadros + voz + efectos + textos, sin musica.  python3 montar.py <carpeta con P600/700/800.ttf> [--borrador]"""
import sys, os, re, json, wave, subprocess, difflib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from tomas import TOMAS, TOTAL, FPS
os.chdir(os.path.dirname(os.path.abspath(__file__))); FU = sys.argv[1]; BORR = '--borrador' in sys.argv; W, H, SR = 1080, 1920, 44100; DUR = TOTAL/FPS
TIT = [(0, 'ESTÁ DE CABEZA', 'Y NO SE DERRAMA'), (9.625, 'TUS GALLINAS', 'SE SIRVEN SOLAS'), (51.625, 'SI SE DERRAMA', 'REVISA ESTO'), (56.46, 'PARA QUE DURE', 'HAZ ESTO'), (66.5, 'TUS GALLINAS', 'SE SIRVEN SOLAS')]
AVISOS = [(6.75, 7.55, 'SIN LLAVE'), (7.6, 8.33, 'SIN LUZ'), (13.4, 15.46, 'PLATO MÁS ANCHO'), (22.0, 23.25, 'GRUESO DE UN DEDO'), (25.4, 27.87, 'MÁS BAJO QUE EL PLATO'), (30.3, 31.46, 'HASTA ABAJO DEL HUECO'), (32.5, 33.42, 'BIEN CERRADA'), (36.05, 37.67, 'VOLTEA TODO JUNTO'), (38.95, 40.04, 'ENTRE DOS'), (45.2, 46.04, 'NO ENTRA AIRE'), (48.95, 49.75, 'ENTRA UNA BURBUJA'), (53.0, 54.4, 'HUECO MUY ALTO'), (54.7, 56.46, 'TAPA FLOJA'), (57.9, 58.92, 'A LA ALTURA DEL LOMO'), (59.35, 60.21, 'A LA SOMBRA'), (60.4, 61.75, 'AGUA LIMPIA CADA DÍA'), (64.0, 66.5, '20 LITROS = 20 GALLINAS')]      # letrero verde
PASOS = [(19.42, 27.87, '1'), (27.98, 33.42, '2'), (33.52, 40.04, '3')]      # numero grande
# ---------- subtitulos: reparto que respeta la puntuacion ----------
g = open('guion.md').read().split('## Voz')[1].split('## Escenas')[0]; p = ' '.join(re.sub(r'^\d+\. ', '', l) for l in g.strip().splitlines() if re.match(r'\d+\. ', l)).split()
w = json.load(open('audio/palabras.json')); norm = lambda s: re.sub(r'\W', '', s.lower()); ini = [None]*len(p)
for a, b, n in difflib.SequenceMatcher(None, [norm(x) for x in p], [norm(x[0]) for x in w], autojunk=False).get_matching_blocks():
    for q in range(n): ini[a+q] = w[b+q][1]
ini[0] = 0.; ok = [j for j in range(len(p)) if ini[j] is not None]; cum = np.cumsum([0]+[len(x)+1 for x in p]); ini = np.interp(cum[:-1], np.r_[cum[ok], cum[-1]], [ini[j] for j in ok]+[w[-1][2]])
FLOJA = set('el la los las un una unos unas de del con por y que a en ese esa este esta tu tus se te le su porque hasta como al no ni o más dos sin lo mira todos lava deja sale'.split()); SUB = []; ib = 0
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
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'audio/voz_bebedero.mp3', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16)/32768; voz = np.zeros(n); voz[:min(n, len(x))] = x[:n]; voz *= .16/np.sqrt((voz[np.abs(voz) > .02]**2).mean())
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
    if i and k not in ('f2', 'h2'): pon(soplo(.34, 300, 3500), TOMAS[k][0]-.17, .045)
def cadena(a, b, vel, v=.020):      # vel: vueltas por segundo (f de t)
    q = 0.; t = a
    while t < b: pon(clic(), t, v); t += 1/(14*max(vel(t-a), .08))
def burb(a, b, dens, v=.04):
    for t in np.arange(a, b, 1/dens): pon(pop(rng.uniform(260, 720)), t+rng.uniform(0, .5/dens), v*rng.uniform(.5, 1))
def chorro(a, b, v=.030): pon(seguido(b-a, 350, 3200), a, v); burb(a, b, 9, .03)
def tal(a, b):      # taladro
    d = b-a; u = np.arange(int(d*SR))/SR; ph = 2*np.pi*np.cumsum(120+60*np.clip(u/.3, 0, 1)-25*np.sin(np.pi*u/d))/SR; pon(sum(np.sin(k*ph)/k for k in range(1, 9))*np.clip(np.minimum(u/.08, (d-u)/.15), 0, 1), a, .045); pon(seguido(d, 1500, 6000), a, .012)
def coca(a, b, cada=.62, v=.035):
    for t in np.arange(a, b, cada): pon(coc(), t+rng.uniform(0, .3), v)
def sorbo(t, v=.05): pon(pop(rng.uniform(420, 620)), t, v)
for t in (.55, .70, 1.52, 1.95, 2.6): pon(coc(), t, .075)
pon(plin(880), 2.05, .05)
for t in np.arange(3.6, 4.2, .2): sorbo(t, .09)
coca(4.3, 8.2, .55); [sorbo(t) for t in np.arange(4.4, 8.2, .27)]; pon(plin(880), 6.75, .06); pon(plin(988), 7.6, .06); pon(guau(), 5.7, .05); pon(guau(), 5.95, .05)
for t, v in ((10.52, .30), (11.20, .16), (12.94, .24)): pon(golpe(), t, v)
pon(plin(740), 13.5, .05); pon(plin(988), 14.05, .05); pon(mal(), 17.5, .09); pon(mal(), 18.2, .09)
tal(20.35, 21.9); pon(plin(988), 22.05, .06); pon(pop(500), 23.2, .14)
pon(soplo(.7, 300, 2600), 24.1, .07); pon(golpe(), 25.2, .20); pon(plin(740), 25.45, .05); pon(plin(988), 26.6, .06)
pon(seguido(2.95, 350, 3200), 27.95, .034); burb(28.0, 30.8, 10, .035); pon(plin(988), 30.4, .06); pon(golpe(), 32.46, .28); pon(clic(), 32.5, .18); pon(clic(), 32.56, .10); pon(plin(1320), 32.75, .05)
pon(golpe(), 34.85, .18); pon(soplo(1.1, 200, 1800), 36.05, .08); burb(36.4, 37.6, 14, .05); pon(golpe(), 37.15, .32); pon(soplo(1.2, 200, 1800), 38.4, .08); burb(38.8, 39.9, 14, .05); pon(golpe(), 39.62, .32); pon(plin(1320), 39.75, .05)
burb(40.45, 43.0, 12, .055); pon(seguido(2.7, 300, 2200), 40.45, .024); pon(plin(740), 43.5, .06)
for t in np.arange(44.5, 45.9, .37): pon(pop(700), t, .05)
pon(mal(), 45.25, .08); [sorbo(t, .09) for t in np.arange(46.7, 47.9, .24)]; pon(plop(), 48.98, .55); burb(49.1, 50.0, 6, .07); burb(49.6, 50.7, 9, .04); pon(plin(988), 50.75, .05); [sorbo(t, .08) for t in (51.1, 51.35)]
pon(seguido(4.8, 350, 3000), 51.65, .030); burb(51.7, 56.4, 13, .035); pon(mal(), 53.4, .09); pon(mal(), 55.6, .09); pon(coc(), 52.0, .06); pon(coc(), 52.2, .06); pon(coc(), 54.45, .06)
pon(golpe(), 56.78, .26); pon(plin(988), 57.95, .06); coca(57.2, 60.2, .7); pon(plin(740), 59.4, .05); pon(seguido(1.2, 400, 3200), 60.5, .035); pon(plop(), 60.6, .2)
for t in np.arange(62.0, 63.6, .175): pon(soplo(.17, 1200, 5200), t, .030)
coca(63.6, 66.5, .16, .035); pon(plin(988), 64.05, .06); coca(66.5, 69.5, .42); [sorbo(t) for t in np.arange(66.7, 69.4, .3)]; pon(guau(), 68.95, .06); pon(guau(), 69.18, .06); pon(plin(1320), 67.8, .05)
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
sal = 'salida/bebedero_'+('borrador' if BORR else 'final')+'.mp4'; ES = (540, 960) if BORR else (W, H)
p_ = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{ES[0]}x{ES[1]}', '-r', str(FPS), '-i', '-', '-i', 'salida/mezcla.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7', '-ar', '44100', '-c:v', 'libx264', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', sal], stdin=subprocess.PIPE)
i = 0
for k, (t0, m) in TOMAS.items():
    for j in range(m):
        t = i/FPS; im = Image.open(cuadro(k, j)).convert('RGB').resize((W, H), Image.LANCZOS)
        if not BORR: im = im.filter(ImageFilter.UnsharpMask(2, 45, 2))
        num = next(((s, float(np.clip((t-a)/.25, 0, 1))) for a, b, s in PASOS if a <= t < b), None); c = capa([q for q, z in enumerate(TIT) if z[0] <= t+1e-6][-1], [s for a, s in SUB if a <= t+1e-6][-1], next((s for a, b, s in AVISOS if a <= t < b), None), num); im.paste(c, (0, 0), c); p_.stdin.write((im.resize(ES) if BORR else im).tobytes()); i += 1
p_.stdin.close(); assert p_.wait() == 0; print(sal, i, 'cuadros')
