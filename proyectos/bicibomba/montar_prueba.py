"""Monta la prueba del nino pedaleando.  python3 montar_prueba.py <carpeta con P600/700/800.ttf>"""
import sys, os, wave, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__))); FU = sys.argv[1]; W, H, SR, FPS, N = 1080, 1920, 44100, 24, 150; T0, TS = 48.62, 2.63
SUB = [(0, 'Paso cinco'), (1.12, '¡Pedalea!'), (2.13, 'Cada disco empuja'), (3.27, 'El agua que tiene encima'), (4.38, 'Hasta que sale por arriba')]
n = N*SR//FPS; T = np.arange(n)/SR; rng = np.random.default_rng(4); sfx = np.zeros(n)
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'audio/voz_bicibomba.mp3', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16)/32768
x = x*.16/np.sqrt((x[np.abs(x) > .02]**2).mean()); voz = x[int(T0*SR):int(T0*SR)+n].copy(); voz *= np.clip(T/.02, 0, 1)*np.clip((6.05-T)/.08, 0, 1)
def fil(s, lo, hi): F = np.fft.rfft(s); f = np.fft.rfftfreq(len(s), 1/SR); s = np.fft.irfft(F*np.clip((f/lo)**2, 0, 1)/(1+(f/hi)**4), len(s)); return s/s.std()
def pon(s, t, v): a = int(t*SR); m = min(len(s), n-a); sfx[a:a+m] += v*s[:m]
E_ = lambda d: np.arange(int(d*SR))/SR
vel = np.interp(T, [0, .95, 1.5, 2.8, 4.4, N/FPS], [0, 0, .30, .62, .80, .82]); ang = np.cumsum(vel)/SR      # vueltas de pedal
sfx += .006*fil(rng.standard_normal(n), 150, 900)
for k in range(1, int(ang[-1]*14)): t = np.searchsorted(ang, k/14)/SR; u = E_(.03); pon(np.sin(2*np.pi*2300*u)*np.exp(-u*260)+.4*fil(rng.standard_normal(len(u)), 2500, 7000)*np.exp(-u*300), t, .020)      # cadena
for k in range(1, int(ang[-1]*6)): t = np.searchsorted(ang, k/6)/SR; u = E_(.09); f = rng.uniform(300, 480); pon(np.sin(2*np.pi*(f*u+f*4*u*u))*np.exp(-u*40), t, .035)      # discos en el agua
ch = fil(rng.standard_normal(n), 350, 3200); sfx += .035*ch*np.clip((T-TS-.05)/.4, 0, 1)*(1+.25*np.sin(T*9))
for t in np.arange(TS+.3, 6, .11): u = E_(.08); f = rng.uniform(420, 900); pon(np.sin(2*np.pi*(f*u+f*5*u*u))*np.exp(-u*45), t+rng.uniform(0, .06), .03)
env = np.convolve(np.abs(voz), np.ones(4410)/4410, 'same'); mez = np.tanh((voz+sfx*(1-.40*np.clip(env/.06, 0, 1))*np.clip((n/SR-T)/.3, 0, 1))*1.15)
with wave.open('salida/mezcla_p.wav', 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mez, -1, 1)*32000).astype(np.int16).tobytes())
F_ = lambda p, s: ImageFont.truetype(f'{FU}/P{p}.ttf', s); VE = (120, 235, 90)
def linea(d, y, tx, fu, c): d.text((W/2+3, y+5), tx, font=fu, fill=(0, 0, 0, 150), anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0, 150)); d.text((W/2, y), tx, font=fu, fill=c, anchor='mm', stroke_width=4, stroke_fill=(20, 28, 18))
def capa(su, k):      # k: entrada del numero del paso
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); linea(d, 130, 'HAZ TU BOMBA DE AGUA', F_(700, 58), 'white'); linea(d, 204, 'CON UNA BICICLETA', F_(800, 76), VE); linea(d, 1540, su, F_(600, 62), 'white')
    if k > 0: r = int(82*k*(1+.25*np.sin(min(k, 1)*np.pi))); d.ellipse((880-r, 350-r, 880+r, 350+r), fill=(28, 150, 40, 255), outline='white', width=8); d.text((880, 350), '5', font=F_(800, max(int(112*r/82), 1)), fill='white', anchor='mm')
    return im
sal = 'salida/prueba_pedaleando.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', 'salida/mezcla_p.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7', '-ar', '44100', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', sal], stdin=subprocess.PIPE)
for i in range(N):
    t = i/FPS; im = Image.open(f'salida/prueba/{i+1:04d}.png').convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 45, 2)); c = capa([s for a, s in SUB if a <= t+1e-6][-1], float(np.clip((t-.1)/.25, 0, 1))); im.paste(c, (0, 0), c); p.stdin.write(im.tobytes())
p.stdin.close(); assert p.wait() == 0; print(sal)
