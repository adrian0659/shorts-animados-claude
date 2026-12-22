"""Coloca una voz grabada sobre los tiempos de las escenas.  python3 ajustar_voz.py voz.wav voz.json(palabras de Whisper)
Corta por frases, acelera poco y parejo, y pone cada frase donde la decia la guia -> audio/final/N.wav + palabras.json"""
import sys, os, re, json, wave, subprocess, difflib, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR = 44100
def leer(p): w = wave.open(p); return np.frombuffer(w.readframes(10**9), np.int16).astype(float)/32768, w.getframerate()
V, r = leer(sys.argv[1]); assert r == SR; PW = json.load(open(sys.argv[2])); GU = json.load(open('audio/palabras.json'))
norm = lambda s: re.sub(r'\W', '', s.lower())
g = open('guion.md').read().split('## Voz')[1].split('## Escenas')[0]; FR = [re.sub(r'^\d+\. ', '', l).split() for l in g.strip().splitlines() if re.match(r'\d+\. ', l)]
def tiempos(p, w):      # inicio de cada palabra del guion segun la transcripcion w
    t = [None]*len(p)
    for a, b, n in difflib.SequenceMatcher(None, [norm(x) for x in p], [norm(x[0]) for x in w], autojunk=False).get_matching_blocks():
        for q in range(n): t[a+q] = w[b+q][1]
    ok = [i for i in range(len(p)) if t[i] is not None]; c = np.cumsum([0]+[len(x)+1 for x in p])
    return np.interp(c[:-1], np.r_[c[ok], c[-1]], [t[i] for i in ok]+[w[-1][2]])
TV = tiempos([x for f in FR for x in f], PW); env = np.sqrt(np.convolve(V**2, np.ones(882)/882, 'same')); habla = env > 10**(-40/20)
def pausa(t):           # pausa real mas cercana al inicio de una palabra: (fin de lo anterior, inicio de lo siguiente)
    a, b = int(max(t-.55, 0)*SR), int((t+.35)*SR); q = np.flatnonzero(np.diff(np.r_[1, habla[a:b].astype(int), 1])); q = q.reshape(-1, 2) if len(q) else []
    q = [(x, y) for x, y in q if (y-x)/SR > .09]; return max(((a+x, a+y) for x, y in q), key=lambda z: z[1]-z[0]) if q else None
def tempo(x, k):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={k:.4f}', '-f', 's16le', '-'], input=(x*32767).astype(np.int16).tobytes(), stdout=subprocess.PIPE, check=True).stdout, np.int16).astype(float)/32768
os.makedirs('audio/final', exist_ok=True); SAL = {}; k0 = 0; fin = np.flatnonzero(habla)[-1]
for i, p in enumerate(FR, 1):
    x, rr = leer(f'audio/guia{i}.wav'); D = round((len(x)/rr+(.45 if i == 8 else .06))*24)/24; tg = tiempos(p, GU[str(i)]); tv = TV[k0:k0+len(p)]
    ini = [0]; A = [pausa(tv[0])[1] if k0 else np.flatnonzero(habla)[0]]; B = []
    for j in range(1, len(p)):
        if re.search(r'[.,:;]$', p[j-1]):
            z = pausa(tv[j])
            if z and z[0] > A[-1]: B.append(z[0]); A.append(z[1]); ini.append(j)
    B.append(pausa(TV[k0+len(p)])[0] if i < 8 else fin); d = (np.array(B)-A)/SR; obj = np.array([max(tg[j]-.03, .03) for j in ini]); obj[0] = .04; gap = .10; tope = D-(.40 if i == 8 else .02)
    for k in np.arange(1.10, 1.32, .01):
        if d.sum()/k+gap*(len(d)-1)+.04 <= tope: break
    k = max(k, 1.12); e = d/k; s = obj.copy()
    for q in range(1, len(s)): s[q] = max(s[q], s[q-1]+e[q-1]+gap)
    s[-1] = min(s[-1], tope-e[-1])
    for q in range(len(s)-2, -1, -1): s[q] = min(s[q], s[q+1]-gap-e[q])
    o = np.zeros(int(D*SR)+SR//2); pal = []
    for q, (a, b) in enumerate(zip(A, B)):
        m = int(.03*SR); y = tempo(V[max(a-m, 0):b+int(.05*SR)], k); f = int(.012*SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); c = max(int(s[q]*SR)-int(min(m, a)/k), 0); o[c:c+len(y)] += y[:len(o)-c]
        for j in range(ini[q], ini[q+1] if q+1 < len(ini) else len(p)): t0 = s[q]+max(tv[j]-a/SR, 0)/k; pal.append([p[j], round(t0, 2), round(t0+.2, 2)])
    o = o[:int(D*SR)]; w = wave.open(f'audio/final/{i}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(o, -1, 1)*32767).astype(np.int16).tobytes()); w.close(); SAL[i] = pal; k0 += len(p)
    print(i, 'x%.2f' % k, 'frases', len(d), 'desfase vs imagen', np.round(s-obj, 2), 'fin', round(s[-1]+e[-1], 2), '/', round(D, 2))
json.dump(SAL, open('audio/final/palabras.json', 'w'), ensure_ascii=False)
