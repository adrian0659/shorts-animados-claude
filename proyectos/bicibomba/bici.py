"""Bicibomba: pozo en corte, bicicleta, cuerda con discos y nino pedaleando."""
import os, sys
AQUI_B = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(AQUI_B), 'biogas'))
import comun; from comun import *
comun.CULTIVO = 'maiz'; M['espiga'] = m_liso('espiga', (.44, .38, .12), (.66, .55, .20), 30)
# ---------- medidas (mundo) ----------
YC, YB = -.30, -.17                 # plano del corte; plano de la bicicleta
XW = -.12                           # centro del pozo = eje de la rueda de atras
RTP, RMP, ZTP, ZFP, NA = .30, .37, .10, -1.12, -.60      # pozo: radios, borde, fondo, nivel del agua
E_, LIFT = .80, .14                 # escala del nino y de la bici; cuanto se levanta
RL, RR, HB, CK = .27, .232, .27, .100      # llanta delantera, rin, eje de pedales, biela (local)
FT, FD = -.36, .50                  # ejes de las ruedas respecto a los pedales (adelante +)
X0 = XW-E_*FT; RAIZ = T3(X0, YB, LIFT) @ Matrix.Rotation(math.pi/2, 4, 'Z') @ Matrix.Scale(E_, 4)
def W_(f, lat, h): return RAIZ @ Vector((lat, -f, h))       # lat < 0: lado de la camara
ZE = LIFT+E_*RL; RC = E_*RR+.010    # altura del eje; radio al que va la cuerda
XS = XW-RC                          # tubo de subida
GUIA = (XS+.075, -.93); ZTE = .305  # centro de la botella guia; altura de la salida
RP = .040                           # radio interior del tubo de subida
REL = 1.25                          # vueltas de la rueda por vuelta de pedal
M['tubo'] = liso('tubo', (.40, .50, .58), .4, .2); M['pvc'] = liso('pvc', (.80, .82, .80), .35, .3); M['goma'] = liso('goma', (.035, .034, .036), .7); M['disco'] = liso('disco', (.90, .24, .02), .5); M['cuerda'] = m_liso('cuerda', (.72, .60, .34), (.86, .76, .50), 90, .8)
M['aguaz'] = m_trans('aguaz', (.05, .36, .62), .50, .10); M['aguat'] = m_trans('aguat', (.02, .34, .80), .46, .16); M['aguac'] = m_trans('aguac', (.16, .55, .88), .85, .22); M['marco'] = liso('marco', (.74, .05, .03), .28, .8); M['cadena'] = liso('cadena', (.16, .15, .14), .4)

def terreno():
    def hueco(x, y, z):
        if z > -.02 and y > YC+.03: return (x-XW)**2+(y-YC)**2 < (RMP-.012)**2
        return abs(x-XW) < RMP-.014 and z > ZFP-.09
    c = Campo(YC, llano=2.2, patio=1.6, hueco=hueco, prof=2.4, relieve=.28)
    c.adornos(libre=lambda x, y: math.hypot(x-XW, y-YC) < .45 or (abs(y-YB) < .20 and .3 < x < .9)); c.casa(-3.4, 12.); return c
class Pozo:
    def __init__(s):
        a = (0., math.pi); L = lambda o: setattr(o, 'location', (XW, YC, 0))
        L(giro('muro_p', [(0, ZFP-.10), (RMP, ZFP-.10), (RMP, ZTP), (RTP, ZTP), (RTP, ZFP), (0, ZFP)], M['cemento'], *a)); L(giro('borde', [(RTP-.012, ZTP-.03), (RMP+.02, ZTP-.03), (RMP+.02, ZTP+.02), (RTP-.012, ZTP+.02)], M['cemento'], -.012, math.pi+.012))
        L(giro('agua_p', [(0, ZFP+.002), (RTP-.004, ZFP+.002), (RTP-.004, NA), (0, NA)], M['aguaz'], *a))
class Rueda:
    def __init__(s, r, llanta, n=16):
        q = [(r-.030, -.010), (r-.022, -.024), (r, -.026), (r-.010, 0), (r, .026), (r-.022, .024), (r-.030, .010)]; s.o = [giro('rin', [(a*E_, b*E_) for a, b in q], M['metal'], n=90)]
        if llanta: a = np.linspace(0, 2*math.pi, 14, endpoint=False); s.o.append(giro('llanta', [((r+.016+.026*math.cos(b))*E_, .026*math.sin(b)*E_) for b in a], M['goma'], n=90))
        else: s.o.append(giro('forro', [(a*E_, b*E_) for a, b in [(r-.012, 0), (r+.003, -.030), (r+.009, -.030), (r-.003, 0), (r+.009, .030), (r+.003, .030)]], M['goma'], n=90))
        m = Malla()
        for i in range(n):
            a, g = i/n*2*math.pi, 1 if i % 2 else -1; b = a+(.35 if i % 4 < 2 else -.35); u = np.linspace(0, 1, 4)[:, None]
            tubo(m, (V3(.022*math.cos(b), .022*math.sin(b), g*.030)*(1-u)+V3((r-.025)*math.cos(a), (r-.025)*math.sin(a), 0)*u)*E_, .0030*E_*1.15, 6)
        s.o.append(poner('rayos', m.a_mesh('rayos', M['metal']))); s.o.append(giro('maza', [(0, -.045*E_), (.022*E_, -.045*E_), (.022*E_, .045*E_), (0, .045*E_)], M['metal'], n=24))
        s.v = caja((0, 0, 0), (.05*E_, .022*E_, .010*E_), M['amarillo']); s.r = r      # reflector: deja ver que gira
    def pon(s, c, th):
        W = Matrix.Translation(c) @ Matrix.Rotation(th, 4, 'Y') @ Matrix.Rotation(math.pi/2, 4, 'X')
        for o in s.o: o.matrix_world = W
        s.v.matrix_world = W @ T3(s.r*.62*E_, 0, .012)
class Grupo:
    """Recuerda las piezas creadas entre abre() y cierra() para moverlas todas juntas con una matriz."""
    def abre(s): s._a = set(sc.collection.objects)
    def cierra(s): bpy.context.view_layer.update(); s.pz = [(o, o.matrix_world.copy()) for o in sc.collection.objects if o not in s._a]; s.nom = {o for o, _ in s.pz}
    def mueve(s, G):      # fijas: desde su sitio; moviles: ya puestas en este cuadro
        for o, m0 in s.pz: o.matrix_world = G @ (o.matrix_world if o in s.mov else m0)
    def ver(s, si):
        for o, _ in s.pz: o.hide_render = not si
class Bici(Grupo):
    def __init__(s, vieja=False):
        s.abre()
        b = lambda p, q, r, ma='marco', r2=None: barra(W_(*p), W_(*q), r*E_, M[ma], r2 and r2*E_)
        SI, CB = (-.185, 0, .70), (.36, 0, .72)        # punta del tubo del asiento, cabeza de la direccion
        b((0, 0, HB), SI, .017); b((0, 0, HB), (.385, 0, .60), .021); b((-.165, 0, .655), CB, .018); b((.392, 0, .56), (.345, 0, .80), .023)
        for g in (-1, 1):
            b((0, g*.028, HB), (FT, g*.055, RL), .011); b((-.160, g*.022, .64), (FT, g*.055, RL), .010); b((.392, g*.045, .57), (FD, g*.050, RL), .013, 'metal'); b((FT, 0, RL), (FT, g*.115, RL), .012, 'metal')
        b((.392, -.05, .575), (.392, .05, .575), .015, 'metal'); b((.345, 0, .80), (.325, 0, .93), .013, 'metal')
        s.mano = {g: (Vector((g*.215, -.315, .985)), Vector((-g, -.28, .02))) for g in (1, -1)}
        for g in (-1, 1):
            P = crom([W_(.325, 0, .93), W_(.350, g*.08, .945), W_(.345, g*.15, .985), W_(.290, g*.27, .985)], 24); t = Tubo('manubrio', M['metal']); t.pon(P, .0115*E_); b((.332, g*.175, .985), (.288, g*.275, .985), .0165, 'goma')
        b(SI, (-.200, 0, .755), .012, 'metal')
        si = Pieza('sillin', [S('m', (0, .055, 0), (.095, .085, .026)), C('m', (0, .0, 0), (0, -.135, .002), .038, .020)], M['goma'], .04, .008).o; si.matrix_world = RAIZ @ T3(0, .185, .762)
        b((0, -.05, HB), (0, .05, HB), .024, 'metal')
        s.plato = [giro('plato', [(.050, -.004), (.072, -.004), (.072, .004), (.050, .004)], M['metal'], n=48)]+[caja((0, 0, 0), (.13, .016, .007), M['metal']) for _ in range(3)]; s.pin = giro('pinon', [(0, -.004), (.0576, -.004), (.0576, .004), (0, .004)], M['metal'], n=40); s.hp = [caja((0, 0, 0), (.016, .016, .012), M['negro']) for _ in range(5)]
        P = [];  rp, rc = .076, .061; d = -FT; be = math.asin((rp-rc)/d)      # cadena: contorno de los dos platos
        for a in np.linspace(-math.pi/2+be, math.pi/2-be, 24): P.append((rp*math.cos(a), HB+rp*math.sin(a)))
        for a in np.linspace(math.pi/2-be, 1.5*math.pi+be, 24): P.append((FT+rc*math.cos(a), RL+rc*math.sin(a)))
        P.append(P[0]); P = np.array(P); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s.LC = L[-1]; s.cad = lambda q: (np.interp(q % s.LC, L, P[:, 0]), np.interp(q % s.LC, L, P[:, 1]))
        s.esl = [caja((0, 0, 0), (.021, .010, .011), M['cadena'], bis=.2) for _ in range(46)]
        s.bie = [caja((0, 0, 0), (.024, .018, CK+.03), M['metal'], bis=.3) for _ in (0, 1)]; s.ped = [caja((0, 0, 0), (.075, .080, .020), M['goma']) for _ in (0, 1)]
        s.ra, s.rd = (Rueda(RL-.042, True) if vieja else Rueda(RR, False)), Rueda(RL-.042, True); s.cierra(); s.mov = set(s.plato+[s.pin, s.ra.v, s.rd.v]+s.hp+s.esl+s.bie+s.ped+s.ra.o+s.rd.o)
    def pedal(s, a, g):      # g=-1 lado de la camara
        q = a+(0 if g < 0 else math.pi); return CK*math.sin(q), HB+CK*math.cos(q)
    def pon(s, a, th=None, G=None):
        th = a*REL if th is None else th; s.ra.pon(W_(FT, 0, RL), th); s.rd.pon(W_(FD, 0, RL), 0.35); LA = -.050
        F = lambda f, lat, h, an: RAIZ @ T3(lat, -f, h) @ Matrix.Rotation(math.pi/2, 4, 'Z') @ Matrix.Rotation(-an, 4, 'Y')      # x local = atras, y = lado
        for i, o in enumerate(s.plato): o.matrix_world = F(0, LA, HB, -a-i*math.pi/3) @ (Matrix.Rotation(math.pi/2, 4, 'X') if True else Matrix())
        s.pin.matrix_world = F(FT, LA, RL, -th) @ Matrix.Rotation(math.pi/2, 4, 'X')
        for i, o in enumerate(s.hp): q = i*1.2566; o.matrix_world = F(FT, LA-.004, RL, -th) @ T3(.036*math.cos(q), 0, .036*math.sin(q))
        n = len(s.esl)
        for i, o in enumerate(s.esl): q = i/n*s.LC-a*.076; f, h = s.cad(q); f2, h2 = s.cad(q+.004); o.matrix_world = F(f, LA, h, 0) @ Matrix.Rotation(math.atan2(h2-h, f2-f), 4, 'Y')
        for i, g in enumerate((1, -1)):
            f, h = s.pedal(a, g); q = a+(0 if g < 0 else math.pi); s.bie[i].matrix_world = RAIZ @ T3(g*.072, -f/2, (h+HB)/2) @ Matrix.Rotation(q, 4, 'X'); s.ped[i].matrix_world = RAIZ @ T3(g*.122, -f, h)
        if G is not None: s.mueve(G)
def soporte():
    for y in (-.105, .105):
        for x in (-1, 1): barra((XW, YB+y, ZE), (XW+x*.335, YB+y*.95, ZTP+.02), .014, M['verde'])
        barra((XW-.20, YB+y*1.2, ZTP+.02+.40*(ZE-ZTP)), (XW+.20, YB+y*1.2, ZTP+.02+.40*(ZE-ZTP)), .010, M['verde'])
    x = X0+E_*FD; caja((x, YB, LIFT/2), (.30, .19, LIFT), M['madera'], bis=.08)
    for g in (-1, 1): caja((x+g*.105, YB, LIFT+.025), (.05, .12, .06), M['madera'], bis=.1)
class Bomba(Grupo):
    """Tubo en corte, guia, cuerda con discos y agua que sube. te: con salida arriba. ruta: 'rueda' (cerrada) o 'suelta' (entra por arriba, da la vuelta y vuelve)."""
    def __init__(s, te=True, ruta='rueda'):
        s.abre()
        medio_tubo([[XS, YB, z] for z in np.linspace(GUIA[1]+.055, ZTE-.04, 6)], RP, M['tubo'], .011); te and medio_tubo([[XS, YB, z] for z in np.linspace(ZTE-.055, ZTE+.055, 4)], RP+.012, M['tubo'], .012)
        m = Malla(); te and tubo(m, [(XS-.045, YB, ZTE), (XS-.13, YB, ZTE), (XS-.195, YB, ZTE-.002), (XS-.228, YB, ZTE-.014), (XS-.242, YB, ZTE-.040)], .032, 20); poner('salida', m.a_mesh('salida', M['pvc'])); s.boca = V3(XS-.242, YB, ZTE-.040)
        m = Malla(); u = np.linspace(0, 1, 8); tubo(m, np.stack([0*u+XS, 0*u+YB, GUIA[1]+.055-.05*u], 1), RP+.006+.022*u**2, 24); f = m.f[0]; m.f[0] = f[np.array([m.v[0][q][:, 1].mean() > YB for q in f])]; poner('campana', m.a_mesh('campana', M['pvc']))
        o = giro('botella', [(0, -.075), (.052, -.075), (.052, .075), (0, .075)], M['verde'], n=32); o.matrix_world = T3(GUIA[0], YB+.03, GUIA[1]) @ Matrix.Rotation(math.pi/2, 4, 'X'); caja((GUIA[0]-.01, YB+.13, GUIA[1]+.03), (.26, .035, .26), M['madera'], bis=.1)
        z0 = GUIA[1]; P = [(XS, z) for z in np.linspace(z0, ZE, 60)]+[(XW-RC*math.cos(a), ZE+RC*math.sin(a)) for a in np.linspace(0, math.pi, 40)[1:]]+[(XW+RC+(GUIA[0]+.075-XW-RC)*u, ZE+(z0-ZE)*u) for u in np.linspace(0, 1, 60)[1:]]+[(GUIA[0]+.075*math.cos(a), z0-.075*math.sin(a)) for a in np.linspace(0, math.pi, 24)[1:]]
        if ruta == 'suelta': P = [(XS, z) for z in np.linspace(ZTE+.9, z0, 90)]+[(GUIA[0]-.075*math.cos(a), z0-.075*math.sin(a)) for a in np.linspace(0, math.pi, 24)[1:]]+[(GUIA[0]+.075+.075*u, z0+2.0*u) for u in np.linspace(0, 1, 60)[1:]]
        P = np.array(P); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s.L = L[-1]; s.P = P; s.Lq = L; s.cerrada = ruta == 'rueda'; s.en = lambda q: (np.interp(q % s.L, L, P[:, 0]), np.interp(q % s.L, L, P[:, 1]))
        s.cu = Tubo('cuerda', M['cuerda'], 8); s.traza(0, s.L); s.n = round(s.L/.19); s.d = [giro('disco', [(0, -.008), (RP-.005, -.008), (RP-.005, .008), (0, .008)], M['disco'], n=28) for _ in range(s.n)]; s.nu = [[bolita('nudo', .0135, M['cuerda'], 3) for _ in (0, 1)] for _ in range(s.n)]
        s.ag = giro('columna', [(0, 0), (RP-.003, 0), (RP-.003, 1), (0, 1)], M['aguat'], n=32); s.te = giro('agua_te', [(0, -.045), (RP+.009, -.045), (RP+.009, .012), (0, .012)], M['aguat'], n=32); s.te.location = (XS, YB, ZTE)
        s.ch = Tubo('chorro', M['aguac'], 14); s.go = [bolita('gota', 1, M['aguac'], 2) for _ in range(16)]; s.cierra(); s.mov = set(s.d+[k for x in s.nu for k in x]+[s.ag])
    def traza(s, q0, q1):      # dibuja la cuerda de q0 a q1
        q = np.linspace(q0, q1-1e-4, max(int((q1-q0)/.018), 3)); s.tr = (q0, q1); P = np.array([(s.en(x)[0], YB, s.en(x)[1]) for x in q]); s.cu.pon(P, .0075)
    def discos(s, av, G=None, paso=None):      # discos solo donde hay cuerda
        for i, o in enumerate(s.d):
            q = (i*(paso or s.L/s.n)+av); q = q % s.L if s.cerrada else q; ok = any(s.tr[0]+.01 < q+k*s.L < s.tr[1]-.01 for k in ((0, 1) if s.cerrada else (0,))); q = min(max(q, 0), s.L-.005) if not s.cerrada else q; x, z = s.en(q); x2, z2 = s.en(q+.004); T_ = Vector((x2-x, 0, z2-z)).normalized(); R_ = T_.to_track_quat('Z', 'Y').to_matrix().to_4x4(); o.matrix_world = Matrix.Translation((x, YB, z)) @ R_; o.hide_render = not ok
            for g, k in zip((-1, 1), s.nu[i]): k.matrix_world = Matrix.Translation(Vector((x, YB, z))+T_*g*.017); k.hide_render = not ok
        if G is not None:
            s.ag.hide_render = s.te.hide_render = s.ch.o.hide_render = True
            for o in s.go: o.hide_render = True
            s.mueve(G)
    def pon(s, a, sube, sale, t, ycae):
        """a: angulo de pedal; sube: altura del agua; sale: 0..1 fuerza del chorro; ycae: altura donde cae"""
        s.discos(a*REL*RC)
        z0 = GUIA[1]+.02; s.ag.matrix_world = T3(XS, YB, z0) @ Matrix.Diagonal((1, 1, max(min(sube, ZTE-.045)-z0, .01), 1)); s.te.hide_render = sube < ZTE-.03
        s.ch.o.hide_render = sale < .03; b = s.boca
        if sale >= .03:
            T_ = math.sqrt(2*max(b[2]-ycae, .02)/3.2); u = np.linspace(0, 1, 22); al = min(sale*1.6, 1.); tt = u*T_*al; vx = -.13-.05*sale-.012*math.sin(a*4)
            P = np.stack([b[0]+vx*tt, 0*tt+b[1], b[2]-.5*3.2*tt**2], 1); s.ch.pon(P, .026*(.55+.45*sale)*(1-.30*u)*(1+.09*np.sin(u*10-t*32))*np.clip((1-u)*9+.5, 0, 1)); fin = P[-1]
        for i, o in enumerate(s.go):
            u = (t*2.7+i/16*3) % 1; o.hide_render = sale < .75; k = int(t*2.7+i/16*3); an = i*2.4+k*1.9
            if sale >= .75: o.scale = (.010*(1-.5*u),)*3; o.location = Vector(fin)+Vector((.045*u*math.cos(an), .045*u*math.sin(an), .22*u-.26*u*u))
class Nino(Persona):
    def __init__(s): super().__init__(M, 'nino')
    def pedalea(s, bici, a, fuerza=1., cabeza=(0, 0, 0), mira=(0, 0), cierra=0., cejas=.5, sonrie=.5, tor=0., suelta=0.):
        k = fuerza; pies, pun = [], []
        for g in (1, -1):
            f, h = bici.pedal(a, g); q = a+(0 if g < 0 else math.pi); inc = .10+.22*math.sin(q-.6)      # talon arriba al subir, plano al empujar
            inc *= .4+.6*k; dy, dz = .065, -.085      # la planta delantera va sobre el pedal
            v = Vector((0, dy, .085+.012)); v = Vector((0, .065*math.cos(inc)+.085*math.sin(inc)*.0, .097+.065*math.sin(inc))); pies.append(Vector((g*.122, -f+v.y, h+v.z-.097)).lerp(Vector((g*.24, -.34, HB+.20)), suelta)); pun.append(inc*(1-suelta)-.35*suelta)
        ba = math.sin(a); cad = (.010*ba*k, .165, .880+.004*math.cos(2*a)*k)
        t = (.40+tor+.025*k*math.cos(2*a), .045*k*ba, .05*k*ba); m = [bici.mano[1], bici.mano[-1]]
        return s.posar(cad, 0, t, (cabeza[0]-.24-.03*k*math.cos(2*a), cabeza[1]-.03*k*ba, cabeza[2]), pies, m, mira, cierra, cejas, sonrie, raiz=RAIZ, cabezon=1.06, sentado=True, punta=pun)
