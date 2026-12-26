"""Tomas del bebedero.  python3 escenas.py TOMA --foto .1,.5,.9  |  --todo [--borrador]   (retoma donde quedo)"""
import argparse
from tomas import TOMAS as TB
ap = argparse.ArgumentParser(); ap.add_argument('toma'); ap.add_argument('--foto', default=''); ap.add_argument('--todo', action='store_true'); ap.add_argument('--muestras', type=int, default=10); ap.add_argument('--escala', type=int, default=50); ap.add_argument('--borrador', action='store_true'); A = ap.parse_args()
import cubeta; from cubeta import *
E = A.toma; N = TB[E][1]; D = N/FPS; TI = TB[E][0]; vz = lambda s: s-TI; TM = .70      # vz: segundo de la voz -> segundo de la toma; TM: alto de la mesa
borde = lambda a, r=.215, z=NIVEL: (r*math.cos(a), r*math.sin(a), z)      # punto del agua en el angulo a
mira_a = lambda a: a-math.pi/2+0.                                          # gallina parada afuera en el angulo a, mirando al centro
Y1 = (0, 1, .1)

if E == 'a1':      # el gancho: de cabeza y no se derrama
    gallinero(); M['aguam'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .36; b = Bebedero(); b.pon(); g = Bebe(ROJA).sitio(borde(-.35), mira_a(-.35)); fl = Flecha(.10, .009); on = Onda(); H = hueco_en(b.c, VOLT, .004)
    def estado(t):
        k = sv(t, 3.25, 3.6)*(.93+.07*math.cos(t*13)); at = .17-.10*sv(t, .55, .75)-.07*sv(t, 2.9, 3.2)+.05*sv(t, 1.5, 1.62)*(1-sv(t, 2.3, 2.6)); lad = .16*sv(t, .9, 1.05)*(1-sv(t, 1.5, 1.6))-.16*sv(t, 1.9, 2.05)*(1-sv(t, 2.7, 2.9))
        g.pon(t, max(k, .30*sv(t, .6, .8)*(1-sv(t, 1.5, 1.6))+.35*sv(t, 2.3, 2.6)*(1-sv(t, 3.0, 3.2))), at, .35*math.sin(t*5)*(1-sv(t, 2.6, 3.0)), .05*abs(math.sin(math.pi*min(max(t-1.5, 0)/.16, 1))), lad)
        on.pon(borde(-.35), t, sv(t, 3.4, 3.5)); q = sv(t, 1.95, 2.2)*(1-sv(t, 3.2, 3.4)); fl.pon(H+Vector((0, -.030, .052+.010*math.sin(t*9))), (0, .10, -1), q); u = sv(t, 1.5, 2.3)-.75*sv(t, 3.0, 3.6); camara(.19-.13*u, 0, .13, 1.42-.40*u, 10*u, 17+14*u, 4.)
elif E == 'a2':      # beben todas
    gallinero(); b = Bebedero(); b.pon(); L = [Bebe(c, e).sitio(borde(a), mira_a(a)) for a, c, e in ((-.35, ROJA, 1.1), (-2.65, BLANCA, 1.12), (.75, NEGRA, 1.05), (2.3, DORADA, 1.1), (1.55, ROJA, 1.0))]; do = Perro(M); on = Onda()
    def estado(t):
        for i, g in enumerate(L): g.pon(t, trago(t, .1+.37*i, 1.6+.13*i), 0, .25*math.sin(t*2+i)*(1-trago(t, .1+.37*i, 1.6+.13*i)))
        on.pon(borde(-2.65), t, 1); do.posar(T3(.44, 1.05, 0) @ Matrix.Rotation(-.30, 4, 'Z') @ Matrix.Scale(1.1, 4), t, (.12, .16*math.sin(t*2.4), .0), (-.1, -.2), parp(t, .8, 2.6), 1.2); camara(.02, .05, .24, 1.95-.20*t/D, -10+14*t/D, 13, 4.)
elif E == 'a3':      # mira como se hace
    gallinero(); mesa(TM); b = Bebedero(); b.pon(T3(.0, .02, TM)); c = Campesino(M)
    def estado(t):
        p = sv(t, .05, .35); w = .03*math.sin(t*9)*p; m = Vector((.40, .10, .90)).lerp(Vector((.42, -.02, 1.24+w)), p); m2 = Vector((-.40, .10, .88)).lerp(Vector((-.30, -.02, TM+.27)), p)
        actuar(c, 0, .58, 0, 0, 1, 1.03, (0, 0, .004*math.sin(t*5)), (.06, .03*math.sin(t*4), 0), (.05, .08*p, .05), [(m, (.2, -.2, 1)), (m2, (0, .3, 1))], cierra=parp(t, .7), cejas=.5+.5*p, sonrie=.5+.5*p); camara(0, .1, 1.12, 1.75-.12*t/D, -5+6*t/D, 6, 3.)
elif E == 'b1':      # los materiales caen en la mesa
    gallinero(); mesa(TM, .10, 1.36); c = Campesino(M); cu, ta, pl = Cubeta(hueco=False), Tapa(), Plato(); md, me_ = Medida(2*RP_, .011), Medida(2*RM, .011); t1, t2, t3 = vz(10.30), vz(10.98), vz(12.72)
    cae = lambda t, t0: (0 if t > t0+.22 else 1.4*(1-max((t-t0)/.22, 0)**2)) if t > t0 else 9; reb = lambda t, t0, h=.05: h*abs(math.sin(math.pi*min(max(t-t0-.22, 0)/.22, 1)))
    def estado(t):
        cu.pon(T3(-.34, .10, TM+cae(t, t1)+reb(t, t1))); ta.pon(T3(.02, .20, TM+.168+cae(t, t2)+reb(t, t2)) @ Matrix.Rotation(-1.15, 4, 'X') @ Matrix.Rotation(math.pi, 4, 'X') @ T3(0, 0, -HC)); pl.pon(T3(.335, .02, TM+cae(t, t3)+reb(t, t3)) @ T3(0, -.0, .0) @ Matrix.Rotation(.0, 4, 'X'))
        ul = max([x for x in (0, t1, t2, t3) if x <= t+.25]); s = sum(math.exp(-((t-x-.25)/.07)**2) for x in (t1, t2, t3)); lx = {0: 0, t1: -.5, t2: 0, t3: .5}[ul]; k = sv(t, ul-.1, ul+.2) if ul else 0; gi = lx*k if ul != t3 else .5*sv(t, t3-.1, t3+.2)
        md.pon((.335, -.27, TM+.155), sv(t, vz(13.45), vz(13.8))); me_.pon((-.34, -.10, TM+HC+.035), sv(t, vz(14.0), vz(14.35))); m = Vector((.42, .30, TM+.06)).lerp(Vector((.50, .16, TM+.42)), sv(t, vz(13.4), vz(13.8)))
        actuar(c, 0, .72, 0, 0, 1, 1, (0, 0, -.02*s), (.10, 0, .2*gi), (.10+.05*s, .05*math.sin(t*3), gi*.6), [(m, Y1), (Vector((-.52, .42, TM+.06)), Y1)], mira=(.25*gi, -.30 if ul else 0), cierra=max(parp(t, 2.1, 4.4), .7*min(s, 1)), cejas=.8, sonrie=.65); camara(0, .1, .98, 2.42-.12*t/D, -4+8*t/D, 13, 3.)
elif E == 'b2':      # nunca con veneno ni pintura
    gallinero(); mesa(TM, .10, 1.36); c = Campesino(M); v, p = Cubeta(ma='veneno', hueco=False, texto='', asa=False), Cubeta(ma='tapab', hueco=False, texto='', asa=False); v.mas(giro('banda', [(ro(.03)-.001, .03), (ro(.03)+.0025, .03), (ro(.225)+.0025, .225), (ro(.225)-.001, .225)], M['tapab'])); v.mas(letrero('VENENO', .056, M['equis'], .195, -math.pi/2, .0035)); X = [equis(.05), equis(.05)]
    cr = Pieza('calavera', [S('m', (0, 0, .120), (.044, .016, .038)), S('m', (0, 0, .081), (.026, .014, .020))], M['negro'], .010, .004).o; cr.location = (0, -ro(.11)-.004, 0); v.mas(cr); [v.mas(q) for q in [bolita('ojc', (.011, .006, .012), M['tapab'], 3) for _ in (0, 1)] if not setattr(q, 'location', (0, 0, 0))]
    for i, (o, m0) in enumerate(v.p[-2:]): v.p[len(v.p)-2+i] = (o, T3(.017*(2*i-1), -ro(.11)-.020, .118))
    for i, (a, L) in enumerate(((-2.3, .16), (-1.95, .24), (-1.62, .12), (-1.25, .27), (-.9, .15))): p.mas(barra(((ro(HC)+.001)*math.cos(a), (ro(HC)+.001)*math.sin(a), HC), ((ro(HC-L)+.001)*math.cos(a), (ro(HC-L)+.001)*math.sin(a), HC-L), .021, M['balde'], .025)); q = bolita('g', .027, M['balde'], 3); q.location = ((ro(HC-L)+.001)*math.cos(a), (ro(HC-L)+.001)*math.sin(a), HC-L); p.mas(q)
    p.mas(giro('bordep', [(RM-.02, HC-.012), (RM+.010, HC-.012), (RM+.010, HC+.004), (RM-.02, HC+.004)], M['balde'])); t1, t2 = vz(17.45), vz(18.15)
    def estado(t):
        v.pon(T3(-.27, .04, TM)); p.pon(T3(.27, .04, TM)); a, b_ = sv(t, t1, t1+.18), sv(t, t2, t2+.18); X[0]((-.27, -.24, TM+.19), .34, a); X[1]((.27, -.24, TM+.19), .34, b_); no = sv(t, .4, .8); w = .10*math.sin(t*8.5)*no
        actuar(c, 0, .72, 0, 0, 1, 1.03, (0, 0, 0), (.08, 0, 0), (.06, 0, .30*math.sin(t*6.5)*no), [(Vector((.36+w, .22, 1.32)), (.1, -.1, 1)), None], mira=(0, -.05), cierra=parp(t, .25, 2.4), cejas=-.7, sonrie=.05); camara(0, .1, 1.02, 2.15-.15*t/D, 5-7*t/D, 7, 3.)
elif E == 'c1':      # el hueco, con taladro
    gallinero(); mesa(TM); c = Campesino(M); an = -.72; cu = Cubeta(an); W0 = T3(-.12, .04, TM); cu.pon(W0); P = hueco_en(cu, W0); d = Vector((math.cos(an), math.sin(an), 0)); R_ = Matrix((d, Vector((0, 0, 1)).cross(d), Vector((0, 0, 1)))).transposed().to_4x4(); tl = Cosa()      # taladro: la punta en el origen, el cuerpo hacia +X
    tl.mas(barra((0, 0, 0), (.095, 0, 0), .006, M['metal'], .010)); tl.mas(barra((.09, 0, 0), (.135, 0, 0), .014, M['negro'], .024)); tl.mas(barra((.13, 0, 0), (.30, 0, 0), .036, M['verde'], .040, 24)); [tl.mas(q) for x_ in (.13, .30) for q in [bolita('tp', (.020, .037, .037), M['verde'], 3)] if not setattr(q, 'location', (x_, 0, 0))]; tl.mas(caja((.235, 0, -.085), (.052, .044, .15), M['negro'], bis=.25)); tl.mas(caja((.235, 0, -.175), (.105, .070, .055), M['verde'], bis=.2)); tl.mas(caja((.195, 0, -.050), (.016, .018, .034), M['rojo'], bis=.2))
    vi = [(bolita('vir', (.007, .003, .004), M['cub'], 2), i) for i in range(26)]; md = Flecha(.075, .0075); RR_ = random.Random(2); vv = [(RR_.uniform(.1, .5), RR_.uniform(-.35, .35), RR_.uniform(.1, .7), RR_.random()) for _ in vi]
    def estado(t):
        lle = sv(t, .15, .95); en = sv(t, vz(20.55), vz(21.5)); sa = sv(t, vz(21.75), vz(22.3)); gira = vz(20.3) < t < vz(21.9); x = .22*(1-lle)+.006-.055*en+.42*sa; Q = P+d*x+Vector((0, 0, .06*sa)); vb = .0016*math.sin(t*150)*gira; tl.pon(Matrix.Translation(Q+Vector((0, 0, vb))) @ R_ @ Matrix.Rotation(t*0, 4, 'X')); cu.hu.hide_render = en < .5
        for (o, i), (a, b_, e, f) in zip(vi, vv): t0 = vz(20.65)+f*1.0; u = t-t0; o.hide_render = not 0 < u < .6; o.location = P+d*(.01+a*u)+Vector((-d.y, d.x, 0))*b_*u+Vector((0, 0, e*u-2.6*u*u)); o.rotation_euler = (u*20, i, u*9)
        man = Q+d*.235+Vector((0, 0, -.085)); mr = Vector((-.12, .19, TM+HC+.005)); at = sv(t, vz(22.4), vz(22.9)); k = sv(t, vz(23.15), vz(23.4)); tg = Vector((-d.y, d.x, 0)); md.pon(P-tg*(-.022-.008*math.sin(t*9))+d*.016, (-tg.x, -tg.y, 0), 0); md.pon(P-Vector((tg.x, tg.y, 0))*(.024+.008*math.sin(t*9))+d*.020, (tg.x, tg.y, 0), k)
        actuar(c, .46, .52, 0, -.55, 1, 1, (0, 0, -.03), (.16, 0, -.05), (.20-.1*at, 0, -.18), [(man, (0, 0, 1)), (mr, (1, 0, .05))], mira=(-.10, -.32), cierra=parp(t, .5, 2.95, 4.2), cejas=.3+.5*at, sonrie=.35+.4*at); u = sv(t, .3, 1.2); z = sv(t, vz(22.0), vz(22.9)); camara(.10-.05*u-.05*z, 0, .99+.02*u+.0*z, 1.95-.75*u-.42*z, 14+18*z, 9, 3.4)
elif E == 'c2':      # volteada, el hueco queda mas bajo que el borde del plato
    gallinero(); mesa(TM); cu = Cubeta(math.pi/2); pl = Plato((0, math.pi)); pl.pon(T3(0, .02, TM)); ZN = TM+PISO+HC-HU+RH; ln = [barra((-1, 0, 0), (1, 0, 0), r, M[m]) for r, m in ((.0042, 'guia_v'), (.0042, 'blanco'))]; fl = Flecha(.085, .0085); mb = Medida(BORDE-(ZN-TM), .0040)
    def estado(t):
        k = sv(t, .05, .85); z = .0+.17*math.sin(math.pi*min(k*1.0, 1)*.5)*0; ba = sv(t, .85, 1.25); C_ = Vector((0, .02, TM+HC/2+.30*(1-ba)+PISO*ba)); cu.pon(Matrix.Translation(C_) @ Matrix.Rotation(math.pi*k, 4, 'X') @ T3(0, 0, -HC/2))
        g = sv(t, vz(25.35), vz(25.8)); p = sv(t, vz(26.55), vz(26.95))
        for o, w, zz in ((ln[0], g, ZN), (ln[1], p, TM+BORDE)): o.hide_render = w < .02; o.matrix_world = T3(-.36*(1-w)*1., -.20, zz) @ Matrix.Diagonal((.36*max(w, .01), 1, 1, 1))
        fl.pon((-.015-.012*math.sin(t*9)-.0, -.215, ZN-RH), (1, 0, 0), g); mb.pon((.30, -.20, (ZN+TM+BORDE)/2), 0, True); u = sv(t, .9, 1.7); camara(0, 0, TM+.20-.06*u, 1.62-.72*u, 0, 5-2.5*u, 4.)
elif E == 'd1':      # agua hasta abajito del hueco
    gallinero(); mesa(TM); cu = Cubeta(corte=(0., math.pi)); W0 = T3(0, 0, TM); cu.pon(W0); ag = Agua(5, 'aguat', 0., math.pi); ar = Agua(4, 'aguac', 0., math.pi); na = Persona(M, 'nina'); Pies(-.46, .46, .20); man = Tubo('manguera', M['verde']); ch = Tubo('chorro', M['aguac']); sa = Salpica(12, .007); ln = barra((-.27, 0, 0), (.27, 0, 0), .0045, M['guia_v']); fl = Flecha(.09, .009); ZT_ = HU-RH-.012
    def estado(t):
        lv = .016+(ZT_-.016)*cl(t, (0, 0), (vz(28.6), .03), (vz(30.85), 1), (9, 1)); ci = sv(t, vz(30.75), vz(30.95)); r = lambda z: ro(z)-GR-.001; ag.pon([(0, .014), (r(.014), .014), (r((lv+.014)/2), (lv+.014)/2), (r(lv), lv), (0, lv)], W0 @ T3(0, .003, 0)); ar.pon([(0, lv-.004), (r(lv), lv-.004), (r(lv), lv), (0, lv)], W0 @ T3(0, .002, 0))
        n = Vector((-.05, .06, TM+HC+.085+.02*math.sin(t*3)*(1-ci))); m = Vector((-.17, .12, TM+HC+.115)); q = n-m; man.pon(crom([n, m+q*.4+Vector((0, 0, .012)), m, m-q*.6-Vector((0, 0, .02)), (-.44, .16, TM+.30), (-.58, .10, TM+.02), (-.75, .0, .35), (-.9, 0, .02)], 60), .0155); on = 1-ci; ch.o.hide_render = on < .05; z = np.linspace(0, 1, 14); ch.pon(np.stack([n.x+.045*z**.6, n.y-.0*z, n.z+(TM+lv-n.z)*z**1.5], 1), .012*on*(1+.12*np.sin(z*16-t*40)))
        sa.pon((n.x+.045, n.y, TM+lv), (0, 0, .55), t, on, .35, .22); k = sv(t, vz(30.35), vz(30.7)); ln.hide_render = k < .02; ln.matrix_world = T3(0, -.006, TM+lv) @ Matrix.Diagonal((max(k, .01), 1, 1, 1)); H = Vector((ro(HU), 0, TM+HU)); fl.pon(H+Vector((.022+.008*math.sin(t*9), -.01, 0)), (-1, 0, 0), k)
        actuar(na, -.46, .46, .20, .45, .74, 1.10, (0, 0, 0), (.06, 0, .1), (.20, .04*math.sin(t*3), .10), [(m-q*.15, (.85, -.3, .25)), None], mira=(.10, -.28), cierra=parp(t, .9, 2.5), cejas=.8, sonrie=.5+.4*ci); camara(-.09, 0, TM+.23, 1.56-.14*t/D, 3-3*t/D, 6, 3.4)
elif E == 'd2':      # tapa bien cerrada
    gallinero(); mesa(TM); cu = Cubeta(); ta = Tapa(); W0 = T3(0, 0, TM); cu.pon(W0); na = Persona(M, 'nina'); Pies(0, .44, .34)
    def estado(t):
        a = sv(t, 0, .45); z = .16*(1-a)+.016*(1-sv(t, vz(32.30), vz(32.46))); em = .5*(1-a); s = math.exp(-((t-vz(32.50))/.06)**2); W = W0 @ T3(0, 0, z) @ Matrix.Rotation(-.35*(1-a), 4, 'X') @ Matrix.Rotation(.05*math.sin(t*11)*(1-sv(t, vz(32.2), vz(32.4)))*a, 4, 'Y'); ta.pon(W); f = sv(t, vz(32.75), vz(33.05)); h = [(W @ Vector((g*.115, .03, HC+.035))).lerp(Vector((g*.34, .16, TM+HC+.22+.02*math.sin(t*12))), f) for g in (1, -1)]
        actuar(na, 0, .44, .34, 0, .74, 1.10, (0, 0, -.025*s), (.26-.18*f, 0, 0), (.22-.24*f+.06*s, .07*f*math.sin(t*8), 0), [(h[0], (1, .3, .1+.9*f)), (h[1], (-1, .3, .1+.9*f))], mira=(0, -.32*(1-f)), cierra=max(parp(t, .4), .6*s), cejas=.3+.6*f, sonrie=.4+.65*f); camara(0, .1, TM+.34, 1.38-.10*t/D, -4+4*t/D, 8, 3.)
elif E in ('e1', 'e2'):      # plato encima y voltereta
    gallinero(); mesa(TM, .08, 1.10, .60); b = Bebedero(); c = Campesino(M); ALT = HC+.026; DL = T3(0, 0, ALT) @ RX; no = None
    if E == 'e2': no = Persona(M, 'nino'); Pies(-.56, .40, .26)
    sa = Salpica(14, .008)
    def estado(t):
        e = E == 'e1'; t0, t1 = (vz(36.0), vz(37.2)) if e else (vz(38.35), vz(39.65)); po = sv(t, .1, vz(34.85)) if e else 1; th = math.pi*sv(t, t0+.12, t1-.12); al = .175*sv(t, t0-.25, t0+.25)*(1-sv(t, t1-.2, t1+.12)); tem = .006*math.sin(t*41)*(1 if al > .02 else 0)*(1 if e else .6); C_ = Vector((0, .04, TM+ALT/2+al+tem)); W = Matrix.Translation(C_) @ Matrix.Rotation(-th, 4, 'X') @ T3(0, 0, -ALT/2)
        b.c.pon(W); b.t.pon(W); PL = W @ T3(0, 0, .30*(1-po)) @ Matrix.Rotation(.5*(1-po), 4, 'Y') @ DL; b.p.pon(PL); lle = sv(t, t1-.05, t1+.40); b.a.nivel(PISO+(NIVEL-PISO)*lle, T3(0, .04, TM)); 
        if th < 3.1: b.a.o.hide_render = True
        sa.pon((0, -.20, TM+.09), (0, -.1, .7), t, 1 if 0 < t-t1 < .35 else 0, .35, .9); lib = sv(t, t1+.15, t1+.45); s = 1 if al > .02 else 0
        if e:
            pr = sv(t, vz(34.95), vz(35.6)); hp = [Vector(PL @ Vector((g*.262, 0, .06))) for g in (1, -1)]; hc = [C_+Vector((g*.205, .0, -.03)) for g in (1, -1)]; H = [a.lerp(q, pr).lerp(Vector((g*.42, .06, TM+.45)), lib) for a, q, g in zip(hp, hc, (1, -1))]; actuar(c, 0, .60, 0, 0, 1, 1, (0, 0, -.03*s), (.14, 0, 0), (.14-.16*lib, .05*math.sin(t*3), 0), [(H[0], (0, .4, 1) if pr > .5 else Y1), (H[1], (0, .4, 1) if pr > .5 else Y1)], mira=(0, -.28*(1-lib)), cierra=max(parp(t, .8, 2.4), .45*s), cejas=.6-.9*s, sonrie=.5-.35*s+.45*lib); camara(0, .1, 1.05, 1.98-.12*t/D, 5-6*t/D, 9, 3.)
        else:
            H = [(C_+Vector((.205, q, 0))).lerp(Vector((.42+.2*(q > 0), q-.05, TM+.50)), lib) for q in (.075, -.075)]; actuar(c, .60, .38, 0, -.95, 1, 1, (0, 0, -.03*s), (.18-.1*lib, 0, 0), (.12-.1*lib, 0, -.15), [(H[0], (0, .2, 1)), (H[1], (0, .2, 1))], mira=(-.1, -.22), cierra=max(parp(t, .4, 2.2), .4*s), cejas=.6-.8*s, sonrie=.5-.3*s+.45*lib)
            J = [(C_+Vector((-.205, q, 0))).lerp(Vector((-.36-.1*(q > 0), q, TM+.50)), lib) for q in (-.065, .065)]; actuar(no, -.56, .36, .26, .95, .74, 1.1, (0, 0, -.03*s), (.18-.1*lib, 0, 0), (.10-.1*lib, 0, .15), [(J[0], (0, .2, 1)), (J[1], (0, .2, 1))], mira=(.1, -.2), cierra=max(parp(t, .7, 1.9), .55*s), cejas=.7-.9*s, sonrie=.6-.3*s+.5*lib); camara(0, .1, 1.05, 2.25-.12*t/D, -5+7*t/D, 9, 3.)
elif E in ('f1', 'f2'):      # por dentro: por que se detiene
    gallinero(); co = Corte(); PH = Vector((ro(HU), 0, co.zh)); go = Tubo('sale', M['aguac']); ai = [bolita('aire', .016, M['aire'], 3) for _ in range(4)]; fv = Flecha(.07, .008, 'amarillo'); g = Bebe(ROJA, 1.12).sitio((.222, -.0, NIVEL-.012), math.pi/2+math.pi+.25*0); L0 = .325; X = equis(.05)
    if E == 'f1':
        t0, t1, t2 = vz(40.45), vz(42.75), vz(43.45)
        def estado(t):
            z = cl(t, (0, PISO), (t0, PISO), (vz(41.4), .045), (t1, NIVEL-.012), (t2, NIVEL), (9, NIVEL)); de = L0-(z-PISO)*.62; co.pon(de, z); f = sv(t, t0-.05, t0+.12)*(1-sv(t, t1-.1, t2)); co.burbujas(t, f*.8)
            go.o.hide_render = f < .04; q = np.linspace(0, 1, 14); x1 = PH.x+.020+.030*f; go.pon(np.stack([PH.x-.012+(x1-PH.x+.012)*q, 0*q-.010, PH.z+(z-PH.z-.004)*q**2 if z < PH.z else PH.z+0*q], 1), .0105*f*(1+.12*np.sin(q*12-t*38)))
            fv.pon(PH+Vector((.095+.010*math.sin(t*9), -.02, .0)), (1, 0, 0), sv(t, t0, t0+.2)*(1-sv(t, t1-.35, t1)));
            for i, o in enumerate(ai):      # el aire rebota en el agua y no entra
                k = sv(t, vz(44.3)+.08*i, vz(44.5)+.08*i); u = abs(math.sin(t*4.2+i*.8)); o.hide_render = k < .05; o.scale = (k*(1+.15*(u < .2)),)*2+(k*(1-.25*(u < .2)),); o.location = (.196+.022*(i % 2)+.010*i, -.035+.008*i, NIVEL+.018+(.055+.014*i)*u)
            X((PH.x+.045, -.09, PH.z+.125), .11, sv(t, vz(45.2), vz(45.4))); g.pon(t, .30*sv(t, 2.0, 2.4)+.05*math.sin(t*3), .20-.06*sv(t, 1.0, 1.3), .2*math.sin(t*2.6)); u = sv(t, .1, 1.2); w = sv(t, vz(42.6), vz(43.8)); camara(.12+.07*w, 0, .150-.020*w, 1.40-.14*u-.24*w, 0, 5, 5.)
    else:
        def estado(t):
            baj = sv(t, vz(46.7), vz(47.95)); b1 = sv(t, vz(48.95), vz(49.15)); re = sv(t, vz(49.6), vz(50.8)); z = NIVEL-.026*baj+.026*re; co.pon(L0-(NIVEL-PISO)*.62-.030*re, z); f = sv(t, vz(49.5), vz(49.7))*(1-sv(t, vz(50.5), vz(50.8)))
            for i, (o, q) in enumerate(co.b):      # una burbuja grande y dos chicas
                u = (t-vz(48.75)-.42*i)/.95; o.hide_render = not (0 < u < 1) or i > 3; r = (.022, .013, .016, .012)[i % 4]; u = min(max(u, 0), 1); o.scale = (r*min(u*8+.3, 1),)*3; ent = min(u/.22, 1); x = PH.x+.030-.075*ent-.03*max(u-.22, 0); zz = PH.z+.012+(co.dentro-PH.z-.02)*max(u-.18, 0)/.82; o.location = (x+.004*math.sin(u*20), -.014, zz)
            go.o.hide_render = f < .04; q = np.linspace(0, 1, 12); go.pon(np.stack([PH.x-.012+.050*q, 0*q-.010, PH.z-.006-.010*q**2], 1), .0085*f*(1+.12*np.sin(q*12-t*38)))
            fv.pon(PH+Vector((.095+.010*math.sin(t*9), -.02, -.006)), (1, 0, 0), sv(t, vz(49.6), vz(49.8))*(1-sv(t, vz(50.6), vz(50.8)))); [setattr(o, 'hide_render', True) for o in ai]; X((0, 0, -3), .1, 0)
            k = sv(t, .15, .5)*(1-sv(t, vz(47.95), vz(48.25)))+sv(t, vz(50.9), vz(51.2)); g.pon(t, k*(.94+.06*math.cos(t*15)), .10*(1-sv(t, .0, .4)), .25*math.sin(t*2.2)*(1-k)); w = sv(t, vz(47.9), vz(48.8)); camara(.23-.06*w, 0, .150, 1.22-.12*w, 0, 5, 5.)
elif E == 'g':      # dos errores
    gallinero(); xs = (-.46, .46); A_, B_ = Corte(HU-.115, xs[0]), Corte(HU, xs[1], floja=True, sem=2); X = equis(.05); hl = [Tubo('derr', M['aguac'], 8) for _ in range(8)]; go = Tubo('sale', M['aguac']); pu = [torno('charco', [(0, .006), (.9, .006), (1, .0)], M['charco'], 72, 0) for _ in (0, 1)]; ga = Bebe(BLANCA, 1.1); ga.sitio((0, -.15, .12), .3); sa = Salpica(22, .008, 5); sf = [Salpica(9, .006, 7+i) for i in range(2)]
    fh, ft = Flecha(.08, .009), Flecha(.08, .009)
    def estado(t):
        zz = BORDE-.003+.002*math.sin(t*11); A_.pon(.33-.045*sv(t, 0, 3), zz); B_.pon(.31-.040*sv(t, 1.5, 5), zz); A_.burbujas(t, .8); B_.burbujas(t, 1., -.135, 1.2); q = np.linspace(0, 1, 14); H = Vector((xs[0]+ro(HU-.115), 0, A_.zh)); go.pon(np.stack([H.x-.01+.085*q, 0*q-.012, H.z+.0-(H.z-zz)*q**2], 1), .012*(1+.12*np.sin(q*12-t*38)))
        for i, h in enumerate(hl): x = xs[i//4]; an = (0.05, .5, math.pi-.5, math.pi-.05)[i % 4]; h.pon(np.stack([x+(.262+.030*np.minimum(q*4, 1))*math.cos(an), .02+(.262+.030*np.minimum(q*4, 1))*math.sin(an), zz+.004-(zz)*np.maximum(q-.2, 0)/.8], 1), .013*(1+.25*np.sin(q*12-t*32+i))*(1-.2*q))
        for i, o in enumerate(pu): e = .30+.07*sv(t, 0, 4); o.matrix_world = T3(xs[i], .02, .004) @ Matrix.Diagonal((e*1.12, e*.95, 1, 1))
        for i, s_ in enumerate(sf): s_.pon((xs[i]+.29*(1 if i == 0 else -1), .0, .02), (0, -.1, .55), t, 1, .32, .3)
        sac = .20*math.sin(t*40)*(1 if (t*.8) % 1 < .45 else 0); ga.r0 = Vector((.0, .16, 0)); ga.ang = .1; ga.pon(t, 0, 0, .3*math.sin(t*3), 0, sac); sa.pon((0, .1, .30), (0, -.1, .8), t, 1 if abs(sac) > .001 else 0, .45, .9)
        tp = vz(54.35); k1 = sv(t, vz(53.35), vz(53.55)); k2 = sv(t, vz(55.55), vz(55.75)); seg = t > tp+.2; X((xs[1]-.0, -.10, .235) if seg else (xs[0]-.02, -.10, .235), .17, k2 if seg else k1*(1-sv(t, tp, tp+.15))); fh.pon(H+Vector((.020+.006*math.sin(t*9), -.02, .034+.009*math.sin(t*9))), (-.55, 0, -.83), sv(t, vz(52.9), vz(53.1))*(1-sv(t, tp, tp+.2))); ft.pon((xs[1]-.150+.01*math.sin(t*9)*-1-.03, -.05, Z0+.012), (.9, 0, -.35), sv(t, vz(54.7), vz(54.9)))
        camara(cl(t, (0, -.12), (vz(52.6), -.40), (tp, -.40), (tp+.55, .42), (9, .42)), 0, cl(t, (0, .17), (9, .17)), cl(t, (0, 1.75), (vz(52.7), 1.16), (tp, 1.12), (tp+.28, 1.35), (tp+.6, 1.14), (9, 1.08)), 0, 6, 5.)
elif E in ('h1', 'h2'):      # en ladrillos, a la altura del lomo y a la sombra
    gallinero(); hl = ladrillos(T3(0, 0, 0)); b = Bebedero(); BW = T3(0, 0, hl); se = Persona(M, 'senora'); gs = [Bebe(c, e) for c, e in ((ROJA, 1.12), (BLANCA, 1.1), (DORADA, 1.05))]
    for g, a in zip(gs, (math.pi+.25, .65, 1.9)): p = borde(a, .215, NIVEL+hl); g.sitio(p, mira_a(a))
    if E == 'h1':
        ln = barra((-1, 0, 0), (1, 0, 0), .007, M['guia_v']); ZL = .335*1.12
        def estado(t):
            k = sv(t, .0, .32); su = .22*(1-k*k); b.pon(T3(0, 0, hl+su+.015*abs(math.sin(math.pi*min(max(t-.32, 0)/.16, 1))))); q = sv(t, vz(57.9), vz(58.35)); ln.hide_render = q < .02; ln.matrix_world = T3(-.20-.32*(1-q), -.30, ZL) @ Matrix.Diagonal((.40*max(q, .01), 1, 1, 1))
            for i, g in enumerate(gs): v = sv(t, .5+.15*i, .9+.15*i)*trago(t, .45+.3*i, 2.2) if i else sv(t, 2.1, 2.4); g.pon(t, v, .06*(1-sv(t, .4, .8)), .2*math.sin(t*3+i)*(1-v))
            m = [(Vector((g_*.20+.0, .06, hl+.24+su)).lerp(Vector((.50 if g_ > 0 else -.06, .26, .52)), sv(t, .4, .75)), Y1) for g_ in (1, -1)]; actuar(se, .22, .62, 0, -.15, 1, 1, (0, 0, -.20), (.45-.08*sv(t, .4, .9), 0, 0), (.22, .05*math.sin(t*3), 0), [m[0], m[1]], mira=(-.05, -.32), cierra=parp(t, 1.1), cejas=.7, sonrie=.8); camara(-.10, 0, .44, 1.78-.14*sv(t, .5, 1.6), 0, 5, 4.)
    else:
        te = caja((-.2, -.6, 3.2), (3.4, 3.6, .06), M['madera']); te.visible_camera = False
        def estado(t):
            b.pon(BW); [g.pon(t, trago(t, .1+.3*i, 2.0)) for i, g in enumerate(gs)]; p = sv(t, .0, .35); actuar(se, .62, .55, 0, -.35, 1, 1, (0, 0, .004*math.sin(t*4)), (.04, .02*math.sin(t*4), 0), (.04, .05*math.sin(t*4), 0), [(Vector((.95, .35, .95)).lerp(Vector((.98, .25, 1.42)), p), (0, 0, 1)), None], mira=(0, 0), cierra=parp(t, .6), cejas=.8, sonrie=.9); camara(.12, .2, .86, 2.75-.15*t/D, -4+4*t/D, 6, 3.)
elif E == 'h3':      # agua limpia y plato lavado
    gallinero(); mesa(TM, .10, 1.2); se = Persona(M, 'senora'); pl = Plato(); tina = torno('tina', [(0, 0), (.24, 0), (.31, .15), (.325, .15), (.325, .165), (.30, .165), (.232, .012), (0, .012)], M['balde']); tina.location = (0, .02, TM); aj = torno('ajab', [(0, .0), (.29, 0)], M['aguac']); aj.location = (0, .02, TM+.125); ch = [Tubo('cae', M['aguac'], 10) for _ in range(3)]; es = caja((0, 0, 0), (.15, .05, .10), M['amarillo'], bis=.25); R_ = random.Random(3); fo = [(bolita('esp', 1, M['espuma'], 3), R_.uniform(0, 6.28), R_.uniform(.0, 1)**.5, R_.uniform(.012, .028)) for _ in range(46)]; ft = [(bolita('esp', 1, M['espuma'], 3), R_.uniform(0, 6.28), R_.uniform(.3, 1)**.5, R_.uniform(.018, .042)) for _ in range(40)]; sa = Salpica(12, .007)
    def estado(t):
        v = sv(t, .05, .75); la = sv(t, vz(61.45), vz(61.95)); C_ = Vector((0, -.04, TM+.31)); W = Matrix.Translation(C_+Vector((0, .04*la, .03*la))) @ Matrix.Rotation(.10+1.05*v+.17*la, 4, 'X') @ T3(0, 0, -.05); pl.pon(W); f = sv(t, .35, .7)*(1-sv(t, vz(61.1), vz(61.5))); q = np.linspace(0, 1, 14); a = W @ Vector((0, -.262, BORDE))
        for i, c in enumerate(ch): x = (i-1)*.055; c.o.hide_render = f < .04; c.pon(np.stack([x*(1-.4*q), a.y-.035*q, a.z-(a.z-TM-.125)*q**1.6], 1), .017*f*(1+.15*np.sin(q*12-t*36+i*2)))
        sa.pon((0, a.y-.03, TM+.14), (0, -.05, .6), t, f, .35, .4); th = t*9; r = .115; p = W @ Vector((r*math.cos(th), r*.8*math.sin(th), PISO+.030)); p0 = Vector((.40, .0, TM+.25)); p = p0.lerp(p, sv(t, vz(61.6), vz(62.0))); es.matrix_world = Matrix.Translation(p) @ W.to_3x3().to_4x4() @ Matrix.Rotation(math.pi/2, 4, 'X') @ Matrix.Rotation(.3*math.sin(th), 4, 'Z'); es.hide_render = t < vz(61.35)
        for i, (o, an, e, s_) in enumerate(fo): k = sv(t, vz(62.0)+.03*i, vz(62.2)+.03*i); o.hide_render = k < .05; o.scale = (s_*k,)*3; o.matrix_world = Matrix.Translation(W @ Vector((.205*e*math.cos(an+.1*math.sin(t*2)), .205*e*math.sin(an), PISO+.004))) @ Matrix.Scale(max(s_*k, 1e-4), 4)
        for i, (o, an, e, s_) in enumerate(ft): o.matrix_world = T3(.27*e*math.cos(an), .02+.27*e*math.sin(an), TM+.128) @ Matrix.Scale(s_, 4)
        nr = Vector((W.to_3x3() @ Vector((0, 0, 1)))); hl_ = W @ Vector((-.265, .03, .07)); hr = (W @ Vector((.265, .03, .07))).lerp(p+nr*.066, sv(t, vz(61.3), vz(61.6))); actuar(se, 0, .62, 0, 0, 1, 1, (0, 0, 0), (.12, .02*math.sin(t*9)*la, 0), (.14, .06*math.sin(t*3), 0), [(hr, (0, .3, 1)), (hl_, (0, .3, 1))], mira=(0, -.32), cierra=parp(t, .9, 2.6), cejas=.6, sonrie=.6+.3*la); camara(0, .1, TM+.38, 1.82-.16*t/D, 5-7*t/D, 9, 3.)
elif E == 'h4':      # veinte litros, veinte gallinas
    gallinero(); hl = ladrillos(T3(0, 0, 0)); b = Bebedero(); b.pon(T3(0, 0, hl)); cs = (ROJA, BLANCA, DORADA, NEGRA); gd = [Bebe(c, 1.0) for c in cs]; ge = [Bebe(c, 1.0) for c in cs]; ad = [Copias(g.g, 1) for g in gd]; af = [Copias(g.g, 2) for g in ge]
    for g in gd: g.sitio((0, -.215, NIVEL+hl), math.pi)
    rot = lambda a: Matrix.Rotation(a, 4, 'Z')
    def estado(t):
        for i, g in enumerate(gd): a = i*math.pi/4; g.sitio((0, -.215, NIVEL+hl), math.pi); g.pon(t, trago(t, .27*i, 1.8)); R0 = g.R.copy(); g.g.posar(rot(a) @ R0, t, g.pm*trago(t, .27*i, 1.8)); ad[i].pon(rot(a) @ R0, [rot(a+math.pi) @ R0])
        for i, g in enumerate(ge):
            G = lambda j: rot(2*math.pi*(j+.5)/12+.12*math.sin(j*4)) @ T3(0, -(1.02+.10*math.sin(j*7)), 0) @ Matrix.Rotation(math.pi+.35*math.sin(j*5), 4, 'Z') @ T3(0, 0, .02*abs(math.sin(t*6+i)))
            g.g.posar(G(i), t, .9*max(0, math.sin(t*3.2+i*1.7))**2*(i % 2), .4*math.sin(t*2.5+i)); af[i].pon(G(i), [G(i+4), G(i+8)])
        camara(0, .06, .10, 2.95-.75*sv(t, 1.9, D+.3)*0-.25*t/D, -8+16*t/D, 40-4*t/D, 7.)
elif E == 'i':      # que se sirvan solas
    gallinero(); hl = ladrillos(T3(0, 0, 0)); b = Bebedero(); b.pon(T3(0, 0, hl)); gs = [Bebe(c, e) for c, e in ((ROJA, 1.12), (BLANCA, 1.1), (DORADA, 1.05), (NEGRA, 1.08))]; do = Perro(M); c = Campesino(M); no = Persona(M, 'nino'); YH, ZH = 1.25, .80
    for g, a in zip(gs, (-.25, math.pi+.75, 2.75, .75)): g.sitio(borde(a, .215, NIVEL+hl), mira_a(a))
    for x in (-1.05, 1.05): barra((x, YH, 0), (x*1.03, YH, 1.75), .06, M['madera'])
    u = np.linspace(-1, 1, 41); v = np.linspace(-1, 1, 13); m = Malla(); U, V = np.meshgrid(u, v, indexing='ij'); w = .30*(1-.75*np.abs(U)**3); m.mas(np.stack([U*.84, V*w, .30*U**2+.16*V**2*(1-U**2*.8)], -1).reshape(-1, 3), rejilla(41, 13), np.stack([U*.8, V*.3, 0*U], -1).reshape(-1, 3)); ham = poner('hamaca', m.a_mesh('hamaca', tela('hamaca', (.75, .12, .10)))); cu = [barra((g*.80, 0, .27), (g*1.05, 0, .62), .010, M['cuerda']) for g in (-1, 1)]
    def estado(t):
        s = .10*math.sin(t*2.6); W = T3(0, YH, ZH+.62) @ Matrix.Rotation(s, 4, 'X') @ T3(0, 0, -.62); [setattr(o, 'matrix_world', W) for o in [ham]+cu]
        for i, g in enumerate(gs): k = trago(t, .15+.31*i, 1.8+.1*i); g.pon(t, k, 0, .2*math.sin(t*3+i)*(1-k))
        R = W @ T3(-.66, .0, .13) @ Matrix.Rotation(1.47, 4, 'Y') @ Matrix.Rotation(-math.pi/2, 4, 'Z') @ Matrix.Scale(.80, 4); c.posar((0, 0, .735), 0, (.38, 0, 0), (.30, .05*math.sin(t*3), .45), [Vector((.10, -.10, .02)), Vector((-.10, -.10, .02))], [(Vector((.10, -.30, .98)), Vector((1, 0, .1))), (Vector((-.10, -.31, 1.03)), Vector((1, 0, .1)))], raiz=R, cierra=sv(t, .2, .5) if t < 2.2 else 1-sv(t, 2.2, 2.4)*.0, cejas=.6, sonrie=.8)
        ju = abs(math.sin(t*6)); actuar(no, -.66, .52, .03*ju, .3, .74, 1.12, (0, 0, 0), (0, .04*math.sin(t*6), 0), (.10, .06*math.sin(t*6), .1), [(Vector((-.42, .34, 1.10+.03*math.sin(t*7))), (0, 0, 1)), None], mira=(.05, -.1), cierra=parp(t, .9, 2.3), cejas=1, sonrie=1.1)
        do.posar(T3(.62, -.12, 0) @ Matrix.Rotation(-1.05, 4, 'Z') @ Matrix.Scale(1.0, 4), t, (.12+.16*max(math.sin(t*5), 0), .06*math.sin(t*4), 0), (-.05, -.2), parp(t, .7, 2.1), 1.5); camara(0, .3, .72, 2.95-.15*t/D, 3-4*t/D, 9, 2.6)

preparar(A.muestras, A.escala); sal = f"{AQ}/salida/{('b_' if A.borrador else '')+E if A.todo else 'fotos'}"; os.makedirs(sal, exist_ok=True)
for f in (range(0, N, 2 if A.borrador else 1) if A.todo else [min(int(float(x)*N), N-1) for x in A.foto.split(',') if x]):
    ruta = f'{sal}/{f:04d}.png' if A.todo else f'{sal}/{E}_{f:04d}.png'
    if A.todo and os.path.exists(ruta): continue
    t0 = time.time(); estado(f/FPS); bpy.context.view_layer.update(); sc.render.filepath = ruta+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(ruta+'.tmp.png', ruta); print(f'CUADRO {E} {f}/{N} {time.time()-t0:.1f}s', flush=True)
