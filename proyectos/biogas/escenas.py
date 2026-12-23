"""Tomas del video de biogas.  python3 escenas.py TOMA --foto .1,.5,.9 (fraccion)  |  python3 escenas.py TOMA --todo   (retoma donde quedo)"""
import sys, argparse, json
from tomas import TOMAS
ap = argparse.ArgumentParser(); ap.add_argument('toma'); ap.add_argument('--foto', default=''); ap.add_argument('--todo', action='store_true'); ap.add_argument('--muestras', type=int, default=10); ap.add_argument('--escala', type=int, default=50); ap.add_argument('--parte', default='0/1'); ap.add_argument('--borrador', action='store_true'); A = ap.parse_args()
from comun import *
E = A.toma; N = TOMAS[E][1]; D = N/FPS; TARDE = E == 'h3'
XB = -1.28
def equis(e=.045):
    m = llama_m('equis', (.85, .02, .02), 1.1); o = [caja((0, 0, 0), (1, e/.35, e/.35), m, bis=.1) for _ in (0, 1)]
    def pon(p, tam, k):      # k: 0 no se ve, 1 completa
        k2 = k*(1+.35*math.sin(min(k, 1)*math.pi))
        for q, a in zip(o, (.785, -.785)): q.hide_render = k < .02; q.matrix_world = T3(*p) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Scale(max(tam*k2, 1e-4), 4)
    return pon
def corte():      # terreno partido por la mitad del tanque
    P = crom(np.array([[XB, .03, .10], [XB+.02, .03, -.10], [XB+.10, .03, -.32], [-.86, .03, -.80], [-.64, .03, -1.08], [-.50, .03, -1.20]]), 60)
    def hueco(x, y, z):
        if z > -.02 and y > .06: return x*x+y*y < (RM-.012)**2 
        if abs(x) < RM-.014 and z > ZF-.105: return True
        return z > -1.3 and x < -.5 and min((P[:, 0]-x)**2+(P[:, 2]-z)**2) < .058**2
    c = Campo(.075, llano=2.2, patio=1.75, hueco=hueco, prof=2.5, relieve=.28); c.adornos(libre=lambda x, y: math.hypot(x, y) < .85 or (abs(x-XB) < .36 and y < .6)); c.casa(-3.6, 12.); tq = Tanque(True); entrada(True, XB)
    PT = crom([[XB, .03, .06], [XB+.02, .03, -.10], [XB+.10, .03, -.32], [-.86, .03, -.80], [-.64, .03, -1.08], [-.52, .03, -1.19]], 60); medio_tubo(PT, .062, M['metal']); return c, tq, PT
def quita_frente():      # la caja de mezcla se ve por dentro
    for o in list(sc.collection.objects):
        if o.name.startswith('k') and abs(o.location.x-XB) < .01 and abs(o.location.y-.025) < .01: bpy.data.objects.remove(o)
class Mezcla:      # lo que hay dentro de la caja
    def __init__(s): s.o = caja((0, 0, 0), (.476, .465, 1), M['mezcla'], bis=.0); s.o.data.materials.clear(); s.o.data.materials.append(M['mezcla'])
    def pon(s, n): s.o.hide_render = n < .01; s.o.matrix_world = T3(XB, .262, .11+n/2) @ Matrix.Diagonal((1, 1, max(n, .001), 1))
class Burbujas:
    def __init__(s, n, sem=1, focos=None):
        r = random.Random(sem); s.b = [(bolita('bur', 1, M['burbuja'], 3), *(focos[r.randrange(len(focos))] if focos else (r.uniform(-.50, .50), r.uniform(-1.28, -.75))), r.random(), r.uniform(.014, .034), r.uniform(.34, .52), r.uniform(0, 6)) for _ in range(n)]
    def pon(s, t, k=1.):
        for i, (o, x, z, f, r, v, q) in enumerate(s.b):
            L = NIV-z; u = ((t*v/L+f) % 1.); o.hide_render = i >= k*len(s.b); cr = min(u*L/.12, 1); o.scale = (r*(.35+.65*cr)*(1+.4*u),)*3; o.location = (np.clip(x+.028*math.sin(u*14+q)*cr, -.53, .53), -.012, z+u*L)
class Chorro:
    def __init__(s, ma, r=.03): s.t = Tubo('chorro', ma); s.r = r; s.g = [bolita('gota', .012, ma, 2) for _ in range(5)]
    def pon(s, a, b, k, t):      # de a hasta b; k: 0..1 aparece por arriba, 1..2 se corta por arriba
        ok = .02 < k < 1.98; s.t.o.hide_render = not ok
        for o in s.g: o.hide_render = not (.8 < k < 1.95)
        if ok:
            a, b = Vector(a), Vector(b); P = bez(a, a.lerp(b, .5)+Vector((0, 0, .5*(a.z-b.z)*.85)), b, n=30); u0, u1 = max(k-1, 0), min(k, 1); P = np.array([[np.interp(u, np.linspace(0, 1, 30), P[:, j]) for j in range(3)] for u in np.linspace(u0, max(u1, u0+.03), 24)]); q = np.linspace(0, 1, 24); s.t.pon(P, s.r*(1-.35*q)*(1+.10*np.sin(q*9-t*30))*np.clip(np.minimum(q*8+.35, (1-q)*8+.35), 0, 1))
        for i, o in enumerate(s.g): u = (t*3.1+i*.2) % 1; an = i*2.5+int(t*3.1+i*.2)*1.7; o.location = Vector(b)+Vector((.09*u*math.cos(an), .06*u*math.sin(an), .16*u-.24*u*u))
quieta = lambda x, y, t, i=0: math.sin(t*2.1+i)*.004
NADA = lambda t: None

if E == 'a1':      # la vaca suelta la plasta y se hace la loca
    c = Campo(-1.05, patio=1.2); c.adornos(); c.casa(-3.0, 12.); v = Vaca(M); G = .95; R = T3(.06, .55, 0) @ Matrix.Rotation(G, 4, 'Z'); pl = [plasta('pl', .10, 2, 2), plasta('pl', .075, 2, 4)]; mo = plasta('mo', .24, 3, 1); W = R @ Vector((-.10, 1.12, 0)); TC = (.42, .62)
    mos = [bolita('mosca', (.008, .006, .006), M['pupila'], 2) for _ in range(3)]
    def estado(t):
        lo = sv(t, .92, 1.12); h = cl(t, (0, (0, 0)), (.35, (0, .02)), (.62, (.05, 0)), (.90, (.05, 0)), (1.15, (-.10, .10)), (9, (-.10, .12)))
        v.posar(R, t, (.04+h[0]*.6, .0, -.34), (.02+h[0], .10*lo, -.58+.30*lo), .9 if t < .30 else (.0 if t < 1.0 else .25), (.35*parp(t, .66)-.1, .35*parp(t, .70)-.1), (.40*lo, .32*lo), max(parp(t, .24), .55*parp(t, .62)), 0, 1.)
        for i, o in enumerate(pl):
            u = t-TC[i]; z = .80-4.9*u*u-.6*u; o.hide_render = u < 0 or z < .02+.09*i; o.location = (W.x, W.y, max(z, 0)); e = min(u/.06, 1) if u > 0 else 0; o.scale = (e*.8+.01, e*.8+.01, e*1.25+.01)
        k = sv(t, TC[0]+.28, TC[0]+.42)*.6+sv(t, TC[1]+.24, TC[1]+.36)*.4; b = .22*math.exp(-9*max(t-.92, 0))*math.sin(32*(t-.92))*(t > .92); mo.hide_render = k < .02; mo.location = (W.x, W.y, 0); mo.scale = (k*(1-b)+.01, k*(1-b)+.01, k*(1+b)+.01)
        for i, o in enumerate(mos): w = t*5+i*2.1; o.hide_render = t < 1.1; o.location = W+Vector((.16*math.sin(w), .1*math.cos(1.3*w), .40+.07*math.sin(2*w)))
        a = 4.10-.12*sv(t, 0, D); camara(.0, .4, .92, a, 2, 9)
elif E in ('a2', 'a4', 'g2', 'h1'):
    k = Cocina(); s = Persona(M, 'senora') if E != 'a2' else None; X = equis()
    c = Campo(4.5, hx=6); c.adornos(500, 30, 40, None)
    if E == 'a2':
        ch = bolita('chispa', .006, M['fuego2'], 3)
        def estado(t):
            f = sv(t, .20, .42); k.pon(t, (f*(1+.5*parp(t, .40)), sv(t, .62, .82)), 1, 1, False); ch.hide_render = not .10 < t < .26; ch.location = (-.20, -.06, k.HM+.14); ch.scale = (1+math.sin(t*90)*.5,)*3; a = .66-.10*t/D; camara(-.17, 0, k.HM+.15, a, -8+4*t/D, 16, 2.4)
    elif E == 'a4':
        cu = barra((0, 0, 0), (0, 0, .42), .010, M['mango']); ci = [torno('cil', [(0, 0), (.13, 0), (.14, .03), (.14, .38), (.11, .45), (.05, .47), (0, .47)], M['verde']), torno('cil2', [(.085, .45), (.095, .45), (.095, .55), (.085, .55)], M['verde']), torno('cil3', [(0, .47), (.025, .47), (.025, .53), (0, .53)], M['metal'])]
        for o in ci: o.location = (.30, -.55, .33); 
        caja((.30, -.55, .16), (.40, .36, .33), M['madera'], bis=.05)
        def estado(t):
            k.pon(t+3, (1, 0), 1.); a = t*5.2; b = k.co+V3(.055*math.cos(a), .045*math.sin(a), .10); q = Vector((-.34+.03*math.cos(a), .27+.02*math.sin(a), 1.30)); e = (q-Vector(b)).normalized(); cu.matrix_world = Matrix.Translation(b) @ e.to_track_quat('Z', 'Y').to_matrix().to_4x4(); m = Vector(b)+e*.33
            actuar(s, .10, .66, 0, 0, 1, 1, (0, 0, .004*math.sin(t*4)), (.10, .03*math.sin(a), 0), (.10*(1-sv(t, .5, .9)), .07*math.sin(t*2.4), .25-.2*sv(t, .5, .9)), [((.42, .36, .845), (0, 1, .1)), (m, e)], mira=(0, -.25*(1-sv(t, .5, .9))), cierra=parp(t, .5, 1.75), cejas=.7, sonrie=.5+.5*sv(t, .5, .9))
            X((.30, -.80, .60), .56, sv(t, 1.25, 1.45)); camara(.05, .2, 1.02, 2.35-.12*t/D, -3+5*t/D, 7, 2.8)
    elif E == 'g2':
        def estado(t):
            u = sv(t, .25, 1.15); k.pon(t+2, (1, 0), .04+.96*u); W = [h.matrix_world @ Vector((g*.20, -.06, -.12)) for g, h in zip((-1, 1), k.hojas)]; W = [k.hojas[0].matrix_world @ Vector((.14, -.05, -.05)), k.hojas[1].matrix_world @ Vector((-.14, -.05, -.05))]
            suelta = sv(t, .62, .95); r = [Vector((.42+g*.42, 1.12, 1.62)) for g in (-1, 1)]
            actuar(s, .42, 1.12, 0, math.pi, 1, 1, (0, 0, 0), (.10*(1-u), 0, 0), (-.05, .08*math.sin(t*2), 0), [(W[0].lerp(r[0], suelta), (0, 0, 1)), (W[1].lerp(r[1], suelta), (0, 0, 1))], sonrie=.8); camara(.22, .8, 1.28, 2.5-.15*t/D, -4, 6, 2.8)
    else:
        def estado(t):
            ab = sv(t, .30, .80); f = sv(t, 1.15, 1.40); g = sv(t, 1.55, 1.80); k.pon(t, (g*(1+.4*parp(t, 1.7)), f*(1+.5*parp(t, 1.3))), 1, ab, False)
            an = math.pi/2*(1-ab)-.1; ll = Vector((.73+.05*math.cos(an), .16+.05*math.sin(an), k.HM+.135)); su = sv(t, 1.0, 1.6); m = ll.lerp(Vector((.60, .37, .845)), su); ap = Vector((-.06, .37, .845))
            actuar(s, .24, .66, 0, .05, 1, 1, (0, 0, 0), (.16-.12*su, 0, .1*(1-su)), (.12, 0, .30*(1-su)-.08*su), [(m, Vector((0, .3, 1)).lerp(Vector((0, 1, .1)), su)), (ap, (0, 1, .1))], mira=(.12*(1-su), -.35), cierra=parp(t, .95, 2.5), cejas=.9*f, sonrie=.35+.65*f)
            ce = sv(t, 1.5, 3.4); camara(.20-.12*ce, .1, 1.16-.06*ce, 2.15-.75*ce, -4+6*ce, 7+4*ce, 2.8)
elif E in ('a3', 'c1', 'c2', 'c3', 'd'):
    c, tq, PT = corte(); quita_frente(); caj = Mezcla(); flu = Tubo('flujo', M['mezcla']); bu = Burbujas(46 if E == 'd' else 26, 3, [(x, z) for x, z in ((-.40, -1.10), (-.16, -1.20), (.10, -1.04), (.36, -1.18), (.42, -.88), (-.30, -.80), (.02, -.72))] if E == 'd' else None); camp = Campesino(M) if E != 'd' else None
    def flujo(u0, u1, t):
        flu.o.hide_render = u1-u0 < .02
        if u1-u0 >= .02: L = np.linspace(u0, u1, 40); P = np.array([[np.interp(u, np.linspace(0, 1, 60), PT[:, j]) for j in range(3)] for u in L]); flu.pon(P, .050*(1+.07*np.sin(L*40-t*22))*np.clip((u1-L)*30+.3, 0, 1))
    if E == 'a3':
        bal = Balde(M['balde'], M['caca']); ch = Chorro(M['mezcla'], .042); gal = Gallina(M); PIE = ((.12, 0, 0), (-.12, 0, 0))
        def estado(t):
            i = sv(t, .10, .70)*(1-sv(t, 1.55, 2.1)); an = 1.95*i; ce = Vector((XB, .52, .86+.06*i)); W = Matrix.Translation(ce) @ Matrix.Rotation(an, 4, 'X') @ T3(0, 0, -.16); bal.pon(W, .22*(1-sv(t, .45, 1.5)), an); la = W @ Vector((0, -.15, .295))
            ch.pon(la, (XB, .22, .25), cl(t, (0, 0), (.45, 0), (.75, 1), (1.35, 1), (1.7, 2), (9, 2)), t); n = .24*sv(t, .65, 1.4)*(1-.75*sv(t, 1.5, 3.4))+.05; caj.pon(n); flujo(sv(t, 2.6, 3.9)*.9, sv(t, 1.05, 1.9), t)
            k_ = .02+.98*sv(t, 2.15, 4.0); q = .010*math.sin(t*22)*sv(t, 2.1, 2.3)*(1-sv(t, 3.7, 4.1)); tq.man.pon(tq.pon(k_, 1, t=t, tamb=q), .016); bu.pon(t+2, sv(t, 1.5, 2.6)); al = sv(t, 2.3, 2.9)
            h = [(W @ Vector((g*.165, 0, .20)), W.to_3x3() @ Vector((0, .2, 1))) for g in (1, -1)]
            actuar(camp, XB, 1.02, 0, .55*al, 1, 1, (0, 0, .004*math.sin(t*3)), (.22*(1-al)+.12*i, 0, 0), (.12*(1-al)-.05*al, 0, .1*al), h, mira=(.3*al, -.35*(1-al)), cierra=parp(t, 1.9, 3.6), cejas=al, sonrie=.1+.7*al); gal.posar(T3(1.12, .55, 0) @ Matrix.Rotation(-1.1, 4, 'Z') @ Matrix.Scale(1.15, 4), t, .9*(parp(t, .5)+parp(t, 1.1)), .3*al)
            camara(-.33, .2, .18, 4.35-.25*sv(t, 2, D), 2, 5, 2.8)
    elif E == 'c1':
        bs = [Balde(M['balde'], M['agua']), Balde(M['balde'], M['caca'])]; cs = [Chorro(M['agua'], .032), Chorro(M['caca'], .034)]
        def estado(t):
            i = sv(t, .55, 1.2)*(1-sv(t, 2.1, 2.6)); h = []; tq.man.pon(tq.pon(.25, 1), .016); caj.pon(.30*sv(t, 1.0, 2.1)+.004); flujo(0, 0, t); bu.pon(t, 0)
            for g, b, q in zip((1, -1), bs, cs):
                an = -g*1.75*i; W = T3(XB+g*(.335-.03*i), .30, .84+.09*i) @ Matrix.Rotation(an, 4, 'Y') @ T3(0, 0, -.16); b.pon(W, .23*(1-sv(t, .95, 2.0))); la = W @ Vector((-g*.15, 0, .295)); q.pon(la, (XB+g*.07, .27, .17), cl(t, (0, 0), (.85, 0), (1.1, 1), (1.75, 1), (2.05, 2), (9, 2)), t+g); h.append((W @ Vector((g*.150, .06, .235)), W.to_3x3() @ Vector((0, 1, .15))))
            actuar(camp, XB, .92, 0, 0, 1, 1, (0, 0, .003*math.sin(t*3)), (.10+.05*i, 0, 0), (.16, .06*math.sin(t*2.2), 0), h, mira=(.35*math.sin(t*2.6), -.35), cierra=parp(t, .4, 2.2), cejas=.5, sonrie=.3); camara(XB, .3, .86, 2.55-.15*t/D, 3, 9, 2.4)
    elif E == 'c2':
        palo = barra((0, 0, 0), (0, 0, 1.15), .018, M['mango']); gr = [plasta('gr', .045, 1, i) for i in range(6)]; gal = Gallina(M); surco = [torno('onda', [(r-.006, 0), (r, .006), (r+.006, 0)], M['mezcla'], 40) for r in (.07, .13)]
        def estado(t):
            a = -t*6.2; caj.pon(.30); tq.man.pon(tq.pon(.25, 1), .016); flujo(0, 0, t); bu.pon(t, 0); b = Vector((XB+.115*math.cos(a), .27+.10*math.sin(a), .20)); q = Vector((XB+.26+.05*math.cos(a), .50+.03*math.sin(a), 1.22)); e = (q-b).normalized(); palo.matrix_world = Matrix.Translation(b) @ e.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            for i, o in enumerate(gr): w = a*.8+i*1.05; r = .08+.022*i; r = min(r, .17); z = 1-sv(t, .3+.17*i, .9+.17*i); o.hide_render = z < .03; o.scale = (z+.01,)*3; o.location = (XB+r*math.cos(w), .27+r*math.sin(w), .405)
            for i, o in enumerate(surco): o.location = (XB+.02*math.cos(a), .27+.02*math.sin(a), .409); f = 1+.10*math.sin(t*8+i*2); o.scale = (f, f, 1+.4*math.sin(t*9+i))
            actuar(camp, XB, 1.0, 0, 0, 1, 1, (.03*math.cos(a), .02*math.sin(a), 0), (.20+.05*math.sin(a), .05*math.cos(a), 0), (.16, 0, 0), [(b+e*.74, e), (b+e*.95, e)], mira=(.15*math.cos(a), -.45), cierra=parp(t, .9), cejas=.2, sonrie=.35); gal.posar(T3(XB+.55, .52, 0) @ Matrix.Rotation(-1.15, 4, 'Z') @ Matrix.Scale(1.25, 4), t, 0, .35*math.sin(t*3)); camara(XB+.02, .3, .82, 2.3-.15*t/D, -5, 13, 2.4)
    elif E == 'c3':
        palo = barra((0, 0, 0), (0, 0, 1.15), .018, M['mango'])
        def estado(t):
            u = sv(t, .35, 1.9); caj.pon(.30-.22*sv(t, .5, D)); flujo(0, u, t); tq.man.pon(tq.pon(.25+.05*sv(t, 1.8, D), 1), .016); bu.pon(t, .15); b = Vector((XB+.42, .62, .0)); q = Vector((XB+.34, .72, 1.1)); e = (q-b).normalized(); palo.matrix_world = Matrix.Translation(b) @ e.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            actuar(camp, XB-.02, 1.0, 0, .25, 1, 1, (0, 0, 0), (.14, 0, 0), (.12, 0, .1), [(b+e*.92, e), ((XB-.30, .85, .84), (-.2, -1, .3))], mira=(.25, -.45), cierra=parp(t, 1.2), cejas=.3, sonrie=.4)
            q = cl(t, (0, (XB+.10, .72, 2.35)), (.45, (XB+.10, .70, 2.35)), (1.9, (-.72, -.62, 1.9)), (D, (-.60, -.62, 1.95))); camara(q[0], .1, q[1], q[2], 2, 5, 2.8)
    else:
        PB_ = [(-.40, -1.10), (-.16, -1.20), (.10, -1.04), (.36, -1.18), (.42, -.88), (-.30, -.80), (.02, -.72)]; bi = [Bicho(co, .060+.010*(i % 3), i) for i, co in enumerate(((.18, .55, .08), (.80, .25, .05), (.45, .12, .55), (.10, .50, .45), (.75, .50, .05), (.70, .12, .25), (.18, .55, .08)))]; com = [plasta('com', .030, 1, i) for i in range(14)]; r_ = random.Random(4); cp = [(r_.uniform(-.52, .52), r_.uniform(-1.27, -.62), r_.random()) for _ in com]; gal = Gallina(M); v = Vaca(M); caj.pon(.06); flujo(0, 0, 0)
        def estado(t):
            k_ = .05+.92*sv(t, 4.7, 8.0); tq.man.pon(tq.pon(k_, 0, t=t, tamb=.008*math.sin(t*20)*sv(t, 4.6, 5)*(1-sv(t, 7.6, 8.1))), .016); bu.pon(t+.5, .12+.88*sv(t, 1.6, 4.4))
            for i, (b, (x, z)) in enumerate(zip(bi, PB_)): b.pon(x, -.075, z, t)
            for i, (o, (x, z, f)) in enumerate(zip(com, cp)):
                j = min(range(7), key=lambda q: math.hypot(PB_[q][0]-x, PB_[q][1]-z)); u = (t*.42+f) % 1; w = sv(u, .15, .85); o.location = (x+(PB_[j][0]-x)*w, -.10-.03*w, z+(PB_[j][1]-.015-z)*w); o.scale = (max(1-sv(u, .8, .97), .01)*min(u*8, 1)+.001,)*3; o.rotation_euler = (1.2, t+i, 0)
            sa = abs(math.sin((t-6.0)*7))*.10*sv(t, 6., 6.1)*(1-sv(t, 7.2, 7.4)); gal.posar(T3(1.02, .30, sa) @ Matrix.Rotation(-1.0-.5*sv(t, 6, 6.2), 4, 'Z') @ Matrix.Scale(1.2, 4), t, .9*max(parp(t/1.6, 3.0/1.6), parp(t/1.6, 4.4/1.6)), 0)
            v.posar(T3(-1.0, 2.35, 0) @ Matrix.Rotation(.45, 4, 'Z'), t, (.1, 0, 0), (0, 0, -.2), 1., (.1*math.sin(t*2), .1), (0, 0), parp(t, 5.6, 7.7), 0, 1.)
            q = cl(t, (0, (.02, -.90, 1.62)), (2.9, (.0, -.87, 1.78)), (5.0, (.0, -.22, 2.35)), (6.6, (0, .16, 3.25)), (9, (0, .20, 3.3))); camara(q[0], 0, q[1], q[2], 2, cl(t, (0, 2), (3, 2), (6, 6), (9, 6)), 3.2)
elif E in ('e', 'f'):
    CX = 3.95; c = Campo(-1.05, hx=4.6, llano=3.4, patio=1.75); c.adornos(4600, 46, 90, 3.15, lambda x, y: math.hypot(x, y) < .85 or (x > 1.95 and y > 1.1 and y < 4.2)); tq = Tanque(False); entrada(False, XB if E == 'e' else -2.6)
    if E == 'f': c.casa(CX, 2.7)
    else: c.casa(-3.6, 12.)
    camp = Campesino(M); MF = Tubo('m2', M['manguera'])
    PH = crom([(.905, .13, 1.30), (.93, .10, .75), (1.02, .05, .10), (1.35, .12, .03), (2.0, .75, .03), (2.62, 1.22, .06), (2.78, 1.33, .45), (2.80, 1.36, .75)], 90); MF.pon(PH, .017); barra((.90, .13, 1.22), (.90, .13, 1.40), .026, M['metal'])
    if E == 'e':
        barra((.90, .13, 1.31), (1.02, .13, 1.31), .020, M['metal']); barra((1.02, .13, 1.29), (1.02, .13, 1.92), .018, M['metal']); barra((1.02, .13, 1.90), (1.13, .13, 1.98), .020, M['metal']); pal = caja((0, 0, 0), (.13, .022, .016), M['rojo']); barra((1.02, .13, 1.42), (1.02, .07, 1.42), .012, M['metal']); hum = [bolita('hu', 1, M['humo'], 3) for _ in range(26)]; X = equis()
        fo = (-.05, 2.55, 0); lg = [barra((fo[0]+.20*math.cos(a), fo[1]+.20*math.sin(a), .04), (fo[0]-.08*math.cos(a), fo[1]-.08*math.sin(a), .20), .035, M['madera']) for a in np.linspace(0, 5.2, 6)]; fg = Fuego(.07, 7, .42, M['fuego'], M['fuego2'], .075)
        def estado(t):
            ab = sv(t, 2.55, 3.0); k_ = cl(t, (0, .30), (1.9, 1.), (2.9, 1.), (6.6, .06), (9, .05)); tq.man.pon(tq.pon(k_, 1, tamb=.006*math.sin(t*18)*(1-sv(t, 1.8, 2.1))), .016); pal.matrix_world = T3(1.02, .062, 1.42) @ Matrix.Rotation(math.pi/2*ab, 4, 'Y') @ T3(.035, 0, 0); m = pal.matrix_world @ Vector((.05, -.01, 0)); fg.pon(T3(fo[0], fo[1], .12), t, 1); su = sv(t, 3.5, 4.2)
            for i, o in enumerate(hum):
                u = (t*.50+i/26) % 1; na = t-u/.50; o.hide_render = na < 2.75 or na > 6.7; r = .035+.17*u; e = r*min(u*8, 1)*(1-u)**.45; o.scale = (max(e, .001),)*3; o.location = (1.15+.16*u+.06*math.sin(i*2.3), .13+.12*math.cos(i*1.9), 2.0+.80*u**.8+.05*math.sin(u*9+i))
            m2 = m.lerp(Vector((1.13, -.06, 1.02)), su); X((fo[0]+.02, fo[1]-.55, .42), .95, sv(t, 4.75, 4.95))
            actuar(camp, 1.36, .30, 0, -.42+.25*su, 1, 1, (0, 0, .003*math.sin(t*3)), (.05, 0, 0), (-.12*ab*(1-su)-.03, 0, -.22+.22*su), [None, (m2, (.1, 0, 1) if su < .5 else (.1, -.4, 1))], mira=(-.3*(1-su), .15*ab), cierra=parp(t, .8, 2.4, 4.4, 6.9), cejas=.2+.6*ab, sonrie=.15+.1*su); camara(.50, .3, 1.10, cl(t, (0, 4.05), (3, 3.95), (9, 4.2)), -3+3*t/D, 7, 3.2)
    else:
        rx, ry = -.92, -.20; caja((rx, ry, .66), (.055, .055, 1.33), M['madera'], bis=.1)
        for i, (z, q) in enumerate(((.52, 'rojo'), (.80, 'amarillo'), (1.08, 'verde'))): caja((rx, ry-.035, z), (.17, .03, .27), M[q], bis=.12)
        fl = giro('flecha', [(0, 0), (.05, 0), (0, .12)], M['blanco'], n=24); br = Tubo('brazo', M['metal']); do = Perro(M); pul = [bolita('pul', .034, llama_m('pulso', (.45, 1., .15), 1.6), 3) for _ in range(9)]; fle = [caja((0, 0, 0), (.09, .05, .26), M['blanco'], bis=.1), giro('pf', [(0, 0), (.13, 0), (0, .18)], M['blanco'], n=4)]
        LP_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PH, axis=0), axis=1))]
        def estado(t):
            k_ = cl(t, (0, .80), (1.0, 1.), (3.45, 1.), (4.35, .0), (5.0, .0), (5.75, .95), (6.1, .95), (9, .45)); tq.man.pon(tq.pon(k_, 1), .016); z = tq.altura(k_)+HD_-.03; zi = .46+.68*k_; W = T3(rx+.10, ry-.075, zi); fl.matrix_world = T3(rx+.19, ry-.05, zi) @ Matrix.Rotation(-math.pi/2, 4, 'Y'); br.pon(bez((-.50, -.27, z), (rx+.30, -.34, z), (rx+.32, ry-.05, zi), (rx+.17, ry-.05, zi), n=16), .011)
            pe = sv(t, 5.8, 6.1); q = .05*math.sin(t*9)
            for i, o in enumerate(fle): o.hide_render = pe < .02; o.matrix_world = T3(0, -.30, tq.cima+(.42 if i == 0 else .32)+q) @ (Matrix() if i == 0 else Matrix.Rotation(math.pi, 4, 'X') @ Matrix.Rotation(.785, 4, 'Z')) @ Matrix.Scale(max(pe, .01), 4)
            for i, o in enumerate(pul): u = (t*.42+i/9); s_ = (u % 1)*LP_[-1]; o.hide_render = t < 6.0 or (u % 1) > (t-5.95)*.9; o.location = [np.interp(s_, LP_, PH[:, j]) for j in range(3)]; e = 1+.2*math.sin(t*12+i); o.scale = (e, e, e)
            aj = sv(t, 3.5, 4.0)*(1-sv(t, 5.1, 5.6)); se = sv(t, .2, .8)*(1-sv(t, 2.3, 3.2)); do.posar(T3(-1.28, -.55, 0) @ Matrix.Rotation(.45, 4, 'Z') @ Matrix.Scale(.95, 4), t, (-.10+.25*aj, .25*aj*math.sin(t*3), .30), (.1, .1), parp(t, 1.4, 3.9), 1-.8*aj)
            actuar(camp, -1.30, .48, 0, .35, 1, 1, (0, 0, .003*math.sin(t*3)), (.02+.10*aj, 0, 0), (.02+.10*aj, .06*math.sin(t*2), .15), [(Vector((-1.0, .28, .72)).lerp(Vector((-.98, .10, 1.22)), se), (.2, -.6, .7)), None], mira=(.25, -.15*aj), cierra=parp(t, 1.0, 3.3, 5.2), cejas=.8*(1-aj), sonrie=.7*(1-aj)+.02)
            q = cl(t, (0, (-.55, 1.04, 4.05)), (5.9, (-.48, 1.02, 3.95)), (6.5, (-.30, 1.0, 3.8)), (8.1, (2.35, .98, 3.6)), (9.5, (2.75, 1.05, 3.6))); camara(q[0], .2, q[1], q[2], cl(t, (0, 3), (6, 1), (9, -5)), 7, 3.2)
elif E == 'g1':
    c = Campo(-1.05, llano=2.2, patio=1.4); c.adornos(1500); c.casa(-3.0, 12.); camp = Campesino(M); Z = 1.02; barra((-1.4, 0, Z), (1.4, 0, Z), .030, M['manguera']); giro('un', [(0, -.075), (.050, -.075), (.055, -.06), (.055, -.012), (.047, -.008), (.047, .008), (.055, .012), (.055, .06), (.050, .075), (0, .075)], M['metal'], n=6).matrix_world = T3(0, 0, Z) @ Matrix.Rotation(math.pi/2, 4, 'Y')
    for x in (-.95, .95): caja((x, .02, Z/2), (.07, .07, Z), M['madera'])
    esp = Pieza('esponja', [S('m', (0, 0, 0), (.085, .05, .048))], M['amarillo'], .01, .006, lambda P, d: np.maximum(d, np.abs(P[:, 0])-.07)).o; r_ = random.Random(2); fo = [(r_.uniform(-.13, .13), r_.uniform(0, 6.28), r_.uniform(.012, .026), r_.uniform(.5, 1.7)) for _ in range(90)]; fob = [bolita('fo', 1, M['espuma'], 3) for _ in fo]
    bb = [(bolita('bb', 1, M['jabon'], 4), *q) for q in ((.01, 1.2, .060, 2.4, 1.0), (-.03, 2.2, .040, 2.7, .8), (.035, .7, .045, 3.0, .9), (.0, 1.7, .055, 3.4, .8), (-.02, .9, .042, 3.7, .7))]; mf = [barra((0, 0, 0), (.15, 0, 0), .0065, M['fosforo']), bolita('cab', .011, M['rojo'], 3)]; fg = Fuego(.0, 1, .12, M['fuego'], M['fuego2'], .030); X = equis()
    def estado(t):
        f = sv(t, .3, 2.0); x = .11*math.cos(t*7.0)*(1-sv(t, 2.0, 2.3)); fu = sv(t, 2.05, 2.6); pe = Vector((x+.02, -.055, Z+.055)).lerp(Vector((.40, -.10, Z-.10)), fu); esp.location = pe; md = pe+Vector((.035, .055, .055))
        for o, (dx, a, r, n) in zip(fob, fo): k = sv(t, n-.1, n+.15)*(1-.25*sv(t, 3, D)); o.hide_render = k < .02; o.scale = (r*k+1e-4,)*3; o.location = (dx, -.052*abs(math.cos(a))-.004, Z+.055*math.sin(a))
        for o, dx, a, r, n, dd in bb: u = ((t-n)/dd) % 1.25; o.hide_render = t < n or u > 1; o.scale = (r*(.2+.8*min(u, 1)**.6),)*3; o.location = (dx, -.05-r*.5, Z+.045+r*.7*min(u, 1)+.05*max(u-.75, 0))
        en = sv(t, 3.9, 4.5); no = sv(t, 5.30, 5.48); p = Vector((-.62, -.10, Z-.20)).lerp(Vector((-.31, -.09, Z+.10)), en); W = Matrix.Translation(p) @ Matrix.Rotation(-.45, 4, 'Y')
        for o in mf: o.matrix_world = W @ (T3(.15, 0, 0) if o is mf[1] else Matrix()); o.hide_render = en < .01
        fg.pon(Matrix.Translation(W @ Vector((.15, 0, .0))), t, en if t < 9 else 0); mi = W @ Vector((-.012, .02, 0)); X((-.22, -.24, Z+.20), .40, no)
        ne = .28*math.sin((t-5.25)*10)*sv(t, 5.25, 5.4); actuar(camp, .02, .52, 0, 0, 1, 1, (0, 0, .003*math.sin(t*3)), (.12, 0, 0), (.14-.06*no, 0, ne), [(md, (1, 0, .15)), (mi if en > .01 else Vector((-.45, .28, .80)).lerp(mi, en), (.1, -1, .2))], mira=(-.05-.15*en*(1-no), -.55*(1-no)), cierra=parp(t, 1.2, 3.2, 4.6), cejas=.7*sv(t, 2.4, 2.7)*(1-no), sonrie=.35*(1-no)); camara(0, .1, 1.22, cl(t, (0, 1.75), (2.3, 1.55), (3.9, 1.5), (D, 1.6)), 4-6*t/D, 6, 3.2)
elif E == 'b2':
    c = Campo(-.78); c.adornos(); c.casa(-3.0, 12.); v = Vaca(M); camp = Campesino(M); bal = Balde(M['balde']); mo = plasta('mo', .145, 3, 1); BX = .12
    pla = [caja((BX, -.15, .10), (.46, .42, .05), M['metal'], bis=.2)]; caja((BX, -.15, .035), (.50, .46, .07), M['rojo'], bis=.2); caja((BX, .10, .55), (.07, .06, .98), M['rojo'], bis=.1); ZR = 1.13
    for ma, r0, y in ((M['rojo'], .235, .08), (M['blanco'], .205, .045)): giro('dial', [(0, 0), (r0, 0), (r0, .05), (0, .05)], ma).matrix_world = T3(BX, y, ZR) @ Matrix.Rotation(math.pi/2, 4, 'X')
    ang = lambda kg: math.radians(-130+260*kg/40)
    for kg in range(0, 41, 5): a = ang(kg); g = kg % 10 == 0; caja((0, 0, 0), (.010, .006, .035 if g else .022), M['negro']).matrix_world = T3(BX, -.008, ZR) @ Matrix.Rotation(a, 4, 'Y') @ T3(0, 0, .178)
    def texto(s, p, tam, ma): cu = bpy.data.curves.new('tx', 'FONT'); cu.body = s; cu.size = tam; cu.align_x = cu.align_y = 'CENTER'; cu.extrude = .003; cu.offset = .002; cu.materials.append(ma); o = poner('tx', cu); o.matrix_world = T3(*p) @ Matrix.Rotation(math.pi/2, 4, 'X'); return o
    for kg in (0, 10, 20, 30, 40): a = ang(kg); texto(str(kg), (BX+.128*math.sin(a), -.010, ZR+.128*math.cos(a)), .048, M['negro'])
    texto('25 kg', (BX, -.012, ZR-.075), .062, M['rojo']); ag = caja((0, 0, 0), (.012, .008, .17), M['rojo'], bis=.05); bot = giro('bot', [(0, 0), (.020, 0), (.020, .02), (0, .02)], M['rojo'], n=24); bot.matrix_world = T3(BX, -.012, ZR) @ Matrix.Rotation(math.pi/2, 4, 'X')
    def estado(t):
        b = sv(t, 0, .55); z = .62*(1-b)+.125; im = math.exp(-4*max(t-.55, 0)); kg = 25*sv(t, .50, .75)*(1-.35*im*math.cos(16*(t-.6))*(t > .6)); hu = -.010*sv(t, .5, .6); ag.matrix_world = T3(BX, -.022, ZR) @ Matrix.Rotation(ang(kg), 4, 'Y') @ T3(0, 0, .065); pla[0].location.z = .10+hu
        P = Vector((BX-.10*(1-b), -.17, z+hu)); W = Matrix.Translation(P); bal.pon(W); bal.a.matrix_world = W @ T3(0, 0, .285) @ Matrix.Rotation(math.radians(-139+110*sv(t, 1.0, 1.3)), 4, 'X') @ T3(0, 0, -.285); mo.location = P+Vector((0, 0, .235)); mo.scale = (.92, .92, 1.1)
        su = sv(t, .95, 1.6); m = (W @ Vector((0, 0, .44))).lerp(Vector((-.30, .10, .90)), su); ba = 1-sv(t, .7, 1.6)
        actuar(camp, -.52, .24, 0, .35-.2*su, 1, 1, (0, 0, -.05*b*ba), (.15+.42*b*ba, .25*b*ba, 0), (.05, 0, .25-.1*su), [(m, (1, 0, .0) if su < .4 else (-.3, -.9, .35)), None], mira=(.3, -.2+.25*su), cierra=parp(t, .9, 2.8), cejas=.9*su, sonrie=.2+.6*su)
        vo = sv(t, 1.6, 2.1); v.posar(T3(.78, 1.55, 0) @ Matrix.Rotation(-.22, 4, 'Z'), t, (.12, 0, -.05), (.05, .10*vo, -.25+.25*vo), 1-.8*vo, (.1*math.sin(t*2)+.4*parp(t, 1.7), .1+.4*parp(t, 1.75)), (-.2*(1-vo), -.1), parp(t, 1.2, 3.1), 0, 1.)
        camara(.02, 0, .92, 2.75-.20*sv(t, .8, D), 3-5*t/D, 7, 2.2)
elif E == 'h2':
    c = Campo(-.80, patio=1.5); c.adornos(1600); c.casa(-3.0, 12.); camp = Campesino(M); bal = Balde(M['balde'], M['mezcla']); ch = Chorro(M['mezcla'], .034); PL = [(-.62, -.42), (-.22, -.46), (.20, -.42), (.62, -.46), (-.45, -.02), (.47, -.02)]; su_ = [caja((0, y, .02), (1.75, .26, .09), M['tierra'], bis=.45) for y in (-.44, -.02)]; obs = [Tubo(n, M[m]).o for n, m in (('ta', 'tallo'), ('pe', 'pec'), ('ho', 'hoja'))]; to = [[bolita('tom', .034, M['rojo'], 3) for _ in range(4)] for _ in PL]; charco = torno('charco', [(0, .012), (.7, .010), (1, 0)], M['mezcla'])
    def estado(t):
        G = [Malla() for _ in range(3)]
        for i, (x, y) in enumerate(PL):
            g = .30+.70*sv(t, .55+.10*i, 1.7+.10*i); planta(*G, (x, y, .05), .62*g+.05, 1., 60+i, 13, .13*(.6+.4*g), t, r0=.012)
            for j, o in enumerate(to[i]): a = j*1.7+i; k = sv(t, 1.1+.12*j+.08*i, 1.5+.12*j+.08*i); o.hide_render = k < .02; o.scale = (k*(1+.25*math.sin(min(k, 1)*math.pi)),)*3; o.location = (x+.075*math.cos(a), y-.055-.03*abs(math.sin(a)), .05+(.62*g+.05)*(.30+.15*j))
        for o, m, n in zip(obs, G, ('tallo', 'pec', 'hoja')): q = o.data; o.data = m.a_mesh(n, M[n]); bpy.data.meshes.remove(q)
        i = .75+.25*sv(t, 0, .3); an = 1.75*i; W = Matrix.Translation((0, .42, .86)) @ Matrix.Rotation(an, 4, 'X') @ T3(0, 0, -.16); bal.pon(W, .20*(1-sv(t, .2, 1.9)), an); la = W @ Vector((0, -.15, .295)); ch.pon(la, (0, .03, .06), cl(t, (0, .9), (.1, 1), (1.6, 1), (2.0, 2), (9, 2)), t); e = .08+.22*sv(t, 0, 1.4); charco.location = (0, -.02, .062); charco.scale = (e*1.7, e*.55, 1)
        h = [(W @ Vector((g*.165, 0, .20)), W.to_3x3() @ Vector((0, .2, 1))) for g in (1, -1)]; actuar(camp, 0, .92, 0, 0, 1, 1, (0, 0, .003*math.sin(t*3)), (.24, 0, 0), (.08, .05*math.sin(t*3), 0), h, mira=(.2*math.sin(t*2), -.35*(1-sv(t, 1.3, 1.6))), cierra=parp(t, 1.0), cejas=.8, sonrie=.8); camara(0, .1, .85, 2.75-.15*t/D, -3+4*t/D, 10, 2.8)
elif E == 'h3':
    c = Campo(-1.05, hx=3.2, llano=2.2, patio=1.7); c.adornos(3600); c.casa(-3.2, 11.); camp = Campesino(M); se = Persona(M, 'senora'); no = Persona(M, 'nino'); na = Persona(M, 'nina'); do = Perro(M); ga = Gallina(M); v = Vaca(M)
    caja((0, -.22, .52), (1.10, .50, .05), M['madera'], bis=.2)
    for x in (-.48, .48):
        for y in (-.40, -.04): caja((x, y, .25), (.06, .06, .50), M['madera'])
    ja = torno('jarra', [(0, 0), (.055, 0), (.062, .02), (.050, .15), (.058, .20), (.050, .20), (.044, .15), (0, .15)], M['blanco']); ja.location = (.0, -.25, .545); ol = torno('ol', [(0, 0), (.10, 0), (.11, .01), (.115, .13), (.122, .135), (.108, .14), (.10, .11), (0, .11)], M['olla']); ol.location = (.36, -.15, .545)
    for x in (-.38, -.16, .15, .42): p = torno('plato', [(0, 0), (.06, 0), (.085, .016), (.08, .020), (.055, .008), (0, .008)], M['blanco']); p.location = (x, -.36, .545); q = bolita('com', (.045, .045, .022), M['amarillo' if x < 0 else 'rojo'], 3); q.location = (x, -.36, .565)
    va = [torno('vaso', [(0, 0), (.028, 0), (.032, .085), (.0, .080)], M['blanco']) for _ in (0, 1)]; vap = [bolita('vap', 1, M['humo'], 3) for _ in range(6)]
    def estado(t):
        al = sv(t, .5, 1.0); br = al*(1+.04*math.sin(t*7)); q = .004*math.sin(t*3)
        actuar(camp, -.80, .50, 0, .18, 1, 1, (0, 0, q), (0, 0, 0), (0, .06*math.sin(t*2), -.05), [((-.34, .40, 1.02), (0, .3, 1)), None], mira=(0, 0), cierra=parp(t, .9, 2.7), cejas=.8, sonrie=.9)
        actuar(se, .80, .50, 0, -.18, 1, 1, (0, 0, -q), (0, 0, 0), (0, -.06*math.sin(t*2), .05), [None, ((.46, .22, .92), (.3, -.8, .4))], cierra=parp(t, 1.5, 3.0), cejas=.8, sonrie=1)
        for p, x, g, es, i, f in ((no, -.24, 1, .68, 0, 0), (na, .22, -1, .63, 1, .8)):
            z = .03*abs(math.sin(t*5+f)); m = Vector((x+g*.02, -.03, .72+z)).lerp(Vector((x-g*.16, .0, 1.02+z)), br if i == 0 else sv(t, 1.4, 1.9)); va[i].matrix_world = Matrix.Translation(m) @ T3(0, -.0, -.035); d = [None, None]; d[1 if g > 0 else 0] = (m, (0, 0, 1)); actuar(p, x, .22, z, 0, es, 1.28, (0, 0, 0), (0, 0, 0), (0, .09*math.sin(t*3+f), 0), d, cierra=parp(t, 1.2+f, 3.2), cejas=.9, sonrie=1)
        v.posar(T3(.02, 2.0, 0) @ Matrix.Rotation(0, 4, 'Z') @ Matrix.Scale(1.18, 4), t, (-.10, 0, 0), (-.04, .10*math.sin(t*1.8), .05*math.sin(t*1.2)), .9 if t < 2.2 else .1, (.12*math.sin(t*2)+.5*parp(t, 2.4), .1+.5*parp(t, 2.5)), (0, 0), parp(t, .7, 2.9) if t < 9 else 0, 0, 1.)
        do.posar(T3(-.72, -.45, 0) @ Matrix.Rotation(.40, 4, 'Z') @ Matrix.Scale(.85, 4), t, (-.1, .1*math.sin(t*4), -.2), (0, 0), parp(t, 1.9), 1.); ga.posar(T3(.78, -.55, 0) @ Matrix.Rotation(-.7, 4, 'Z') @ Matrix.Scale(1.05, 4), t, .9*max(parp(t/1.4, 1.0/1.4), parp(t/1.4, 1.5/1.4)), 0)
        for i, o in enumerate(vap): u = (t*.5+i/6) % 1; e = (.02+.045*u)*min(u*6, 1)*(1-u)**.5; o.scale = (max(e*.6, .001),)*3; o.location = (.36+.02*math.sin(i*2+u*6), -.15, .70+.20*u)
        camara(0, .2, 1.02, cl(t, (0, 3.55), (D, 3.95)), 3-4*t/D, 7, 3.2)
preparar(A.muestras, A.escala, TARDE)
sal = f"{AQUI}/salida/{('b_' if A.borrador else '')+E if A.todo else 'fotos'}"; os.makedirs(sal, exist_ok=True); i_, n_ = map(int, A.parte.split('/'))
for f in (range(i_, N, 2 if A.borrador else n_) if A.todo else [min(int(float(x)*N), N-1) for x in A.foto.split(',') if x]):
    ruta = f'{sal}/{f:04d}.png' if A.todo else f'{sal}/{E}_{f:04d}.png'
    if A.todo and os.path.exists(ruta): continue
    t0 = time.time(); estado(f/FPS); bpy.context.view_layer.update(); sc.render.filepath = ruta+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(ruta+'.tmp.png', ruta); print(f'CUADRO {E} {f}/{N} {time.time()-t0:.1f}s', flush=True)
