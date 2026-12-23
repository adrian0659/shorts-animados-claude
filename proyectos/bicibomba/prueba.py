"""Prueba del nino pedaleando (6 s).  python3 prueba.py --foto .2,.8 | --todo [--parte 0/3]"""
import argparse
ap = argparse.ArgumentParser(); ap.add_argument('--foto', default=''); ap.add_argument('--todo', action='store_true'); ap.add_argument('--parte', default='0/1'); ap.add_argument('--muestras', type=int, default=10); ap.add_argument('--escala', type=int, default=50); ap.add_argument('--salto', type=int, default=1); ap.add_argument('--sal', default='prueba'); A = ap.parse_args()
from bici import *
N = 150; D = N/FPS
# velocidad del pedal (rad/s): arranca con esfuerzo y agarra ritmo
tt = np.linspace(0, D, 3001); vel = 2*math.pi*np.interp(tt, [0, .95, 1.5, 2.8, 4.4, D], [0, 0, .30, .62, .80, .82]); AN = .55+np.r_[0, np.cumsum(.5*(vel[1:]+vel[:-1])*np.diff(tt))]
ang = lambda t: float(np.interp(t, tt, AN)); SU = NA+(AN-AN[0])*REL*RC; TS = float(np.interp(ZTE, SU, tt)); print('sale el agua a', round(TS, 2), 's')
terreno(); Pozo(); soporte(); bi = Bici(); bo = Bomba(); ni = Nino(); va = Vaca(M); ba = Balde(M['balde'], M['aguac']); XBA = bo.boca[0]-.085; EB = .70
def estado(t):
    a = ang(t); f = float(np.interp(t, tt, vel))/(2*math.pi*.8); s = sv(t, TS, TS+.5); ll = .03+.15*max(t-TS-.2, 0)/(D-TS); ba.pon(T3(XBA, YB+.02, 0) @ Matrix.Scale(EB, 4), ll if t > TS+.25 else 0.); bi.pon(a); bo.pon(a, float(np.interp(t, tt, SU)), s*(1+.06*math.sin(a*3)) if t > TS else 0, t, (ll+.005)*EB)
    ale = sv(t, TS-.1, TS+.45); esf = sv(t, .85, 1.2)*(1-sv(t, 2.2, 3.)); g = cl(t, (0, -1.20), (.60, -1.15), (1.05, -.84), (TS-.1, -.86), (TS+.45, -1.20), (D, -1.12))      # mira a camara, se concentra, celebra
    ni.pedalea(bi, a, min(f, 1), (.05+.10*esf-.06*ale, 0, g), (-.10*ale, -.12*esf), parp(t, .42, 2.0, TS+.15, 5.4), .5+.5*ale-.9*esf, .55-.35*esf+.6*ale, .07*esf)
    R = T3(-.60, 1.35, 0) @ Matrix.Rotation(.30, 4, 'Z') @ Matrix.Scale(.80, 4); va.posar(R, t, (.10+.12*ale, 0, .02), (.12+.10*ale, .10*ale, .02), .9*(1-ale), (.35*parp(t, 1.3, TS+.2)-.1, .35*parp(t, 1.36, TS+.26)-.1), (.0, -.25), parp(t, .9, 3.1, 5.), 0, 1.)
    u = sv(t, 0, D); camara(-.03, YB, .40-.03*u, 3.42-.14*u, 5-3*u, 6.5)
preparar(A.muestras, A.escala); sal = f'{AQUI_B}/salida/{A.sal}'; os.makedirs(sal, exist_ok=True)
if A.foto: fs = [int(float(x)*(N-1)) for x in A.foto.split(',')]; nom = 'f_%s.png'
else: i, n = map(int, A.parte.split('/')); fs = list(range(0, N, A.salto))[i::n]; nom = '%s.png'
for k in fs:
    r = f'{sal}/'+nom % f'{k+1:04d}'
    if not A.foto and os.path.exists(r): continue
    t0 = time.time(); estado(k/FPS); sc.render.filepath = r+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(r+'.tmp.png', r); print(k, round(time.time()-t0, 1), flush=True)
