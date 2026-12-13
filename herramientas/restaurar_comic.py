"""Restaura páginas de cómic escaneadas para que se vean como un cómic moderno.

1. Blanquea el papel amarillento (balance de blancos sobre las zonas claras) y ajusta niveles.
2. Quita la trama de puntos, el ruido de JPG y define las líneas con Real-ESRGAN x4 Anime 6B.
3. Aviva un poco los colores y deja la página al doble de tamaño.

Uso: python3 restaurar_comic.py MODELO.safetensors carpeta_entrada carpeta_salida [páginas...]
Modelo: hf_hub_download("hlky/RealESRGAN_x4plus_anime_6B", "diffusion_pytorch_model.safetensors")
"""
import sys, os, glob, time
import numpy as np, torch, spandrel
from PIL import Image, ImageEnhance, ImageFilter
from safetensors.torch import load_file

ESCALA_FINAL = float(os.environ.get("ESCALA", 2))
SATURACION = float(os.environ.get("SATURACION", 1.18))

def blanquear(im):
    a = np.asarray(im).astype(np.float32)
    lum = a.mean(axis=2)
    croma = a.max(axis=2) - a.min(axis=2)
    papel = (lum >= np.percentile(lum, 80)) & (croma <= np.percentile(croma[lum > np.percentile(lum, 80)], 40))
    blanco = np.median(a[papel], axis=0) * 0.98        # color del papel -> blanco
    negro = np.percentile(a.reshape(-1, 3), 0.5, axis=0)
    a = (a - negro) / np.maximum(blanco - negro, 1) * 255
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def escalar(modelo, im, tile=384, solape=16):
    x = torch.from_numpy(np.array(im)).permute(2, 0, 1).float().div(255)[None]
    _, _, h, w = x.shape; s = modelo.scale
    out = torch.zeros(1, 3, h * s, w * s)
    with torch.inference_mode():
        for y0 in range(0, h, tile):
            for x0 in range(0, w, tile):
                ya, xa = max(y0 - solape, 0), max(x0 - solape, 0)
                yb, xb = min(y0 + tile + solape, h), min(x0 + tile + solape, w)
                r = modelo(x[:, :, ya:yb, xa:xb])
                y1, x1 = min(y0 + tile, h), min(x0 + tile, w)
                out[:, :, y0*s:y1*s, x0*s:x1*s] = r[:, :, (y0-ya)*s:(y0-ya+y1-y0)*s, (x0-xa)*s:(x0-xa+x1-x0)*s]
    return Image.fromarray((out[0].clamp(0, 1).permute(1, 2, 0).numpy() * 255).round().astype(np.uint8))

def main():
    pesos, ent, sal = sys.argv[1:4]; solo = sys.argv[4:]
    torch.set_num_threads(os.cpu_count())
    modelo = spandrel.ModelLoader().load_from_state_dict(load_file(pesos)).eval()
    os.makedirs(sal, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(ent, "*.jpg")) + glob.glob(os.path.join(ent, "*.png"))):
        nombre = os.path.splitext(os.path.basename(f))[0]
        if solo and nombre not in solo: continue
        t = time.time()
        im = blanquear(Image.open(f).convert("RGB"))
        im = escalar(modelo.model, im)
        w, h = Image.open(f).size
        im = im.resize((int(w * ESCALA_FINAL), int(h * ESCALA_FINAL)), Image.LANCZOS)
        im = ImageEnhance.Color(im).enhance(SATURACION)
        im = im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
        im.save(os.path.join(sal, nombre + ".jpg"), quality=93)
        print(f"{nombre}: {time.time()-t:.0f} s", flush=True)

if __name__ == "__main__":
    main()
