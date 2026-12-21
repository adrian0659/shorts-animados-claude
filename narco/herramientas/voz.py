#!/usr/bin/env python3
"""Voz del narrador y tiempos por palabra con ElevenLabs (solo biblioteca estándar de Python).

Necesita la variable de entorno ELEVENLABS_API_KEY (nunca la escribas en el chat ni en un archivo del proyecto).

1) Generar la voz desde el guion:
   python voz.py generar guion.txt public/ --voz <voice_id> [--modelo eleven_multilingual_v2] [--velocidad 1.05]
   → public/voz.mp3 y public/palabras.json

2) Si grabaste tu propia voz, saca solo los tiempos:
   python voz.py transcribir public/voz.mp3 public/
   → public/palabras.json

3) Ver voces disponibles:
   python voz.py voces

palabras.json = [{"palabra": "En", "inicio": 0.05, "fin": 0.18}, ...]
"""
import base64
import json
import os
import sys
import urllib.request
import uuid

API = 'https://api.elevenlabs.io/v1'


def clave():
    k = os.environ.get('ELEVENLABS_API_KEY')
    if not k:
        sys.exit('Falta ELEVENLABS_API_KEY. Configúrala en tu terminal (no la pegues en el chat).')
    return k


def pedir(url, datos=None, tipo='application/json'):
    req = urllib.request.Request(url, data=datos, method='POST' if datos else 'GET')
    req.add_header('xi-api-key', clave())
    if datos:
        req.add_header('Content-Type', tipo)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f'ElevenLabs respondió {e.code}: {e.read().decode()[:400]}')


def palabras_de_caracteres(al):
    chars = al['characters']
    ini = al['character_start_times_seconds']
    fin = al['character_end_times_seconds']
    out, actual, a, b = [], '', None, None
    for c, s, e in zip(chars, ini, fin):
        if c.isspace():
            if actual:
                out.append({'palabra': actual, 'inicio': round(a, 3), 'fin': round(b, 3)})
            actual, a = '', None
            continue
        if a is None:
            a = s
        actual += c
        b = e
    if actual:
        out.append({'palabra': actual, 'inicio': round(a, 3), 'fin': round(b, 3)})
    return out


def generar(guion, carpeta, voz, modelo, velocidad):
    texto = open(guion, encoding='utf-8').read()
    # Quita marcas de escena como [01] o líneas de comentario #
    lineas = []
    for l in texto.splitlines():
        l = l.strip()
        if not l or l.startswith('#'):
            continue
        if l.startswith('[') and ']' in l:
            l = l.split(']', 1)[1].strip()
        lineas.append(l)
    texto = ' '.join(lineas)
    cuerpo = {
        'text': texto,
        'model_id': modelo,
        'voice_settings': {'stability': 0.42, 'similarity_boost': 0.8, 'style': 0.35, 'use_speaker_boost': True, 'speed': velocidad},
    }
    r = pedir(f'{API}/text-to-speech/{voz}/with-timestamps?output_format=mp3_44100_192', json.dumps(cuerpo).encode())
    os.makedirs(carpeta, exist_ok=True)
    open(os.path.join(carpeta, 'voz.mp3'), 'wb').write(base64.b64decode(r['audio_base64']))
    pal = palabras_de_caracteres(r.get('alignment') or r['normalized_alignment'])
    json.dump(pal, open(os.path.join(carpeta, 'palabras.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'voz.mp3 + palabras.json ({len(pal)} palabras, {pal[-1]["fin"]:.1f} s)')


def transcribir(audio, carpeta):
    limite = uuid.uuid4().hex
    partes = []
    for k, v in (('model_id', 'scribe_v1'), ('language_code', 'spa'), ('timestamps_granularity', 'word')):
        partes.append(f'--{limite}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    nombre = os.path.basename(audio)
    partes.append(f'--{limite}\r\nContent-Disposition: form-data; name="file"; filename="{nombre}"\r\nContent-Type: application/octet-stream\r\n\r\n'.encode())
    partes.append(open(audio, 'rb').read())
    partes.append(f'\r\n--{limite}--\r\n'.encode())
    r = pedir(f'{API}/speech-to-text', b''.join(partes), f'multipart/form-data; boundary={limite}')
    pal = [{'palabra': w['text'].strip(), 'inicio': round(w['start'], 3), 'fin': round(w['end'], 3)}
           for w in r.get('words', []) if w.get('type', 'word') == 'word' and w['text'].strip()]
    json.dump(pal, open(os.path.join(carpeta, 'palabras.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(f'palabras.json ({len(pal)} palabras)')


def voces():
    for v in pedir(f'{API}/voices')['voices']:
        l = v.get('labels', {})
        print(v['voice_id'], '|', v['name'], '|', l.get('gender', ''), l.get('age', ''), l.get('accent', ''), l.get('description', '') or l.get('descriptive', ''))


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    g = sub.add_parser('generar')
    g.add_argument('guion')
    g.add_argument('carpeta')
    g.add_argument('--voz', required=True)
    g.add_argument('--modelo', default='eleven_multilingual_v2')
    g.add_argument('--velocidad', type=float, default=1.05)
    t = sub.add_parser('transcribir')
    t.add_argument('audio')
    t.add_argument('carpeta')
    sub.add_parser('voces')
    a = ap.parse_args()
    if a.cmd == 'generar':
        generar(a.guion, a.carpeta, a.voz, a.modelo, a.velocidad)
    elif a.cmd == 'transcribir':
        transcribir(a.audio, a.carpeta)
    else:
        voces()
