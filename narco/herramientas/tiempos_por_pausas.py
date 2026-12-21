#!/usr/bin/env python3
"""Calcula tiempos por palabra SIN servicio de transcripción, usando las pausas del audio.

Sirve cuando la voz llega sin tiempos (por ejemplo, una toma de ElevenLabs que no trae la lista "words").
1. Detecta los tramos con voz (ffmpeg silencedetect).
2. Reparte las palabras del guion entre esos tramos con programación dinámica: los cortes caen de preferencia
   después de un signo (. , : ; ? !) y cada tramo recibe un número de letras proporcional a lo que dura.
3. Dentro de cada tramo reparte el tiempo según el largo de cada palabra.
Es preciso a nivel de frase (lo que necesita sincronizar.py); a nivel de sílaba no lo es.

Uso:
  python tiempos_por_pausas.py voz_original.mp3 guion.txt palabras_estimadas.json [--umbral -35] [--pausa 0.22]
Después úsalo igual que la lista de ElevenLabs: ritmo.py voz_original.mp3 palabras_estimadas.json public/
"""
import argparse
import json
import re
import subprocess


def tramos_de_voz(audio, umbral, pausa):
    r = subprocess.run(['ffmpeg', '-i', audio, '-af', f'silencedetect=noise={umbral}dB:d={pausa}', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', audio],
                               capture_output=True, text=True).stdout)
    ini = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', r)]
    fin = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r)]
    tramos, t = [], 0.0
    for s, e in zip(ini, fin + [dur] * (len(ini) - len(fin))):
        if s - t > 0.08:
            tramos.append((t, s))
        t = e
    if dur - t > 0.08:
        tramos.append((t, dur))
    return tramos


def palabras_del_guion(ruta):
    out = []
    for l in open(ruta, encoding='utf-8'):
        l = l.strip()
        if not l or l.startswith('#'):
            continue
        if l.startswith('[') and ']' in l:
            l = l.split(']', 1)[1]
        out += l.split()
    return out


def peso(p):
    # Los números se leen largos («2016» = «dos mil dieciséis»).
    n = sum(len(x) * 4 for x in re.findall(r'\d+', p))
    return len(re.sub(r'\d', '', p)) + n + 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('audio')
    ap.add_argument('guion')
    ap.add_argument('salida')
    ap.add_argument('--umbral', type=float, default=-35)
    ap.add_argument('--pausa', type=float, default=0.22)
    a = ap.parse_args()
    T = tramos_de_voz(a.audio, a.umbral, a.pausa)
    W = palabras_del_guion(a.guion)
    w = [peso(p) for p in W]
    pref = [0]
    for x in w:
        pref.append(pref[-1] + x)
    k = sum(e - s for s, e in T) / pref[-1]  # segundos por unidad de peso
    corte_ok = [bool(re.search(r'[.,:;?!…]$', p)) for p in W]
    n, m = len(W), len(T)
    INF = float('inf')
    # dp[j][i]: costo mínimo de poner las primeras i palabras en los primeros j tramos
    dp = [[INF] * (n + 1) for _ in range(m + 1)]
    atras = [[0] * (n + 1) for _ in range(m + 1)]
    dp[0][0] = 0
    for j in range(1, m + 1):
        d = T[j - 1][1] - T[j - 1][0]
        for i in range(1, n + 1):
            mejor, arg = INF, 0
            for h in range(max(0, i - 40), i):
                if dp[j - 1][h] == INF:
                    continue
                c = dp[j - 1][h] + ((pref[i] - pref[h]) * k - d) ** 2
                if i < n and not corte_ok[i - 1]:
                    c += 0.6  # cortar a media frase cuesta
                if c < mejor:
                    mejor, arg = c, h
            dp[j][i], atras[j][i] = mejor, arg
    # reconstruye
    grupos, i = [], n
    for j in range(m, 0, -1):
        h = atras[j][i]
        grupos.append((h, i, T[j - 1]))
        i = h
    grupos.reverse()
    res = []
    for h, i, (s, e) in grupos:
        tot = pref[i] - pref[h] or 1
        t = s
        for q in range(h, i):
            dt = (e - s) * w[q] / tot
            res.append({'palabra': W[q], 'inicio': round(t, 3), 'fin': round(t + dt, 3)})
            t += dt
    json.dump(res, open(a.salida, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'{len(T)} tramos de voz · {len(res)} palabras → {a.salida}')
    for h, i, (s, e) in grupos:
        print(f'  {s:6.2f}–{e:6.2f}  {" ".join(W[h:i])[:70]}')


if __name__ == '__main__':
    main()
