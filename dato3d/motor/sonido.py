"""Sonido del estilo «dato curioso»: efectos y música sintetizados (sin derechos de autor), mezcla con la voz
y unión con el video.

Uso:
    python3 motor/sonido.py ejemplos/manzana
Lee:   <proyecto>/voz.mp3 (o voz.wav), <proyecto>/salida/sonidos.json (lo escribe render.mjs), <proyecto>/salida/imagen.mp4
Crea:  <proyecto>/salida/mezcla.wav y <proyecto>/salida/final.mp4

Niveles: voz al frente; música 16 dB abajo de la voz; efectos unos 9 dB abajo; final a -14 LUFS con pico de -1 dB.
Tipos de efecto: pop, papel, toc, swish, whoosh, soplo, brillo, bip, boing, ting, squish, grave, agua, gota, crac.
"""
import json, subprocess, sys, os
import numpy as np

SR = 48000
r = np.random.default_rng(7)


def t_(d):
    return np.arange(int(d * SR)) / SR


def env(n, a=.005, d=.2, curva=4.0):
    x = np.arange(n) / SR
    e = np.minimum(1, x / max(a, 1e-4)) * np.exp(-np.maximum(0, x - a) * curva / max(d, 1e-3))
    return e


def lp(x, f):  # filtro pasa bajos de un polo, rápido
    a = np.exp(-2 * np.pi * f / SR); y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x):
        s = (1 - a) * v + a * s; y[i] = s
    return y


def ruido(d):
    return r.standard_normal(int(d * SR))


def barrido(d, f0, f1):
    t = t_(d); f = f0 * (f1 / f0) ** (t / d); return np.sin(2 * np.pi * np.cumsum(f) / SR)


def efecto(tipo):
    if tipo == 'pop':
        d = .09; return barrido(d, 900, 300) * env(int(d * SR), .002, .05)
    if tipo == 'papel':   # crujido: ráfagas de ruido filtrado
        d = .35; x = ruido(d) * (r.random(int(d * SR)) < .08) * 3 + ruido(d) * .15
        return (x - lp(x, 1800)) * env(int(d * SR), .01, .25, 3)
    if tipo == 'toc':     # golpecito en madera/papel
        d = .12; return (np.sin(2 * np.pi * 180 * t_(d)) * .8 + lp(ruido(d), 900) * .6) * env(int(d * SR), .001, .04)
    if tipo in ('swish', 'whoosh'):
        d = .28 if tipo == 'swish' else .5; n = int(d * SR); x = ruido(d)
        cen = np.linspace(.0, 1, n); f = 400 + 3000 * np.sin(np.pi * cen)
        y = np.zeros(n); s = 0.0
        for i in range(n):
            a = np.exp(-2 * np.pi * f[i] / SR); s = (1 - a) * x[i] + a * s; y[i] = s
        return (y * np.sin(np.pi * cen) ** 2) * 2.2
    if tipo == 'soplo':
        d = .9; x = lp(ruido(d), 700); return x * np.sin(np.pi * np.linspace(0, 1, len(x))) ** 1.5 * 1.6
    if tipo == 'brillo':  # campanitas que suben
        d = 1.0; y = np.zeros(int(d * SR))
        for k, f in enumerate([1568, 2093, 2637, 3136, 4186]):
            i = int(k * .08 * SR); n = len(y) - i; y[i:] += np.sin(2 * np.pi * f * t_(n / SR)) * env(n, .002, .35) * .35
        return y
    if tipo == 'bip':
        d = .16; return np.sign(np.sin(2 * np.pi * 880 * t_(d))) * .25 * env(int(d * SR), .005, .12, 2)
    if tipo == 'boing':
        d = .35; t = t_(d); f = 220 + 160 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 6)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), .003, .3, 3)
    if tipo == 'ting':
        d = .9; t = t_(d); return (np.sin(2 * np.pi * 2350 * t) + .4 * np.sin(2 * np.pi * 4700 * t)) * env(len(t), .001, .5) * .6
    if tipo == 'squish':
        d = .3; x = lp(ruido(d), 500) * 1.5; t = t_(d); return (x + np.sin(2 * np.pi * np.cumsum(140 - 80 * t / d) / SR) * .4) * env(len(t), .02, .18)
    if tipo == 'grave':   # golpe grave del remate
        d = 1.4; t = t_(d); return (np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 1.2) + 35) / SR) + lp(ruido(d), 120) * .5) * env(len(t), .004, .7, 3)
    if tipo == 'agua':    # chapuzón corto
        d = .5; t = t_(d); return (lp(ruido(d), 2200) * 1.4 * env(len(t), .004, .12) + barrido(d, 380, 900) * env(len(t), .06, .12) * .5)
    if tipo == 'gota':
        d = .12; return barrido(d, 700, 1500) * env(int(d * SR), .002, .05)
    if tipo == 'crac':
        d = .2; x = ruido(d) * (r.random(int(d * SR)) < .05) * 4 + ruido(d) * .3; return (x - lp(x, 1200)) * env(int(d * SR), .001, .06)
    raise ValueError('efecto desconocido: ' + tipo)


def musica(dur, bpm=104, semilla=3):
    """Base alegre y ligera: bajo pulsado, acordes tipo marimba y un shaker. Sin voces."""
    rr = np.random.default_rng(semilla); n = int(dur * SR); y = np.zeros(n); beat = 60 / bpm
    prog = [(60, [0, 4, 7]), (57, [0, 3, 7]), (53, [0, 4, 7]), (55, [0, 4, 7])]   # C Am F G
    m2f = lambda m: 440 * 2 ** ((m - 69) / 12)
    def nota(f, t0, d, amp, brillo=3.0):
        i = int(t0 * SR); k = min(n - i, int(d * SR))
        if k <= 0: return
        tt = np.arange(k) / SR
        y[i:i + k] += amp * (np.sin(2 * np.pi * f * tt) + .25 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt * 18)) * np.exp(-tt * brillo)
    t = 0.0; c = 0
    while t < dur:
        raiz, acorde = prog[c % 4]
        for b in range(4):
            tb = t + b * beat
            nota(m2f(raiz - 24), tb, beat * .9, .5, 5)                          # bajo
            if b in (1, 3):
                for iv in acorde: nota(m2f(raiz + iv), tb, beat, .16, 6)         # acorde marimba
            for s in (0, .5):                                                     # shaker
                i = int((tb + s * beat) * SR); k = min(n - i, int(.06 * SR))
                if k > 0: y[i:i + k] += rr.standard_normal(k) * np.exp(-np.arange(k) / SR * 60) * .05
        mel = [7, 12, 9, 7, 4, 7, 9, 12]
        for j, iv in enumerate(mel):
            if rr.random() < .7: nota(m2f(raiz + 12 + iv), t + j * beat / 2, beat / 2, .1, 7)
        t += 4 * beat; c += 1
    return y


def rms(x):
    x = x[np.abs(x) > 1e-4]; return float(np.sqrt(np.mean(x ** 2))) if len(x) else 1e-9


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    P = sys.argv[1].rstrip('/'); S = os.path.join(P, 'salida')
    info = json.load(open(os.path.join(S, 'sonidos.json')))
    voz_arch = next(os.path.join(P, f) for f in ('voz.wav', 'voz.mp3') if os.path.exists(os.path.join(P, f)))
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', voz_arch, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    voz = np.frombuffer(raw, np.float32).astype(np.float64)
    dur = max(info['duracion'], len(voz) / SR + .2); n = int(dur * SR)
    V = np.zeros(n); V[:len(voz)] = voz
    fx = np.zeros(n)
    for s in info['sonidos']:
        e = efecto(s['tipo']); e = e / (np.max(np.abs(e)) + 1e-9) * s.get('vol', .6)
        i = int(s['t'] * SR); k = min(n - i, len(e))
        if k > 0: fx[i:i + k] += e[:k]
    mu_cfg = info.get('musica') or {}
    mu = musica(dur, mu_cfg.get('bpm', 104), mu_cfg.get('semilla', 3))
    corte = mu_cfg.get('corte')
    if corte:   # la música se corta en el remate (con una caída rápida de 0.15 s)
        i = int(corte * SR); k = int(.15 * SR); mu[i:i + k] *= np.linspace(1, 0, min(k, n - i)); mu[i + k:] = 0
    mu[:int(.05 * SR)] *= np.linspace(0, 1, int(.05 * SR)); mu[-int(.4 * SR):] *= np.linspace(1, 0, int(.4 * SR))
    rv = rms(V)
    mu *= rv / rms(mu) * 10 ** (-16 / 20)
    fx *= rv / rms(fx) * 10 ** (-9 / 20)
    pico = np.max(np.abs(V)); fx = np.clip(fx, -.7 * pico, .7 * pico)
    mez = V + mu + fx
    mez /= np.max(np.abs(mez)) + 1e-9; mez *= .9
    wav = os.path.join(S, 'mezcla.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1:LRA=11', '-ar', str(SR), wav],
                   input=mez.astype(np.float64).tobytes(), check=True)
    img = os.path.join(S, 'imagen.mp4'); fin = os.path.join(S, 'final.mp4')
    if os.path.exists(img):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', img, '-i', wav, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', fin], check=True)
        print('Listo:', fin)
    else:
        print('Mezcla lista:', wav, '(falta salida/imagen.mp4: corre primero motor/render.mjs)')


if __name__ == '__main__':
    main()
