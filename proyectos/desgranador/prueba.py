"""Prueba del tubo transparente (5 s).  python3 prueba.py --foto .2,.8 | --todo [--parte 0/3]"""
import argparse
ap = argparse.ArgumentParser(); ap.add_argument('--foto', default=''); ap.add_argument('--todo', action='store_true'); ap.add_argument('--parte', default='0/1'); ap.add_argument('--muestras', type=int, default=10); ap.add_argument('--escala', type=int, default=50); ap.add_argument('--salto', type=int, default=1); ap.add_argument('--sal', default='prueba'); A = ap.parse_args()
from piezas import *
N = 120; D = N/FPS; XT, YT = 0., -.30; ZB = 1.030; ZR = ZB+LT      # boca de abajo y de arriba del tubo
c = Campo(-1.05, llano=2.2, patio=1.6); c.adornos(1500); c.casa(-3.0, 12.)
caja((0, YT, ZM-.03), (1.5, .62, .06), M['madera'], bis=.1)
for x in (-.6, .6): caja((x, YT, (ZM-.06)/2), (.09, .5, ZM-.06), M['madera'])
W0 = T3(XT, YT, ZR); Tubo_().pon(W0); mz = Mazorca(); EB = .62; ba = Balde(M['balde']); ba.pon(T3(XT, YT, ZM) @ Matrix.Scale(EB, 4)); PISO, RB = ZM+.140, .084
# ---------- giro de la muneca: empuja girando y vuelve a agarrar ----------
P_, G_, K0, NG = .62, .43, -2.10, 8; TF = K0+NG*P_-(P_-G_)       # ultimo giro termina en TF
Z_INI, Z_FIN = ZR+ZTO+.004, ZR+ZTO-LG-.004                       # altura de la punta de la mazorca
def giro_(t):      # vueltas de la mazorca, avance 0-1, angulo de la muneca
    k = min(max((t-K0)/P_, 0), NG-1e-6); i = int(k); u = (k-i)*P_; e = sv(u, 0, G_); r = sv(u, G_, P_) if i < NG-1 else 0; return math.radians(118)*(i+e), (i+e)/NG, math.radians(-59+118*(e-r))
CAE = TF+.10
def pos_maz(t):
    a, f, m = giro_(t); W = T3(XT, YT, Z_INI+(Z_FIN-Z_INI)*f)
    if t > CAE:      # el olote pelado resbala, sale por abajo y se recuesta en el balde
        u = t-CAE; z = Z_FIN-.5*2.6*u*u-.03*u; zf = PISO+.012; tc = CAE+(-.03+math.sqrt(.03**2+2*2.6*(Z_FIN-zf)))/2.6
        z = max(z, zf); v = max(t-tc, 0); inc = math.radians(31)*(1-math.exp(-v*6)*math.cos(v*13))*min(v*6, 1); W = T3(XT-.030*sv(v, 0, .3), YT-.012*sv(v, 0, .3), z) @ Matrix.Rotation(inc, 4, 'Y')
    return W @ Matrix.Rotation(a, 4, 'Z'), a, m
# ---------- cada grano se suelta cuando lo alcanza un tornillo y cae ----------
S_ = 8; dt = 1/FPS/S_; NP = int((D-K0)/dt)+1; rn = np.random.default_rng(8); ts = K0+np.arange(NP)*dt; ZP = np.array([Z_INI+(Z_FIN-Z_INI)*giro_(t)[1] for t in ts]); AP = np.array([giro_(t)[0] for t in ts])
paso = 2*math.pi/NT; sue = np.full(mz.n, NP); 
for j in range(mz.n):
    b = ZP+mz.z[j] < ZR+ZTO+.0015; i0 = np.argmax(b) if b.any() else None
    if i0 is None: continue
    f = np.floor((AP+mz.a[j])/paso-.5); q = np.nonzero(f[i0:] > f[i0])[0]; sue[j] = i0+(q[0] if len(q) else 0)
p = np.zeros((mz.n, 3)); v = np.zeros((mz.n, 3)); rot = np.zeros((mz.n, 3)); w = rn.normal(0, 9, (mz.n, 3)); quieto = np.zeros(mz.n, bool); bot = np.zeros(mz.n, int); GRAV = 3.4; HP, HR = [], []
rad = RB*.92*np.sqrt(rn.random(mz.n)); alto = PISO+.017*(1-(rad/RB)**2)+rn.uniform(-.001, .004, mz.n)
for i in range(NP):
    n_ = np.nonzero(sue == i)[0]
    if len(n_):
        a = AP[i]+mz.a[n_]; d = np.stack([np.cos(a), np.sin(a), 0*a], 1); q = np.stack([-np.sin(a), np.cos(a), 0*a], 1); p[n_] = d*mz.r[n_, None]+np.array([0, 0, 1])*(ZP[i]+mz.z[n_])[:, None]; v[n_] = d*rn.uniform(.10, .22, (len(n_), 1))+q*rn.uniform(.03, .16, (len(n_), 1))-np.array([0, 0, .10]); rot[n_] = 0
    s = (sue <= i) & ~quieto; v[s, 2] -= GRAV*dt; p[s] += v[s]*dt; rot[s] += w[s]*dt; r = np.hypot(p[:, 0], p[:, 1]); den = s & (p[:, 2] > ZB-.002)
    for lim, sg in ((RI-.0055, 1), (ROL+.0055, -1)):      # paredes: tubo por fuera, olote por dentro
        c_ = den & ((r-lim)*sg > 0)
        if c_.any(): u = p[c_, :2]/r[c_, None]; p[c_, :2] = u*lim; vn = (v[c_, :2]*u).sum(1, keepdims=True); v[c_, :2] -= 1.45*vn*u*(vn*sg > 0)
    fu = s & (p[:, 2] <= ZB); r = np.hypot(p[:, 0], p[:, 1]); c_ = fu & (r > RB-.004)
    if c_.any(): u = p[c_, :2]/r[c_, None]; p[c_, :2] = u*(RB-.004); v[c_, :2] *= .3
    pi = PISO+.017*np.clip(1-(r/RB)**2, 0, 1)+.0035; c_ = fu & (p[:, 2] < pi)
    if c_.any(): p[c_, 2] = pi[c_]; bot[c_] += 1; v[c_, 2] *= -.28; v[c_, :2] = v[c_, :2]*.6+rn.normal(0, .05, (c_.sum(), 2)); w[c_] *= .5; quieto |= c_ & (bot > 2)
    if ts[i] >= -1e-9 and (i-round(-K0/dt)) % S_ == 0: HP.append(p.copy()); HR.append(rot.copy())
print('se sueltan', (sue < NP).sum(), 'de', mz.n, '| quietos', quieto.sum(), '| cuadros', len(HP))
# monton que ya habia en el balde
me = mz.g[0].data
for k in range(2100):
    r = RB*1.0*math.sqrt(rn.random()); a = rn.uniform(0, 6.283); o = poner('mg', me); o.matrix_world = T3(XT+r*math.cos(a), YT+r*math.sin(a), PISO+.017*(1-(r/RB)**2)-rn.uniform(0, .009)) @ eu(*rn.uniform(0, 6.283, 3)).to_4x4()
dr = torno('fondo', [(0, .010), (RB*.7, .002), (RB*.93, -.004)], M['grano']); dr.location = (XT, YT, PISO-.002)
m1 = guante(.0165); m2 = guante(RE)
def estado(t):
    Wm, a, mu = pos_maz(t); i = round((t-K0)/dt); k = min(int(round(t*FPS)), len(HP)-1); mz.ol.matrix_world = Wm
    for j, o in enumerate(mz.g):
        if sue[j] > i: ca, sa = math.cos(mz.a[j]), math.sin(mz.a[j]); o.matrix_world = Wm @ T3(mz.r[j]*ca, mz.r[j]*sa, mz.z[j]) @ Matrix.Rotation(mz.a[j], 4, 'Z') @ Matrix.Scale(mz.e[j], 4)
        else: x = HP[k][j]; o.matrix_world = T3(XT+x[0], YT+x[1], x[2]) @ eu(*HR[k][j]).to_4x4() @ Matrix.Rotation(AP[sue[j]]+mz.a[j], 4, 'Z') @ Matrix.Scale(mz.e[j], 4)
    z = Z_INI+(Z_FIN-Z_INI)*giro_(t)[1]+LG+CABO+.002; sube = sv(t, CAE-.02, CAE+.5); W = T3(XT, YT, z+.16*sube) @ Matrix.Rotation(math.radians(200)+mu*.75, 4, 'Z') @ Matrix.Rotation(.42, 4, 'Y')
    W = T3(XT, YT, z+.16*sube) @ Matrix.Rotation(math.radians(205)+mu*.62, 4, 'Z')
    for o in m1: o.matrix_world = W
    W = T3(XT, YT, ZB+.062) @ Matrix.Rotation(math.radians(20)+.03*math.sin(mu), 4, 'Z')
    for o in m2: o.matrix_world = W
    u = sv(t, .1, 1.7); w_ = sv(t, CAE-.35, CAE+.45); camara(XT, YT, 1.150+.018*u-.075*w_, .70-.15*u+.13*w_, 8-6*u, 14, 5.0)
preparar(A.muestras, A.escala); sal = f'{AQUI_D}/salida/{A.sal}'; os.makedirs(sal, exist_ok=True)
if A.foto: fs = [int(float(x)*(N-1)) for x in A.foto.split(',')]; nom = 'f_%s.png'
else: i, n = map(int, A.parte.split('/')); fs = list(range(0, N, A.salto))[i::n]; nom = '%s.png'
for k in fs:
    r = f'{sal}/'+nom % f'{k+1:04d}'
    if not A.foto and os.path.exists(r): continue
    t0 = time.time(); estado(k/FPS); sc.render.filepath = r+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(r+'.tmp.png', r); print(k, round(time.time()-t0, 1), flush=True)
