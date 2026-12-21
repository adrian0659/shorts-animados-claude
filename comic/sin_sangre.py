#!/usr/bin/env python3
"""Suaviza la sangre de páginas de cómic: el rojo intenso pasa a un tono oscuro sin color (como sombra de tinta).

Uso:  python3 sin_sangre.py paginas/*.jpg  [--salida paginas_suaves] [--tono gris|azul]
Solo cambia rojos saturados (sangre, salpicaduras). Rosas, naranjas y pieles casi no se tocan.
Las onomatopeyas rojas también se oscurecen.
"""
import argparse
import os

import numpy as np
from PIL import Image

TONOS = {"gris": (0.0, 0.0), "azul": (0.62, 0.35)}  # (matiz, saturación) del color nuevo


def suavizar(img, tono="gris"):
    hsv = np.asarray(img.convert("HSV")).astype(np.float32) / 255.0
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    # matiz centrado en el rojo carmesí: la sangre va de ~340° a ~6°; el pelo rojo-naranja (>10°) no se toca
    hc = np.where(h > 0.5, h - 1, h) * 360            # grados en (-180, 180]
    rojo = np.clip((hc + 25) / 6, 0, 1) * np.clip((9 - hc) / 4, 0, 1)
    rojo *= np.clip((s - 0.40) / 0.15, 0, 1)            # solo colores bien saturados
    rojo *= np.clip((v - 0.10) / 0.10, 0, 1)
    nh, ns = TONOS[tono]
    out = hsv.copy()
    out[..., 0] = h * (1 - rojo) + nh * rojo
    out[..., 1] = s * (1 - rojo) + ns * rojo
    out[..., 2] = v * (1 - rojo) + (v * 0.38) * rojo   # más oscuro, como sombra
    rgb = Image.fromarray((out * 255).clip(0, 255).astype(np.uint8), "HSV").convert("RGB")
    return rgb, float(rojo.mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paginas", nargs="+")
    ap.add_argument("--salida", default=None)
    ap.add_argument("--tono", default="gris", choices=TONOS)
    a = ap.parse_args()
    for ruta in a.paginas:
        dest = a.salida or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(ruta))), "paginas_suaves")
        os.makedirs(dest, exist_ok=True)
        img, frac = suavizar(Image.open(ruta), a.tono)
        img.save(os.path.join(dest, os.path.basename(ruta)), quality=95)
        print(f"{ruta}: {frac * 100:.1f}% de la página cambiada")


if __name__ == "__main__":
    main()
