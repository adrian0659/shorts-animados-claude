"""Tomas del desgranador.  python3 escenas.py TOMA --foto .1,.5,.9  |  --todo [--borrador]   (retoma donde quedo)"""
import argparse
from tomas import TOMAS as TB
ap = argparse.ArgumentParser(); ap.add_argument('toma'); ap.add_argument('--foto', default=''); ap.add_argument('--todo', action='store_true'); ap.add_argument('--muestras', type=int, default=10); ap.add_argument('--escala', type=int, default=50); ap.add_argument('--borrador', action='store_true'); A = ap.parse_args()
from piezas import *
E = A.toma; N = TB[E][1]; D = N/FPS; TI = TB[E][0]; vz = lambda s: s-TI      # vz: segundo de la voz -> segundo de la toma
M['guia_v'] = llama_m('guia_v', (.12, .75, .06), 1.0); M['equis'] = llama_m('equis', (.85, .02, .02), 1.1); M['marca'] = liso('marca', (.02, .02, .03), .8); M['petate'] = m_liso('petate', (.56, .42, .20), (.72, .57, .30), 60, .9)
def equis(e=.045):
    o = [caja((0, 0, 0), (1, e/.35, e/.35), M['equis'], bis=.1) for _ in (0, 1)]
    def pon(p, tam, k):
        for q, a in zip(o, (.785, -.785)): q.hide_render = k < .02; q.matrix_world = T3(*p) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Scale(max(tam*k*(1+.35*math.sin(min(k, 1)*math.pi)), 1e-4), 4)
    return pon
def paloma():
    o = [caja((0, 0, 0), (l, .16, .16), M['guia_v'], bis=.1) for l in (.48, 1.)]
    def pon(p, tam, k):
        for q, a, c in zip(o, (.785, -.785), ((-.30, 0, -.17), (.19, 0, .02))): q.hide_render = k < .02; q.matrix_world = T3(*p) @ Matrix.Scale(max(tam*k*(1+.35*math.sin(min(k, 1)*math.pi)), 1e-4), 4) @ T3(*c) @ Matrix.Rotation(a, 4, 'Y')
    return pon
class Medida:      # flecha doble a lo largo de X
    def __init__(s, L, r=.006): s.L, s.r = L, r; s.b = barra((-L/2+r*3, 0, 0), (L/2-r*3, 0, 0), r, M['guia_v']); s.c = [giro('pf', [(0, 0), (r*2.8, 0), (0, r*5)], M['guia_v'], n=24) for _ in (0, 1)]; s.t = [caja((0, 0, 0), (r*1.4, r*1.4, r*9), M['guia_v']) for _ in (0, 1)]
    def pon(s, p, k):
        W = T3(*p) @ Matrix.Diagonal((max(k, 1e-3), 1, 1, 1)); s.b.matrix_world = W
        for o in [s.b]+s.c+s.t: o.hide_render = k < .03
        for g, o, q in zip((-1, 1), s.c, s.t): o.matrix_world = W @ T3(g*(s.L/2-s.r*5), 0, 0) @ Matrix.Rotation(g*math.pi/2, 4, 'Y'); q.matrix_world = W @ T3(g*s.L/2, 0, 0)
class Caen:      # granos o polvo que caen de un punto, sin parar
    def __init__(s, n, me=None, sem=3, e=1.): q = random.Random(sem); s.e = e; s.g = [(poner('ca', me or malla_grano()), q.random(), q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(0, 6)) for _ in range(n)]
    def pon(s, a, piso, t, k=1., dur=.5, abre=.10, v=0., g=3.4):
        for i, (o, f, x, y, r) in enumerate(s.g): u = ((t/dur+f) % 1)*dur; o.hide_render = i >= k*len(s.g); o.matrix_world = T3(a[0]+x*abre*u, a[1]+y*abre*u, max(a[2]+v*u-g/2*u*u, piso)) @ eu(r+u*9*x, u*8*y, r).to_4x4() @ Matrix.Scale(s.e, 4)
def polvo(r, ma): o = bolita('pv', r, M[ma], 1); me = o.data; bpy.data.objects.remove(o); return me
def campo_llano(yc=-1.05, casa=(-3.0, 12.), n=2600, **k): c = Campo(yc, llano=2.2, patio=1.6, **k); c.adornos(n); casa and c.casa(*casa); return c
TM = .84
def mesa(y=.10, L=1.5, A_=.60):
    caja((0, y, TM-.025), (L, A_, .05), M['madera'], bis=.2)
    for x in (-L/2+.08, L/2-.08):
        for q in (y-A_/2+.06, y+A_/2-.06): caja((x, q, (TM-.05)/2), (.07, .07, TM-.05), M['madera'])
# ---------- puesto del nino: cajon, balde y tubo ----------
EN, YT, ZC, EB = .74, -.32, .165, .75; ZTB = .46; PB = ZC+.188; RBB = radio_balde(EB, .188)
class Puesto:
    def __init__(s, lleno=True, K0=None, NG=5, entra=1.0, dur=None):
        caja((0, YT, ZC/2), (.46, .36, ZC-.02), M['madera'], bis=.06); [caja((0, YT-.185, z), (.48, .02, .06), M['mango'], bis=.15) for z in (.04, ZC-.045)]
        s.ba = Balde(M['balde']); s.mo = monton(0, 0, 0, RBB, 800, e=1.5) if lleno else []; s.mb = [o.matrix_basis.copy() for o in s.mo]; s.tu = Tubo_(False); s.ni = Persona(M, 'nino'); enguanta(s.ni, .0165, RE/EN-.006); gira_muneca(s.ni); s.de = Desgrane(0, YT, ZTB, PB, RBB, K0, NG, dur or D, entra=entra, eg=1.5, desde=(.27, .04, .02)) if K0 is not None else None
    def balde(s, x=0., z=0.):
        s.ba.pon(T3(x, YT, ZC+z) @ Matrix.Scale(EB, 4))
        for o, b in zip(s.mo, s.mb): o.matrix_world = T3(x, YT, PB+z) @ b
    def pon(s, t, xb=0., zb=0., cab=(.16, 0, 0), mira=(0, -.25), **k):
        s.balde(xb, zb); s.tu.pon(T3(0, YT, ZTB+LT)); c, m = s.de.pon(t) if s.de else (Vector((.30, -.05, .62)), 0); s.ni.tw = [-m*.55, .10*math.sin(m)]; b = .05*math.sin(m)
        actuar(s.ni, 0, 0, 0, 0, EN, 1.08, (0, 0, -.004), (.10, .3*b, b), (cab[0], cab[1]+.4*b, cab[2]), [(c, (0, 0, 1)), (Vector((0, YT, ZTB+.075)), (0, 0, 1))], mira=mira, pies=((.17, .02, 0), (-.17, .02, 0)), **k)
# ---------- primer plano: tubo transparente y manos con guantes ----------
ZB1 = 1.03; YP = -.30; ZM1 = .70
class Cerca:
    def __init__(s, claro=True, balde=True, baja=0.):
        campo_llano(); caja((0, YP, ZM1-.03), (1.5, .62, .06), M['madera'], bis=.1); s.tu = Tubo_(claro); s.m1, s.m2 = brazo(.0165), brazo(RE); s.ZR = ZB1+LT
        if balde: s.ba = Balde(M['balde']); s.ba.pon(T3(0, YP, ZM1) @ Matrix.Scale(.62, 4)); s.PI, s.RB = ZM1+.140, radio_balde(.62, .140); monton(0, YP, s.PI, s.RB, 2100)
    def izq(s, m=0., z=.075): mueve(s.m2, T3(0, YP, ZB1+z) @ Matrix.Rotation(math.radians(20)+.03*math.sin(m), 4, 'Z'))
    def der(s, c, m=0., an=205): mueve(s.m1, Matrix.Translation(c) @ Matrix.Rotation(math.radians(an)+m*.62, 4, 'Z'))

if E in ('a1', 'i4'):      # con los dedos: duele  /  la semilla, a mano y con calma
    campo_llano(); mesa(); se = Persona(M, 'senora'); mz = Mazorca(); ES_ = 1.35; pl = torno('plato', [(0, .012), (.10, .014), (.150, .050), (.158, .050), (.110, 0), (0, 0)], M['blanco' if E == 'i4' else 'balde']); pl.location = (.02, -.02, TM); monton(.02, -.02, TM+.030, .125, 420, .016, e=1.5); ca = Caen(7, e=1.5); gira_muneca(se); du = [giro('chispa', [(0, 0), (.010, 0), (0, .055)], M['rojo'], n=8) for _ in range(6)]
    sin0 = mz.z > LG*.74
    def estado(t):
        an = 1.05; c = Vector((.0, -.06, 1.135)); eje = Vector((math.sin(an), 0, math.cos(an))); W = Matrix.Translation(c-eje*.17) @ Matrix.Rotation(an, 4, 'Y') @ Matrix.Rotation(.5*t, 4, 'Z') @ Matrix.Scale(ES_, 4); mz.pon(W, sin0 | ((mz.z > LG*.60) & (np.sin(mz.a+t*1.5) > .2)))
        du_ = sv(t, 1.35, 1.6) if E == 'a1' else 0; fr_ = math.sin(t*15)*(1-du_); mI = c-eje*.135; mD = c+eje*(.105+.014*fr_)+Vector((0, -.012, .018)); q = Vector((.235+.026*math.sin(t*38), -.20, 1.20)); mD = mD.lerp(q, du_); se.tw = [.35*fr_, 0]
        ca.pon((c+eje*.10)-Vector((0, .02, .03)), TM+.035, t, (1-du_)*1., .42, .12)
        for i, o in enumerate(du): a = i*math.pi/3+.3; k = du_*(.7+.4*abs(math.sin(t*12))); o.hide_render = k < .05; o.matrix_world = Matrix.Translation(mD+Vector((math.cos(a), -.25, math.sin(a)))*(.085+.02*k)) @ Vector((math.cos(a), 0, math.sin(a))).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Scale(max(k, .01), 4)
        if E == 'a1': kw = dict(mira=(.10*du_, -.36*(1-du_)-.05), cierra=max(parp(t, .7), .55*du_), cejas=-.6-.3*du_, sonrie=-.35-.1*du_); cab = (.20-.14*du_, .06*math.sin(t*3)+.10*du_, .14*du_)
        else: kw = dict(mira=(.02, -.38*(1-sv(t, 1.4, 1.8))), cierra=parp(t, 1.0), cejas=.7, sonrie=.8); cab = (.20-.16*sv(t, 1.4, 1.8), .05*math.sin(t*3), 0)
        actuar(se, 0, .34, 0, 0, 1, 1.03, (0, 0, .003*math.sin(t*5)), (.07, 0, 0), cab, [(mD, eje.lerp(Vector((0, 0, 1)), du_)), (mI, eje)], **kw); camara(.02, 0, 1.235, 1.48-.10*t/D, -5+7*t/D, 7, 3.)
elif E == 'a2':      # el nino lo hace en segundos
    campo_llano(); p = Puesto(K0=vz(4.85), NG=5, entra=1.25); do = Perro(M)
    def estado(t):
        s = sv(t, vz(5.7), vz(6.2)); p.pon(t, cab=(.16-.14*s, 0, 0), mira=(0, -.32*(1-s)), cierra=parp(t, .6, 2.4, 4.1), cejas=.4+.6*s, sonrie=.6+.5*s); do.posar(T3(-.62, .30, 0) @ Matrix.Rotation(.75, 4, 'Z'), t, (.02, .12*math.sin(t*4)*s, .15), (.1, 0), parp(t, .9, 3.1), 1.+.4*s); u = sv(t, vz(4.6), vz(6.0)); camara(0, YT, .840-.09*u, 1.38-.06*u, 6-8*t/D, 8, 3.)
elif E == 'a3':      # es solo un pedazo de tubo
    campo_llano(); ni = Persona(M, 'nino'); enguanta(ni, .0165, RE/EN-.006); tu = Tubo_(False)
    def estado(t):
        k = sv(t, .05, .5); c = Vector((-.10, -.24, .62)).lerp(Vector((.0, -.42, .80)), k); g = .55*math.sin(t*2.6); W = Matrix.Translation(c) @ Matrix.Rotation(.18*math.sin(t*2.1), 4, 'Z') @ Matrix.Rotation(math.radians(58), 4, 'X') @ T3(0, 0, .125) @ Matrix.Rotation(g, 4, 'Z'); tu.pon(W); eje = (W.to_3x3() @ Vector((0, 0, 1)))
        actuar(ni, .02, 0, 0, 0, EN, 1.08, (0, 0, .003*math.sin(t*5)), (.02, 0, .10), (-.03, .10*math.sin(t*3), -.06), [None, (c, eje)], mira=(0, .0), cierra=parp(t, .9), cejas=.9, sonrie=1.05); camara(.0, -.2, .90, 1.02-.14*t/D, 0, 9, 3.)
elif E == 'b1':      # los materiales caen
    campo_llano(-.95); camp = Campesino(M); mesa(.06, 1.5, .66); tu = Tubo_(False, .42, False); ta = taladro(); li = lija(.20, .15); me_ = [Junto(*x[:2]) for x in Tubo_(False).t]; [bpy.data.objects.remove(o) for o in list(sc.collection.objects) if o.name.startswith(('tubo', 'filo')) and o not in tu.o]
    for j in me_: j.o = [(j.o[0][0], Matrix()), (j.o[1][0], T3(RE-RTO+.0002, 0, 0) @ RY)]
    tt, ts, td, tl = vz(10.32), vz(12.50), vz(14.45), vz(15.40); cae = lambda t, t0: (0 if t > t0+.22 else 1.3*(1-max((t-t0)/.22, 0)**2)) if t > t0 else 9; reb = lambda t, t0, h=.05: h*abs(math.sin(math.pi*min(max(t-t0-.22, 0)/.22, 1)))
    def estado(t):
        tu.pon(T3(.27, .12, TM+RE*1.35+cae(t, tt)+reb(t, tt)) @ Matrix.Rotation(.14, 4, 'Z') @ Matrix.Scale(1.35, 4) @ RY); ta.pon(T3(.10, -.10, TM+.036*1.45+cae(t, td)+reb(t, td)) @ Matrix.Rotation(2.75, 4, 'Z') @ RX @ Matrix.Scale(1.45, 4) @ T3(.0, 0, 0)); li.matrix_world = T3(.02, -.19, TM+.003+cae(t, tl)*.6+reb(t, tl, .02)) @ Matrix.Rotation(.2+.4*max(tl+.3-t, 0), 4, 'Z') @ Matrix.Rotation(.3*math.sin(t*14)*(t < tl+.22), 4, 'X')
        for i, j in enumerate(me_): q = ts+i*.07; j.pon(T3(-.37+.075*(i % 4), -.02-.11*(i//4), TM+.010+cae(t, q)+reb(t, q, .04)) @ Matrix.Rotation(1.9+.5*math.sin(i*2.3), 4, 'Z') @ Matrix.Scale(2.1, 4))
        ult = max([x for x in (0, tt, ts, td, tl) if x <= t+.25]); obj = {0: 0, tt: .0, ts: -.28, td: .26, tl: 0}[ult]; k = sv(t, ult-.1, ult+.2); s = sum(math.exp(-((t-x-.25)/.07)**2) for x in (tt, ts, td, tl)); fi = sv(t, tl+.45, tl+.75)
        actuar(camp, 0, .74, 0, 0, 1, 1, (0, 0, -.02*s), (.08, 0, .2*obj), (.12*k*(ult > 0)*(1-fi)+.06*s, .05*math.sin(t*3), .5*obj*(1-fi)), [(Vector((.43, .34, .90)), (0, 1, .1)), (Vector((-.43, .34, .90)), (0, 1, .1))], mira=(.2*obj, -.30*(1-fi) if ult else 0), cierra=max(parp(t, .4, 2.4, 4.5), .7*min(s, 1)), cejas=.8, sonrie=.6+.3*fi); camara(0, 0, 1.12, 1.76-.10*t/D, -4+8*t/D, 13, 3.)
elif E == 'c1':      # corta un pedazo de una cuarta
    campo_llano(-.95); camp = Campesino(M); mesa(.0, 1.5, .56); a_, b_ = Tubo_(False, .44, False), Tubo_(False, LT, False); se_ = serrucho(); me_ = Medida(LT, .0065); YS = -.04; ZT_ = TM+RE; ca = Caen(26, polvo(.0032, 'blanco')); tf = vz(19.75); enguanta(camp, .0165, RE-.006)
    def estado(t):
        k = sv(t, vz(17.3), tf); fin = sv(t, tf+.02, tf+.30); y = .075*math.sin(t*2*math.pi*2.3)*(1-fin)*(t > vz(17.2)); a_.pon(T3(-.001, YS, ZT_) @ RY); b_.pon(T3(LT+.001+.05*fin, YS, ZT_-.0) @ RY); z = TM+.012+(2*RE+.004)*(1-k)+.20*fin; W = T3(.0+.10*fin, YS+.20+y, z); se_.pon(W)
        me_.pon((LT/2+.05*fin, YS-.02, ZT_+RE+.040), sv(t, vz(18.75), vz(19.15))); ca.pon((0, YS-.03, ZT_-.01), TM+.003, t, 1. if vz(17.4) < t < tf else 0, .30, .22, .10)
        actuar(camp, -.05, .50, 0, 0, 1, 1, (0, 0, -.02), (.20+.25*y, 0, -.15*y), (.20, 0, .06), [(W @ Vector((0, .040, .055)), (0, .35, .94)), (Vector((-.24, YS, ZT_+.004)), (1, 0, .02))], mira=(.05, -.36), cierra=parp(t, .8, 2.7), cejas=.3+.5*fin, sonrie=.35+.4*fin); camara(.02, 0, 1.13, 1.68-.20*sv(t, .1, 2.2), 14-6*t/D, 13, 3.)
elif E == 'c2':      # lija los bordes
    c = Cerca(False, False); li = lija(.105, .085); ca = Caen(30, polvo(.0016, 'blanco')); caja((0, YP, ZM1+.11), (.30, .26, .22), M['mango'], bis=.05)
    for o, q, _ in c.tu.t: bpy.data.objects.remove(o); bpy.data.objects.remove(q)
    c.tu.t = []
    def estado(t):
        w = t*2*math.pi*2.2; x, y = .022*math.cos(w), .018*math.sin(w); c.tu.pon(T3(0, YP, c.ZR)); c.izq(); li.matrix_world = T3(x, YP+y, c.ZR+.0015) @ Matrix.Rotation(.3+.12*math.sin(w), 4, 'Z') @ Matrix.Diagonal((1, 1, -.6, 1)); c.der(Vector((x+.004, YP+y, c.ZR+.058)), .3*math.sin(w)); ca.pon((RE*math.cos(w*.7), YP-RE, c.ZR-.002), ZM1+.22, t, 1., .42, .10); camara(0, YP, 1.215, .56-.05*t/D, 6-8*t/D, 17, 5.)
elif E in ('d1', 'd2'):      # puntos y huecos alrededor del tubo
    campo_llano(); caja((0, YP, ZM1-.03), (1.5, .62, .06), M['madera'], bis=.1); caja((0, YP, ZM1+.05), (.26, .24, .10), M['mango'], bis=.08); tu = Tubo_(False); ZR1 = ZM1+.10+LT; m2 = brazo(RE); PH = math.radians(-36 if E == 'd1' else -48); d = Vector((math.cos(PH), math.sin(PH), 0)); C0 = Vector((0, YP, ZR1+ZTO)); TT = np.linspace(vz(23.55), vz(26.9), 8) if E == 'd1' else np.array([-9.]*8)
    for o, q, _ in tu.t: bpy.data.objects.remove(o); bpy.data.objects.remove(q)
    tu.t = []; ma_ = [giro('marca', [(0, 0), (.0034 if E == 'd1' else .0037, 0), (.0034 if E == 'd1' else .0037, .0005), (0, .0005)], M['marca'], n=20) for _ in range(8)]; ar = giro('linea', [(RE+.0002, -.0006), (RE+.0008, -.0006), (RE+.0008, .0006), (RE+.0002, .0006)], M['guia_v'])
    def marcas(th, ver):
        for i, o in enumerate(ma_): o.hide_render = not ver(i); o.matrix_world = T3(*C0) @ Matrix.Rotation(PH+i*math.pi/4+th, 4, 'Z') @ T3(RE+.0002, 0, 0) @ RY
    if E == 'd1':
        lp = Junto(barra((.016, 0, 0), (.21, 0, 0), .0042, M['amarillo']), barra((0, 0, 0), (.016, 0, 0), .0008, M['mango'], .0042), barra((-.0002, 0, 0), (.004, 0, 0), .0004, M['negro'], .0012), barra((.21, 0, 0), (.22, 0, 0), .0045, M['rosa'])); m1 = brazo(.0095)
        def estado(t):
            i = int(np.searchsorted(TT, t, 'right'))-1; u = t-TT[i] if i >= 0 else 0; P = TT[1]-TT[0]; e = sv(u, .10, P-.03) if 0 <= i < 7 else (sv(u, .3, 1.2)*2.2 if i == 7 else 0); th = -(max(i, 0)+e)*math.pi/4; tu.pon(T3(0, YP, ZR1) @ Matrix.Rotation(th, 4, 'Z')); marcas(th, lambda j: t >= TT[j]); ar.hide_render = t < vz(26.5); ar.matrix_world = T3(*C0)
            w = -math.radians(45)*(e if 0 <= i < 7 else 0)+math.radians(45)*(sv(u, 0, .10) if 0 < i < 8 else 0)*0; mueve(m2, T3(0, YP, ZR1-LT+.062) @ Matrix.Rotation(math.radians(38)+w*.5, 4, 'Z')); lej = min(abs(t-x) for x in TT); s = .016*min(lej/.12, 1)+.12*sv(t, TT[7]+.12, TT[7]+.6)+.10*(1-sv(t, TT[0]-.6, TT[0]-.12)); W = Matrix.Translation(C0+d*(RE+.0006+s)) @ Matrix.Rotation(PH, 4, 'Z') @ Matrix.Rotation(-.30, 4, 'Y'); lp.pon(W); mueve(m1, W @ T3(.140, 0, 0) @ RY @ Matrix.Rotation(math.radians(-115), 4, 'Z')); camara(.03, YP, 1.0, .46-.05*sv(t, 0, 2.5)-.04*t/D, 5-6*t/D, 21, 5.)
    else:
        ta = taladro(); m1 = brazo(.024); vi = Caen(22, polvo(.0022, 'blanco')); t1, t2 = .0, .66
        def estado(t):
            u = t % .66; i = min(int(t/.66), 1); e = sv(u, .50, .66) if i == 0 else 0; th = -(3+i+e)*math.pi/4; tu.pon(T3(0, YP, ZR1) @ Matrix.Rotation(th, 4, 'Z')); marcas(th, lambda j: True); ar.hide_render = True; mueve(m2, T3(0, YP, ZR1-LT+.062) @ Matrix.Rotation(math.radians(38), 4, 'Z')); s = .030-.050*sv(u, .02, .30)+.050*sv(u, .34, .50); W = Matrix.Translation(C0+d*(RE+s)) @ Matrix.Rotation(PH+math.pi, 4, 'Z') @ T3(0, 0, .0006*math.sin(t*160)); ta.pon(W); mueve(m1, W @ T3(-.176, 0, -.080) @ Matrix.Rotation(math.radians(8), 4, 'Z')); vi.pon(C0+d*(RE+.002), ZM1+.10, t, 1. if .10 < u < .45 else 0, .34, .25, .12); camara(.05, YP, .99, .50-.05*t/D, 2, 19, 5.)
elif E in ('e1', 'e2'):      # la boca del tubo, muy de cerca
    c = Campo(-1.6, llano=2.4, patio=1.2); c.adornos(1500); c.casa(-2.6, 12.); Z = 1.0; W0 = T3(0, -.1, Z) @ RX @ Matrix.Scale(4, 4); tu = Tubo_(True)
    for y in (.15, .55): caja((0, y, (Z-.176)/2-.02), (.34, .10, Z-.176), M['madera']); [caja((g*.17, y, Z-.15), (.06, .10, .14), M['madera']) for g in (-1, 1)]
    if E == 'e1':
        def estado(t): tu.pon(W0, [.055*(1-sv(t, vz(30.55)+.16*i, vz(30.55)+.16*i+.42)) for i in range(NT)]); camara(0, -.1, Z, .86-.20*sv(t, .3, D), 26-6*t/D, 11, 3.6)
    else:
        ol, ll = Mazorca(3), Mazorca(5); X, pa = equis(.05), paloma(); sin = np.ones(ol.n, bool)
        def estado(t):
            tu.pon(W0); q = sv(t, vz(33.05), vz(35.05)); z = .16-.40*q; ol.pon(W0 @ T3(0, 0, z) @ Matrix.Rotation(t*1.4, 4, 'Z'), sin, q < .995); e = sv(t, vz(35.2), vz(36.15)); tm_ = sv(t, vz(36.1), vz(36.25)); ll.pon(W0 @ T3(0, 0, .16+(ZTO-.030-.16)*e+.0015*math.sin(t*50)*tm_) @ Matrix.Rotation(t*.9*(1-tm_)+.10*math.sin(t*31)*tm_, 4, 'Z'), None, t > vz(35.15))
            pa((.20, -.40, Z+.27), .15, sv(t, vz(34.2), vz(34.4))*(1-sv(t, vz(35.1), vz(35.25)))); X((.20, -.40, Z+.27), .15, sv(t, vz(36.2), vz(36.4))); camara(.06, -.25, Z+.02, .98-.06*t/D, 34-4*t/D, 13, 3.2)
elif E == 'f':      # balde abajo, mazorca adentro, y a girar
    campo_llano(); p = Puesto(K0=vz(41.65), NG=5, entra=1.75); ga = Gallina(M)
    def estado(t):
        k = sv(t, vz(38.45), vz(39.05)); s = sv(t, vz(41.9), vz(42.5)); ta_ = sv(t, vz(39.6), vz(40.4)); p.pon(t, .75*(1-k), .03*math.sin(math.pi*k), cab=(.20-.14*s, 0, .10*(1-k)), mira=(.05, -.34*(1-s)), cierra=parp(t, .5, 2.3, 4.6), cejas=.5+.4*s, sonrie=.5+.5*s); ga.posar(T3(-.60, -.10, 0) @ Matrix.Rotation(.7, 4, 'Z') @ Matrix.Scale(1.2, 4), t, .8*max(math.sin(t*3.1), 0), .3*math.sin(t*2)); u = sv(t, vz(41.2), vz(42.4)); camara(.02, YT, .840-.09*u, 1.38-.06*u, -8+8*t/D, 8, 3.)
elif E == 'g1':      # asi funciona por dentro
    c = Cerca(); d1 = Desgrane(0, YP, ZB1, c.PI, c.RB, -2.10, 8, D, sem=3); d2 = Desgrane(0, YP, ZB1, c.PI, c.RB, 4.05, 8, D, sem=5, entra=.75)
    def estado(t):
        c.tu.pon(T3(0, YP, c.ZR)); a, m = d1.pon(t); seg = t > 3.25; b, m_ = d2.pon(t, seg)
        if seg: a, m = b, m_
        c.der(a, m); c.izq(m); u = sv(t, .1, 1.7); w = sv(t, d1.CAE-.35, d1.CAE+.45); v = sv(t, 3.7, 4.6); camara(0, YP, 1.185-.015*u-.045*w+.06*v, .78-.20*u+.16*w-.10*v, 8-6*u, 14, 5.0)
elif E == 'g2':      # pocos kilos contra 8 a 15
    campo_llano(); mesa(.0, 1.5, .62); se, ni = Persona(M, 'senora'), Persona(M, 'nino'); enguanta(ni, .0165, .0165); P1 = monton(0, 0, 0, .085, 230, .035, 4, 1.6); P2 = monton(0, 0, 0, .215, 1700, .17, 5, 1.6); B1, B2 = [o.matrix_basis.copy() for o in P1], [o.matrix_basis.copy() for o in P2]; caja((.30, .52, .14), (.5, .36, .28), M['mango'], bis=.05)
    def estado(t):
        k1 = .25+.75*sv(t, vz(48.6), vz(50.6)); k2 = sv(t, vz(51.0), vz(53.6)); s = sv(t, vz(51.3), vz(51.8))
        for P, B, x, k in ((P1, B1, -.30, k1), (P2, B2, .24, max(k2, .02))):
            for i, (o, b) in enumerate(zip(P, B)): o.hide_render = k < .05 or (i < len(P)-1 and i > (.12+.88*k)*len(P)); o.matrix_world = T3(x, -.02, TM+.004) @ T3(b.translation.x*k**.5, b.translation.y*k**.5, b.translation.z*k) @ T3(-b.translation.x, -b.translation.y, -b.translation.z) @ b @ (Matrix.Diagonal((max(k**.5, .05)*.93, max(k**.5, .05)*.93, max(k, .05)*.93, 1)) if i == len(P)-1 else Matrix())
        q = sv(t, .5, 1.0)*(1-s); actuar(se, -.28, .52, 0, .12, 1, 1.02, (0, 0, -.015*q), (.06+.06*q, .03*math.sin(t*2), 0), (.10*q, .10*q, .10+.35*s), [(Vector((-.17, .16, 1.56)) if 0 else Vector((-.06, .22, .92)), (0, 1, .1)), (Vector((-.54, .22, .92)), (0, 1, .1))], mira=(.15*s, -.25*(1-s)), cierra=max(parp(t, 1.0, 4.2), .45*q), cejas=-.6*q+.9*s, sonrie=-.2*q+.7*s)
        z = 1.20+.10*s*abs(math.sin(t*7)); actuar(ni, .30, .50, .28, -.12, EN, 1.1, (0, 0, .01*s*abs(math.sin(t*7))), (0, 0, 0), (.02, .06*math.sin(t*4), .15), [(Vector((.52, .20, 1.02+(z-1.02)*s)), (0, -.3, 1)), (Vector((.10, .20, 1.02+(z-1.02)*s)), (0, -.3, 1))], mira=(-.05, -.22*(1-s)), cierra=parp(t, .6, 2.9, 5.0), cejas=.5+.5*s, sonrie=.5+.6*s); camara(0, 0, 1.16, 1.86-.10*t/D, -3+6*t/D, 12, 3.)
elif E in ('h1', 'h2'):      # se traba / quedan granos
    c = Cerca(); mz = Mazorca(3); X = equis(.05); fl = [giro('pf', [(0, 0), (.010, 0), (0, .020)], M['guia_v'], n=20) for _ in (0, 1)]; ran = np.random.default_rng(2).random(mz.n)
    def flechas(k, hacia, t):
        for g, o in zip((-1, 1), fl): o.hide_render = k < .03; o.matrix_world = T3(g*(RE+.030+.006*math.sin(t*10)), YP-.02, c.ZR+ZTO) @ Matrix.Rotation(g*hacia*math.pi/2, 4, 'Y') @ Matrix.Scale(max(k, .01), 4)
    if E == 'h1':
        def estado(t):
            s = sv(t, vz(55.25), vz(55.65)); f = sv(t, vz(55.75), vz(56.3)); j = 1-s; m = .16*math.sin(t*40)*j; z = c.ZR+ZTO-.058+.15*s; W = T3(.0012*math.sin(t*61)*j, YP, z) @ Matrix.Rotation(m, 4, 'Z'); mz.pon(W, mz.z < .052); c.tu.pon(T3(0, YP, c.ZR), .0075*f); c.der(W @ Vector((0, 0, LG+CABO+.002)), m*2); c.izq(m); X((.095, YP-.12, c.ZR+.075), .075, sv(t, .15, .35)*(1-s)); flechas(sv(t, vz(55.6), vz(55.8)), 1, t); camara(0, YP, 1.215, .66-.08*t/D, 4-3*t/D, 15, 5.)
    else:
        def estado(t):
            s = sv(t, vz(57.85), vz(58.2)); f = .0075*(1-sv(t, vz(58.25), vz(59.05))); z = c.ZR+.035+.25*s; W = T3(0, YP-.01, z) @ Matrix.Rotation(1.6*math.sin(t*1.8), 4, 'Z'); mz.pon(W, ran > .24); c.tu.pon(T3(0, YP, c.ZR), f); c.der(W @ Vector((0, 0, LG+CABO+.002)), .4*math.sin(t*1.8)); c.izq(); X((.095, YP-.12, c.ZR+.125), .075, sv(t, vz(57.2), vz(57.4))*(1-s)); flechas(sv(t, vz(58.1), vz(58.3)), -1, t); camara(0, YP, 1.30-.09*s, .68-.13*s, 3-3*t/D, 15, 5.)
elif E == 'h3':      # secar las mazorcas al sol
    campo_llano(-1.3); caja((0, -.10, .012), (.95, .80, .018), M['petate'], .05); ga = Gallina(M); ms = [Mazorca(10+i) for i in range(7)]; se = Persona(M, 'senora')
    for i, m_ in enumerate(ms): x, y = [(-.30, -.32), (.0, -.35), (.29, -.31), (-.17, -.08), (.15, -.06), (-.32, .14), (.02, .17)][i]; m_.pon(T3(x-.12, y, .052) @ Matrix.Rotation(.25*math.sin(i*2.3), 4, 'Z') @ RY @ Matrix.Scale(1.35, 4))
    def estado(t):
        ga.posar(T3(.56, -.05, 0) @ Matrix.Rotation(-.9, 4, 'Z') @ Matrix.Scale(1.2, 4), t, .8*max(math.sin(t*4), 0)); actuar(se, -.04, .62, 0, 0, 1, 1, (0, 0, -.02), (.34, 0, 0), (.12, .05*math.sin(t*3), 0), [(Vector((.26, .32, .66)), (0, 1, .1)), (Vector((-.34, .32, .66)), (0, 1, .1))], mira=(0, -.36), cierra=parp(t, 1.1), cejas=.7, sonrie=.6); camara(.02, 0, .88, 2.20-.14*t/D, 5-6*t/D, 20, 3.4)
elif E == 'i1':      # usa guantes
    campo_llano(); ni = Persona(M, 'nino')
    for i in (0, 1): bpy.data.objects.remove(ni.manos[i].o); ni.manos[i] = abierta()
    def estado(t):
        k = sv(t, vz(62.95), vz(63.35)); w = .012*math.sin(t*9)*k; actuar(ni, 0, 0, 0, 0, EN, 1.08, (0, 0, .003*math.sin(t*5)), (.0, 0, 0), (0, .08*math.sin(t*3.2), 0), [(Vector((.24, -.12, .60)).lerp(Vector((.205+w, -.24, .93)), k), (1, -.1, .05)), (Vector((-.24, -.12, .60)).lerp(Vector((-.205+w, -.24, .93)), k), (1, .1, .05))], mira=(0, 0), cierra=parp(t, .5, 1.5), cejas=.9, sonrie=.9); camara(0, -.1, .97, 1.24-.10*t/D, -3+5*t/D, 5, 3.)
elif E == 'i2':      # nunca los dedos adentro
    c = Cerca(); X = equis(.05); g = guante(.0165, True); q = g.q; for_ = [g.o, Pieza('puno', [C('m', (-q-.082, 0, 0), (-q-.055, 0, 0), .043, .039)], M['guante'], .004, .004).o, Pieza('manga', [C('m', (-q-.42, 0, 0), (-q-.075, 0, 0), .062, .044)], M['puno'], .004, .006).o]; mueve(c.m1, T3(0, 0, -9))
    def estado(t):
        b = sv(t, .1, .75); s = sv(t, vz(65.35), vz(65.6)); z = c.ZR+.23-.115*b+.055*s+.004*math.sin(t*9); mueve(for_, T3(-.008, YP, z) @ Matrix.Rotation(math.radians(200), 4, 'Z') @ Matrix.Rotation(.12*math.sin(t*16)*s, 4, 'Z')); c.tu.pon(T3(0, YP, c.ZR)); c.izq(); X((.0, YP-.14, c.ZR+.010), .11, sv(t, vz(65.3), vz(65.5))); camara(0, YP, 1.225, .66-.06*t/D, 3, 17, 5.)
elif E == 'i3':      # granos quebrados
    campo_llano(); caja((0, YP, ZM1-.03), (1.5, .62, .06), M['madera'], bis=.1); monton(.02, YP+.06, ZM1+.002, .075, 520, .030, 6); mr = np.random.default_rng(5); ro = [(grano_roto(), x, y, a) for x, y, a in ((-.030, -.030, .4), (.004, -.040, 2.2), (.036, -.028, 4.0))]
    for _ in range(9): o = poner('sg', bpy.data.meshes['grano.001'] if 'grano.001' in bpy.data.meshes else malla_grano()); o.matrix_world = T3(mr.uniform(-.07, .07), YP-.045+mr.uniform(-.02, .02), ZM1+.0034) @ Matrix.Rotation(mr.uniform(0, 6), 4, 'Z')
    def estado(t):
        for i, (L, x, y, a) in enumerate(ro):
            k = sv(t, .45+.12*i, .60+.12*i)
            for g, o in zip((1, -1), L): o.matrix_world = T3(x, YP+y, ZM1+.0045) @ Matrix.Rotation(a, 4, 'Z') @ T3(-.0012*g*k, -.0042*g*k, .004*math.sin(math.pi*k)) @ Matrix.Rotation(-.5*g*k, 4, 'X') @ Matrix.Scale(1.45, 4)
        camara(.003, YP-.015, ZM1+.020, .185-.03*t/D, 6-8*t/D, 28, 8.)
elif E == 'i5':      # final: toda la familia
    campo_llano(-1.2); p = Puesto(K0=-.55, NG=5, entra=.5); camp, se, na, do, ga = Campesino(M), Persona(M, 'senora'), Persona(M, 'nina'), Perro(M), Gallina(M)
    def estado(t):
        p.pon(t, cab=(.02, 0, 0), mira=(0, 0), cierra=parp(t, .9), cejas=1., sonrie=1.1); j = abs(math.sin(t*7))
        actuar(se, -.52, .52, 0, .12, 1, 1.03, (0, 0, .004*math.sin(t*4)), (.02, .03*math.sin(t*4), 0), (.02, .06*math.sin(t*4), .05), [None, (Vector((-.78, .30, 1.50+.05*math.sin(t*8))), (0, -.2, 1))], mira=(.05, 0), cierra=parp(t, .6), cejas=.9, sonrie=1.)
        actuar(camp, .56, .56, 0, -.12, 1, 1, (0, 0, .004*math.sin(t*4+1)), (.02, .03*math.sin(t*4), 0), (0, .05*math.sin(t*4), .02), [(Vector((.84, .32, 1.55+.05*math.sin(t*8+1))), (0, -.2, 1)), None], mira=(-.05, 0), cierra=parp(t, 1.1), cejas=1., sonrie=.9)
        actuar(na, .50, -.02, .05*j, -.2, .66, 1.12, (0, 0, 0), (0, .04*math.sin(t*6), 0), (0, .06*math.sin(t*6), .1), [(Vector((.70, -.16, 1.02+.05*j)), (0, -.2, 1)), (Vector((.33, -.16, 1.02+.05*j)), (0, -.2, 1))], mira=(0, 0), cierra=parp(t, .4, 1.4), cejas=1, sonrie=1.1)
        do.posar(T3(-.56, -.05, 0) @ Matrix.Rotation(.35, 4, 'Z'), t, (-.08, .08*math.sin(t*4), 0), (0, .1), parp(t, .7), 1.4); ga.posar(T3(.36, -.56, 0) @ Matrix.Rotation(.9, 4, 'Z') @ Matrix.Scale(.8, 4), t, .8*max(math.sin(t*6), 0)); camara(.02, YT, .97, 2.30-.12*t/D, 3-4*t/D, 8, 2.8)

preparar(A.muestras, A.escala); cd.clip_start = .01; sal = f"{AQUI_D}/salida/{('b_' if A.borrador else '')+E if A.todo else 'fotos'}"; os.makedirs(sal, exist_ok=True)
for f in (range(0, N, 2 if A.borrador else 1) if A.todo else [min(int(float(x)*N), N-1) for x in A.foto.split(',') if x]):
    ruta = f'{sal}/{f:04d}.png' if A.todo else f'{sal}/{E}_{f:04d}.png'
    if A.todo and os.path.exists(ruta): continue
    t0 = time.time(); estado(f/FPS); bpy.context.view_layer.update(); sc.render.filepath = ruta+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(ruta+'.tmp.png', ruta); print(f'CUADRO {E} {f}/{N} {time.time()-t0:.1f}s', flush=True)
