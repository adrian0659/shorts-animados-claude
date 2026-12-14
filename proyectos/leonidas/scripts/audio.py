"""Música original + efectos de sonido sintetizados (numpy), sincronizados con src/tiempos.json.

Uso:
  python3 scripts/audio.py            -> public/mezcla.wav (música + efectos; añade la voz si existe public/voz.wav)

Todo el sonido se genera aquí: no usa muestras de nadie.
"""
import json
import os
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR = 48000
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(os.path.join(RAIZ, "src/tiempos.json")))
ESC = {e["id"]: (e["inicio"], e["fin"]) for e in T["escenas"]}
DUR = T["escenas"][-1]["fin"] + 0.6
N = int(DUR * SR)
rng = np.random.default_rng(7)


def en(id_, frac):
    a, b = ESC[id_]
    return a + (b - a) * frac


def filtro(x, f, tipo="low", orden=2):
    f = np.asarray(f, dtype=float) / (SR / 2)
    f = float(f) if f.ndim == 0 else f
    sos = butter(orden, f, btype=tipo, output="sos")
    return sosfilt(sos, x)


def env(n, ataque=0.005, caida=0.3):
    t = np.arange(n) / SR
    a = np.minimum(1, t / max(ataque, 1e-4))
    return a * np.exp(-t / caida)


def poner(buf, x, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(x))
    buf[i:j] += x[: j - i] * g


def nota(m):  # midi -> Hz
    return 440.0 * 2 ** ((m - 69) / 12)


# ------------------------------------------------------------------ instrumentos
def pluck(f, dur=0.6, brillo=4000):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = sum((1 / k) * np.sin(2 * np.pi * f * k * t) for k in range(1, 7))
    return filtro(x * env(n, 0.002, dur / 3), brillo)


def campana(f, dur=1.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.2)
    return x * env(n, 0.002, dur / 3)


def pad(fs, dur, corte=1400):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for f in fs:
        for d in (-0.15, 0.0, 0.17):
            ph = rng.uniform(0, 1)
            x += 2 * (((f * (1 + d / 100)) * t + ph) % 1) - 1
    x = filtro(x / (len(fs) * 3), corte)
    a = np.minimum(1, t / 0.5) * np.minimum(1, (dur - t) / 0.4).clip(0)
    return x * a


def taiko(g=1.0, f0=110):
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    f = f0 * (1 + 1.2 * np.exp(-t / 0.03))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.28)
    x += filtro(rng.normal(0, 1, n), 900) * np.exp(-t / 0.04) * 0.6
    return x * g


def hat(g=0.3):
    n = int(0.08 * SR)
    return filtro(rng.normal(0, 1, n), 7000, "high") * env(n, 0.001, 0.02) * g


def redoble(t0, t1, buf, g0=0.1, g1=0.6):
    t = t0
    while t < t1:
        k = (t - t0) / (t1 - t0)
        n = int(0.06 * SR)
        x = filtro(rng.normal(0, 1, n), [1500, 6000], "band") * env(n, 0.001, 0.03)
        poner(buf, x, t, g0 + (g1 - g0) * k)
        t += 0.11 - 0.06 * k


def sub(f, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    a = np.minimum(1, t / 0.8) * np.minimum(1, (dur - t) / 0.8).clip(0)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t)) * a


# ------------------------------------------------------------------ efectos
def woosh(dur=0.5, g=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = rng.normal(0, 1, n)
    k = t / dur
    a = np.sin(np.pi * k) ** 2
    lo = filtro(x, 500)
    hi = filtro(x, 2500)
    return (lo * (1 - k) + hi * k) * a * g


def boom(g=1.0, dur=2.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 45 * t * (1 + 0.6 * np.exp(-t / 0.1))) * np.exp(-t / 0.7)
    x += filtro(rng.normal(0, 1, n), 1200) * np.exp(-t / 0.35) * 0.8
    return x * g


def explosion(g=1.0):
    n = int(2.2 * SR)
    t = np.arange(n) / SR
    x = filtro(rng.normal(0, 1, n), 900) * (np.exp(-t / 0.5) + 0.3 * np.exp(-t / 0.05))
    x += np.sin(2 * np.pi * 38 * t) * np.exp(-t / 0.5) * 0.8
    return x * g


def golpe_sello(g=1.0):
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 90 * t) * np.exp(-t / 0.08)
    x += filtro(rng.normal(0, 1, n), 2500) * np.exp(-t / 0.02)
    return x * g


def crujido(g=1.0):  # hueso / rama
    n = int(0.25 * SR)
    x = np.zeros(n)
    for i in range(14):
        p = int(rng.uniform(0, 0.12) * SR)
        m = int(0.01 * SR)
        x[p : p + m] += filtro(rng.normal(0, 1, m), [800, 5000], "band") * rng.uniform(0.3, 1)
    return x * g


def pop(g=0.6):
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    f = 300 + 900 * np.exp(-t / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.06) * g


def brillo(g=0.4):
    out = np.zeros(int(1.0 * SR))
    for i, m in enumerate([84, 88, 91, 96]):
        poner(out, campana(nota(m), 0.8), i * 0.07, 0.5)
    return out * g


def graznido(g=0.6):
    out = np.zeros(int(1.0 * SR))
    for k in range(2):
        n = int(0.28 * SR)
        t = np.arange(n) / SR
        f0 = 520 - 120 * t / 0.28
        src = np.sign(np.sin(2 * np.pi * np.cumsum(f0) / SR)) + 0.4 * rng.normal(0, 1, n)
        x = filtro(src, [900, 2400], "band") * np.sin(np.pi * t / 0.28) ** 0.5
        poner(out, x, k * 0.38, 1.0)
    return out * g


def estatica(dur, g=0.15):
    n = int(dur * SR)
    x = filtro(rng.normal(0, 1, n), [1500, 5000], "band")
    x *= 0.6 + 0.4 * (rng.random(n // 2400 + 1).repeat(2400)[:n] > 0.3)
    return x * g


def fuego(dur, g=0.12):
    n = int(dur * SR)
    x = filtro(rng.normal(0, 1, n), 700) * 0.6
    for _ in range(int(dur * 14)):
        p = int(rng.uniform(0, dur) * SR)
        c = crujido(0.25)
        x[p : p + len(c)] += c[: max(0, min(len(c), n - p))]
    return x * g


def viento(dur, g=0.1):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return filtro(rng.normal(0, 1, n), 500) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * t)) * g


def pajaro(g=0.15):
    n = int(0.15 * SR)
    t = np.arange(n) / SR
    f = 3000 + 1500 * np.sin(2 * np.pi * 18 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.15) * g


def pasos(t0, t1, buf, cada=0.42, g=0.25):
    t = t0
    while t < t1:
        n = int(0.12 * SR)
        x = filtro(rng.normal(0, 1, n), 600) * env(n, 0.002, 0.03)
        poner(buf, x, t, g)
        t += cada


def alarma(dur, g=0.06):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 600 + 250 * np.sin(2 * np.pi * 0.7 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * g


# ------------------------------------------------------------------ música
mus = np.zeros(N)
fx = np.zeros(N)
BEAT = 0.6  # 100 bpm
ACORDES = [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]]  # Am F Dm E


def acorde_en(t):
    return ACORDES[int(t / (4 * BEAT)) % 4]


def seccion(id_, f0, f1, estilo):
    a, b = en(id_, f0), en(id_, f1)
    # pad de acordes por compás
    t = a - (a % (4 * BEAT))
    while t < b:
        ini, fin = max(t, a), min(t + 4 * BEAT, b)
        if fin - ini > 0.2:
            ac = acorde_en(t)
            g = {"epico": 0.35, "suave": 0.18, "tension": 0.22, "batalla": 0.3, "brillante": 0.28, "vacio": 0.12}[estilo]
            corte = 900 if estilo in ("tension", "vacio") else 1600
            poner(mus, pad([nota(m - 12) for m in ac], fin - ini, corte), ini, g)
            if estilo in ("epico", "batalla", "tension", "vacio"):
                poner(mus, sub(nota(ac[0] - 24), fin - ini), ini, 0.25)
        t += 4 * BEAT
    # pulsos
    k = int(np.ceil(a / (BEAT / 2)))
    while k * BEAT / 2 < b:
        tt = k * BEAT / 2
        ac = acorde_en(tt)
        paso = k % 8
        if estilo in ("suave", "brillante"):
            if paso % 2 == 0:
                m = ac[[0, 1, 2, 1][(paso // 2) % 4]] + 12
                poner(mus, campana(nota(m), 0.9) if estilo == "suave" else pluck(nota(m), 0.5), tt, 0.16)
            if estilo == "brillante" and paso % 2 == 1:
                poner(mus, hat(0.12), tt)
        if estilo in ("epico", "batalla"):
            poner(mus, pluck(nota(ac[0] - 12), 0.25, 1500), tt, 0.22)
            if paso in (0, 3, 6) or (estilo == "batalla" and paso in (0, 2, 3, 4, 6, 7)):
                poner(mus, taiko(0.55 if paso == 0 else 0.35), tt)
            poner(mus, hat(0.08), tt + BEAT / 4)
        if estilo == "tension":
            poner(mus, hat(0.14), tt)  # reloj
            if paso == 0:
                poner(mus, taiko(0.35, 70), tt)
        if estilo == "vacio" and paso == 0:
            poner(mus, campana(nota(ac[0] + 24), 1.5), tt, 0.08)
        k += 1


def tambor_guerra(t0, t1, buf, g=0.4):
    t = t0
    k = 0
    while t < t1:
        poner(buf, taiko(g if k % 4 == 0 else g * 0.6, 70), t)
        t += BEAT
        k += 1


seccion("gancho", 0, 1, "epico")
seccion("edad0", 0, 1, "suave")
seccion("edad7", 0, 0.42, "suave")
seccion("edad7", 0.42, 1, "tension")
seccion("edad20", 0, 1, "epico")
seccion("edad50", 0, 0.45, "vacio")
seccion("edad50", 0.45, 1, "brillante")
seccion("edad60", 0, 0.42, "batalla")
seccion("edad60", 0.42, 0.78, "vacio")
seccion("edad60", 0.78, 1, "epico")
seccion("termopilas", 0, 1, "tension")
seccion("traicion", 0, 0.3, "batalla")
seccion("traicion", 0.3, 0.68, "tension")
seccion("traicion", 0.68, 1, "vacio")
seccion("legado", 0, 0.5, "vacio")
seccion("legado", 0.5, 1, "brillante")
seccion("final", 0, 1, "tension")
poner(mus, pad([nota(45), nota(52), nota(57), nota(60)], 2.2, 1200), en("final", 1) - 1.6, 0.35)
for t, g in [(0.0, 0.9), (en("edad20", 0.75), 0.6), (en("edad50", 0.45), 0.7), (en("edad60", 0.78), 0.9),
             (en("termopilas", 0.62), 1.0), (en("legado", 0.5), 0.8), (en("final", 0.45), 0.7)]:
    poner(mus, taiko(g, 60), t)

# ------------------------------------------------------------------ efectos
poner(fx, boom(0.6), 0.0)
poner(fx, viento(ESC["gancho"][1], 0.08), 0.0)
cortes = [ESC[e][0] for e in ESC if e != "gancho"] + [
    en("edad7", 0.42), en("edad50", 0.45), en("edad60", 0.42), en("edad60", 0.78),
    en("traicion", 0.3), en("traicion", 0.68), en("legado", 0.5)]
for t in cortes:
    poner(fx, woosh(0.45, 0.35), t - 0.3)
poner(fx, pop(0.5), en("edad0", 0.78))
for i in range(3):
    poner(fx, pop(0.35), en("edad7", 0) + 0.3 + i * 0.27)
poner(fx, woosh(0.4, 0.3), en("edad7", 0.42 + 0.58 * 0.6))
poner(fx, brillo(0.35), en("edad7", 0.42 + 0.58 * 0.78))
poner(fx, golpe_sello(0.7), en("edad20", 0.45))
poner(fx, brillo(0.45), en("edad50", 0.45) + 0.1)
poner(fx, estatica(en("edad60", 0.78) - en("edad60", 0.42), 0.05), en("edad60", 0.42))
tambor_guerra(en("edad60", 0.78), ESC["edad60"][1], fx, 0.3)
poner(fx, golpe_sello(1.0), en("termopilas", 0.62))
d = ESC["traicion"][1] - ESC["traicion"][0]
for k in range(3):
    t0 = en("traicion", 0.3 * k / 3)
    for m in range(4):
        poner(fx, crujido(0.5), t0 + 0.2 + m * 0.35)
        poner(fx, golpe_sello(0.35), t0 + 0.25 + m * 0.35)
pasos(en("traicion", 0.3), en("traicion", 0.68), fx, 0.3, 0.18)
poner(fx, woosh(1.5, 0.15), en("traicion", 0.75))
poner(fx, viento(ESC["legado"][1] - ESC["legado"][0], 0.07), ESC["legado"][0])
poner(fx, brillo(0.5), en("legado", 0.5) + 0.1)
poner(fx, pop(0.5), en("final", 0.45))


# ------------------------------------------------------------------ mezcla
def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x**2)) + 1e-9)


voz_path = os.path.join(RAIZ, "public/voz.wav")
mus *= 10 ** ((-20 - rms_db(mus)) / 20)
fx *= 10 ** ((-24 - rms_db(fx)) / 20)
if os.path.exists(voz_path):
    v, vsr = sf.read(voz_path)
    if v.ndim > 1:
        v = v.mean(axis=1)
    if vsr != SR:
        from scipy.signal import resample_poly

        v = resample_poly(v, SR, vsr)
    v = v[:N] if len(v) >= N else np.pad(v, (0, N - len(v)))
    voz_activa = v[np.abs(v) > 0.02]
    v *= 10 ** ((-17 - rms_db(voz_activa)) / 20) if len(voz_activa) else 1
    # ducking: baja la música mientras hay voz
    envv = np.convolve(np.abs(v), np.ones(4800) / 4800, mode="same")
    duck = 1 - 0.55 * np.clip(envv / (envv.max() * 0.25 + 1e-9), 0, 1)
    mus *= 10 ** (-6 / 20) * duck
    fx *= 10 ** (-4 / 20)
    mezcla = v + mus + fx
    print("voz incluida")
else:
    mezcla = mus + fx
    print("sin voz (solo música y efectos)")

pico = np.max(np.abs(mezcla))
mezcla *= min(1.0, 0.89 / pico) if pico > 0 else 1
mezcla = np.tanh(mezcla * 1.1) / np.tanh(1.1)
fade = int(0.5 * SR)
mezcla[-fade:] *= np.linspace(1, 0, fade)
est = np.stack([mezcla, mezcla], axis=1)
sf.write(os.path.join(RAIZ, "public/mezcla.wav"), est, SR, subtype="PCM_16")
print("ok", round(len(mezcla) / SR, 2), "s")
