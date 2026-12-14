"""Ajusta los tiempos de las escenas a tu voz grabada.

Uso:
  python3 scripts/sincronizar.py ruta/a/tu_voz.(mp3|m4a|wav|ogg)

Qué hace:
  1. Convierte tu grabación a public/voz.wav (mono, 48 kHz) y recorta el silencio del principio.
  2. Busca las pausas más largas (una menos que el número de escenas) (las que dejas entre una edad y la siguiente) y las usa como cortes de escena.
  3. Escribe src/tiempos.json. Los subtítulos se reparten dentro de cada escena según el largo de cada frase.
Después:  python3 scripts/audio.py  &&  ./render.sh video
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
IDS = [e["id"] for e in json.load(open(os.path.join(RAIZ, "src/tiempos.json")))["escenas"]]
NC = len(IDS) - 1  # número de pausas largas a buscar

if len(sys.argv) < 2:
    sys.exit(__doc__)
destino = os.path.join(RAIZ, "public/voz.wav")
subprocess.run(
    ["ffmpeg", "-y", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", str(SR),
     "-af", "highpass=f=70,silenceremove=start_periods=1:start_threshold=-45dB", destino],
    check=True,
)
v, _ = sf.read(destino)

# energía en ventanas de 20 ms
win = int(0.02 * SR)
n = len(v) // win
e = np.sqrt(np.mean(v[: n * win].reshape(n, win) ** 2, axis=1))
umbral = max(np.percentile(e, 30) * 1.5, e.max() * 0.03)
voz = e > umbral
# rellena huecos muy cortos (entre palabras)
pausas = []
i = 0
while i < n:
    if not voz[i]:
        j = i
        while j < n and not voz[j]:
            j += 1
        if i > 0 and j < n:
            pausas.append((i * 0.02, j * 0.02))
        i = j
    else:
        i += 1
fin_voz = (np.nonzero(voz)[0][-1] + 1) * 0.02 if voz.any() else len(v) / SR

largas = sorted(pausas, key=lambda p: p[1] - p[0], reverse=True)[:NC]
if len(largas) < NC:
    sys.exit(f"Solo encontré {len(largas)} pausas. Deja ~1 segundo de silencio entre cada edad y vuelve a intentarlo.")
largas.sort()
cortes = [0.0] + [round(a + (b - a) * 0.6, 2) for a, b in largas] + [round(fin_voz + 1.2, 2)]
escenas = [{"id": IDS[k], "inicio": cortes[k], "fin": cortes[k + 1]} for k in range(len(IDS))]
for e_ in escenas:
    print(f"{e_['id']:>7}: {e_['inicio']:6.2f} - {e_['fin']:6.2f}  ({e_['fin'] - e_['inicio']:.1f} s)")
json.dump({"fuente": os.path.basename(sys.argv[1]), "escenas": escenas, "frases": None},
          open(os.path.join(RAIZ, "src/tiempos.json"), "w"), indent=2, ensure_ascii=False)
print("src/tiempos.json actualizado. Revisa que cada edad caiga en su escena.")
