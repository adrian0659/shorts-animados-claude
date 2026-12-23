"""Tomas de la bicibomba.  python3 escenas.py TOMA --foto .1,.5,.9  |  --todo [--borrador]   (retoma donde quedo)"""
import argparse
from tomas import TOMAS as TB
ap = argparse.ArgumentParser(); ap.add_argument('toma'); ap.add_argument('--foto', default=''); ap.add_argument('--todo', action='store_true'); ap.add_argument('--muestras', type=int, default=10); ap.add_argument('--escala', type=int, default=50); ap.add_argument('--borrador', action='store_true'); A = ap.parse_args()
import bici; from bici import *
E = A.toma; N = TB[E][1]; D = N/FPS; TI = TB[E][0]; vz = lambda s: s-TI      # vz: segundo de la voz -> segundo de la toma
M['guia_v'] = llama_m('guia_v', (.12, .75, .06), 1.0); M['equis'] = llama_m('equis', (.85, .02, .02), 1.1); M['vidrio'] = m_trans('vidrio', (.80, .92, 1.), .38, .10)
def equis(e=.045):
    o = [caja((0, 0, 0), (1, e/.35, e/.35), M['equis'], bis=.1) for _ in (0, 1)]
    def pon(p, tam, k):
        for q, a in zip(o, (.785, -.785)): q.hide_render = k < .02; q.matrix_world = T3(*p) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Scale(max(tam*k*(1+.35*math.sin(min(k, 1)*math.pi)), 1e-4), 4)
    return pon
class Medida:      # flecha doble a lo largo de X (o Z)
    def __init__(s, L, r=.012, ma='guia_v', topes=True):
        s.L = L; s.b = barra((-L/2+r*3, 0, 0), (L/2-r*3, 0, 0), r, M[ma]); s.c = [giro('pf', [(0, 0), (r*2.8, 0), (0, r*5)], M[ma], n=24) for _ in (0, 1)]; s.r = r; s.t = [caja((0, 0, 0), (r*1.4, r*1.4, r*12), M[ma]) for _ in (0, 1)] if topes else []
    def pon(s, p, k, vert=False):
        W = T3(*p) @ (Matrix.Rotation(math.pi/2, 4, 'Y') if vert else Matrix()) @ Matrix.Diagonal((max(k, 1e-3), 1, 1, 1))
        for o in [s.b]+s.c+s.t: o.hide_render = k < .03
        s.b.matrix_world = W
        for g, o in zip((-1, 1), s.c): o.matrix_world = W @ T3(g*(s.L/2-s.r*5), 0, 0) @ Matrix.Rotation(g*math.pi/2, 4, 'Y')
        for g, o in zip((-1, 1), s.t): o.matrix_world = W @ T3(g*s.L/2, 0, 0)
def vaso(): return [torno('vaso', [(.0, 0), (.034, 0), (.040, .11), (.036, .11), (.031, .006), (0, .006)], M['vidrio'], 32), torno('agv', [(0, .008), (.030, .008), (.035, .085), (0, .085)], M['aguac'], 32)]
def en_mano(v, m, lleno=1.):
    for o in v: o.matrix_world = Matrix.Translation(m) @ Matrix.Scale(1.55, 4) @ T3(0, 0, -.040)
class Salpica:      # gotas que saltan en arco
    def __init__(s, n, r=.012, sem=3): R_ = random.Random(sem); s.g = [(bolita('sal', r*R_.uniform(.6, 1.3), M['aguac'], 2), R_.random(), R_.uniform(-1, 1), R_.uniform(-1, 1), R_.uniform(.7, 1.2)) for _ in range(n)]
    def pon(s, a, v, t, k=1., dur=.7, abre=.25, g=3.2):      # salen de a con velocidad v
        for i, (o, f, x, y, e) in enumerate(s.g): u = ((t/dur+f) % 1)*dur; o.hide_render = i >= k*len(s.g); o.location = Vector(a)+Vector((v[0]*e+x*abre, v[1]*e+y*abre, v[2]*e))*u-Vector((0, 0, g/2*u*u))
def campo_llano(yc=-1.05, casa=(-3.0, 12.), n=3000, **k): c = Campo(yc, llano=2.2, patio=1.6, **k); c.adornos(n); casa and c.casa(*casa); return c
EST = lambda f: Matrix.Translation(RAIZ @ Vector((0, -f, 0)))

if E == 'a1':      # la bici vieja junto a la basura, con una gallina en el sillin
    campo_llano(-.75); bici.LIFT = 0.; bici.RAIZ = T3(.05, .10, 0) @ Matrix.Rotation(math.pi/2, 4, 'Z') @ Matrix.Scale(1.0, 4); bici.E_ = 1.0
    M['marco'] = m_liso('marco_v', (.20, .055, .025), (.42, .10, .05), 26, .7); M['cadena'] = m_liso('cad_v', (.10, .05, .025), (.22, .11, .05), 40, .8)
    b = Bici(True); ga = Gallina(M); ca = torno('caneca', [(0, 0), (.21, 0), (.215, .03), (.24, .62), (.262, .64), (.262, .67), (.235, .67), (.20, .05), (0, .04)], M['metal']); ca.location = (.62, .62, 0)
    for z in (.20, .42): giro('aro', [(.225, z-.012), (.24, z-.012), (.24, z+.012), (.225, z+.012)], M['metal']).location = (.62, .62, 0)
    for i, (x, y, r, q) in enumerate(((.55, .60, .15, 'negro'), (.72, .66, .12, 'blanco'), (.64, .50, .09, 'amarillo'))): o = bolita('bolsa', r, M[q], 4); o.location = (x, y, .72+.02*i); [setattr(v, 'co', v.co*(1+.22*noise.noise(v.co*16+Vector((i, 0, 0))))) for v in o.data.vertices]
    barra((-.30, .42, 0), (-.20, .16, .72), .030, M['madera'])
    def estado(t):
        b.pon(.9, 0.); W = bici.RAIZ @ T3(0, .185, .785); s = sv(t, .45, .75); ga.posar(T3(*W.translation) @ Matrix.Rotation(.75, 4, 'Z') @ T3(0, 0, .05*math.sin(math.pi*s)), t, 0, .5*math.sin(t*9)*(1-s)); camara(.08, .1, .72, 2.75-.35*sv(t, 0, D*1.3), 10-6*t/D, 6, 3.)
elif E in ('a2', 'a3', 'g1', 'g2', 'g3', 'i1', 'i4'):
    terreno(); Pozo(); soporte(); bi = Bici(); bo = Bomba(); ni = Nino(); ba = Balde(M['balde'], M['aguac']); XBA = bo.boca[0]-.085; EB = .70
    def comun_(t, a, sube, sale, ll, **k): ba.pon(T3(XBA, YB+.02, 0) @ Matrix.Scale(EB, 4), ll); bi.pon(a); bo.pon(a, sube, sale, t, (ll+.005)*EB); ni.pedalea(bi, a, **k)
    if E in ('a2', 'a3'):
        do = Perro(M); sa = Salpica(26)
        def estado(t):
            T_ = TB[E][0]-TB['a2'][0]+t; a = 1+T_*2*math.pi*.85; mo = sv(T_, 2.0, 2.4) if E == 'a3' else 0
            comun_(t, a, 9, 1.05+.05*math.sin(a*3), .20, fuerza=1, cabeza=(0, .05*math.sin(t*3), -1.12), mira=(-.10, .0), cierra=parp(t, .8, 2.2), cejas=1., sonrie=1.1)
            sac = .16*math.sin(t*46)*mo; do.posar(T3(-.86, .22, 0) @ Matrix.Rotation(.55, 4, 'Z') @ Matrix.Rotation(sac, 4, 'Y') @ Matrix.Scale(1.05, 4), t, (-.05, sac, .1), (.1, 0), max(parp(t, .5, 1.4), .85*mo), 1.4)
            sa.pon((XBA, YB, .22), (-.20, .55, 1.15), t, .9 if E == 'a3' else .5, .62, .22)
            if E == 'a2': camara(-.03, YB, .46, 3.5-.25*t/D, 6-2*t/D, 6.5)
            else: camara(-.17+.02*t, YB, .74, 2.95-.25*t/D, -9+4*t/D, 6, 2.6)
    elif E in ('g1', 'g2', 'g3'):
        g0 = TB['g1'][0]; tt = np.linspace(0, 7, 3501); vel = 2*math.pi*np.interp(tt, [0, 1.15, 1.6, 2.6, 4.6, 7], [0, 0, .30, .55, .62, .70]); AN = .55+np.r_[0, np.cumsum(.5*(vel[1:]+vel[:-1])*np.diff(tt))]
        T2 = TB['g2'][0]-g0; T3_ = TB['g3'][0]-g0+.22
        def estado(t):
            T_ = TI-g0+t; a = float(np.interp(T_, tt, AN)); f = float(np.interp(T_, tt, vel))/(2*math.pi*.7); esf = sv(T_, 1.0, 1.35)*(1-sv(T_, 2.4, 3.2)); ale = sv(T_, T3_-.1, T3_+.4)
            su = NA+cl(T_, (0, 0), (1.15, 0), (T2, .22), (T3_-.02, ZTE-NA-.02), (T3_+.1, 1.2), (9, 1.3)); s = sv(T_, T3_, T3_+.35); ll = .03+.13*max(T_-T3_-.15, 0)/1.2 if T_ > T3_+.15 else 0
            comun_(T_, a, su, s*(1+.06*math.sin(a*3)) if s > 0 else 0, ll, fuerza=min(f, 1), cabeza=(.05+.10*esf-.06*ale, 0, cl(T_, (0, -1.2), (.7, -1.15), (1.2, -.84), (T3_, -.86), (T3_+.4, -1.18), (9, -1.12))), mira=(-.10*ale, -.12*esf), cierra=parp(T_, .5, 2.1, 5.0), cejas=.5+.5*ale-.9*esf, sonrie=.55-.35*esf+.6*ale, tor=.07*esf)
            if E == 'g1': camara(-.03, YB, .42, 3.45-.12*t/D, 5, 6.5)
            elif E == 'g2': u = t/D; camara(-.20, YB, -.36+.34*u, 1.30-.05*u, 4-3*u, 5, 3.2)
            else: camara(-.16, YB, .74, 2.75-.30*t/D, -7, 6, 3.)
    elif E == 'i1':      # al parar, la rueda se devuelve
        def estado(t):
            t1, t2 = .55, 1.05; a = 6+(2*math.pi*.7*(min(t, t1)+(.5*(t2-t1)*(1-(1-min(max(t-t1, 0)/(t2-t1), 1))**2)))); r = max(t-1.35, 0); vr = 2*math.pi*1.35; a -= vr*(r**2/1.2 if r < .6 else .3+r-.6)*(1-.0*r) if r > 0 else 0
            cae = sv(t, 1.35, 3.3); su = 9 if t < 1.35 else ZTE+(NA-ZTE)*cae; s = 1-sv(t, .6, 1.2); so = sv(t, 1.25, 1.6); as_ = sv(t, 1.3, 1.6)
            comun_(t, a, su, s, .19, fuerza=1-so, suelta=so, cabeza=(.05+.12*as_, .06*math.sin(t*9)*as_, -1.1), mira=(-.05, -.30*as_*(1-sv(t, 2.9, 3.3))), cierra=parp(t, .4, 1.4, 3.1), cejas=1.*as_+.3, sonrie=.5+.25*sv(t, 3.0, 3.4)-.35*as_, tor=-.10*as_)
            camara(-.03, YB, .62, 3.15-.28*sv(t, 1.0, 2.2), 6-4*t/D, 6.5)
    else:      # final: toda la familia
        camp = Campesino(M); se = Persona(M, 'senora'); na = Persona(M, 'nina'); do = Perro(M); ga = Gallina(M); v1, v2 = vaso(), vaso()
        def estado(t):
            a = 2+t*2*math.pi*.85; ju = abs(math.sin(t*6.2)); comun_(t, a, 9, 1.05, .20, fuerza=1, cabeza=(0, .06*math.sin(t*5), -1.18), mira=(-.1, 0), cierra=parp(t, 1.5), cejas=1., sonrie=1.15)
            m1 = Vector((-.62, .28, 1.22+.03*math.sin(t*5))); m2 = Vector((.46, .30, 1.05+.03*math.sin(t*5+1))); en_mano(v1, m1); en_mano(v2, m2)
            actuar(se, -.80, .72, 0, .15, 1, 1.05, (0, 0, .004*math.sin(t*4)), (.03, .03*math.sin(t*4), 0), (.02, .06*math.sin(t*4), .05), [(m1, (0, 0, 1)), None], mira=(.05, 0), cierra=parp(t, .9), cejas=.9, sonrie=1.05)
            actuar(na, .62, .42, .03*ju, -.25, .74, 1.12, (0, 0, 0), (0, .04*math.sin(t*6), 0), (0, .06*math.sin(t*6), .1), [None, (m2, (0, 0, 1))], mira=(0, 0), cierra=parp(t, .5, 1.9), cejas=1, sonrie=1.1)
            b_ = Vector((1.12, .55, 1.52+.05*math.sin(t*8))); actuar(camp, .98, .95, 0, -.22, 1, 1, (0, 0, .004*math.sin(t*4)), (.02, .03*math.sin(t*4), 0), (.0, .05*math.sin(t*4), .02), [(b_, (0, -.2, 1)), None], mira=(-.05, 0), cierra=parp(t, 1.2), cejas=1., sonrie=.9)
            do.posar(T3(-.98, .10, 0) @ Matrix.Rotation(.35, 4, 'Z'), t, (-.08, .08*math.sin(t*4), 0), (0, .1), parp(t, .7, 2.), 1.4); ga.posar(T3(1.0, .05, 0) @ Matrix.Rotation(-.7, 4, 'Z'), t, .8*max(math.sin(t*5), 0))
            camara(.05, YB, .56, 4.35-.20*t/D, 3-4*t/D, 6.5, 2.2)
elif E == 'a4':      # la puedes armar tu
    campo_llano(-.75); bici.RAIZ = T3(.05, .75, 0) @ Matrix.Rotation(math.pi/2, 4, 'Z') @ Matrix.Scale(1.0, 4); bici.E_ = 1.; b = Bici(True); camp = Campesino(M); ll = [barra((0, 0, 0), (0, 0, .24), .013, M['metal']), giro('boca', [(.018, -.012), (.040, -.012), (.040, .012), (.018, .012)], M['metal'], .5, 5.7, 24)]
    def estado(t):
        b.pon(.9, 0.); p = sv(t, .10, .42); q = 1+.03*math.sin(t*9)*p; m = Vector((-.33, -.08, .75)).lerp(Vector((-.17, -.60*q, 1.16)), p); m2 = Vector((.40, -.16, 1.08+.02*math.sin(t*7))); W = Matrix.Translation(m2) @ Matrix.Rotation(.25, 4, 'Y'); ll[0].matrix_world = W @ T3(0, 0, -.05); ll[1].matrix_world = W @ T3(0, 0, .22) @ Matrix.Rotation(math.pi/2, 4, 'X') @ Matrix.Rotation(1.57+3.14, 4, 'Z')
        actuar(camp, 0, 0, 0, 0, 1, 1.03, (0, 0, .004*math.sin(t*5)), (.08*p, 0, -.10*p), (-.02, .10*p, .05), [(m2, (.25, 0, 1)), (m, (-.2, -.25, 1))], cierra=parp(t, .75), cejas=1.*p, sonrie=.4+.5*p); camara(.02, 0, 1.14, 1.95-.15*t/D, -4+4*t/D, 4, 2.6)
elif E == 'b1':      # los materiales caen
    campo_llano(-.95); camp = Campesino(M); bici.RAIZ = T3(.0, -.42, 0) @ Matrix.Rotation(math.pi/2, 4, 'Z') @ Matrix.Scale(.80, 4); b = Bici(True); TM = .84; caja((0, .20, TM-.025), (1.50, .56, .05), M['madera'], bis=.2)
    for x in (-.68, .68):
        for y in (-.02, .42): caja((x, y, (TM-.05)/2), (.07, .07, TM-.05), M['madera'])
    g1 = Grupo(); g1.abre(); m = Malla(); u = np.linspace(0, 1, 420); an = u*2*math.pi*9; r = .125+.018*np.sin(an*2.13); tubo(m, np.stack([r*np.cos(an), r*np.sin(an), .014+.085*u+.008*np.sin(an*1.37)], 1), .0125, 8); poner('rollo', m.a_mesh('rollo', M['cuerda'])); g1.cierra(); g1.mov = set()
    g2 = Grupo(); g2.abre()
    for i, (y, z) in enumerate(((-.045, .036), (.045, .036), (0, .105))): o = giro('pvc', [(.027, 0), (.036, 0), (.036, .72), (.027, .72)], M['pvc'], n=28); o.matrix_world = T3(-.36, y, z) @ Matrix.Rotation(math.pi/2, 4, 'Y'); 
    g2.cierra(); g2.mov = set(); g3 = []
    for i in range(6): g = Grupo(); g.abre(); giro('disco', [(.010, 0), (.055, 0), (.055, .018), (.010, .018)], M['disco'], n=32); g.cierra(); g.mov = set(); g3.append(g)
    tb, tc, tp, td = vz(8.62), vz(9.80), vz(11.02), vz(12.30); cae = lambda t, t0: (0 if t > t0+.22 else 1.5*(1-max((t-t0)/.22, 0)**2)) if t > t0 else 9; reb = lambda t, t0, h=.05: h*abs(math.sin(math.pi*min(max(t-t0-.22, 0)/.22, 1)))
    def estado(t):
        z = cae(t, tb)+reb(t, tb); b.pon(.9, 0., T3(0, 0, z)); g1.mueve(T3(-.50, .16, TM+cae(t, tc)+reb(t, tc)) @ Matrix.Rotation(.12*reb(t, tc)*20, 4, 'Y')); g2.mueve(T3(.14, .24, TM+cae(t, tp)+reb(t, tp)) @ Matrix.Rotation(.16, 4, 'Z'))
        for i, g in enumerate(g3): q = td+i*.09; c = i % 3; g.mueve(T3(.42+.13*(c-1)*1.0+.06*(i > 2), .02+.02*(i > 2), TM+.020*(i > 2)+cae(t, q)+reb(t, q, .03)))
        ult = max([x for x in (0, tb, tc, tp, td) if x <= t+.25]); obj = {0: (0, 0), tb: (0, -.45), tc: (-.45, -.35), tp: (.12, -.35), td: (.40, -.35)}[ult]; k = sv(t, ult-.1, ult+.2); s = sum(math.exp(-((t-x-.25)/.07)**2) for x in (tb, tc, tp, td)); pr = {0: 0, tb: 0, tc: -.45, tp: .12, td: .4}[ult]
        actuar(camp, 0, .92, 0, 0, 1, 1, (0, 0, -.02*s), (.10, 0, .25*pr), (.10+.06*s, .05*math.sin(t*3), .5*obj[0]), [(Vector((.42, .30, .90)).lerp(Vector((.55, .30, 1.30)), .6*sv(t, td+.6, td+1.0)), (0, 1, .1)), (Vector((-.42, .34, .90)), (0, 1, .1))], mira=(.2*obj[0], -.35 if ult else 0), cierra=max(parp(t, 2.2, 4.0), .7*min(s, 1)), cejas=.8, sonrie=.6); camara(.0, .0, .84, 2.72-.10*t/D, -4+8*t/D, 9, 2.6)
elif E == 'b2':      # hasta diez metros
    terreno(); Pozo(); camp = Campesino(M); md = Medida(ZTP-ZFP, .016); dg = Perro(M)
    def estado(t):
        k = sv(t, .15, .75); md.pon((XW-RMP-.17, YC-.10, (ZTP+ZFP)/2+(1-k)*(ZTP-ZFP)/2), k, True); actuar(camp, XW, .30, 0, 0, 1, 1, (0, 0, -.06), (.36, 0, 0), (.08, .06*math.sin(t*3), 0), [(Vector((XW+.36, .10, .74)), (0, 1, .1)), (Vector((XW-.36, .10, .74)), (0, 1, .1))], mira=(0, -.35), cierra=parp(t, 1.1), cejas=.8, sonrie=.4)
        dg.posar(T3(.55, .18, 0) @ Matrix.Rotation(-.75, 4, 'Z'), t, (.30, 0, -.2), (0, -.3), parp(t, .6), .8); camara(-.06, YB, .47, 3.45-.15*t/D, 4, 7)
elif E in ('b3', 'c1'):      # la boca del tubo, muy de cerca
    c = Campo(-1.6, llano=2.4, patio=1.2); c.adornos(1500); c.casa(-2.6, 12.); R1, R2 = .148, .166; Z = 1.0; giro('pvc', [(R1, 0), (R2, 0), (R2, 1.3), (R1, 1.3)], M['pvc'], n=96).matrix_world = T3(0, 0, Z) @ Matrix.Rotation(-math.pi/2, 4, 'X')
    for y in (.35, 1.05): caja((0, y, (Z-R2)/2-.02), (.30, .10, Z-R2), M['madera']); [caja((g*.15, y, Z-R2+.02), (.06, .10, .14), M['madera']) for g in (-1, 1)]
    M['sombra_t'] = liso('sombra_t', (.10, .12, .13), .8)
    if E == 'b3':
        me_ = Medida(2*R1-.004, .0095, topes=False)
        def estado(t): me_.pon((0, -.012, Z), sv(t, .45, .85)); camara(.0, .0, Z+.01, 1.12-.14*t/D, 24-6*t/D, 9, 3.6)
    else:
        RD_ = R1-.012; di = giro('disco', [(.012, -.018), (RD_, -.018), (RD_, .018), (.012, .018)], M['disco'], n=96); la = giro('lamina', [(RD_+.004, -.017), (.225, -.017), (.225, .017), (RD_+.004, .017)], M['goma'], n=96); fl = [(giro('pf', [(0, 0), (.017, 0), (0, .034)], M['guia_v'], n=20), giro('pal', [(0, -.05), (.006, -.05), (.006, 0), (0, 0)], M['guia_v'], n=12)) for _ in range(4)]
        P0 = Vector((-.34, -.42, Z+.02)); RX = Matrix.Rotation(math.pi/2, 4, 'X')
        def estado(t):
            en = sv(t, .0, .3); sa = sv(t, vz(18.85), vz(19.4)); va = sv(t, vz(19.45), vz(20.3)); de = sv(t, vz(21.35), vz(22.4)); p = P0.lerp(P0+Vector((.02, -.20, 0)), sa).lerp(Vector((0, -.022, Z)), va); p.y += 1.0*de; di.matrix_world = Matrix.Translation(p) @ Matrix.Rotation((1-va)*2.2*sa, 4, 'Y') @ Matrix.Rotation(.45*(1-va), 4, 'Z') @ RX
            fu = sv(t, vz(19.5), vz(20.2)); la.matrix_world = Matrix.Translation(P0+Vector((-.9*fu, 0, -.5*fu))) @ Matrix.Rotation(.45, 4, 'Z') @ RX; k = sv(t, vz(20.3), vz(20.6))*(1-sv(t, vz(21.3), vz(21.5)))
            for i, (a_, b_) in enumerate(fl):      # cuatro flechas senalan el huequito
                an = math.pi/4+i*math.pi/2; q = Vector((math.cos(an), 0, math.sin(an)))*(R1+.045+.012*math.sin(t*9))+Vector((0, -.05, Z)); W = Matrix.Translation(q) @ Vector((-math.cos(an), 0, -math.sin(an))).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Scale(max(k, .001), 4)
                for o in (a_, b_): o.hide_render = k < .03; o.matrix_world = W
            camara(-.27*(1-va), -.05, Z+.005, 1.12+.42*(1-va)-.24*sv(t, vz(19.6), vz(20.6))+.10*de, 18-4*t/D, 9, 3.6)
elif E == 'c2':      # un disco cada metro, con sus nudos
    campo_llano(-.95); camp = Campesino(M); Z = 1.02; cu = barra((-1.5, 0, Z), (1.5, 0, Z), .0145, M['cuerda'], n=10); di = [giro('disco', [(0, -.013), (.075, -.013), (.075, .013), (0, .013)], M['disco'], n=48) for _ in (0, 1)]; nu = [[bolita('nudo', (.026, .034, .034), M['cuerda'], 4) for _ in (0, 1)] for _ in (0, 1)]
    for l in nu:
        for o in l: [setattr(v, 'co', v.co*(1+.18*math.sin(v.co.x*260+v.co.y*150))) for v in o.data.vertices]
    md = Medida(.80, .013); RY = Matrix.Rotation(math.pi/2, 4, 'Y')
    def estado(t):
        for i, g in enumerate((-1, 1)):
            x = g*(.40+.75*(1-sv(t, .05+.1*i, .55+.1*i))); di[i].matrix_world = T3(x, 0, Z) @ RY
            for j, h in enumerate((-1, 1)): t0 = vz(24.75)+.26*j+.10*i; k = sv(t, t0, t0+.16); o = nu[i][j]; o.hide_render = k < .03; o.matrix_world = T3(x+h*(.038+.05*(1-k)), 0, Z) @ Matrix.Scale(max(k*(1+.5*math.sin(k*math.pi)), .01), 4)
        md.pon((0, -.03, Z-.17), sv(t, vz(23.5), vz(23.95))); te = .012*math.sin(t*5); actuar(camp, 0, .40, 0, 0, 1, 1, (0, 0, 0), (.08, 0, 0), (.16-.10*sv(t, 3.0, 3.4), 0, .16*math.sin(t*2.2)), [(Vector((.60+te, 0, Z)), (1, 0, .02)), (Vector((-.60-te, 0, Z)), (-1, 0, .02))], mira=(.25*math.sin(t*2.2), -.40*(1-sv(t, 3.0, 3.4))), cierra=parp(t, 1.0, 2.9), cejas=.6, sonrie=.5); camara(0, .1, 1.12, 2.62-.12*t/D, 4-8*t/D, 5, 3.)
elif E == 'd':      # la cuerda pasa por el tubo y da la vuelta en la guia
    campo_llano(-.95); camp = Campesino(M); ga = Gallina(M); bo = Bomba(False, 'suelta'); X_, Y_, Z_ = .28, .0, .78; G = T3(X_, Y_, Z_) @ Matrix.Rotation(math.pi/2, 4, 'Y') @ T3(-XS, -YB, 0)
    for x in (-.42, .30):
        for g in (-1, 1): barra((x, .10, Z_-.05), (x+g*.17, .12, 0), .022, M['madera'])
        caja((x, .10, Z_-.055), (.10, .16, .035), M['madera'])
    for g in (-1, 1): barra((X_+GUIA[1], .16, Z_-.20), (X_+GUIA[1]+g*.14, .18, 0), .020, M['madera'])
    LT = bo.L
    def estado(t):
        q = cl(t, (0, .30), (1.0, .45), (vz(29.0), 1.95), (vz(30.3), 2.10), (vz(31.6), 2.18), (vz(32.7), 2.75), (D, 2.95)); bo.traza(0, q); bo.discos(q-.05, G, -.19); xm = X_+ZTE+.42; av = (q*2.2) % 1; mv = .10*(.5-abs(av-.5))*(1 if t < D-.3 else 0)
        m1 = Vector((xm+.06+mv, Y_, Z_)); m2 = Vector((xm-.20-mv, Y_, Z_)); f = np.array(G @ Vector((bo.en(min(q, LT-.01))[0], YB, bo.en(min(q, LT-.01))[1]))); pa = sv(t, vz(28.9), vz(29.9)); ce = sv(t, vz(30.9), vz(31.7))
        actuar(camp, xm-.05, .45, 0, -.10, 1, 1, (0, 0, -.02), (.18, 0, 0), (.22, .04*math.sin(t*3), -.35-.2*pa), [(m1, (1, 0, .02)), (m2, (-1, 0, .02))], mira=(-.25, -.30), cierra=parp(t, 1.2, 3.2, 5.2), cejas=.5, sonrie=.4)
        ga.posar(T3(-.16, .62, 0) @ Matrix.Rotation(-.6, 4, 'Z') @ Matrix.Scale(1.25, 4), t, .7*max(math.sin(t*3.2), 0)*(1-ce), .4*math.sin(t*2)); camara(.72-1.22*pa, .05, .94-.16*pa-.02*ce, 2.15-.55*pa-.22*ce, 8-14*pa, 7, 3.)
elif E == 'e':      # todo baja al pozo
    terreno(); Pozo(); camp = Campesino(M); no = Nino(); do = Perro(M); bo = Bomba(False, 'suelta'); sa = Salpica(16, .011)
    def estado(t):
        dz = cl(t, (0, .98), (vz(34.5), .98), (vz(36.6), .42), (vz(38.1), 0), (9, 0)); dz += .012*math.sin(t*8)*(0 < dz < .97); zt = 1.02-dz; bo.traza(ZTE+.9-max(zt, ZTE+.10), min(ZTE+.9-GUIA[1]+math.pi*.075+(zt-GUIA[1]), bo.L)); bo.discos(.12, T3(0, 0, dz), .19); q = Vector((XS, YB, .86)); r = Vector((GUIA[0]+.075+.0375*(.86-dz-GUIA[1]), YB, .86)); w = .05*math.sin(dz*34); tc = vz(35.65)
        sa.pon((GUIA[0], YB-.06, NA), (0, -.05, .75), t-tc, 1. if tc < t < tc+.45 else 0, .45, .35)
        actuar(camp, XW+.25, .28, 0, -.25, 1, 1, (0, 0, -.03), (.28, 0, 0), (.22, .04*math.sin(t*3), 0), [(r+Vector((0, 0, w)), (0, -.15, 1)), (q+Vector((0, 0, -w)), (0, -.15, 1))], mira=(0, -.38), cierra=parp(t, 1.0, 3.3), cejas=.3, sonrie=.3)
        actuar(no, .77, .12, 0, -.65, .74, 1.1, (0, 0, 0), (.34, 0, 0), (.22, 0, 0), None, mira=(-.1, -.35), cierra=parp(t, 1.7, 4.), cejas=1., sonrie=.6); do.posar(T3(-.84, .22, 0) @ Matrix.Rotation(.85, 4, 'Z'), t, (.22, 0, .1), (0, -.3), parp(t, .8, 3.), 1.)
        camara(-.05, YB, cl(t, (0, .46), (vz(34.5), .50), (D, .45)), cl(t, (0, 3.45), (D, 3.45)), 4-3*t/D, 6.5)
elif E in ('f1', 'f2', 'f3'):
    terreno(); Pozo(); soporte(); camp = Campesino(M); bo = Bomba(); QJ = float(np.interp(-.24, -bo.P[100:155, 1], bo.Lq[100:155])); QA = float(np.interp(ZTE+.07, bo.P[:60, 1], bo.Lq[:60])); RZ_ = Matrix.Rotation(math.pi/2, 4, 'X')
    def quieta_():
        bo.ag.hide_render = bo.te.hide_render = bo.ch.o.hide_render = True
        for o in bo.go: o.hide_render = True
    bi = Bici(E == 'f1')
    if E == 'f1':
        def estado(t):
            quieta_(); bo.traza(QJ, bo.L+QA); bo.discos(.05); c = min(t/.42, 1); z = .30*(1-c*c)+(.035*abs(math.sin(math.pi*(t-.42)/.2)) if .42 < t < .62 else 0); em = .014*math.sin((t-1.2)*22)*sv(t, 1.15, 1.3)*(1-sv(t, 1.75, 2.0)); G = T3(0, 0, z) @ Matrix.Translation((X0, YB, .2)) @ Matrix.Rotation(em, 4, 'X') @ T3(-X0, -YB, -.2); bi.pon(2.2, 0., G); a_ = G @ W_(-.19, -.03, .80); b_ = G @ W_(.345, .13, .985)
            actuar(camp, X0-.02, .36, 0, 0, 1, 1, (0, 0, -.02), (.20+.10*z, 0, 0), (.12-.10*sv(t, 1.9, 2.2), 0, .10), [(b_, (1, 0, .02)), (a_, (0, 1, .1))], mira=(0, -.35*(1-sv(t, 1.9, 2.2))), cierra=parp(t, .5, 1.9), cejas=.4+.5*sv(t, 1.9, 2.2), sonrie=.3+.5*sv(t, 1.9, 2.2)); camara(.02, YB, .74, 2.95-.15*t/D, 6-4*t/D, 7)
    elif E == 'f2':
        a = np.linspace(0, 2*math.pi, 14, endpoint=False); ll = giro('llanta', [((RR+.018+.026*math.cos(q))*E_, .026*math.sin(q)*E_) for q in a], M['goma'], n=90); bi.ra.o[1].hide_render = True; C0 = Vector((XW, YB, ZE)); RF = (RR+.004)*E_; tira = caja((0, 0, 0), (1, .052, .010), M['goma'], bis=.1); X = [None]; cam_y = YB
        def estado(t):
            quieta_(); bo.traza(QJ, bo.L+QA); bo.discos(.05); th = 2*math.pi*sv(t, vz(42.55), vz(44.35)); gi = th+2*math.pi*.5*max(t-vz(44.5), 0)**1.0*sv(t, vz(44.5), vz(44.9)); bi.pon(2.2, gi); fu = sv(t, .12, .95); ll.hide_render = fu > .99
            ll.matrix_world = Matrix.Translation(C0+Vector((-.75*fu, -.38*min(fu*2.2, 1), .25*math.sin(math.pi*fu*.8)))) @ Matrix.Rotation(-2.4*fu, 4, 'Y') @ RZ_ @ Matrix.Rotation(.5*math.sin(math.pi*fu), 4, 'X')
            if X[0]: me = X[0].data; bpy.data.objects.remove(X[0]); bpy.data.meshes.remove(me); X[0] = None
            pf = [(r*E_, z*E_) for r, z in ((RR-.014, 0), (RR+.003, -.032), (RR+.012, -.032), (RR+.0, 0), (RR+.012, .032), (RR+.003, .032))]
            if th > .03: X[0] = giro('forro', pf, M['goma'], math.pi/2, math.pi/2+min(th, 2*math.pi-1e-3), 90); X[0].matrix_world = Matrix.Translation(C0) @ Matrix.Rotation(gi, 4, 'Y') @ RZ_
            qt = 1-th/(2*math.pi); L = .16+.30*qt; es = sv(t, vz(42.0), vz(42.5)); ti = es > .02 and th < 2*math.pi-.05; tira.hide_render = not ti; P = C0+Vector((0, 0, RF)); d = Vector((-1, 0, .42)).normalized(); A_ = P+d*(.5*(1-es)); tira.matrix_world = Matrix.Translation(A_+d*L/2) @ Matrix.Rotation(math.atan2(.42, 1), 4, 'Y') @ Matrix.Diagonal((L, 1, 1, 1))
            m = A_+d*L if ti else C0+Vector((-.36, .10, .32)); su = sv(t, vz(44.3), vz(44.8)); m = m.lerp(Vector((XW-.40, .10, .95)), su); m1 = C0+Vector((.20, .16, .42))
            actuar(camp, XW-.02, .42, 0, 0, 1, 1, (0, 0, -.14), (.30, 0, 0), (.18-.12*su, 0, -.10), [(m1, (0, 1, .1)), (m, (0, 1, .3))], mira=(-.05, -.42*(1-su)), cierra=parp(t, 1.1, 3.4), cejas=.4+.5*su, sonrie=.3+.5*su, pies=((.16, .05, 0), (-.16, .05, 0))); camara(XW-.0, YB, .82, 2.16-.12*sv(t, .8, 1.6), 5-3*t/D, 7, 3.)
    else:
        nu = bolita('union', (.030, .026, .030), M['cuerda'], 4); [setattr(v, 'co', v.co*(1+.2*math.sin(v.co.z*300+v.co.x*170))) for v in nu.data.vertices]; PJ = Vector((bo.en(QJ)[0], YB, bo.en(QJ)[1]))
        def estado(t):
            quieta_(); f = cl(t, (0, QA), (.12, QA+.02), (vz(47.0), QJ-.16), (vz(47.65), QJ-.002), (9, QJ-.002)); bo.traza(QJ, bo.L+f); bo.discos(.05); bi.pon(2.2, 0.); k = sv(t, vz(47.65), vz(47.85)); nu.hide_render = k < .03; nu.matrix_world = Matrix.Translation(PJ) @ Matrix.Scale(max(k*(1+.6*math.sin(k*math.pi)), .01), 4); x, z = bo.en(f); m = Vector((x, YB, z+.01)); su = sv(t, vz(47.95), vz(48.4)); m = m.lerp(Vector((XW+.42, .05, 1.0)), su); m2 = Vector((XW-.30, .16, .80)).lerp(PJ+Vector((.03, .02, -.05)), 0)
            actuar(camp, XW+.05, .36, 0, 0, 1, 1, (0, 0, -.14), (.34-.12*su, 0, 0), (.15-.12*su, 0, .05), [(m, (0, 1, .2)), (m2, (0, 1, .1))], mira=(.05, -.42*(1-su)), cierra=parp(t, .9, 2.2), cejas=.4+.5*su, sonrie=.35+.5*su, pies=((.16, .05, 0), (-.16, .05, 0))); camara(XW+.04, YB, .81, 2.14-.08*t/D, -2+5*t/D, 7, 3.)
elif E == 'h':      # disco flojo y disco apretado
    c = Campo(-1.9, llano=2.6, patio=1.2); c.adornos(1500); c.casa(-2.8, 12.); R_ = .135; ZA, ZB = .42, 1.62; caja((0, .12, ZA-.06), (1.0, .42, .10), M['madera'], bis=.1); caja((0, .12, .18), (.80, .30, .36), M['madera'], bis=.05); XT_ = (-.24, .24); X = equis(.05)
    for x in XT_: medio_tubo([[x, 0, z] for z in np.linspace(ZA, ZB, 6)], R_, M['tubo'], .016); [giro('aro', [(R_+.012, z-.02), (R_+.030, z-.02), (R_+.030, z+.02), (R_+.012, z+.02)], M['pvc'], 0., math.pi).__setattr__('location', (x, 0, 0)) for z in (ZA+.02, ZB-.02)]; barra((x, 0, ZA-.02), (x, 0, 2.6), .012, M['cuerda'])
    d1 = giro('disco', [(0, -.020), (.088, -.020), (.088, .020), (0, .020)], M['disco'], n=64); d2 = Pieza('disco2', [S('m', (0, 0, 0), (R_-.002, R_-.002, .040))], M['disco'], .01, .008, lambda P, q: np.maximum(q, np.abs(P[:, 2])-.026)).o; ag = [giro('col', [(0, 0), (R_-.004, 0), (R_-.004, 1), (0, 1)], M['aguat'], n=48) for _ in (0, 1)]; nk = [[bolita('nudo', .026, M['cuerda'], 3) for _ in (0, 1)] for _ in (0, 1)]; ab = giro('fondo', [(0, 0), (R_-.004, 0), (R_-.004, 1), (0, 1)], M['aguat'], n=48)
    go = [(bolita('g', 1, M['aguac'], 2), i*2.399, rg.random(), rg.uniform(.012, .022)) for i in range(34)]; ch = [giro('chispa', [(0, 0), (.012, 0), (0, .07)], M['amarillo'], n=8) for _ in range(6)]; hil = [Tubo('hilo', M['aguac'], 8) for _ in range(7)]
    def estado(t):
        t2 = vz(58.2); z1 = ZA+.22+.50*sv(t, 0, 3.4)+.06*math.sin(t*4); cae = sv(t, vz(55.8), vz(58.0)); h1 = .34*(1-.93*cae); d1.matrix_world = T3(XT_[0]+.010*math.sin(t*7), 0, z1) @ Matrix.Rotation(.10*math.sin(t*6), 4, 'Y'); ag[0].matrix_world = T3(XT_[0], 0, z1+.02) @ Matrix.Diagonal((1, 1, max(h1, .004), 1)); ag[0].hide_render = h1 < .03
        su = sv(t, 0, .8)*.16+sv(t, t2-.2, t2+.6)*.16; tr = sv(t, t2+.55, t2+.7); z2 = ZA+.22+su+.004*math.sin(t*70)*tr; d2.matrix_world = T3(XT_[1]+.003*math.sin(t*83)*tr, 0, z2) @ Matrix.Diagonal((1, 1, 1+.06*math.sin(t*31)*tr, 1)); ag[1].matrix_world = T3(XT_[1], 0, z2+.027) @ Matrix.Diagonal((1, 1, .34, 1)); nf = .03+.10*cae; ab.matrix_world = T3(XT_[0], 0, ZA) @ Matrix.Diagonal((1, 1, nf, 1))
        for i, l in enumerate(nk):
            for g, o in zip((-1, 1), l): o.location = (XT_[i], 0, (z1 if i == 0 else z2)+g*.042)
        fl = t > vz(55.6)-.2 and cae < .97; dz = z1-.02-ZA-nf
        for i, (o, a_, f, r) in enumerate(go): u = (t*1.9+f) % 1; o.hide_render = not fl; an = a_ if math.sin(a_) < .3 else -a_; o.scale = (r*.8, r*.8, r*1.5); o.location = (XT_[0]+.112*math.cos(an), .112*math.sin(an)*.8, z1-.02-dz*u**1.6)
        for i, h_ in enumerate(hil): an = math.pi+math.pi*(i+.5)/7; h_.o.hide_render = not fl; q = np.linspace(0, 1, 12); h_.pon(np.stack([XT_[0]+.114*math.cos(an)+.004*np.sin(q*9+t*30+i), .114*math.sin(an)+0*q, z1+.05-(.10+.55*dz)*q], 1), .011*(1-.75*q)*(1+.2*np.sin(q*12-t*40+i)))
        for i, o in enumerate(ch): an = [.35, 0, -.35, math.pi-.35, math.pi, math.pi+.35][i]; k = tr*(.6+.4*math.sin(t*30+i*2)); o.hide_render = tr < .05; o.matrix_world = T3(XT_[1]+(R_+.045)*math.cos(an)*1.0, -.03, z2+(R_+.045)*math.sin(an)) @ Vector((math.cos(an), 0, math.sin(an))).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Scale(max(k, .01), 4)
        pr = sv(t, vz(57.6), vz(58.2)); s2 = t > vz(58.35); k = sv(t, vz(57.5), vz(57.68)) if not s2 else sv(t, vz(59.85), vz(60.03)); X((XT_[1 if s2 else 0], -.24, z2+.30 if s2 else z1-.26), .26, k if not (vz(58.2) < t < vz(58.35)) else 0); camara(cl(t, (0, 0), (.7, -.16), (vz(57.8), -.16), (vz(58.5), .18), (9, .18)), 0, cl(t, (0, .98), (9, .98)), cl(t, (0, 1.95), (.8, 1.50), (vz(57.8), 1.42), (vz(58.5), 1.42), (9, 1.36)), 3-5*t/D, 5, 3.4)
elif E == 'i2':      # tapa del pozo
    c = Campo(-.95, llano=2.2, patio=1.4); c.adornos(3000, libre=lambda x, y: math.hypot(x, y-.05) < .55); c.casa(-3.0, 12.); camp = Campesino(M); Y0 = .05; giro('brocal', [(.34, -.1), (.46, -.1), (.46, .34), (.34, .34)], M['cemento']).location = (0, Y0, 0); giro('dentro', [(0, .02), (.34, .02), (.34, .03), (0, .03)], M['negro']).location = (0, Y0, 0); g = Grupo(); g.abre()
    for i in range(7): x = -.42+.14*i; w = 2*math.sqrt(max(.50**2-x*x, .02)); caja((x, 0, .022), (.132, w, .044), M['madera'], bis=.12)
    for y in (-.20, .20): caja((0, y, .060), (.84, .07, .035), M['madera'], bis=.1)
    g.cierra(); g.mov = set()
    def estado(t):
        k = sv(t, .0, .42); z = .345+.42*(1-k*k)+(.02*abs(math.sin(math.pi*(t-.42)/.14)) if .42 < t < .56 else 0); W = T3(0, Y0+.05*(1-k), z) @ Matrix.Rotation(-.35*(1-k), 4, 'X'); g.mueve(W); f = sv(t, .5, .75); actuar(camp, 0, .78, 0, 0, 1, 1, (0, 0, -.16*k+.10*k*f), (.62*k+.15-.35*f, 0, 0), (.0, 0, 0), [((W @ Vector((.40, .18, .06))).lerp(Vector((.42, .55, .95)), f), (0, 1, .1)), ((W @ Vector((-.40, .18, .06))).lerp(Vector((-.42, .55, .95)), f), (0, 1, .1))], mira=(0, -.25*(1-f)), cejas=.5+.4*f, sonrie=.4+.4*f); camara(0, .2, .90, 2.55-.1*t/D, -4, 11, 2.8)
elif E == 'i3':      # hervir el agua
    k = Cocina(); s = Persona(M, 'senora'); k.sopa.data.materials.clear(); k.sopa.data.materials.append(M['aguac']); bu = [bolita('hb', 1, M['aguac'], 3) for _ in range(14)]
    def estado(t):
        k.pon(t+3, (1, 0), 1.); m = k.co+V3(.165, 0, .15)
        for o in k.trz: o.hide_render = True
        for i, o in enumerate(bu): u = (t*2.4+i*.37) % 1; a = i*2.399+int(t*2.4+i*.37); r = .10*((i*.618) % 1)**.5; o.hide_render = False; o.scale = (.018*math.sin(math.pi*u)+.001,)*3; o.location = (k.co[0]+r*math.cos(a), r*math.sin(a), k.co[2]+.147)
        su = sv(t, .5, .9); actuar(s, .10, .66, 0, 0, 1, 1, (0, 0, .004*math.sin(t*4)), (.10, 0, 0), (.12*(1-su), .06*math.sin(t*2.4), .30-.25*su), [((.42, .36, .845), (0, 1, .1)), (Vector((-.40, .32, 1.10+.03*math.sin(t*3))), (.0, -.3, 1))], mira=(0, -.25*(1-su)), cierra=parp(t, .5, 1.6), cejas=.7, sonrie=.5+.5*su); camara(.0, .2, 1.02, 2.15-.18*t/D, -5+6*t/D, 9, 2.8)

preparar(A.muestras, A.escala); sal = f"{AQUI_B}/salida/{('b_' if A.borrador else '')+E if A.todo else 'fotos'}"; os.makedirs(sal, exist_ok=True)
for f in (range(0, N, 2 if A.borrador else 1) if A.todo else [min(int(float(x)*N), N-1) for x in A.foto.split(',') if x]):
    ruta = f'{sal}/{f:04d}.png' if A.todo else f'{sal}/{E}_{f:04d}.png'
    if A.todo and os.path.exists(ruta): continue
    t0 = time.time(); estado(f/FPS); bpy.context.view_layer.update(); sc.render.filepath = ruta+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(ruta+'.tmp.png', ruta); print(f'CUADRO {E} {f}/{N} {time.time()-t0:.1f}s', flush=True)
