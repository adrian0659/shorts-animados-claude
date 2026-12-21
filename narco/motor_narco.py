#!/usr/bin/env python3
"""Motor de shorts de historias del narco (formato «expediente»: fotos reales, voz grave, subtítulos).

Hace un video vertical 1080x1920 a 30 fps a partir de un plan (JSON), fotos/clips y una voz:
- foto o clip a todo lo ancho, centrado, sobre la misma imagen desenfocada y oscura;
- zoom lento (Ken Burns), viñeta, grano y color frío y contrastado;
- franja superior oscura con una etiqueta (alias, fecha, lugar);
- subtítulos en MAYÚSCULAS blancas con contorno negro, 2 a 6 palabras, sincronizados con la voz;
- tarjetas negras de dato («SAN FERNANDO / TAMAULIPAS · 2010 / 72 MIGRANTES» con la cifra en rojo);
- ficha final: foto pequeña sobre negro con leyenda tipo expediente y fundido a negro;
- música oscura sintetizada (o la tuya) que baja sola cuando habla la voz, golpes graves y -14 LUFS.

Uso:
    python3 motor_narco.py plan.json --fotos   # hoja de revisión: una foto por toma (rápido)
    python3 motor_narco.py plan.json           # video final

Plan (ver ejemplos/plan_ejemplo.json):
{
  "salida": "salida/mi_short.mp4",
  "voz": "voz.mp3",               # narración; los tiempos salen solos con Whisper
  "musica": "auto",               # "auto" = música oscura sintetizada; o "musica.mp3"; o null
  "vol_musica": 0.22,
  "tomas": [
    {"texto": "Durante años, esta fue ...", "foto": "fotos/01.jpg", "mov": "zoom_in"},
    {"texto": "Miguel Ángel ...", "foto": "fotos/02.jpg", "etiqueta": "Z-40"},
    {"texto": "La Marina lo detiene ...", "video": "clips/arresto.mp4", "desde": 2.0, "etiqueta": "15 · JULIO · 2013"},
    {"texto": "Su nombre quedó ligado ...", "tipo": "titulo", "impacto": true,
     "lineas": ["SAN FERNANDO", "TAMAULIPAS · 2010", {"t": "72 MIGRANTES", "color": "rojo"}]},
    {"texto": "Hoy espera su juicio ...", "tipo": "ficha", "foto": "fotos/perfil.jpg",
     "leyenda": "PROBABLE RESPONSABLE\\nDE HECHOS ILÍCITOS"}
  ]
}
Opciones por toma:
- "mov": zoom_in (por defecto), zoom_out, pan_der, pan_izq, pan_arriba, pan_abajo, quieto.
- "foco": [x, y] entre 0 y 1, punto de la foto al que se acerca el zoom (p. ej. la cara). Por defecto [0.5, 0.4].
- "bn": true -> blanco y negro.   "fundido": true -> entra con fundido desde la toma anterior.
- "etiqueta": texto de la franja superior. "impacto": true -> golpe grave + pequeño sacudón al entrar.
- "llenar": true -> la foto llena toda la pantalla (sin fondo desenfocado), útil con fotos verticales.
- "lineas" (tipo titulo): la 1ª grande, las demás medianas; cada una puede ser {"t", "color": blanco|gris|rojo,
  "en": 0..1 (en qué parte de la toma aparece)}. Por defecto aparecen escalonadas.
- "dur": segundos fijos (solo si el plan no tiene voz).
Plan general: "subtitulos": false para quitarlos; "max_letras": 19 (letras por renglón de subtítulo).
"""
import difflib
import json
import os
import re
import subprocess
import sys
import unicodedata

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

AQUI = os.path.dirname(os.path.abspath(__file__))
ANCHO, ALTO, FPS = 1080, 1920, 30
SR = 48000
FUENTE = os.path.join(AQUI, "fuentes", "DejaVuSans-Bold.ttf")
FUENTE_MONO = os.path.join(AQUI, "fuentes", "DejaVuSansMono.ttf")
ROJO = (225, 32, 38)
COLORES = {"blanco": (245, 245, 245), "gris": (150, 150, 150), "rojo": ROJO}

# medidas del formato (proporciones de la pantalla, medidas en un short de referencia)
SUB_Y = 0.805                # centro del bloque de subtítulos
TAM_SUB = 64
TAM_ETIQ = 66
_fuentes = {}


def fuente(tam, mono=False):
    k = (tam, mono)
    if k not in _fuentes:
        _fuentes[k] = ImageFont.truetype(FUENTE_MONO if mono else FUENTE, tam)
    return _fuentes[k]


# ---------------------------------------------------------------- audio y tiempos
def leer_audio(ruta, sr=16000, canales=1):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", ruta, "-ac", str(canales), "-ar", str(sr),
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def duracion(ruta):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ruta],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def normal(p):
    p = unicodedata.normalize("NFD", p.lower())
    p = "".join(c for c in p if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9ñ]", "", p)


def palabras_whisper(ruta_voz, cache):
    if os.path.exists(cache):
        with open(cache) as fh:
            return json.load(fh)
    from faster_whisper import WhisperModel
    print("Transcribiendo la voz con Whisper (solo la primera vez)...")
    m = WhisperModel(os.environ.get("WHISPER_MODELO", "small"), compute_type="int8")
    segs, _ = m.transcribe(leer_audio(ruta_voz), language="es", word_timestamps=True)
    pal = [{"p": w.word.strip(), "t0": round(w.start, 3), "t1": round(w.end, 3)} for s in segs for w in s.words]
    with open(cache, "w") as fh:
        json.dump(pal, fh, ensure_ascii=False, indent=0)
    return pal


def palabras_guion(plan):
    """[(palabra tal como está en el guion, índice de toma)]"""
    res = []
    for i, tm in enumerate(plan["tomas"]):
        for p in tm.get("texto", "").split():
            res.append((p, i))
    return res


def tiempos_palabras(plan, base):
    """Da a cada palabra del guion su tiempo (t0, t1) en la voz. Devuelve (lista, duración de la voz)."""
    gp = palabras_guion(plan)
    if not plan.get("voz"):  # sin voz: reparte cada toma en su "dur"
        res, t = [], 0.0
        for i, tm in enumerate(plan["tomas"]):
            ps = [p for p, k in gp if k == i]
            d = tm.get("dur", 3.0)
            for j, p in enumerate(ps):
                res.append((p, i, t + d * j / len(ps), t + d * (j + 1) / len(ps)))
            if not ps:
                res.append(("", i, t, t + d))
            t += d
        return res, t
    voz = os.path.join(base, plan["voz"])
    total = duracion(voz)
    wh = palabras_whisper(voz, os.path.splitext(voz)[0] + ".palabras.json")
    a = [normal(p) for p, _ in gp]
    b = [normal(w["p"]) for w in wh]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    t0 = [None] * len(gp)
    t1 = [None] * len(gp)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                t0[i1 + k], t1[i1 + k] = wh[j1 + k]["t0"], wh[j1 + k]["t1"]
        elif op == "replace" and j2 > j1:  # Whisper oyó otra cosa (p. ej. "el Ascano" por "Lazcano")
            ini, fin = wh[j1]["t0"], wh[j2 - 1]["t1"]
            n = i2 - i1
            for k in range(n):
                t0[i1 + k] = ini + (fin - ini) * k / n
                t1[i1 + k] = ini + (fin - ini) * (k + 1) / n
    # rellenar huecos interpolando entre vecinos
    conocidos = [k for k in range(len(gp)) if t0[k] is not None]
    if not conocidos:
        sys.exit("Whisper no reconoció ninguna palabra del guion: ¿el texto del plan es el mismo que la voz?")
    for k in range(len(gp)):
        if t0[k] is None:
            prev = max([c for c in conocidos if c < k], default=None)
            nxt = min([c for c in conocidos if c > k], default=None)
            a0 = t1[prev] if prev is not None else 0.0
            b0 = t0[nxt] if nxt is not None else total
            ia = prev if prev is not None else -1
            ib = nxt if nxt is not None else len(gp)
            fr = (k - ia) / (ib - ia)
            t0[k] = a0 + (b0 - a0) * fr
            t1[k] = t0[k] + max(0.1, (b0 - a0) / (ib - ia))
    return [(p, i, t0[k], t1[k]) for k, (p, i) in enumerate(gp)], total


def tiempos_tomas(plan, pals, total):
    n = len(plan["tomas"])
    inicios = []
    for i in range(n):
        ts = [t for _, k, t, _ in pals if k == i]
        inicios.append(ts[0] if ts else None)
    inicios[0] = 0.0
    for i in range(1, n):
        if inicios[i] is None:
            inicios[i] = inicios[i - 1] + 1.5
        inicios[i] = max(inicios[i - 1] + 0.5, inicios[i] - 0.06)  # corte justo antes de la palabra
    fin = (total if plan.get("voz") else pals[-1][3]) + plan.get("cola", 1.2)
    return [(inicios[i], inicios[i + 1] if i + 1 < n else fin) for i in range(n)], fin


CORTAS = {"de", "del", "la", "las", "el", "los", "a", "al", "y", "e", "o", "en", "que", "con", "por", "para",
          "su", "sus", "un", "una", "lo", "se", "sin", "mas", "muy", "tan"}


def bloques_subtitulo(pals, max_letras=19):
    """Agrupa palabras en bloques de hasta 2 renglones; corta siempre en , . ; : ? ! …"""
    bloques, cur = [], []

    def cerrar():
        if cur:
            bloques.append(list(cur))
            cur.clear()

    for w in pals:
        p = w[0]
        if not p:
            continue
        prueba = " ".join(x[0] for x in cur + [w])
        if cur and (len(prueba) > 2 * max_letras or cur[-1][1] != w[1] and len(" ".join(x[0] for x in cur)) > 8):
            cerrar()
        cur.append(w)
        if re.search(r"[,.;:?!…]$", p):
            cerrar()
    cerrar()
    # un bloque no termina en «de», «la», «a»...: esa palabra pasa al bloque siguiente
    for i in range(len(bloques) - 1):
        while len(bloques[i]) > 1 and normal(bloques[i][-1][0]) in CORTAS \
                and not re.search(r"[,.;:?!…]$", bloques[i][-1][0]):
            bloques[i + 1].insert(0, bloques[i].pop())
    res = []
    for i, b in enumerate(bloques):
        texto = " ".join(x[0] for x in b).upper()
        ini = b[0][2] - 0.05
        fin = bloques[i + 1][0][2] - 0.05 if i + 1 < len(bloques) else b[-1][3] + 0.8
        fin = min(fin, b[-1][3] + 0.9)
        res.append((texto, ini, fin))
    return res


def renglones(texto, max_letras):
    pal, lin = texto.split(), [""]
    for p in pal:
        if lin[-1] and len(lin[-1]) + 1 + len(p) > max_letras:
            lin.append(p)
        else:
            lin[-1] = (lin[-1] + " " + p).strip()
    if len(lin) > 2:  # reequilibrar en dos renglones
        mitad = len(texto) // 2
        corte = texto.rfind(" ", 0, mitad + 4)
        lin = [texto[:corte], texto[corte + 1:]]
    elif len(lin) == 2 and len(lin[1]) < 4:
        lin = [" ".join(lin)]
    return lin


# ---------------------------------------------------------------- imagen
_cache = {}


def abrir(ruta):
    if ruta not in _cache:
        im = ImageOps.exif_transpose(Image.open(ruta)).convert("RGB")
        _cache[ruta] = im
    return _cache[ruta]


def gradar(im, bn=False):
    """Look de expediente: algo desaturado, contraste, sombras frías."""
    if bn:
        im = ImageOps.grayscale(im).convert("RGB")
        return ImageEnhance.Contrast(im).enhance(1.15)
    im = ImageEnhance.Color(im).enhance(0.78)
    im = ImageEnhance.Contrast(im).enhance(1.12)
    a = np.asarray(im).astype(np.float32)
    a[..., 2] = a[..., 2] * 1.03 + 3
    a[..., 0] = a[..., 0] * 0.98
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def fondo_desenfocado(im):
    asp = ANCHO / ALTO
    w, h = im.size
    if w / h > asp:
        cw, ch = h * asp, h
    else:
        cw, ch = w, w / asp
    x0, y0 = (w - cw) / 2, (h - ch) / 2
    bg = im.resize((ANCHO // 10, ALTO // 10), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
    bg = bg.filter(ImageFilter.GaussianBlur(5)).resize((ANCHO, ALTO), Image.BILINEAR)
    return ImageEnhance.Brightness(bg).enhance(0.42)


def suave(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def recorte(w, h, mov, u, foco):
    """Rectángulo de la foto que se ve en el instante u (0..1): zoom lento hacia el foco."""
    e = suave(u) * 0.6 + u * 0.4  # casi lineal, como un Ken Burns de documental
    z = {"zoom_in": 1.0 - 0.09 * e, "zoom_out": 0.91 + 0.09 * e, "quieto": 1.0}.get(mov, 0.93)
    cw, ch = w * z, h * z
    fx, fy = foco
    cx = w / 2 + (fx - 0.5) * (w - cw)
    cy = h / 2 + (fy - 0.5) * (h - ch)
    if mov == "pan_der":
        cx = w / 2 + (-1 + 2 * e) * (w - cw) / 2
    elif mov == "pan_izq":
        cx = w / 2 + (1 - 2 * e) * (w - cw) / 2
    elif mov == "pan_abajo":
        cy = h / 2 + (-1 + 2 * e) * (h - ch) / 2
    elif mov == "pan_arriba":
        cy = h / 2 + (1 - 2 * e) * (h - ch) / 2
    x0 = min(max(cx - cw / 2, 0), w - cw)
    y0 = min(max(cy - ch / 2, 0), h - ch)
    return x0, y0, x0 + cw, y0 + ch


def encuadrar(img, asp, mov, u, foco, tam):
    """Recorta img a la proporción asp alrededor del foco, aplica el movimiento y la escala a tam."""
    w, h = img.size
    cw, ch = (h * asp, h) if w / h > asp else (w, w / asp)
    ox, oy = (w - cw) * foco[0], (h - ch) * foco[1]
    x0, y0, x1, y1 = recorte(cw, ch, mov, u, foco)
    return img.resize(tam, Image.BICUBIC, box=(x0 + ox, y0 + oy, x1 + ox, y1 + oy))


_vin = None
_grano = []


def vineta():
    global _vin
    if _vin is None:
        y, x = np.mgrid[0:ALTO, 0:ANCHO].astype(np.float32)
        r = np.sqrt(((x - ANCHO / 2) / (ANCHO * 0.62)) ** 2 + ((y - ALTO / 2) / (ALTO * 0.6)) ** 2)
        _vin = np.clip(1.08 - 0.55 * r ** 2.2, 0.35, 1.0)[..., None]
    return _vin


def grano(f):
    if not _grano:
        rng = np.random.default_rng(7)
        for _ in range(6):
            g = rng.normal(0, 7.0, (ALTO // 2, ANCHO // 2)).astype(np.float32)
            g = np.asarray(Image.fromarray(g).resize((ANCHO, ALTO), Image.BILINEAR))
            _grano.append(g[..., None])
    return _grano[f % len(_grano)]


def tam_que_cabe(d, texto, tam, minimo=30, ancho=0.92):
    while tam > minimo and d.textlength(texto, font=fuente(tam)) > ANCHO * ancho:
        tam -= 2
    return tam


def texto_contorno(d, xy, texto, fnt, relleno, alfa=255, borde=5, anchor="mm", espacio=0):
    col = relleno + (alfa,)
    d.text(xy, texto, font=fnt, fill=col, anchor=anchor, stroke_width=borde,
           stroke_fill=(0, 0, 0, alfa), align="center", spacing=espacio)


class Clip:
    """Clip de video leído con ffmpeg (solo los cuadros que se usan)."""

    def __init__(self, ruta, desde, dur):
        self.ruta, self.desde = ruta, desde
        raw = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=width,height", "-of", "csv=p=0", ruta], capture_output=True, text=True,
                             check=True).stdout.strip().split("\n")[0].split(",")
        w, h = int(raw[0]), int(raw[1])
        self.w, self.h = ANCHO, int(round(h * ANCHO / w / 2)) * 2
        out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{desde}", "-i", ruta, "-t", f"{dur + 0.5}",
                              "-vf", f"fps={FPS},scale={self.w}:{self.h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True, check=True).stdout
        n = len(out) // (self.w * self.h * 3)
        if n == 0:
            sys.exit(f"No se pudieron leer cuadros de {ruta} desde {desde} s")
        self.cuadros = np.frombuffer(out[:n * self.w * self.h * 3], np.uint8).reshape(n, self.h, self.w, 3)

    def cuadro(self, t):
        return Image.fromarray(self.cuadros[min(int(t * FPS), len(self.cuadros) - 1)])


class Toma:
    def __init__(self, tm, base, t0, t1, pals):
        self.tm, self.t0, self.t1 = tm, t0, t1
        self.tipo = tm.get("tipo", "foto")
        self.pals = pals
        self.clip = None
        self.img = self.bg = None
        if tm.get("video"):
            self.clip = Clip(os.path.join(base, tm["video"]), tm.get("desde", 0.0), t1 - t0)
        elif tm.get("foto"):
            self.img = gradar(abrir(os.path.join(base, tm["foto"])), tm.get("bn", False))
            self.bg = fondo_desenfocado(self.img)
        elif self.tipo not in ("titulo", "negro"):
            sys.exit(f"La toma «{tm.get('texto', '')[:40]}» no tiene foto ni video (o pon \"tipo\": \"titulo\").")

    # -- imagen principal (sin textos)
    def base(self, t):
        u = (t - self.t0) / max(0.01, self.t1 - self.t0)
        tm = self.tm
        if self.tipo in ("titulo", "negro"):
            lienzo = Image.new("RGB", (ANCHO, ALTO), (8, 8, 9))
        elif self.tipo == "ficha":
            lienzo = Image.new("RGB", (ANCHO, ALTO), (0, 0, 0))
            img = self.img
            asp = min(img.width / img.height, 0.78)  # retrato vertical, como ficha de detenido
            fw = int(ANCHO * 0.50)
            fh = min(int(fw / asp), int(ALTO * 0.44))
            fw = int(fh * asp)
            foto = encuadrar(img, fw / fh, "zoom_in", u * 0.6, tm.get("foco", (0.5, 0.4)), (fw, fh))
            lienzo.paste(foto, ((ANCHO - fw) // 2, int(ALTO * 0.50) - fh // 2))
        else:
            if self.clip:
                src = gradar(self.clip.cuadro(t - self.t0), tm.get("bn", False))
                bg = fondo_desenfocado(src)
            else:
                src, bg = self.img, self.bg
            mov = tm.get("mov", "zoom_in")
            foco = tm.get("foco", (0.5, 0.4))
            if self.clip and "mov" not in tm:
                mov = "quieto"
            if tm.get("llenar"):
                lienzo = encuadrar(src, ANCHO / ALTO, mov, u, foco, (ANCHO, ALTO))
            else:
                lienzo = bg.copy()
                # la foto ocupa todo el ancho y entre 58% y 74% del alto (las anchas se recortan a los lados)
                fh = int(round(ANCHO * src.height / src.width))
                lo, hi = tm.get("alto", (0.58, 0.74)) if isinstance(tm.get("alto"), list) else \
                    ((tm["alto"], tm["alto"]) if "alto" in tm else (0.58, 0.74))
                fh = int(min(max(fh, ALTO * lo), ALTO * hi))
                foto = encuadrar(src, ANCHO / fh, mov, u, foco, (ANCHO, fh))
                dy = 0
                if tm.get("impacto") and t - self.t0 < 0.3:
                    k = 1 - (t - self.t0) / 0.3
                    dy = int(np.sin((t - self.t0) * 90) * 14 * k)
                lienzo.paste(foto, (0, (ALTO - fh) // 2 - int(ALTO * 0.01) + dy))
        return lienzo

    # -- textos encima
    def textos(self, capa, t, subs):
        tm = self.tm
        d = ImageDraw.Draw(capa)
        lt = t - self.t0
        if tm.get("etiqueta"):
            y0, y1 = int(ALTO * 0.078), int(ALTO * 0.150)
            d.rectangle([0, y0, ANCHO, y1], fill=(10, 10, 10, 175))
            a = int(255 * min(1, lt / 0.2 + 0.4))
            et = tm["etiqueta"].upper()
            d.text((ANCHO / 2, (y0 + y1) / 2), et, font=fuente(tam_que_cabe(d, et, TAM_ETIQ)), anchor="mm",
                   fill=(245, 245, 245, a))
        if self.tipo == "titulo":
            lineas = tm.get("lineas", [])
            ys = [0.418, 0.497, 0.585, 0.635, 0.68]
            for i, l in enumerate(lineas):
                if isinstance(l, str):
                    l = {"t": l}
                en = l.get("en", 0.0 if i < 2 else 0.18 * (i - 1))
                u = (t - self.t0) / max(0.01, self.t1 - self.t0)
                if u < en:
                    continue
                dt = (u - en) * (self.t1 - self.t0)
                a = int(255 * min(1.0, dt / 0.25))
                col = l.get("color", "blanco" if i < 2 else "rojo")
                tam = 108 if i == 0 else 62
                y = ys[i] if i < len(ys) else ys[-1] + 0.045 * (i - len(ys) + 1)
                tam = tam_que_cabe(d, l["t"].upper(), tam)
                d.text((ANCHO / 2, ALTO * y), l["t"].upper(), font=fuente(tam), anchor="mm",
                       fill=COLORES.get(col, COLORES["blanco"]) + (a,))
        if self.tipo == "ficha" and tm.get("leyenda"):
            a = int(200 * min(1.0, lt / 0.6))
            ley = tm["leyenda"].upper()
            ley = "\n".join(" ".join(list(r)).replace("   ", "  ") for r in ley.split("\n"))
            tam = 42
            while tam > 22 and max(d.textlength(r, font=fuente(tam, True)) for r in ley.split("\n")) > ANCHO * 0.9:
                tam -= 2
            d.multiline_text((ANCHO / 2, ALTO * 0.61), ley, font=fuente(tam, mono=True), anchor="mm",
                             fill=(205, 205, 205, a), align="center", spacing=6,
                             stroke_width=1, stroke_fill=(0, 0, 0, a))
        for texto, s0, s1, lin in subs:
            if s0 <= t < s1:
                a = int(255 * min(1.0, (t - s0) / 0.12))
                tam = TAM_SUB
                while tam > 34 and max(d.textlength(r, font=fuente(tam)) for r in lin) > ANCHO * 0.9:
                    tam -= 2
                fnt = fuente(tam)
                alto_l = tam * 1.15
                y = ALTO * SUB_Y - (len(lin) - 1) * alto_l / 2
                for k, r in enumerate(lin):
                    texto_contorno(d, (ANCHO / 2, y + k * alto_l), r, fnt, (250, 250, 250), a, borde=5)


def componer(toma, t, f, subs, anterior=None):
    im = toma.base(t)
    lt = t - toma.t0
    if anterior is not None and toma.tm.get("fundido") and lt < 0.35:
        im = Image.blend(anterior.base(min(t, anterior.t1 - 0.001)), im, lt / 0.35)
    a = np.asarray(im).astype(np.float32)
    if toma.tipo != "ficha":
        a = a * vineta()
    a = a + grano(f)
    capa = Image.new("RGBA", (ANCHO, ALTO), (0, 0, 0, 0))
    toma.textos(capa, t, subs)
    out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    out.paste(capa, (0, 0), capa)
    if toma.tipo in ("titulo", "negro") and lt < 0.25 and not toma.tm.get("fundido"):  # entra desde negro
        out = Image.blend(Image.new("RGB", out.size), out, lt / 0.25)
    return out


# ---------------------------------------------------------------- sonido
def sintetizar_musica(dur, golpes, ruta):
    """Cama oscura: dron grave en Re menor, pulso lento de latido, aire filtrado y golpes en los impactos."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(3)
    dron = (0.30 * np.sin(2 * np.pi * 36.71 * t) + 0.18 * np.sin(2 * np.pi * 73.42 * t + 0.4)
            + 0.08 * np.sin(2 * np.pi * 110.0 * t + 1.1) + 0.05 * np.sin(2 * np.pi * 87.31 * t))
    dron *= 0.75 + 0.25 * np.sin(2 * np.pi * t / 7.0)
    ruido = rng.normal(0, 1, n).astype(np.float32)
    k = int(SR / 400)
    aire = np.convolve(ruido, np.ones(k) / k, mode="same") * 0.6
    aire *= 0.5 + 0.5 * np.sin(2 * np.pi * t / 11.0 + 2)
    pulso = np.zeros(n, np.float32)
    lat = np.arange(int(SR * 0.35)) / SR
    golpe_lat = np.sin(2 * np.pi * 52 * lat) * np.exp(-lat * 14)
    periodo = 60 / 66
    for i, ti in enumerate(np.arange(1.0, dur - 1, periodo)):
        for off, g in ((0.0, 1.0), (0.24, 0.6)):
            s = int((ti + off) * SR)
            e = min(n, s + len(golpe_lat))
            pulso[s:e] += 0.35 * g * golpe_lat[:e - s]
    tension = 0.025 * np.sin(2 * np.pi * 587.33 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 5.0)) ** 3
    mus = dron + aire + pulso + tension
    bt = np.arange(int(SR * 2.5)) / SR
    boom = (np.sin(2 * np.pi * (48 - 14 * bt) * bt) * np.exp(-bt * 2.2)
            + 0.4 * rng.normal(0, 1, len(bt)) * np.exp(-bt * 9) * 0.3)
    for g in golpes:
        s = int(g * SR)
        e = min(n, s + len(boom))
        if s < n:
            mus[s:e] += 1.3 * boom[:e - s]
    fade = np.minimum(1, np.minimum(t / 1.5, (dur - t) / 2.0))
    mus = mus * np.clip(fade, 0, 1)
    mus = mus / (np.abs(mus).max() + 1e-6) * 0.8
    pcm = (np.stack([mus, mus], 1) * 32767).astype(np.int16)
    import wave
    with wave.open(ruta, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def mezclar(plan, base, video, total, golpes, salida):
    entradas, filtro = ["-i", video], None
    mus = plan.get("musica", "auto")
    ruta_mus = None
    if mus == "auto":
        ruta_mus = salida + ".musica.wav"
        sintetizar_musica(total, golpes, ruta_mus)
    elif mus:
        ruta_mus = os.path.join(base, mus)
    vol = plan.get("vol_musica", 0.22)
    if plan.get("voz"):
        entradas += ["-i", os.path.join(base, plan["voz"])]
        if ruta_mus:
            entradas += ["-stream_loop", "-1", "-i", ruta_mus]
            filtro = (f"[1:a]aformat=channel_layouts=stereo,aresample={SR},asplit=2[v1][v2];"
                      f"[2:a]aformat=channel_layouts=stereo,aresample={SR},volume={vol},"
                      f"afade=t=out:st={max(0, total - 2):.2f}:d=2[m];"
                      f"[m][v2]sidechaincompress=threshold=0.04:ratio=3:attack=30:release=500[md];"
                      f"[v1][md]amix=inputs=2:normalize=0:duration=first,apad,loudnorm=I=-14:TP=-1.5[a]")
        else:
            filtro = "[1:a]apad,loudnorm=I=-14:TP=-1.5[a]"
    elif ruta_mus:
        entradas += ["-i", ruta_mus]
        filtro = "[1:a]loudnorm=I=-14:TP=-1.5[a]"
    cmd = ["ffmpeg", "-y", "-v", "error"] + entradas
    if filtro:
        cmd += ["-filter_complex", filtro, "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "copy", "-t", f"{total:.2f}", "-movflags", "+faststart", salida]
    subprocess.run(cmd, check=True)
    if mus == "auto" and ruta_mus and os.path.exists(ruta_mus):
        os.remove(ruta_mus)


# ---------------------------------------------------------------- principal
def preparar(plan, base):
    pals, total_voz = tiempos_palabras(plan, base)
    tiempos, total = tiempos_tomas(plan, pals, total_voz)
    subs = []
    if plan.get("subtitulos", True):
        ml = plan.get("max_letras", 19)
        subs = [(tx, a, min(b, total - 0.3), renglones(tx, ml)) for tx, a, b in bloques_subtitulo(pals, ml)]
    return pals, tiempos, total, subs


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    ruta_plan = sys.argv[1]
    base = os.path.dirname(os.path.abspath(ruta_plan))
    with open(ruta_plan, encoding="utf-8") as fh:
        plan = json.load(fh)
    pals, tiempos, total, subs = preparar(plan, base)
    for tm, (a, b) in zip(plan["tomas"], tiempos):
        print(f"{a:6.2f}-{b:6.2f}  {tm.get('tipo', 'foto'):6s} {tm.get('texto', '')[:64]}")
    salida = os.path.join(base, plan.get("salida", "salida/short.mp4"))
    os.makedirs(os.path.dirname(salida), exist_ok=True)

    if "--fotos" in sys.argv:
        fotos = []
        for i, (tm, (a, b)) in enumerate(zip(plan["tomas"], tiempos)):
            tmid = a + (b - a) * 0.6
            toma = Toma(tm, base, a, b, pals)
            im = componer(toma, tmid, i, subs).resize((270, 480))
            ImageDraw.Draw(im).text((6, 6), f"{i} · {a:.1f}s", fill="yellow")
            fotos.append(im)
        cols = 6
        filas = (len(fotos) + cols - 1) // cols
        hoja = Image.new("RGB", (cols * 270, filas * 480), "black")
        for i, f in enumerate(fotos):
            hoja.paste(f, ((i % cols) * 270, (i // cols) * 480))
        ruta = os.path.splitext(salida)[0] + "_hoja.jpg"
        hoja.save(ruta, quality=85)
        print(f"Hoja de revisión: {ruta}")
        return

    tmp = salida + ".sinaudio.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{ANCHO}x{ALTO}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                           "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    n = int(round(total * FPS))
    k, actual, anterior = 0, None, None
    for f in range(n):
        t = f / FPS
        while k + 1 < len(tiempos) and t >= tiempos[k + 1][0]:
            k += 1
        if actual is None or actual.idx != k:
            anterior = actual
            actual = Toma(plan["tomas"][k], base, *tiempos[k], pals)
            actual.idx = k
        im = componer(actual, t, f, subs, anterior)
        if t > total - 1.0:  # fundido final a negro
            im = Image.blend(Image.new("RGB", im.size), im, max(0.0, (total - t) / 1.0))
        ff.stdin.write(im.tobytes())
        if f % (FPS * 5) == 0:
            print(f"  {t:5.1f}/{total:.1f} s")
    ff.stdin.close()
    ff.wait()
    golpes = [a for tm, (a, _) in zip(plan["tomas"], tiempos) if tm.get("impacto")]
    mezclar(plan, base, tmp, total, golpes, salida)
    os.remove(tmp)
    print(f"Listo: {salida}  ({total:.1f} s)")


if __name__ == "__main__":
    main()
