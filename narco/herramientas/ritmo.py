#!/usr/bin/env python3
"""Ajusta el ritmo de la narración: acorta pausas largas y acelera sin cambiar el tono.
Los shorts de este estilo van a 3.0–3.6 palabras por segundo, casi sin silencios.

Uso:
  python ritmo.py voz_original.mp3 palabras_originales.json public/ [--velocidad 1.15] [--pausa 0.28]

- palabras_originales.json puede venir de ElevenLabs (lista "words" con text/start/end, como la que devuelve
  la herramienta de voz o la transcripción) o de voz.py (palabra/inicio/fin).
- --pausa: ninguna pausa entre palabras quedará más larga que esto (segundos, antes de acelerar).
- --velocidad: 1.0 = igual; 1.15 = 15 % más rápido (atempo de ffmpeg, no cambia el tono).
Escribe public/voz.mp3 y public/palabras.json con los tiempos nuevos. Necesita ffmpeg.
"""
import argparse
import json
import os
import subprocess


def leer_palabras(ruta):
    d = json.load(open(ruta, encoding='utf-8'))
    if isinstance(d, dict):
        d = d.get('words') or d.get('palabras') or []
    out = []
    for w in d:
        if 'palabra' in w:
            out.append((w['palabra'], float(w['inicio']), float(w['fin'])))
        elif w.get('type', 'word') == 'word' and w.get('text', '').strip():
            out.append((w['text'].strip(), float(w['start']), float(w['end'])))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('audio')
    ap.add_argument('palabras')
    ap.add_argument('carpeta')
    ap.add_argument('--velocidad', type=float, default=1.15)
    ap.add_argument('--pausa', type=float, default=0.28)
    a = ap.parse_args()
    pal = leer_palabras(a.palabras)
    margen = 0.04
    # Tramos a conservar: desde el inicio de cada palabra hasta el fin (+ la pausa permitida).
    tramos = []
    for i, (_, s, e) in enumerate(pal):
        ini = max(0.0, s - margen) if i == 0 else s
        sig = pal[i + 1][1] if i + 1 < len(pal) else e + 0.5
        fin = min(sig, e + a.pausa)
        if tramos and ini <= tramos[-1][1] + 1e-3:
            tramos[-1][1] = fin
        else:
            tramos.append([ini, fin])
    # Mapa de tiempos viejo → nuevo (antes de acelerar)
    nuevas, acum = [], 0.0
    j = 0
    for (txt, s, e) in pal:
        while not (tramos[j][0] - 1e-3 <= s <= tramos[j][1] + 1e-3):
            acum += tramos[j][1] - tramos[j][0]
            j += 1
        base = acum - tramos[j][0]
        nuevas.append({'palabra': txt, 'inicio': round((s + base) / a.velocidad, 3), 'fin': round((min(e, tramos[j][1]) + base) / a.velocidad, 3)})
    partes = ''.join(f'[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS[t{k}];' for k, (s, e) in enumerate(tramos))
    une = ''.join(f'[t{k}]' for k in range(len(tramos)))
    filtro = f'{partes}{une}concat=n={len(tramos)}:v=0:a=1[c];[c]atempo={a.velocidad}[o]'
    os.makedirs(a.carpeta, exist_ok=True)
    salida = os.path.join(a.carpeta, 'voz.mp3')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', a.audio, '-filter_complex', filtro, '-map', '[o]',
                    '-ar', '44100', '-b:a', '192k', salida], check=True)
    json.dump(nuevas, open(os.path.join(a.carpeta, 'palabras.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', salida],
                               capture_output=True, text=True).stdout)
    print(f'voz.mp3: {dur:.1f} s · {len(nuevas)} palabras · {len(nuevas) / dur:.2f} palabras/s')


if __name__ == '__main__':
    main()
