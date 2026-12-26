#!/usr/bin/env python3
"""Separa los 41 territorios del mapa de Battleworld (Secret Wars #2) -> PNG donde cada píxel vale su número.

Uso: python3 separar_mapa.py mapa.jpg territorios.png     (necesita scikit-image y scipy)
0 = fuera del planeta, 1-41 = territorio, 100 = mar. Solo hay que correrlo una vez.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.segmentation import watershed

SEMILLAS = {  # número: puntos dentro del territorio, en píxeles del mapa de 2200x1691
    1: [(1470, 474), (1480, 400), (1700, 420), (1560, 385), (1476, 440), (1820, 400), (1650, 470), (1286, 425), (900, 420), (1080, 480), (1600, 420), (1750, 460)], 2: [(1400, 480), (1450, 510)],
    3: [(590, 600), (570, 700), (450, 790), (460, 940), (510, 840), (560, 960), (650, 1040), (560, 1060), (480, 1020), (2100, 940), (2040, 650), (2030, 690), (2050, 1070), (2110, 740), (506, 800), (2100, 815), (600, 610), (620, 1000), (2060, 700), (2040, 1010)], 4: [(656, 650), (640, 590)],
    5: [(656, 850), (625, 740)], 6: [(720, 835), (694, 750), (720, 660)], 7: [(772, 612), (795, 636)], 8: [(775, 805)],
    9: [(863, 730), (790, 685)], 10: [(1020, 840), (950, 860), (912, 880), (1060, 850), (984, 930), (1000, 965), (1090, 900), (1000, 860)], 11: [(858, 820)],
    12: [(1020, 755), (1000, 650), (930, 810)], 13: [(1110, 1012), (1160, 920), (1130, 1010), (1148, 965)], 14: [(1149, 730), (1115, 650)], 15: [(1147, 840)],
    16: [(1040, 985), (1090, 960), (1080, 950), (1090, 1000), (1062, 995)], 17: [(1045, 1035), (1056, 1052)], 18: [(1200, 695)], 19: [(1298, 780), (1265, 660), (1350, 870)],
    20: [(1245, 770), (1215, 780), (1225, 790)], 21: [(1250, 890)], 22: [(1380, 1040), (1380, 1080), (1220, 1030), (1351, 998), (1470, 975)], 23: [(1110, 1064)], 24: [(1200, 1075), (1162, 1094)],
    25: [(1288, 1105), (1555, 1050), (1130, 1135)], 26: [(1450, 1070)], 27: [(1669, 850)], 28: [(1522, 1062)],
    29: [(1512, 780), (1450, 820)], 30: [(1715, 685)], 31: [(1897, 896), (1960, 730)], 32: [(1850, 630), (1830, 710), (1930, 630), (1900, 700), (1880, 685)],
    33: [(1995, 724)], 34: [(1563, 692)], 35: [(1668, 1110), (1733, 1110), (1700, 1150), (1703, 1130)], 36: [(1703, 1008)],
    37: [(700, 1070), (625, 1140), (700, 1168), (1892, 1130), (880, 1110)], 38: [(1585, 1240), (1600, 1290), (1650, 1240), (1850, 1230), (1700, 1290), (1610, 1270), (720, 1220), (794, 1265), (1721, 1265), (870, 1300)], 39: [(980, 1265)],
    40: [(1340, 1245)], 41: [(800, 1181), (1000, 1160), (1200, 1156), (1500, 1158), (1750, 1180), (1880, 1195)],
}
MAR = [(1000, 560), (720, 520), (700, 940), (850, 960), (1400, 620), (1480, 870), (1850, 520), (1550, 560), (1160, 1240),
       (1050, 1110), (1590, 1120), (1950, 600), (1600, 940), (950, 1000), (1190, 460), (1100, 1197), (1440, 1290), (1230, 1300),
       (1760, 1120), (1230, 640), (580, 990), (1430, 720), (1590, 1200), (1560, 1285), (1090, 1135), (600, 900), (630, 930), (600, 945), (640, 890)]


def ovalo(a):
    """Máscara del planeta: se mide el borde derecho (el izquierdo lo tapa un rayo de luz) y se refleja."""
    claro = a.min(2) > 244
    cx, m = 1286, np.zeros(claro.shape, bool)
    ys = np.arange(362, 1302)
    ext = np.array([np.where(~claro[y, cx:2180])[0].max() for y in ys], float)
    ext = np.polyval(np.polyfit((ys - 830) / 480, ext, 6), (ys - 830) / 480)
    for y, e in zip(ys, ext):
        m[y, int(cx - e) + 3:int(cx + e) - 3] = True
    return m


def main():
    a = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
    mask = ovalo(a)
    marcas = np.zeros(mask.shape, np.int32)
    yy, xx = np.mgrid[:mask.shape[0], :mask.shape[1]]
    for n, pts in list(SEMILLAS.items()) + [(100, MAR)]:
        r = 3 if n == 41 else 5
        for x, y in pts:
            marcas[(xx - x) ** 2 + (yy - y) ** 2 <= r * r] = n
    marcas[~mask] = 0
    # las fronteras son líneas negras; la cuadrícula blanca las corta, así que se cierran los huecos
    lum = a.max(2)
    borde = ndi.grey_closing(np.clip(150 - lum, 0, 150), size=5)
    lab = np.stack([ndi.median_filter(a[..., c], 5) for c in range(3)], -1)
    grad = sum(ndi.gaussian_gradient_magnitude(lab[..., c], 2) for c in range(3))
    et = watershed(borde * 1.5 + grad, marcas, mask=mask).astype(np.uint8)
    Image.fromarray(et).save(sys.argv[2], optimize=True)


if __name__ == "__main__":
    main()
