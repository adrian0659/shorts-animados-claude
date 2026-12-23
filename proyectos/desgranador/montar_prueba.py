"""Monta la prueba del tubo.  python3 montar_prueba.py ../fuentes"""
import sys, os, wave, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FU = os.path.abspath(sys.argv[1]); os.chdir(os.path.dirname(os.path.abspath(__file__))); W, H, SR, FPS, N = 1080, 1920, 44100, 24, 120; T0 = 43.45; K0, P_, G_, NG = -2.10, .62, .43, 8; CAE = K0+NG*P_-(P_-G_)+.10
SUB = [(0, 'Las puntas de los tornillos'), (1.32, 'Arrancan los granos'), (2.55, 'Y el olote sale'), (3.57, 'Por el otro lado')]
n = N*SR//FPS; T = np.arange(n)/SR; rng = np.random.default_rng(4); sfx = np.zeros(n)
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'audio/voz_desgranador.mp3', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout, np.int16)/32768
x = x*.16/np.sqrt((x[np.abs(x) > .02]**2).mean()); voz = x[int(T0*SR):int(T0*SR)+n].copy(); voz *= np.clip(T/.02, 0, 1)*np.clip((4.72-T)/.08, 0, 1)
def fil(s, lo, hi): F = np.fft.rfft(s); f = np.fft.rfftfreq(len(s), 1/SR); s = np.fft.irfft(F*np.clip((f/lo)**2, 0, 1)/(1+(f/hi)**4), len(s)); return s/s.std()
def pon(s, t, v):
    a = int(t*SR)
    if 0 <= a < n: m = min(len(s), n-a); sfx[a:a+m] += v*s[:m]
E_ = lambda d: np.arange(int(d*SR))/SR
sfx += .005*fil(rng.standard_normal(n), 150, 900)
for k in range(NG):      # cada giro: raspado, crujidos y granos que caen al balde
    t = K0+k*P_; u = E_(G_); r = fil(rng.standard_normal(len(u)), 700, 3800)*np.sin(np.pi*u/G_)**1.3*(1+.7*np.sign(np.sin(2*np.pi*34*u))); pon(r, t, .020) if t >= 0 else (pon(r[int(-t*SR):], 0, .020) if t > -G_ else None)
    for _ in range(26): u = E_(.018); pon(fil(rng.standard_normal(len(u)), 1500, 7000)*np.exp(-u*380), t+rng.uniform(.03, G_), rng.uniform(.02, .06))
    for _ in range(40): u = E_(.05); f = rng.uniform(700, 1700); pon((np.sin(2*np.pi*f*u)+.5*fil(rng.standard_normal(len(u)), 900, 5000))*np.exp(-u*rng.uniform(110, 190)), t+.42+rng.uniform(0, G_), rng.uniform(.010, .030))
u = E_(.22); pon(fil(rng.standard_normal(len(u)), 400, 2600)*np.sin(np.pi*u/.22), CAE, .022); u = E_(.16); pon(np.sin(2*np.pi*190*u)*np.exp(-u*30)+.5*fil(rng.standard_normal(len(u)), 500, 3500)*np.exp(-u*45), CAE+.36, .10); pon(np.sin(2*np.pi*260*u)*np.exp(-u*38), CAE+.55, .05)
env = np.convolve(np.abs(voz), np.ones(4410)/4410, 'same'); mez = np.tanh((voz+sfx*(1-.40*np.clip(env/.06, 0, 1))*np.clip((n/SR-T)/.3, 0, 1))*1.15)
with wave.open('salida/mezcla_p.wav', 'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(mez, -1, 1)*32000).astype(np.int16).tobytes())
F_ = lambda p, s: ImageFont.truetype(f'{FU}/P{p}.ttf', s); VE = (120, 235, 90)
def linea(d, y, tx, fu, c): d.text((W/2+3, y+5), tx, font=fu, fill=(0, 0, 0, 150), anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0, 150)); d.text((W/2, y), tx, font=fu, fill=c, anchor='mm', stroke_width=4, stroke_fill=(20, 28, 18))
def capa(su): im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); linea(d, 130, 'HAZ TU DESGRANADOR', F_(700, 58), 'white'); linea(d, 204, 'CON UN TUBO', F_(800, 76), VE); linea(d, 1540, su, F_(600, 62), 'white'); return im
sal = 'salida/prueba_tubo.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', 'salida/mezcla_p.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7', '-ar', '44100', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', sal], stdin=subprocess.PIPE)
for i in range(N):
    t = i/FPS; im = Image.open(f'salida/prueba/{i+1:04d}.png').convert('RGB').resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 45, 2)); c = capa([s for a, s in SUB if a <= t+1e-6][-1]); im.paste(c, (0, 0), c); p.stdin.write(im.tobytes())
p.stdin.close(); assert p.wait() == 0; print(sal)
