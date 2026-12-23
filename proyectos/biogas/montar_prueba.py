"""Prueba de 7 s: cuadros + titulo + subtitulos + sonidos sintetizados aqui.  python3 montar_prueba.py <carpeta con P600/700/800.ttf>"""
import sys, os, wave, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__))); FU = sys.argv[1]; W, H, FPS, N, SR = 1080, 1920, 24, 168, 44100
SUB = [(0, 'Dale pasto a tu vaca'), (1.15, 'Recoge el estiércol fresco'), (2.55, 'Sin piedras ni tierra'), (3.6, 'Échalo en un balde'), (5.1, 'Y ella te mira así')]
faltan = [i for i in range(N) if not os.path.exists(f'salida/prueba/{i:04d}.png')]; assert not faltan, f'faltan {len(faltan)} cuadros'
# sonido
n = N*SR//FPS; T = np.arange(n)/SR; x = np.zeros(n); rng = np.random.default_rng(2)
def fil(s, lo, hi): F = np.fft.rfft(s); f = np.fft.rfftfreq(len(s), 1/SR); return np.fft.irfft(F*np.clip((f/lo)**2, 0, 1)/(1+(f/hi)**4), len(s))
def pon(s, t, v): a = int(t*SR); m = min(len(s), n-a); x[a:a+m] += v*s[:m]
def soplo(d, lo, hi, p=1.): m = int(d*SR); s = fil(rng.standard_normal(m), lo, hi); return s/s.std()*np.sin(np.pi*np.linspace(0, 1, m)**p)**2
br = fil(rng.standard_normal(n), 150, 900); x += .006*br/br.std()*(1+.4*np.sin(T*1.3))
for k in range(12):                                    # masticar
    t = .15+k/1.55*.5*1.29
    if 1.2 < t < 1.9 or 5.3 < t < 6.5 or t > 6.7: continue
    pon(soplo(.16, 900, 4200, .6), t, .016)
pon(soplo(.42, 500, 3800, .7), 1.12, .06); pon(soplo(.30, 200, 1200), 1.62, .035)      # pala en la tierra
pon(soplo(.55, 300, 1800), 2.75, .022)                                              # giro
u = np.arange(int(.30*SR))/SR; plop = np.sin(2*np.pi*(150*u-210*u*u))*np.exp(-u*17)+.25*fil(rng.standard_normal(len(u)), 300, 1500)*np.exp(-u*25); pon(plop, 4.10, .40)
u = np.arange(int(.22*SR))/SR; pon((np.sin(2*np.pi*620*u)+.5*np.sin(2*np.pi*1490*u))*np.exp(-u*24), 4.11, .035)                                       # balde
u = np.arange(int(.12*SR))/SR; pon(np.sin(2*np.pi*95*u)*np.exp(-u*38), 5.28, .22)                                                                    # pala al piso
u = np.arange(int(.25*SR))/SR; pon(np.sin(2*np.pi*(660+500*u)*u)*np.exp(-u*13), 5.62, .05)                                                          # miradas
x *= np.clip((N/FPS-T)/.25, 0, 1); x /= np.abs(x).max()/.6
with wave.open('salida/prueba.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes())
def f(p, s): return ImageFont.truetype(f'{FU}/P{p}.ttf', s)
def linea(d, y, tx, fu, c): d.text((W/2+3, y+5), tx, font=fu, fill=(0, 0, 0, 150), anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0, 150)); d.text((W/2, y), tx, font=fu, fill=c, anchor='mm', stroke_width=4, stroke_fill=(20, 28, 18))
def capa(s): im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); linea(d, 170, 'GAS PARA COCINAR', f(700, 64), 'white'); linea(d, 250, 'CON ESTIÉRCOL DE VACA', f(800, 72), (120, 235, 90)); linea(d, 1560, s, f(600, 62), 'white'); return im
CA = [(t, capa(s)) for t, s in SUB]; sal = 'salida/biogas_prueba.mp4'
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', 'salida/prueba.wav', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', sal], stdin=subprocess.PIPE)
for i in range(N):
    im = Image.open(f'salida/prueba/{i:04d}.png').convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 45, 2)); c = [c for t, c in CA if t <= i/FPS][-1]; im.paste(c, (0, 0), c); p.stdin.write(im.tobytes())
p.stdin.close(); assert p.wait() == 0; print(sal)
