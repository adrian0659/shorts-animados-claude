#!/usr/bin/env python3
"""Tomas del planeta Battleworld: la cámara vuela por el mapa, el territorio se enciende y sale su nombre.

En el plan, una viñeta de mapa lleva "mapa" en vez de "img":
  {"mapa": "paginas/mapa.jpg", "titulo": "BATTLEWORLD", "subtitulo": "41 DOMINIOS"}   # planeta completo, cascada de luces
  {"mapa": "paginas/mapa.jpg", "num": 1, "nombre": "GREENLAND"}                       # vuela del planeta al territorio 1
  {"mapa": "paginas/mapa.jpg", "num": 2, "nombre": "DYSTOPIA", "desde": 1}            # vuela del territorio 1 al 2
Opcionales: "desde": "planeta" (por defecto), "centro" o un número; "enciende": segundo en que se ilumina (0.75);
"color": [r, g, b]; "cerca": true = en los territorios que salen en las dos orillas (3, 37 y 38) la cámara se acerca al lado izquierdo;
"abre": false = el planeta completo entra sin el blanco inicial. La viñeta que sigue puede llevar "entrada": "destello" para salir del mapa con el destello verde.
Los territorios vienen de battleworld_territorios.png (lo genera separar_mapa.py).
"""
import functools
import os

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
VERDE = (40, 255, 70)
MX, MY = 900, 1700  # espacio negro alrededor del mapa, para que la cámara pueda alejarse
FUENTES = ["/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf",
           "/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf",
           "/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf"]


def suave(x):
    x = min(1.0, max(0.0, x))
    return x * x * x * (x * (6 * x - 15) + 10)


def rebote(x):
    """0 -> 1 pasándose un poquito, para que los textos entren con golpe."""
    x = min(1.0, max(0.0, x))
    return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2


@functools.lru_cache(None)
def etiquetas():
    return np.asarray(Image.open(os.path.join(AQUI, "battleworld_territorios.png")))


@functools.lru_cache(None)
def planeta(ruta):
    """El mapa recortado a su óvalo y puesto en el espacio: fondo oscuro, estrellas y halo azul."""
    src = Image.open(ruta).convert("RGB")
    masc = Image.fromarray(np.where(etiquetas() > 0, 255, 0).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
    W, H = src.width + 2 * MX, src.height + 2 * MY
    lienzo = Image.new("RGB", (W, H), (3, 5, 16))
    d, rng = ImageDraw.Draw(lienzo), np.random.default_rng(7)
    for x, y, b in zip(rng.uniform(0, W, 1500), rng.uniform(0, H, 1500), rng.uniform(70, 255, 1500)):
        r = 0.9 + b / 90
        d.ellipse((x - r, y - r, x + r, y + r), fill=(int(b * .8), int(b * .9), int(b)))
    grande = Image.new("L", (W, H))
    grande.paste(masc, (MX, MY))
    for radio, k in ((70, 0.55), (18, 0.9)):
        halo = grande.resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(radio / 8)).resize((W, H))
        lienzo.paste((40, 120, 235), (0, 0), halo.point(lambda v, k=k: int(v * k)))
    lienzo.paste(src, (MX, MY), masc)
    return lienzo


@functools.lru_cache(None)
def zona(n):
    """(caja, centro) del territorio n, en píxeles del mapa. El centro es el del pedazo más ancho."""
    ys, xs = np.where(etiquetas() == n)
    if not len(xs):
        raise SystemExit(f"No existe el territorio {n} en el mapa.")
    caja = tuple(float(np.percentile(c, q)) for q in (0.3, 99.7) for c in (xs, ys))
    if n in (3, 37, 38):  # están en los dos extremos: se apunta al lado izquierdo
        izq = xs < 1286
        return caja, (float(np.median(xs[izq])), float(np.median(ys[izq])))
    return caja, (float(np.median(xs)), float(np.median(ys)))


def encuadre(que, cerca=False):
    """(cx, cy, ancho) de la cámara en píxeles del mapa."""
    if que == "planeta":
        return 1286, 832, 1430
    if que == "centro":
        return 1280, 850, 620
    if que in (3, 37, 38):
        if not cerca:
            return 1286, 832, 1840
        ys, xs = np.where(etiquetas()[:, :1286] == que)
        ancho = max(430, (xs.max() - xs.min()) * 1.7, (ys.max() - ys.min()) * 1.05)
        return float((xs.min() + xs.max()) / 2 + 0.12 * ancho), float((ys.min() + ys.max()) / 2), float(ancho)
    (x0, y0, x1, y1), _ = zona(que)
    return (x0 + x1) / 2, (y0 + y1) / 2 + 0.05 * (y1 - y0), min(900, max(430, (x1 - x0) * 1.3, (y1 - y0) * 1.05))


@functools.lru_cache(60)
def capa(n, ancho_final):
    """Relleno, contorno y resplandor del territorio, en un recorte del mapa ampliado S veces."""
    (x0, y0, x1, y1), _ = zona(n)
    m = 60
    ox, oy = int(x0) - m, int(y0) - m
    S = min(3.0, max(1.0, 1080 / ancho_final))
    rec = np.zeros((int(y1 - y0) + 2 * m, int(x1 - x0) + 2 * m), np.uint8)
    et = etiquetas()
    ax, ay = max(0, ox), max(0, oy)
    trozo = et[ay:oy + rec.shape[0], ax:ox + rec.shape[1]] == n
    rec[ay - oy:ay - oy + trozo.shape[0], ax - ox:ax - ox + trozo.shape[1]] = trozo * 255
    im = Image.fromarray(rec).filter(ImageFilter.MedianFilter(7))
    im = im.resize((int(im.width * S), int(im.height * S)), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.6 * S))
    lleno = im.point(lambda v: min(255, max(0, int((v - 96) * 4))))
    px = S * ancho_final / 1080  # un píxel de pantalla medido en esta capa
    g = max(3, int(round(3.2 * px)) * 2 + 1)
    borde = ImageChops.subtract(lleno.filter(ImageFilter.MaxFilter(g)), lleno).filter(ImageFilter.GaussianBlur(0.6 * px))
    glow = ImageChops.lighter(borde, lleno.point(lambda v: v // 2)).filter(ImageFilter.GaussianBlur(13 * px))
    glow = glow.point(lambda v: min(255, int(v * 2.2)))
    return lleno, borde, glow, ox, oy, S


def a_pantalla(im, ox, oy, S, vista, W, H):
    x0, y0, k = vista  # esquina y píxeles de mapa por píxel de pantalla
    return im.transform((W, H), Image.AFFINE, (k * S, 0, (x0 - ox) * S, 0, k * S, (y0 - oy) * S), Image.BILINEAR)


@functools.lru_cache(30)
def _letrero(partes, tam):
    ruta = next((f for f in FUENTES if os.path.exists(f)), None)
    fu = ImageFont.truetype(ruta, tam) if ruta else ImageFont.load_default(tam)
    gr = max(4, tam // 9)
    ancho = int(sum(fu.getlength(t) for t, _ in partes)) + 6 * gr
    im = Image.new("RGBA", (ancho, int(tam * 1.5) + 2 * gr))
    for sombra in (True, False):
        x, d = 3 * gr, ImageDraw.Draw(im)
        for t, color in partes:
            if sombra:
                d.text((x + gr * .6, gr + gr), t, font=fu, fill=(0, 0, 0), stroke_width=gr, stroke_fill=(0, 0, 0))
            else:
                d.text((x, gr), t, font=fu, fill=color, stroke_width=gr, stroke_fill=(0, 0, 0))
            x += fu.getlength(t)
    return im


def letrero(im, partes, cx, cy, tam, e):
    """Texto con contorno negro, centrado en (cx, cy), que aparece con rebote (e de 0 a 1)."""
    if e <= 0:
        return
    t = _letrero(partes, tam)
    k = min(1.0, (im.width - 60) / t.width) * max(0.05, 0.45 + 0.55 * rebote(e))
    t = t.resize((max(1, int(t.width * k)), max(1, int(t.height * k))), Image.BICUBIC)
    if e < 0.5:
        t.putalpha(t.getchannel("A").point(lambda v: int(v * e * 2)))
    cx = min(max(cx, t.width / 2 + 16), im.width - t.width / 2 - 16)
    im.paste(t, (int(cx - t.width / 2), int(cy - t.height / 2)), t)


def encender(im, n, fuerza, vista, W, H, color, ancho_final):
    lleno, borde, glow, ox, oy, S = capa(n, ancho_final)
    for c, col, k in ((glow, color, 0.85), (lleno, color, 0.62), (borde, (240, 255, 240), 1.0)):
        im.paste(col, (0, 0), a_pantalla(c, ox, oy, S, vista, W, H).point(lambda v, k=k: int(v * k * fuerza)))


def onda(im, x, y, edad, color):
    """Círculo que se abre desde el territorio, como un radar."""
    if not 0 <= edad < 0.7:
        return
    r, a = 30 + 330 * (1 - (1 - edad / 0.7) ** 2), 1 - edad / 0.7
    m = Image.new("L", (im.width // 2, im.height // 2))
    ImageDraw.Draw(m).ellipse([(x - r) / 2, (y - r) / 2, (x + r) / 2, (y + r) / 2], outline=int(255 * a), width=4)
    im.paste(color, (0, 0), m.resize(im.size, Image.BILINEAR))


def cuadro_mapa(v, base, u, t, W, H):
    lienzo = planeta(os.path.join(base, v["mapa"]))
    color, n, tp = tuple(v.get("color", VERDE)), v.get("num"), v.get("enciende", 0.75)
    alto = 0.44  # altura de la pantalla donde queda lo que se mira
    dur = t / u if u > 0.001 else 3.0

    def camara(tt):
        if n is None:
            cx, cy, w = encuadre("planeta")
            return cx, cy, w * (1.3 - 0.3 * suave(tt / max(dur, 0.1)))
        a, b = encuadre(v.get("desde", "planeta"), v.get("cerca")), encuadre(n, v.get("cerca"))
        e = suave(tt / (tp + 0.1))
        w = a[2] * (b[2] / a[2]) ** e  # zoom parejo a la vista
        # el paneo sigue al zoom para que el destino no se salga de cuadro
        p = e if abs(a[2] - b[2]) < 60 else (w - a[2]) / (b[2] - a[2])
        salto = 1 + 0.18 * np.sin(np.pi * e) * (abs(a[2] - b[2]) < 700)
        w *= float(salto) * (1 - 0.05 * max(0.0, tt - tp) / max(0.5, dur - tp))
        return a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p, w

    def ver(tt):
        cx, cy, w = camara(tt)
        k = w / W
        return cx - w / 2, cy - alto * H * k, k

    def foto(vi):
        x0, y0, k = vi
        return lienzo.resize((W, H), Image.BICUBIC, box=(x0 + MX, y0 + MY, x0 + MX + W * k, y0 + MY + H * k))

    vista = ver(t)
    im = foto(vista)
    a, b = ver(max(0, t - 1 / 75)), ver(t + 1 / 75)
    if abs(a[2] - b[2]) * W + abs(a[0] - b[0]) + abs(a[1] - b[1]) > 14 * vista[2]:  # estela al volar rápido
        suma = np.asarray(im, np.float32).copy()
        for j in range(1, 7):
            q = j / 6 if j % 2 else -j / 6
            suma += np.asarray(foto(ver(max(0, t + q / 75))), np.float32)
        im = Image.fromarray((suma / 7).astype(np.uint8))

    if n is None:
        for i, m in enumerate(range(1, 42)):  # cascada: se encienden uno tras otro de punta a punta
            q = (zona(m)[1][0] - 412) / 1750
            edad = t - (v.get("enciende", 0.9) + q * max(0.6, dur - 1.9))
            if 0 <= edad < 0.75:
                encender(im, m, min(1, edad / 0.1) * (1 - suave((edad - 0.15) / 0.6)), vista, W, H, color, 1700)
        if v.get("titulo"):
            letrero(im, ((v["titulo"], (255, 221, 20)),), W / 2, H * 0.225, 150, (t - 0.25) / 0.35)
        if v.get("subtitulo"):
            letrero(im, ((v["subtitulo"], (255, 255, 255)),), W / 2, H * 0.665, 105, (t - v.get("enciende", 0.9)) / 0.35)
        if t < 0.35 and v.get("abre", True):  # abre desde un blanco desenfocado
            e = suave(t / 0.35)
            im = Image.blend(Image.new("RGB", im.size, "white"), im.filter(ImageFilter.BoxBlur(14 * (1 - e))), 0.35 + 0.65 * e)
        return im

    edad = t - tp
    if edad > 0:
        fin = encuadre(n, v.get("cerca"))[2]
        im = ImageEnhance.Brightness(im).enhance(1 - 0.58 * suave(edad / 0.4))
        latido = 0.93 + 0.07 * np.cos(edad * 5)
        encender(im, n, min(1.0, edad / 0.14) * latido, vista, W, H, color, fin)
        (px, py) = zona(n)[1]
        sx, sy = (px - vista[0]) / vista[2], (py - vista[1]) / vista[2]
        onda(im, sx, sy, edad, color)
        onda(im, sx, sy, edad - 0.18, color)
        if v.get("nombre"):
            (_, y0, _, y1), _c = zona(n)
            if (y1 - y0) / vista[2] < 300:  # territorio bajito: el nombre va arriba para no taparlo
                sy = (y0 - vista[1]) / vista[2] - 95
            letrero(im, ((f"{n}  ", (255, 221, 20)), (v["nombre"], (255, 255, 255))), sx, sy, 104, (edad - 0.12) / 0.3)
    return im


def destello(im, tipo, t):
    """Destello de color a pantalla completa que se desvanece y descubre la toma."""
    color = VERDE if isinstance(tipo, str) else tuple(tipo)
    if t >= 0.45:
        return im
    a = 1.0 if t < 0.05 else (1 - (t - 0.05) / 0.4) ** 1.6
    return Image.blend(im, Image.new("RGB", im.size, color), a)
