"""Monta el short: cuadros + voz + efectos + musica + textos.  python3 montar.py <carpeta de fuentes P600/700/800.ttf> [--borrador]"""
import sys, os, re, json, wave, subprocess, difflib, random, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
AQUI = os.path.dirname(os.path.abspath(__file__)); os.chdir(AQUI); FU = sys.argv[1]; BORR = '--borrador' in sys.argv; W, H, FPS, SR = 1080, 1920, 24, 44100
TIT = [('SUBE AGUA', 'SIN LUZ NI GASOLINA'), ('EL TRUCO ES', 'UNA BOLSA DE AIRE')]
def leer(i):
    w = wave.open(f'audio/guia{i}.wav' if isinstance(i, int) else f'audio/{i}.wav'); r = w.getframerate(); x = np.frombuffer(w.readframes(10**9), np.int16).astype(float)/32768; return x, r
VO = {i: leer(i) for i in range(1, 9)}
NF = {i: round((len(VO[i][0])/VO[i][1]+(.45 if i == 8 else .06))*FPS) for i in VO}; INI = {}; k = 0
for i in NF: INI[i] = k/FPS; k += NF[i]
TOTAL = k/FPS; FIN = os.path.exists('audio/final/8.wav')     # con voz definitiva (ajustar_voz.py) los tiempos de imagen no cambian
print('duracion', round(TOTAL, 2), 's,', k, 'cuadros')

# ---------- subtitulos ----------
g = open('guion.md').read().split('## Voz')[1].split('## Escenas')[0]; FR = [re.sub(r'^\d+\. ', '', l) for l in g.strip().splitlines() if re.match(r'\d+\. ', l)]
PAL = json.load(open('audio/final/palabras.json' if FIN else 'audio/palabras.json')); norm = lambda s: re.sub(r'\W', '', s.lower()); SUB = []
for i, fr in enumerate(FR, 1):
    p = fr.split(); w = PAL[str(i)]; D = NF[i]/FPS; ini = [None]*len(p)
    for a, b, n in difflib.SequenceMatcher(None, [norm(x) for x in p], [norm(x[0]) for x in w], autojunk=False).get_matching_blocks():
        for q in range(n): ini[a+q] = w[b+q][1]
    ini[0] = 0. if ini[0] is None else ini[0]; ok = [j for j in range(len(p)) if ini[j] is not None]; cum = np.cumsum([0]+[len(x)+1 for x in p])
    ini = np.interp(cum[:-1], cum[ok+[len(p)]] if False else np.r_[cum[ok], cum[-1]], [ini[j] for j in ok]+[w[-1][2]])
    # reparto optimo: respeta la puntuacion, evita palabras sueltas y cortes despues de articulos o preposiciones
    FLOJA = {'el','la','los','las','un','una','de','del','con','por','y','que','a','en','ese','este','tu','se','te','le','su','porque','hasta','como','cada','al','unos','no','más','dos'}
    gr = []; ib = 0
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
        gr += l
    for a in gr: s = re.sub(r'[.,:;]+$', '', ' '.join(p[q] for q in a)); SUB.append((INI[i]+max(ini[a[0]]-.05, 0), s[0].upper()+s[1:]))
SUB[0] = (0., SUB[0][1])

# ---------- audio ----------
n = int(TOTAL*SR)+SR; voz = np.zeros(n); sfx = np.zeros(n); mus = np.zeros(n); T = np.arange(n)/SR; rng = np.random.default_rng(4)
def pon(d, s, t, v=1.):
    a = int(t*SR)
    if a < 0: s = s[-a:]; a = 0
    m = min(len(s), len(d)-a)
    if m > 0: d[a:a+m] += v*s[:m]
if FIN: VO = {i: leer(f'final/{i}') for i in VO}
for i, (x, r) in VO.items(): pon(voz, np.interp(np.arange(0, len(x)/r, 1/SR), np.arange(len(x))/r, x), INI[i])
def filtro(x, lo, hi):   # pasabanda por FFT
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(F*np.clip((f/lo)**2, 0, 1)*(1/(1+(f/hi)**4)), len(x))
ru = rng.standard_normal(n); agua = filtro(ru, 350, 2600); agua /= agua.std(); chor = filtro(rng.standard_normal(n), 900, 5500); chor /= chor.std()
def suave(x, a=0., b=1.): x = np.clip((x-a)/(b-a), 0, 1); return x*x*(3-2*x)
src = open('escenas.py').read(); src = src[src.index('def serie('):src.index('AIRE = E >= 7')]
def golpe():
    t = np.arange(int(.35*SR))/SR; return (np.sin(2*np.pi*(70*t+18*(1-np.exp(-t*30))/30*4))*np.exp(-t*16)+.35*np.sin(2*np.pi*410*t)*np.exp(-t*38)+.22*np.sin(2*np.pi*1130*t)*np.exp(-t*55)+.3*rng.standard_normal(len(t))*np.exp(-t*110))
def plin(f=880): t = np.arange(int(.35*SR))/SR; return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*2*f*t))*np.exp(-t*14)
def pasa(): t = np.linspace(0, 1, int(.34*SR)); return filtro(rng.standard_normal(len(t)), 300, 3500)*np.sin(np.pi*t)**2*3
LEJOS = {1: (.35, .45), 5: (.38, .70), 6: (0, .36), 7: (.72, 1), 8: (.75, 1)}   # tramos con la camara lejos: baja el volumen
for i in NF:
    D = NF[i]/FPS; ns = dict(np=np, suave=suave, E=i, DUR=D); exec(src, ns); a = int(INI[i]*SR); m = int(D*SR); tl = np.arange(m)/SR
    vol = np.ones(m)
    if i in LEJOS: l0, l1 = LEJOS[i]; vol = 1-.72*(suave(tl/D, l0-.04, l0+.04)*(1-suave(tl/D, l1, l1+.05) if l1 < 1 else 1))
    if i == 1: vol = 1-.72*suave(tl/D, .25, .55)
    va = np.interp(tl, ns['tt'], ns['va'])/1.5; vb = np.interp(tl, ns['tt'], ns['vb'])/.65
    sfx[a:a+m] += vol*(.012*agua[a:a+m]+.050*np.clip(va, 0, 1)**1.3*agua[a:a+m]+.030*np.clip(vb, 0, 1)*chor[a:a+m])
    for (_a, b, *_r) in ns['CIC']:
        if .02 < b < D-.02 or (i == 4 and b < 0): pon(sfx, golpe(), INI[i]+max(b, 0), (.34 if i in (3, 4) and b < 6 else .17)*float(np.interp(max(b, 0), tl, vol)))
    if i > 1: pon(sfx, pasa(), INI[i]-.17, .07)
    for q, f in {2: ((.20, 740), (.84, 220)), 3: ((.05, 660), (.13, 880)), 5: ((.44, 660), (.58, 880), (.80, 990)), 6: ((.65, 200),), 8: ((.44, 330),)}.get(i, ()): pon(sfx, plin(f), INI[i]+q*D, .07)
# musica: punteo suave en Do mayor, sintetizado aqui
def cuerda(f, d=1.6):
    N_ = int(SR/f); b = rng.uniform(-1, 1, N_); b = (b+np.roll(b, 1)+np.roll(b, 2))/3; L = int(d*SR); o = np.zeros(L); 
    for q in range(0, L, N_): m = min(N_, L-q); o[q:q+m] = b[:m]; b = .4975*(b+np.roll(b, 1))
    return o*np.exp(-np.arange(L)/SR*1.6)
hz = lambda m: 440*2**((m-69)/12); AC = [(48, 55, 64, 67), (45, 57, 60, 64), (41, 57, 60, 65), (43, 55, 59, 62)]; be = 60/104/2; q = 0; memo = {}
while q*be < TOTAL-1.2:
    ac = AC[(q//16) % 4]; no = [ac[0], ac[2], ac[3], ac[1]+12, ac[2], ac[3], ac[1]+12, ac[2]][q % 8]; memo.setdefault(no, cuerda(hz(no))); pon(mus, memo[no], q*be, .8 if q % 8 == 0 else .5)
    if q % 16 == 0: memo.setdefault(-ac[0], cuerda(hz(ac[0]-12), 2.4)); pon(mus, memo[-ac[0]], q*be, .8)
    q += 1
fin = np.clip((TOTAL-T)/1.2, 0, 1); voz *= .16/np.sqrt((voz[np.abs(voz) > .02]**2).mean())
env = np.convolve(np.abs(voz), np.ones(4410)/4410, 'same'); baja = 1-.45*np.clip(env/.06, 0, 1); mus *= .030/np.sqrt((mus**2).mean()+1e-9)
mez = voz+(sfx+(mus if '--musica' in sys.argv else 0))*baja*fin; mez = np.tanh(mez*1.15)[:int(TOTAL*SR)]
os.makedirs('salida', exist_ok=True)
with wave.open('salida/mezcla.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mez, -1, 1)*32000).astype(np.int16).tobytes())
for nm, x in (('voz', voz), ('efectos', sfx*baja), ('musica', mus*baja)): print(nm, 'dB', round(20*np.log10(np.sqrt((x**2).mean())+1e-9), 1))
if '--audio' in sys.argv: sys.exit()

# ---------- imagen ----------
def f(p, s): return ImageFont.truetype(f'{FU}/P{p}.ttf', s)
def linea(d, y, tx, fu, c): d.text((W/2+3, y+5), tx, font=fu, fill=(0, 0, 0, 150), anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0, 150)); d.text((W/2, y), tx, font=fu, fill=c, anchor='mm', stroke_width=4, stroke_fill=(20, 28, 18))
memo = {}
def capa(ti, su):
    if (ti, su) not in memo:
        im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); a, b = TIT[ti]; linea(d, 138, a, f(700, 60), 'white'); linea(d, 212, b, f(800, 74), (120, 235, 90))
        if su: linea(d, 1540, su, f(600, 62), 'white')
        memo.clear(); memo[ti, su] = im
    return memo[ti, su]
sal = 'salida/'+('ariete_borrador.mp4' if BORR else 'ariete_completo.mp4')
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', 'salida/mezcla.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7', '-ar', '44100', '-c:v', 'libx264', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', sal], stdin=subprocess.PIPE)
for i in NF:
    for j in range(NF[i]):
        r = f'salida/e{i}/{j:04d}.png'
        if not os.path.exists(r):
            assert BORR, 'falta '+r
            l = sorted(glob.glob(f'salida/e{i}/[0-9][0-9][0-9][0-9].png')); r = l[-1] if l else None
        im = Image.open(r).convert('RGB') if r else Image.new('RGB', (540, 960), (60, 90, 60))
        b = max(3-j if i > 1 else 0, j-(NF[i]-4) if i < 8 else 0)     # barrido en cada cambio de escena
        if b > 0: w_ = {1: 60, 2: 22, 3: 9}[min(b, 3)]; im = im.resize((w_, im.height), Image.BOX).resize((540, 960), Image.BICUBIC)
        im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 45, 2)); t = INI[i]+j/FPS; su = [s for a, s in SUB if a <= t+1e-6][-1]; c = capa(0 if i < 6 else 1, su); im.paste(c, (0, 0), c); p.stdin.write(im.tobytes())
p.stdin.close(); assert p.wait() == 0; print(sal)
