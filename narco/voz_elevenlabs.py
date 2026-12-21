#!/usr/bin/env python3
"""Genera la voz del short con ElevenLabs a partir del guion del plan (une el "texto" de todas las tomas).

Uso:
    python3 voz_elevenlabs.py plan.json VOICE_ID            # escribe la voz en el archivo "voz" del plan
    python3 voz_elevenlabs.py plan.json VOICE_ID --ver      # solo muestra el texto y cuántas palabras tiene

La clave se lee de la variable ELEVENLABS_API_KEY (nunca la pegues en el chat ni en el plan).
Ajustes pensados para narración de expediente: grave, pausada, sin actuación exagerada.
"""
import json
import os
import sys
import urllib.request

AJUSTES = {"stability": 0.55, "similarity_boost": 0.8, "style": 0.15, "use_speaker_boost": True, "speed": 0.92}


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    ruta_plan, voice_id = sys.argv[1], sys.argv[2]
    base = os.path.dirname(os.path.abspath(ruta_plan))
    with open(ruta_plan, encoding="utf-8") as fh:
        plan = json.load(fh)
    texto = " ".join(t["texto"].strip() for t in plan["tomas"] if t.get("texto"))
    n = len(texto.split())
    print(f"{n} palabras (~{n / 2.6:.0f} s a 2.6 palabras/s)\n{texto}\n")
    if "--ver" in sys.argv:
        return
    salida = os.path.join(base, plan.get("voz", "voz.mp3"))
    cuerpo = json.dumps({"text": texto, "model_id": plan.get("modelo_voz", "eleven_multilingual_v2"),
                         "voice_settings": plan.get("ajustes_voz", AJUSTES)}).encode()
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_192",
        data=cuerpo, method="POST",
        headers={"Content-Type": "application/json", "xi-api-key": os.environ.get("ELEVENLABS_API_KEY", "x")})
    with urllib.request.urlopen(req, timeout=300) as r, open(salida, "wb") as fh:
        fh.write(r.read())
    cache = os.path.splitext(salida)[0] + ".palabras.json"
    if os.path.exists(cache):  # la voz cambió: hay que volver a sacar los tiempos
        os.remove(cache)
    print(f"Voz: {salida}")


if __name__ == "__main__":
    main()
