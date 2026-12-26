#!/usr/bin/env python3
"""Render del plan con varios procesos, y efectos de sonido opcionales para las tomas de mapa.

Uso: python3 render_rapido.py plan.json
En el plan, "efectos": 0.5 agrega (a ese volumen) viento al volar por el planeta, campanazo al encender el
territorio y golpe en cada destello. Los sonidos se sintetizan aquí, no usan archivos de nadie.
"""
import json
import os
import subprocess
import sys
import time
import wave
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motor_comic as mc  # noqa: E402

SR = 44100


def efectos(vistas, total, salida, vol):
    pista, rng = np.zeros(int((total + 2) * SR)), np.random.default_rng(3)

    def poner(x, t):
        i = max(0, int(t * SR))
        if i >= len(pista):
            return
        x = x[:len(pista) - i]
        pista[i:i + len(x)] += x

    def viento(d):
        n = int(d * SR)
        r, y, s = rng.normal(size=n), np.zeros(n), np.linspace(0, 1, n)
        k, a = 0.02 + 0.16 * np.sin(np.pi * s) ** 2, 0.0
        for i in range(n):  # paso bajo que se abre y se cierra
            a += k[i] * (r[i] - a)
            y[i] = a
        return y * np.sin(np.pi * s) ** 1.5 * 1.3

    def campana(f, d=0.9):
        s = np.arange(int(d * SR)) / SR
        return sum(np.sin(2 * np.pi * f * m * s) * g for m, g in ((1, .5), (2.01, .25), (3.02, .12))) * np.exp(-5 * s) * .5

    def golpe():
        s = np.arange(int(0.8 * SR)) / SR
        return (np.sin(2 * np.pi * (45 * s + 6 * (1 - np.exp(-18 * s)))) * np.exp(-6 * s) + rng.normal(size=len(s)) * .25 * np.exp(-28 * s)) * .9

    for v, a, b in vistas:
        if "mapa" in v and v.get("num"):
            tp = v.get("enciende", 0.75)
            poner(viento(tp + 0.25), a)
            poner(campana(660), a + tp)
            poner(golpe() * .5, a + tp)
        elif "mapa" in v:
            t0, dur = v.get("enciende", 0.9), b - a
            for i in range(9):
                poner(campana(520 * 2 ** (i / 9), 0.35) * .35, a + t0 + i / 8 * max(0.6, dur - 1.9))
        if v.get("entrada"):
            poner(golpe(), a)
    x = (np.tanh(pista[:int(total * SR)] * vol) * 32000).astype(np.int16)
    with wave.open(salida, "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
        w.writeframes(x.tobytes())


ruta = os.path.abspath(sys.argv[1])
base = os.path.dirname(ruta)
with open(ruta) as fh:
    plan = json.load(fh)
if plan.get("musica"):
    sys.exit("El render rápido no mezcla música: usa motor_comic.py.")
mc.COMPLETO = plan.get("encuadre") == "completo"
if plan.get("formato") == "horizontal":
    mc.ANCHO, mc.ALTO = 1920, 1080
tiempos, total = mc.tiempos_tomas(plan, base)
vistas = mc.lista_vistas(plan, tiempos)


def cuadro(f):
    t = f / mc.FPS
    k = max(i for i, x in enumerate(vistas) if i == 0 or t >= x[1])
    v, a, b = vistas[k]
    return mc.cuadro(v, base, (t - a) / max(0.01, b - a), t - a).tobytes()


def main():
    ini, n = time.time(), int(round(total * mc.FPS))
    salida = os.path.join(base, plan["salida"])
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    tmp, wav = salida + ".sinaudio.mp4", salida + ".efectos.wav"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{mc.ANCHO}x{mc.ALTO}",
                           "-r", str(mc.FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                           "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as p:
        for b in p.imap(cuadro, range(n), chunksize=6):
            ff.stdin.write(b)
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg falló al codificar el video")
    cmd, filtros, pistas = ["ffmpeg", "-y", "-v", "error", "-i", tmp], [], []
    if plan.get("voz"):
        cmd += ["-i", os.path.join(base, plan["voz"])]
        filtros.append("[1:a]loudnorm=I=-14:TP=-1.5,aresample=44100[v]")
        pistas.append("[v]")
    if plan.get("efectos"):
        efectos(vistas, total, wav, plan["efectos"])
        cmd += ["-i", wav]
        pistas.append(f"[{len(pistas) + 1}:a]")
    if pistas:
        filtros.append(f"{''.join(pistas)}amix=inputs={len(pistas)}:normalize=0:duration=longest,alimiter=limit=0.84:level=0[a]")
        cmd += ["-filter_complex", ";".join(filtros), "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    subprocess.run(cmd + ["-c:v", "copy", "-t", f"{total:.2f}", "-movflags", "+faststart", salida], check=True)
    for x in (tmp, wav):
        if os.path.exists(x):
            os.remove(x)
    print(f"Listo: {salida}  {n} cuadros en {time.time() - ini:.0f} s")


if __name__ == "__main__":
    main()
