"""Une los cuadros, pone titulo y subtitulos y saca el MP4. python3 montar.py <carpeta con P600.ttf y P800.ttf (Poppins)>"""
import sys, glob, subprocess, os
from PIL import Image, ImageDraw, ImageFont
F = sys.argv[1]; W, H, FPS = 1080, 1920, 24
AQUI = os.path.dirname(os.path.abspath(__file__)); cu = sorted(glob.glob(AQUI+'/salida/cuadros/[0-9][0-9][0-9][0-9].png'))
assert len(cu) == 168, f'faltan cuadros: {len(cu)}/168'
SUB = [(0, 'Cuando entierras'), (.75, 'Un pedazo de tallo'), (1.55, 'De yuca'), (2.15, 'Cada nudo despierta'), (3.35, 'Arriba salen hojas'), (4.6, 'Y abajo'), (5.2, 'Se forman las yucas')]
def f(p, s): return ImageFont.truetype(f'{F}/P{p}.ttf', s)
def capa(sub):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    for y, tx, fu, c in ((200, 'LA YUCA SE SIEMBRA', f(700, 70), 'white'), (290, 'CON UN PALO', f(800, 104), (120, 235, 90)), (1540, sub, f(600, 62), 'white')):
        d.text((W/2+3, y+5), tx, font=fu, fill=(0, 0, 0, 150), anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0, 150))
        d.text((W/2, y), tx, font=fu, fill=c, anchor='mm', stroke_width=4, stroke_fill=(20, 28, 18))
    return im
capas = [(t, capa(s)) for t, s in SUB]; sal = AQUI+'/salida/yuca_gancho_prueba.mp4'
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', sal], stdin=subprocess.PIPE)
for i, r in enumerate(cu):
    im = Image.open(r).convert('RGB').resize((W, H), Image.LANCZOS); c = [c for t, c in capas if t <= i/FPS][-1]
    im.paste(c, (0, 0), c); p.stdin.write(im.tobytes())
p.stdin.close(); assert p.wait() == 0; print(sal)
