#!/usr/bin/env python3
"""Pone los tiempos (inicio/fin) de cada escena del plan a partir de palabras.json.

Cada escena del plan lleva "texto": el pedazo exacto de narración que se oye mientras está en pantalla.
El script recorre las palabras en orden y asigna a cada escena el tiempo de su primera y última palabra.
Las escenas quedan pegadas (sin huecos): cada una termina donde empieza la siguiente.

Uso:
  python sincronizar.py public/plan.json public/palabras.json [--antes 0.12]

--antes: segundos que la imagen entra ANTES de su primera palabra (por defecto 0.12 s).
También imprime una tabla para revisar y avisa si una escena dura menos de 1.2 s o más de 6 s.
"""
import argparse
import json
import re
import unicodedata


def limpia(p):
    p = unicodedata.normalize('NFD', p.lower())
    p = ''.join(c for c in p if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9ñ]', '', p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('plan')
    ap.add_argument('palabras')
    ap.add_argument('--antes', type=float, default=0.12)
    a = ap.parse_args()
    plan = json.load(open(a.plan, encoding='utf-8'))
    d = json.load(open(a.palabras, encoding='utf-8'))
    if isinstance(d, dict):
        d = d.get('words') or d.get('palabras') or []
    d = [w if 'palabra' in w else {'palabra': w['text'], 'inicio': w['start'], 'fin': w['end']}
         for w in d if 'palabra' in w or w.get('type', 'word') == 'word']
    pal = [p for p in d if limpia(p['palabra'])]
    lim = [limpia(p['palabra']) for p in pal]
    i = 0
    tiempos = []
    for n, e in enumerate(plan['escenas']):
        objetivo = [limpia(w) for w in e.get('texto', '').split() if limpia(w)]
        if not objetivo:
            raise SystemExit(f'La escena {n + 1} no tiene "texto".')
        # busca la primera palabra cerca de la posición actual (tolera pequeñas diferencias)
        inicio = None
        for j in range(i, min(len(lim), i + 25)):
            if lim[j] == objetivo[0] or (len(objetivo) > 1 and lim[j] == objetivo[1]):
                inicio = j
                break
        if inicio is None:
            inicio = i
        fin = min(len(pal) - 1, inicio + len(objetivo) - 1)
        # ajusta el fin buscando la última palabra de la escena cerca del final esperado
        for j in range(max(inicio, fin - 4), min(len(lim), fin + 5)):
            if lim[j] == objetivo[-1]:
                fin = j
                break
        tiempos.append((pal[inicio]['inicio'], pal[fin]['fin']))
        i = fin + 1
    esc = plan['escenas']
    for n, e in enumerate(esc):
        e['inicio'] = round(0.0 if n == 0 else max(0, tiempos[n][0] - a.antes), 3)
    for n, e in enumerate(esc):
        e['fin'] = round(esc[n + 1]['inicio'] if n + 1 < len(esc) else tiempos[n][1] + 0.35, 3)
    json.dump(plan, open(a.plan, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f'{"#":>3} {"inicio":>7} {"fin":>7} {"dura":>5}  texto')
    for n, e in enumerate(esc):
        d = e['fin'] - e['inicio']
        aviso = '  ← muy corta' if d < 1.2 else '  ← muy larga, pártela' if d > 6 else ''
        print(f'{n + 1:>3} {e["inicio"]:7.2f} {e["fin"]:7.2f} {d:5.2f}  {e["texto"][:50]}{aviso}')
    if i < len(pal) - 1:
        print(f'Aviso: sobran {len(pal) - i} palabras de la voz sin escena. Revisa los "texto" del plan.')


if __name__ == '__main__':
    main()
