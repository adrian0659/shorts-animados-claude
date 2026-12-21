#!/usr/bin/env python3
"""Música de tensión original y efectos para shorts de narco. Solo necesita numpy.

Uso:
  python musica.py <carpeta public/> --duracion 58 [--golpes 3.2,11.5,30] [--semilla 7]

Escribe:
  public/musica.wav           cama oscura: dron grave, latido, cuerdas tensas y tic-tac
  public/sonidos/golpe.wav    impacto cinematográfico (para revelaciones y cifras)
  public/sonidos/whoosh.wav   barrido de aire (cambio de escena con «golpe»)
  public/sonidos/flash.wav    disparo de cámara / flash (fichas, fotos)
  public/sonidos/tecla.wav    golpe de máquina de escribir (títulos)
  public/sonidos/sube.wav     subida de tensión de 2 s (antes del momento fuerte)

--golpes: segundos donde la música hace un «drop» (silencio corto + golpe grave).
Todo es sintetizado aquí: sin derechos de autor de terceros.
"""
import argparse
import os
import wave

import numpy as np

SR = 48000


def t_(d):
    return np.arange(int(d * SR)) / SR


def filtro(x, lo=None, hi=None):
    """Pasa-banda por FFT (suave, sin dependencias)."""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    g = np.ones_like(f)
    if hi:
        g *= 1 / np.sqrt(1 + (f / hi) ** 8)
    if lo:
        g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 8)
    return np.fft.irfft(X * g, n)


def env(n, a, r, sus=1.0):
    e = np.ones(n) * sus
    na, nr = int(a * SR), int(r * SR)
    na = min(na, n)
    e[:na] = np.linspace(0, 1, na) ** 2 if na else e[:na]
    if nr and nr < n:
        e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e


def norm(x, pico=0.9):
    m = np.max(np.abs(x)) or 1
    return x / m * pico


def reverb(x, seg=2.2, mezcla=0.25, semilla=1):
    rng = np.random.default_rng(semilla)
    n = int(seg * SR)
    ir = rng.standard_normal(n) * np.exp(-np.linspace(0, 7, n))
    ir = filtro(ir, hi=5000)
    y = np.fft.irfft(np.fft.rfft(x, len(x) + n) * np.fft.rfft(ir, len(x) + n))[: len(x)]
    return x * (1 - mezcla) + norm(y, np.max(np.abs(x))) * mezcla


def guardar(ruta, x):
    x = np.clip(x, -1, 1)
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    datos = (x * 32767).astype(np.int16)
    with wave.open(ruta, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(datos.tobytes())


def cama(dur, golpes, semilla):
    rng = np.random.default_rng(semilla)
    t = t_(dur)
    n = len(t)
    # Dron grave en Re (D1 + D2 + quinta), con respiración lenta.
    resp = 0.75 + 0.25 * np.sin(2 * np.pi * t / 7.3)
    dron = (np.sin(2 * np.pi * 36.71 * t) + 0.6 * np.sin(2 * np.pi * 73.42 * t + 0.3)
            + 0.25 * np.sin(2 * np.pi * 110.0 * t + 1.1)) * resp
    # Cuerdas tensas: cluster de sierras desafinadas (Re, Mib, La) filtradas.
    cuerdas = np.zeros(n)
    for fr in (293.66, 311.13, 440.0, 587.33):
        for det in (-0.4, 0.35):
            ph = rng.uniform(0, 1)
            cuerdas += 2 * (((fr + det) * t + ph) % 1) - 1
    cuerdas = filtro(cuerdas, lo=200, hi=1800)
    cuerdas *= (0.35 + 0.65 * np.clip(t / dur, 0, 1)) * (0.8 + 0.2 * np.sin(2 * np.pi * t / 3.1))
    # Latido grave (como corazón) cada 0.92 s.
    lat = np.zeros(n)
    golpe_l = np.sin(2 * np.pi * 52 * t_(0.35)) * np.exp(-t_(0.35) * 14)
    for k, s in enumerate(np.arange(0.4, dur, 0.92)):
        for off, amp in ((0, 1.0), (0.18, 0.6)):
            i = int((s + off) * SR)
            j = min(n, i + len(golpe_l))
            if i < n:
                lat[i:j] += golpe_l[: j - i] * amp
    # Tic-tac de reloj muy bajo.
    tic = np.zeros(n)
    clic = filtro(rng.standard_normal(int(0.012 * SR)), lo=3000) * np.exp(-np.linspace(0, 8, int(0.012 * SR)))
    for k, s in enumerate(np.arange(0.2, dur, 0.5)):
        i = int(s * SR)
        j = min(n, i + len(clic))
        tic[i:j] += clic[: j - i] * (1.0 if k % 2 == 0 else 0.6)
    mezcla = (0.55 * norm(dron) + 0.22 * norm(cuerdas) + 0.5 * norm(lat) + 0.08 * norm(tic))
    # Drops: 0.35 s de casi silencio antes de cada golpe y un impacto grave.
    for g in golpes:
        i0, i1 = int((g - 0.35) * SR), int(g * SR)
        if 0 <= i0 < n:
            e = np.ones(n)
            e[i0:i1] = np.linspace(1, 0.08, i1 - i0)
            e[i1:min(n, i1 + int(0.15 * SR))] = np.linspace(0.08, 1, min(n, i1 + int(0.15 * SR)) - i1)
            mezcla *= e
            imp = impacto() * 0.9
            j = min(n, i1 + len(imp))
            mezcla[i1:j] += imp[: j - i1]
    mezcla = reverb(mezcla, 2.6, 0.22, semilla)
    mezcla *= env(n, 1.2, 1.5)
    return norm(mezcla, 0.7)


def impacto():
    t = t_(2.2)
    caida = 75 * np.exp(-t * 3) + 28
    fase = 2 * np.pi * np.cumsum(caida) / SR
    cuerpo = np.sin(fase) * np.exp(-t * 2.2)
    ruido = filtro(np.random.default_rng(3).standard_normal(len(t)), lo=60, hi=2500) * np.exp(-t * 18)
    return norm(reverb(cuerpo + 0.5 * norm(ruido), 2.0, 0.3, 4), 0.95)


def whoosh():
    rng = np.random.default_rng(5)
    t = t_(0.9)
    x = rng.standard_normal(len(t))
    # barrido: ventana de frecuencias que sube y baja
    partes = []
    for k in range(9):
        c = 300 * (2 ** (k * 0.55))
        partes.append(filtro(x, lo=c * 0.7, hi=c * 1.4) * np.exp(-((t - 0.1 - k * 0.06) ** 2) / 0.02))
    y = sum(partes)
    return norm(y * env(len(t), 0.25, 0.4), 0.8)


def flash():
    rng = np.random.default_rng(9)
    t = t_(0.45)
    clic = filtro(rng.standard_normal(len(t)), lo=1500) * np.exp(-t * 60)
    carga = np.sin(2 * np.pi * (3000 + 6000 * t) * t) * np.exp(-t * 9) * 0.15
    return norm(reverb(clic + carga, 0.6, 0.15, 9), 0.85)


def tecla():
    rng = np.random.default_rng(11)
    t = t_(0.18)
    x = filtro(rng.standard_normal(len(t)), lo=900, hi=6000) * np.exp(-t * 70)
    x += 0.5 * np.sin(2 * np.pi * 180 * t) * np.exp(-t * 40)
    return norm(x, 0.8)


def sube():
    rng = np.random.default_rng(13)
    t = t_(2.0)
    x = filtro(rng.standard_normal(len(t)), lo=200, hi=7000) * (t / 2.0) ** 2.5
    tono = np.sin(2 * np.pi * np.cumsum(60 + 340 * (t / 2) ** 2) / SR) * (t / 2) ** 2
    return norm(0.6 * norm(x) + 0.5 * tono, 0.85)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('public')
    ap.add_argument('--duracion', type=float, required=True)
    ap.add_argument('--golpes', default='')
    ap.add_argument('--semilla', type=int, default=7)
    a = ap.parse_args()
    golpes = [float(g) for g in a.golpes.split(',') if g.strip()]
    os.makedirs(os.path.join(a.public, 'sonidos'), exist_ok=True)
    guardar(os.path.join(a.public, 'musica.wav'), cama(a.duracion + 1.0, golpes, a.semilla))
    for nombre, fn in (('golpe', impacto), ('whoosh', whoosh), ('flash', flash), ('tecla', tecla), ('sube', sube)):
        guardar(os.path.join(a.public, 'sonidos', f'{nombre}.wav'), fn())
    print('listo: musica.wav y sonidos/{golpe,whoosh,flash,tecla,sube}.wav')


if __name__ == '__main__':
    main()
