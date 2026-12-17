#!/usr/bin/env python3
"""Tarjetas para shorts «¿Quién ganaría?» (versus de cómics).

Lee un archivo versus.json y crea imágenes verticales 1080x1920 que luego se usan como si fueran
páginas del cómic dentro del plan del motor (motor_comic.py): la cámara las recorre igual que a una viñeta.

Uso:
    python3 tarjetas.py versus.json            # crea todas las tarjetas
    python3 tarjetas.py versus.json vs ficha_a # solo algunas

Tarjetas que salen (en la carpeta "salida" del JSON, por defecto tarjetas/):
    vs.png           portada: A arriba, B abajo, corte diagonal y un «VS» enorme en el centro
    ficha_a.png      presentación de A: su imagen, su nombre, su título y sus estadísticas
    ficha_b.png      lo mismo para B
    comparacion.png  «cara a cara»: barras de A contra barras de B, estadística por estadística
    veredicto.png    el ganador a pantalla completa con la franja «GANADOR» (o «EMPATE»)

versus.json (rutas relativas al propio JSON):
{
  "salida": "tarjetas",
  "pregunta": "¿Quién ganaría?",
  "a": {"nombre": "Battle Beast", "titulo": "El guerrero que busca un rival digno",
        "img": "paginas/p03.jpg", "caja_rel": [0.0, 0.4, 1.0, 1.0], "foco": 0.4, "color": "#d62828"},
  "b": {"nombre": "Thragg", "titulo": "Gran regente del Imperio Viltrumita",
        "img": "paginas/p10.jpg", "caja": [100, 200, 900, 1300], "color": "#7b2cbf"},
  "stats": {"Fuerza": [9, 10], "Velocidad": [7, 10], "Resistencia": [9, 10],
            "Experiencia": [10, 10], "Habilidad de combate": [10, 9]},
  "ganador": "b"          # "a", "b" o "empate"
}
- "caja" en píxeles o "caja_rel" en fracciones recortan la parte de la página que se usa. Sin ninguna,
  la imagen entera. "foco" (0 arriba … 1 abajo) decide qué parte se conserva al recortar en vertical.
- Estadísticas de 0 a 10. Úsalas con criterio: salen de lo que muestran los cómics, no se inventan.
"""
import json
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ANCHO, ALTO = 1080, 1920
AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = [
    os.path.join(AQUI, "..", "fuentes", "Bangers-Regular.ttf"),
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "C:/Windows/Fonts/impact.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]
AMARILLO = (255, 214, 10)


def fuente(tam):
    for f in FUENTES:
        if os.path.exists(f):
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default(tam)


def color(c, defecto):
    c = c or defecto
    if isinstance(c, str):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(c)


# ---------------------------------------------------------------- imágenes
def recorte(p, base):
    img = Image.open(os.path.join(base, p["img"])).convert("RGB")
    if "caja" in p:
        img = img.crop(tuple(int(v) for v in p["caja"]))
    elif "caja_rel" in p:
        a, b, c, d = p["caja_rel"]
        img = img.crop((int(a * img.width), int(b * img.height), int(c * img.width), int(d * img.height)))
    return img


def cubrir(img, w, h, foco=0.35):
    """Escala y recorta para llenar w x h sin deformar. foco: qué altura se conserva (0 arriba, 1 abajo)."""
    k = max(w / img.width, h / img.height)
    nw, nh = int(img.width * k + 0.5), int(img.height * k + 0.5)
    img = img.resize((nw, nh), Image.LANCZOS)
    x = (nw - w) // 2
    y = int((nh - h) * min(1, max(0, foco)))
    return img.crop((x, y, x + w, y + h))


def realzar(img):
    img = ImageEnhance.Contrast(img).enhance(1.12)
    return ImageEnhance.Color(img).enhance(1.15)


def trama(w, h, col, paso=26, fondo=(12, 12, 16)):
    """Fondo de puntos de cómic (semitono) que se agrandan hacia abajo."""
    im = Image.new("RGB", (w, h), fondo)
    d = ImageDraw.Draw(im)
    for y in range(0, h + paso, paso):
        r = 2 + 7 * (y / h)
        for x in range(((y // paso) % 2) * paso // 2, w + paso, paso):
            d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(int(c * 0.35) for c in col))
    return im


def degradado_vertical(w, h, arriba, abajo):
    """Máscara L de 'arriba' a 'abajo' (0-255)."""
    col = Image.linear_gradient("L").resize((1, 256))
    col = col.point(lambda v: int(arriba + (abajo - arriba) * v / 255))
    return col.resize((w, h))


# ---------------------------------------------------------------- texto
def texto(d, xy, s, tam, relleno=(255, 255, 255), borde=10, ancla="mm", sombra=True, max_ancho=None):
    f = fuente(tam)
    while max_ancho and tam > 20 and d.textlength(s, font=f) > max_ancho:
        tam -= 4
        f = fuente(tam)
    if sombra:
        d.text((xy[0] + 8, xy[1] + 10), s, font=f, fill=(0, 0, 0), anchor=ancla, stroke_width=borde,
               stroke_fill=(0, 0, 0))
    d.text(xy, s, font=f, fill=relleno, anchor=ancla, stroke_width=borde, stroke_fill=(0, 0, 0))
    return tam


def lineas(d, s, tam, max_ancho):
    f, pal, res, cur = fuente(tam), s.split(), [], ""
    for p in pal:
        prueba = (cur + " " + p).strip()
        if d.textlength(prueba, font=f) <= max_ancho:
            cur = prueba
        else:
            res.append(cur)
            cur = p
    return res + ([cur] if cur else [])


def estallido(d, c, r_ext, r_int, puntas, col, borde=(0, 0, 0)):
    import math
    pts = []
    for i in range(puntas * 2):
        a = math.pi * i / puntas
        r = r_ext if i % 2 == 0 else r_int
        pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    d.polygon(pts, fill=col, outline=borde, width=10)


# ---------------------------------------------------------------- tarjetas
def tarjeta_vs(cfg, base):
    A, B = cfg["a"], cfg["b"]
    ca, cb = color(A.get("color"), "#d62828"), color(B.get("color"), "#1d4ed8")
    lienzo = Image.new("RGB", (ANCHO, ALTO))
    # A ocupa la mitad de arriba, B la de abajo, separadas por una diagonal
    ia = realzar(cubrir(recorte(A, base), ANCHO, ALTO // 2 + 160, A.get("foco", 0.3)))
    ib = realzar(cubrir(recorte(B, base), ANCHO, ALTO // 2 + 160, B.get("foco", 0.3)))
    lienzo.paste(ib, (0, ALTO // 2 - 160))
    mascara = Image.new("L", (ANCHO, ALTO), 0)
    md = ImageDraw.Draw(mascara)
    y_izq, y_der = ALTO // 2 + 110, ALTO // 2 - 110
    md.polygon([(0, 0), (ANCHO, 0), (ANCHO, y_der), (0, y_izq)], fill=255)
    capa_a = Image.new("RGB", (ANCHO, ALTO))
    capa_a.paste(ia, (0, 0))
    lienzo = Image.composite(capa_a, lienzo, mascara)
    # tinte de color de cada lado hacia el centro
    for col, arriba in ((ca, True), (cb, False)):
        tinte = Image.new("RGB", (ANCHO, ALTO), col)
        g = degradado_vertical(ANCHO, ALTO, 0, 150) if arriba else degradado_vertical(ANCHO, ALTO, 150, 0)
        lado = mascara if arriba else ImageOps.invert(mascara)
        lienzo = Image.composite(tinte, lienzo, ImageChops.multiply(g, lado))
    d = ImageDraw.Draw(lienzo)
    # franja diagonal blanca con borde negro
    d.line([(0, y_izq), (ANCHO, y_der)], fill=(0, 0, 0), width=46)
    d.line([(0, y_izq), (ANCHO, y_der)], fill=(255, 255, 255), width=22)
    c = (ANCHO // 2, ALTO // 2)
    estallido(d, c, 250, 165, 14, AMARILLO)
    texto(d, (c[0], c[1] + 10), "VS", 300, relleno=(255, 255, 255), borde=16)
    # pregunta y nombres
    if cfg.get("pregunta"):
        texto(d, (ANCHO // 2, 120), cfg["pregunta"].upper(), 110, relleno=AMARILLO, borde=10, max_ancho=ANCHO - 80)
    texto(d, (ANCHO // 2, 640), A["nombre"].upper(), 150, relleno=(255, 255, 255), borde=12, max_ancho=ANCHO - 80)
    texto(d, (ANCHO // 2, ALTO - 220), B["nombre"].upper(), 150, relleno=(255, 255, 255), borde=12,
          max_ancho=ANCHO - 80)
    for y, col in ((640 + 95, ca), (ALTO - 220 + 95, cb)):
        d.rectangle((ANCHO // 2 - 220, y - 9, ANCHO // 2 + 220, y + 9), fill=col, outline=(0, 0, 0), width=5)
    return lienzo


def barra(d, x, y, w, h, valor, col, derecha_a_izquierda=False):
    """Barra de 10 segmentos con borde de cómic."""
    seg = w / 10
    for i in range(10):
        lleno = i < round(valor)
        j = 9 - i if derecha_a_izquierda else i
        x0 = x + j * seg
        d.rectangle((x0 + 3, y, x0 + seg - 3, y + h), fill=col if lleno else (45, 45, 52),
                    outline=(0, 0, 0), width=4)


def tarjeta_ficha(cfg, base, lado):
    P = cfg[lado]
    col = color(P.get("color"), "#d62828" if lado == "a" else "#1d4ed8")
    img = realzar(cubrir(recorte(P, base), ANCHO, ALTO, P.get("foco", 0.25)))
    # oscurecer la parte de abajo para leer las estadísticas
    negro = Image.new("RGB", (ANCHO, ALTO), (8, 8, 12))
    img = Image.composite(negro, img, degradado_vertical(ANCHO, ALTO, 0, 255).point(
        lambda v: 0 if v < 95 else min(235, int((v - 95) * 2.4))))
    d = ImageDraw.Draw(img)
    stats = cfg.get("stats", {})
    n = len(stats)
    y = ALTO - 120 - n * 118
    texto(d, (ANCHO // 2, y - 230), P["nombre"].upper(), 160, borde=12, max_ancho=ANCHO - 80)
    if P.get("titulo"):
        for k, ln in enumerate(lineas(d, P["titulo"], 54, ANCHO - 140)[:2]):
            texto(d, (ANCHO // 2, y - 115 + k * 60), ln, 54, relleno=AMARILLO, borde=6, sombra=False)
    idx = 0 if lado == "a" else 1
    for nombre, vals in stats.items():
        texto(d, (70, y + 36), nombre.upper(), 52, borde=6, ancla="lm", sombra=False)
        barra(d, 560, y + 8, 440, 56, vals[idx], col)
        y += 118
    return img


def retrato_circular(img, r, col):
    img = cubrir(img, 2 * r, 2 * r, 0.25)
    m = Image.new("L", (2 * r, 2 * r), 0)
    ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
    out = Image.new("RGBA", (2 * r + 40, 2 * r + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    d.ellipse((0, 0, 2 * r + 39, 2 * r + 39), fill=(0, 0, 0, 255))
    d.ellipse((8, 8, 2 * r + 31, 2 * r + 31), fill=col + (255,))
    out.paste(img, (20, 20), m)
    return out


def tarjeta_comparacion(cfg, base):
    A, B = cfg["a"], cfg["b"]
    ca, cb = color(A.get("color"), "#d62828"), color(B.get("color"), "#1d4ed8")
    img = trama(ANCHO, ALTO, (ca[0] // 2 + cb[0] // 2, ca[1] // 2 + cb[1] // 2, ca[2] // 2 + cb[2] // 2))
    d = ImageDraw.Draw(img)
    texto(d, (ANCHO // 2, 130), cfg.get("titulo_comparacion", "CARA A CARA").upper(), 120, relleno=AMARILLO,
          borde=10, max_ancho=ANCHO - 80)
    r = 200
    for P, col, cx in ((A, ca, ANCHO // 4), (B, cb, 3 * ANCHO // 4)):
        ret = retrato_circular(realzar(recorte(P, base)), r, col)
        img.paste(ret, (cx - ret.width // 2, 250), ret)
        texto(d, (cx, 250 + ret.height + 55), P["nombre"].upper(), 76, borde=8, max_ancho=ANCHO // 2 - 30)
    estallido(d, (ANCHO // 2, 470), 120, 80, 12, AMARILLO)
    texto(d, (ANCHO // 2, 475), "VS", 120, borde=10, sombra=False)
    stats = cfg.get("stats", {})
    y = 870
    paso = min(185, (ALTO - 120 - y) // max(1, len(stats)))
    for nombre, (va, vb) in stats.items():
        texto(d, (ANCHO // 2, y), nombre.upper(), 58, borde=6, sombra=False)
        barra(d, 60, y + 40, 430, 58, va, ca, derecha_a_izquierda=True)
        barra(d, ANCHO - 60 - 430, y + 40, 430, 58, vb, cb)
        y += paso
    return img


def tarjeta_veredicto(cfg, base):
    g = cfg.get("ganador", "empate")
    if g == "empate":
        img = tarjeta_vs(dict(cfg, pregunta=None), base)
        d = ImageDraw.Draw(img)
        d.rectangle((0, ALTO // 2 - 150, ANCHO, ALTO // 2 + 150), fill=AMARILLO, outline=(0, 0, 0), width=12)
        texto(d, (ANCHO // 2, ALTO // 2), "EMPATE", 230, borde=14)
        return img
    P, L = cfg[g], cfg["b" if g == "a" else "a"]
    col = color(P.get("color"), "#d62828")
    img = realzar(cubrir(recorte(P, base), ANCHO, ALTO, P.get("foco", 0.25)))
    d = ImageDraw.Draw(img)
    # franja inclinada «GANADOR»
    franja = Image.new("RGBA", (ANCHO + 400, 300), (0, 0, 0, 0))
    fd = ImageDraw.Draw(franja)
    fd.rectangle((0, 0, franja.width, 300), fill=(0, 0, 0, 255))
    fd.rectangle((0, 14, franja.width, 286), fill=AMARILLO + (255,))
    texto(fd, (franja.width // 2, 150), "GANADOR", 220, borde=14)
    franja = franja.rotate(8, expand=True, resample=Image.BICUBIC)
    img.paste(franja, ((ANCHO - franja.width) // 2, ALTO - 760), franja)
    d = ImageDraw.Draw(img)
    texto(d, (ANCHO // 2, ALTO - 260), P["nombre"].upper(), 170, borde=12, max_ancho=ANCHO - 60)
    d.rectangle((ANCHO // 2 - 260, ALTO - 160, ANCHO // 2 + 260, ALTO - 140), fill=col, outline=(0, 0, 0), width=5)
    # el perdedor, chiquito y en gris, en la esquina
    perd = ImageOps.grayscale(recorte(L, base)).convert("RGB")
    ret = retrato_circular(perd, 120, (90, 90, 90))
    img.paste(ret, (50, 60), ret)
    d.line([(95, 105), (50 + ret.width - 45, 60 + ret.height - 45)], fill=(220, 20, 20), width=22)
    d.line([(50 + ret.width - 45, 105), (95, 60 + ret.height - 45)], fill=(220, 20, 20), width=22)
    return img


TARJETAS = {
    "vs": tarjeta_vs,
    "ficha_a": lambda c, b: tarjeta_ficha(c, b, "a"),
    "ficha_b": lambda c, b: tarjeta_ficha(c, b, "b"),
    "comparacion": tarjeta_comparacion,
    "veredicto": tarjeta_veredicto,
}


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    ruta = sys.argv[1]
    base = os.path.dirname(os.path.abspath(ruta))
    with open(ruta) as fh:
        cfg = json.load(fh)
    salida = os.path.join(base, cfg.get("salida", "tarjetas"))
    os.makedirs(salida, exist_ok=True)
    pedidas = sys.argv[2:] or list(TARJETAS)
    for nombre in pedidas:
        if nombre not in TARJETAS:
            sys.exit(f"No existe la tarjeta «{nombre}». Opciones: {', '.join(TARJETAS)}")
        im = TARJETAS[nombre](cfg, base)
        destino = os.path.join(salida, nombre + ".png")
        im.save(destino)
        print(f"  {destino}")


if __name__ == "__main__":
    main()
