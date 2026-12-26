"""Piezas del bebedero: cubeta, tapa, plato, agua, corte por la mitad y gallinas que beben."""
import os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(os.path.dirname(AQ), 'bicibomba'))
import bici; from bici import *
RM, RB, HC, GR = .165, .138, .36, .007      # cubeta: radio de la boca, de la base, alto, grueso
HU, RH = HC-.052, .014                      # centro y radio del hueco (cubeta parada)
PISO, BORDE, RP_ = .012, .118, .275         # plato
Z0 = PISO+.014                              # altura de la boca cuando esta volteada con su tapa
NIVEL = Z0+HC-HU+RH                         # el agua se queda en la parte de arriba del hueco
M['cub'] = liso('cub', (.90, .56, .03), .35, .35); M['plato'] = liso('plato', (.70, .04, .03), .35, .35); M['tapab'] = liso('tapab', (.88, .88, .84), .4, .3); M['tinta'] = liso('tinta', (.04, .13, .42), .5)
M['ladrillo'] = m_liso('ladrillo', (.50, .14, .06), (.64, .22, .10), 14, .85); M['guia_v'] = llama_m('guia_v', (.12, .75, .06), 1.0); M['equis'] = llama_m('equis', (.85, .02, .02), 1.1); M['veneno'] = liso('veneno', (.10, .11, .12), .4, .3); M['aire'] = m_trans('aire', (1., 1., 1.), .75, .5); M['aguam'] = m_trans('aguam', (.10, .46, .84), .66, .20); M['charco'] = m_trans('charco', (.07, .20, .30), .55, .05)
ro = lambda z: RB+(RM-RB)*z/HC              # radio por fuera a la altura z
RX = Matrix.Rotation(math.pi, 4, 'X')
class Cosa:      # varias piezas que se mueven juntas
    def __init__(s): s.p = []
    def mas(s, o, W=None): bpy.context.view_layer.update(); s.p.append((o, (W or Matrix()) @ o.matrix_world.copy())); return o
    def pon(s, W):
        for o, m in s.p: o.matrix_world = W @ m
    def ver(s, si):
        for o, _ in s.p: o.hide_render = not si
def letrero(tx, tam, ma, z, an, sale=.0015):      # texto pegado a la cubeta
    c = bpy.data.curves.new('tx', 'FONT'); c.body = tx; c.size = tam; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.offset = .0022; o = poner('tx', c); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .012], cuts=3, use_grid_fill=False)
    for v in bm.verts: r = ro(z+v.co.y)+sale; a = an+v.co.x/r; v.co = (r*math.cos(a), r*math.sin(a), z+v.co.y)
    bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(ma); return poner('letrero', me)
def muro(z0, z1, a0, a1, ma, n=96): return giro('cubeta', [(ro(z0)-GR, z0), (ro(z0), z0), (ro(z1), z1), (ro(z1)-GR, z1)], ma, a0, a1, n)
class Cubeta(Cosa):
    """Parada con la base en z=0. an: angulo del hueco; corte: (a0, a1) deja solo esa mitad, con el hueco en el angulo 0."""
    def __init__(s, an=-math.pi/2, ma='cub', corte=None, zh=HU, texto='20 L', asa=True, hueco=True):
        super().__init__(); m = M[ma]; a0, a1 = corte or (0, 2*math.pi); s.an, s.zh = an, zh
        if corte:
            d = .10; b0, b1 = (a0+d, a1) if abs(a0) < .01 else (a0, a1-d); c0, c1 = (a0, a0+d) if abs(a0) < .01 else (a1-d, a1); s.mas(muro(0, HC, b0, b1, m)); s.mas(muro(0, zh-RH, c0, c1, m, 5)); s.mas(muro(zh+RH, HC, c0, c1, m, 5))
        else: s.mas(muro(0, HC, a0, a1, m))
        s.mas(giro('base', [(0, .004), (RB-.002, .004), (RB-.002, .013), (0, .013)], m, a0, a1))
        for z in (HC-.098, HC-.128): s.mas(giro('aro', [(ro(z)-.002, z-.004), (ro(z)+.009, z-.004), (ro(z)+.009, z+.004), (ro(z)-.002, z+.004)], m, a0, a1))
        if not corte:
            s.mas(giro('labio', [(RM-GR, HC-.008), (RM+.004, HC-.008), (RM+.004, HC), (RM-GR, HC)], m))
            if hueco: s.hu = giro('hueco', [(0, -.004), (RH, -.004), (RH, .0012), (0, .0012)], M['negro'], n=28); s.hu.matrix_world = Matrix.Rotation(an, 4, 'Z') @ T3(ro(zh), 0, zh) @ Matrix.Rotation(math.pi/2-.075, 4, 'Y'); s.mas(s.hu)
            if texto: s.mas(letrero(texto, .115, M['tinta'], .135, an))
            if asa:
                a = Malla(); q = np.linspace(0, math.pi, 30); R = ro(HC-.113)+.012; tubo(a, np.stack([R*np.cos(q), .0*q+(R*.62)*np.sin(q)*(-1 if an < 0 else 1), HC-.113-(R*.80)*np.sin(q)], 1), .0035, 8); s.mas(poner('asa', a.a_mesh('asa', M['metal'])), Matrix.Rotation(an-(math.pi/2 if an > 0 else -math.pi/2)+math.pi, 4, 'Z'))
                for g in (0, math.pi): o = bolita('oreja', .014, m, 3); o.location = (R*math.cos(g+an+math.pi/2), R*math.sin(g+an+math.pi/2), HC-.113); s.mas(o)
def hueco_en(c, W, sale=0.): return W @ Vector(((ro(c.zh)+sale)*math.cos(c.an), (ro(c.zh)+sale)*math.sin(c.an), c.zh))
class Tapa(Cosa):      # en el sistema de la cubeta parada
    def __init__(s, corte=None): super().__init__(); a = corte or (0, 2*math.pi); r = RM+.015; s.mas(giro('tapa', [(0, HC+.001), (RM+.005, HC+.001), (RM+.005, HC-.020), (r, HC-.020), (r, HC+.010), (r-.004, HC+.014), (0, HC+.014)], M['tapab'], *a)); s.mas(giro('tapa2', [(RM-.045, HC+.0141), (RM-.035, HC+.0141), (RM-.036, HC+.018), (RM-.044, HC+.018)], M['tapab'], *a))
class Plato(Cosa):
    def __init__(s, corte=None): super().__init__(); s.mas(giro('plato', [(0, 0), (.235, 0), (.262, .105), (RP_, .108), (RP_, BORDE), (.257, BORDE), (.229, PISO), (0, PISO)], M['plato'], *(corte or (0, 2*math.pi)), n=96))
rp = lambda z: .229+(z-PISO)/(BORDE-PISO)*.028      # radio por dentro del plato
VOLT = T3(0, 0, Z0+HC) @ RX                 # cubeta parada -> volteada dentro del plato (plato en el origen)
class Agua:      # solido de giro que cambia de perfil en cada cuadro
    def __init__(s, k, ma, a0=0., a1=2*math.pi, n=72): s.ent = abs(a1-a0-2*math.pi) < 1e-6; s.a = np.linspace(a0, a1, n, endpoint=not s.ent); s.o = giro('agua', [(.1+.01*i, .01*(i % 2)) for i in range(k)], M[ma], a0, a1, n)
    def pon(s, pf, W=None):
        p = np.array(pf, float); r = np.maximum(p[:, 0], 1e-4)[None]; v = np.stack([r*np.cos(s.a)[:, None], r*np.sin(s.a)[:, None], np.repeat(p[None, :, 1], len(s.a), 0)], -1); s.o.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); s.o.data.update(); s.o.matrix_world = W or Matrix()
class AguaPlato(Agua):      # anillo de agua alrededor de la cubeta
    def __init__(s, corte=None, ma='aguac'): super().__init__(4, ma, *(corte or (0, 2*math.pi)))
    def nivel(s, z, W=None): s.o.hide_render = z < PISO+.003; rc = RM+.0155 if z < Z0+.02 else RM-.002; s.pon([(rc if s.ent else RM+.0155, PISO+.001), (rp(PISO)-.001, PISO+.001), (rp(z)-.001, z), (ro(HC-(z-Z0))+.001 if z > Z0 else RM+.0155, z)], W)
class Bebedero:      # armado y lleno, entero
    def __init__(s, texto='20 L'): s.c, s.t, s.p, s.a = Cubeta(math.pi/2, texto=texto), Tapa(), Plato(), AguaPlato(ma='aguam')
    def pon(s, W=None, nivel=NIVEL): W = W or Matrix(); s.W = W; s.c.pon(W @ VOLT); s.t.pon(W @ VOLT); s.p.pon(W); s.a.nivel(nivel, W)
class Corte:
    """Bebedero cortado por la mitad (se ve la de atras). El hueco queda a la derecha. zh: altura del hueco en la cubeta parada."""
    def __init__(s, zh=HU, x=0., z=0., floja=False, sem=1):
        s.W = T3(x, 0, z); s.x, s.z = x, z; mit = (0., math.pi); s.c = Cubeta(corte=(-math.pi, 0.), zh=zh); s.t = Tapa((-math.pi, 0.)); s.p = Plato(mit); s.ad, s.af = Agua(5, 'aguat', *mit), AguaPlato(mit, 'aguat'); s.zh = Z0+HC-zh; s.cv = giro('cresta', [(.0, 0), (1, 0), (1, .004), (0, .004)], M['aguac'], *mit); s.cp = Agua(4, 'aguac', *mit)
        s.c.pon(s.W @ VOLT); s.t.pon(s.W @ (T3(0, 0, -.0) @ VOLT @ (T3(.0, 0, .012) @ Matrix.Rotation(.07, 4, 'Y') if floja else Matrix()))); s.p.pon(s.W); s.b = [(bolita('bur', 1, M['aire'], 3), random.Random(i+sem*50).random()) for i in range(12)]
    rin = staticmethod(lambda z: ro(HC-(z-Z0))-GR-.001)
    def pon(s, dentro, plato, alto=None):      # alturas del agua sobre el piso del plato
        a, b = Z0+.001, dentro; s.ad.pon([(0, a), (s.rin(a), a), (s.rin((a+b)/2), (a+b)/2), (s.rin(b), b), (0, b)], s.W @ T3(0, .003, 0)); s.af.nivel(plato, s.W @ T3(0, .003, 0)); s.dentro, s.plato = dentro, plato
        s.cv.matrix_world = s.W @ T3(0, .002, b-.004) @ Matrix.Diagonal((s.rin(b), s.rin(b), 1, 1)); s.cp.o.hide_render = plato < PISO+.008
        if plato >= PISO+.008: r0 = ro(HC-(plato-Z0))+.001 if plato > Z0 else RM+.0155; s.cp.pon([(r0, plato-.004), (rp(plato)-.001, plato-.004), (rp(plato)-.001, plato), (r0, plato)], s.W @ T3(0, .002, 0))
    def burbujas(s, t, k=1., x0=None, vel=1.1, r=.013):      # suben del hueco (o de x0) a la superficie de adentro
        for i, (o, f) in enumerate(s.b):
            u = (t*vel+f+i*.083) % 1; o.hide_render = i >= k*len(s.b); zz = s.zh if x0 is None else Z0+.012; xx = (s.rin(zz)-.012) if x0 is None else x0
            z = zz+(s.dentro-zz-.01)*u; o.scale = (r*(.55+.6*f)*(.6+.5*u),)*3; o.location = (s.x+xx-(np.sign(xx)*(.05+.10*f))*min(u*1.6, 1)**.6+.006*math.sin(u*14+i), -.012, s.z+z)
class Bebe:
    """Gallina que mete el pico en un punto del agua. ang: hacia donde mira (0 = a la camara)."""
    def __init__(s, col=None, esc=1.1): s.g = Gallina(M, col) if col else Gallina(M); s.e = esc
    @staticmethod
    def pico(p): B = en_eje((0, .02, .15), eu(.75*p)) @ en_eje((0, -.06, .26), eu(.95*p, 0, 0)); return B @ Vector((0, -.218, .391))
    def sitio(s, punto, ang, mete=.012):
        z = (punto[2]-mete-s.piso)/s.e if hasattr(s, 'piso') else (punto[2]-mete)/s.e; a, b = 0., 1.5
        for _ in range(40): m = (a+b)/2; a, b = (m, b) if s.pico(m).z > z else (a, m)
        s.pm = a; q = Matrix.Rotation(ang, 3, 'Z') @ (s.pico(a)*s.e); s.r0 = Vector((punto[0]-q.x, punto[1]-q.y, getattr(s, 'piso', 0.))); s.ang = ang; return s
    def pon(s, t, k, atras=0., gira=0., salto=0., lad=0.):      # k: 0 cabeza arriba .. 1 pico en el agua
        d = Matrix.Rotation(s.ang, 3, 'Z') @ Vector((0, atras, 0)); s.R = Matrix.Translation(s.r0+d+Vector((0, 0, salto))) @ Matrix.Rotation(s.ang, 4, 'Z') @ Matrix.Rotation(lad, 4, 'Y') @ Matrix.Scale(s.e, 4); s.g.posar(s.R, t, s.pm*k, gira)
def trago(t, f=0., per=1.7):      # ciclo natural: bebe, bebe, levanta la cabeza
    u = ((t/per+f) % 1); return .90+.10*math.cos(u*22) if u < .58 else 1-1.0*float(suave(u, .58, .72))*(1-float(suave(u, .86, 1.)))
class Copias:      # la misma gallina repetida en otros sitios
    def __init__(s, g, n): s.g = g; s.src = [p.o for p in g.piezas]+[q for o in g.ojos for q in (o.b, o.i, o.p, o.l, o.a, o.c)]; s.c = [[poner('cop', o.data) for o in s.src] for _ in range(n)]
    def pon(s, R0, Rs):
        bpy.context.view_layer.update(); I_ = R0.inverted()
        for l, R in zip(s.c, Rs):
            for o, q in zip(s.src, l): q.matrix_world = R @ I_ @ o.matrix_world; q.hide_render = o.hide_render
class Onda:      # aritos en el agua donde bebe la gallina
    def __init__(s, n=3): s.a = [giro('onda', [(.93, 0), (1, 0), (1, .0012), (.93, .0012)], M['espuma'], n=40) for _ in range(n)]
    def pon(s, p, t, k):
        for i, o in enumerate(s.a): u = (t*1.3+i/len(s.a)) % 1; o.hide_render = k < .5 or u > .85; o.matrix_world = T3(p[0], p[1], p[2]+.001) @ Matrix.Diagonal((.010+.040*u, .010+.040*u, 1-u, 1))
def ladrillos(W, pisos=3, h=.068):      # torre pareja; devuelve la altura
    for j in range(pisos):
        for i in range(2 if j % 2 else 2):
            for k in range(2): x, y = (.118*(2*i-1), .118*(2*k-1)); q = caja((0, 0, 0), (.228, .225, h-.004), M['ladrillo'], bis=.1); q.matrix_world = W @ Matrix.Rotation(.04*math.sin(j*3+i), 4, 'Z') @ T3(x, y, h*(j+.5))
    return h*pisos
def mesa(tm, y=.10, ancho=1.30, fondo=.46):
    caja((0, y, tm-.025), (ancho, fondo, .05), M['madera'], bis=.2)
    for x in (-ancho/2+.08, ancho/2-.08):
        for q in (-1, 1): caja((x, y+q*(fondo/2-.06), (tm-.05)/2), (.07, .07, tm-.05), M['madera'])
def equis(e=.045):
    o = [caja((0, 0, 0), (1, e/.35, e/.35), M['equis'], bis=.1) for _ in (0, 1)]
    def pon(p, tam, k):
        for q, a in zip(o, (.785, -.785)): q.hide_render = k < .02; q.matrix_world = T3(*p) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Scale(max(tam*k*(1+.35*math.sin(min(k, 1)*math.pi)), 1e-4), 4)
    return pon
class Medida:      # flecha doble a lo largo de X (o Z)
    def __init__(s, L, r=.010, ma='guia_v'): s.L, s.r = L, r; s.b = barra((-L/2+r*3, 0, 0), (L/2-r*3, 0, 0), r, M[ma]); s.c = [giro('pf', [(0, 0), (r*2.8, 0), (0, r*5)], M[ma], n=24) for _ in (0, 1)]
    def pon(s, p, k, vert=False):
        W = T3(*p) @ (Matrix.Rotation(math.pi/2, 4, 'Y') if vert else Matrix()) @ Matrix.Diagonal((max(k, 1e-3), 1, 1, 1))
        for o in [s.b]+s.c: o.hide_render = k < .03
        s.b.matrix_world = W
        for g, o in zip((-1, 1), s.c): o.matrix_world = W @ T3(g*(s.L/2-s.r*5), 0, 0) @ Matrix.Rotation(g*math.pi/2, 4, 'Y')
class Flecha:      # flecha que senala: punta en p, viene desde la direccion d
    def __init__(s, L=.12, r=.010, ma='guia_v'): s.o = [giro('pf', [(0, 0), (r*3, 0), (0, r*5.5)], M[ma], n=24), giro('pal', [(0, -L), (r, -L), (r, .002), (0, .002)], M[ma], n=16)]; s.h = r*5.5
    def pon(s, p, d, k):
        d = Vector(d).normalized(); W = Matrix.Translation(Vector(p)-d*s.h) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Scale(max(k, .001), 4)
        for o in s.o: o.hide_render = k < .03; o.matrix_world = W
class Salpica:      # gotas que saltan en arco
    def __init__(s, n, r=.012, sem=3): R_ = random.Random(sem); s.g = [(bolita('sal', r*R_.uniform(.6, 1.3), M['aguac'], 2), R_.random(), R_.uniform(-1, 1), R_.uniform(-1, 1), R_.uniform(.7, 1.2)) for _ in range(n)]
    def pon(s, a, v, t, k=1., dur=.7, abre=.25, g=3.2):
        for i, (o, f, x, y, e) in enumerate(s.g): u = ((t/dur+f) % 1)*dur; o.hide_render = i >= k*len(s.g); o.location = Vector(a)+Vector((v[0]*e+x*abre, v[1]*e+y*abre, v[2]*e))*u-Vector((0, 0, g/2*u*u))
class Pies:      # nino parado en un banquito
    def __init__(s, x, y, h): caja((x, y, h-.02), (.34, .28, .04), M['madera'], bis=.2); [caja((x+a*.13, y+b*.10, (h-.04)/2), (.04, .04, h-.04), M['madera']) for a in (-1, 1) for b in (-1, 1)]
def fardo(x, y, z, g=0., e=1.):      # paca de paja
    q = Pieza('fardo', [S('m', (0, 0, 0), .5)], M['paja_f'], .01, .016, lambda P, d: np.maximum(np.maximum(np.abs(P[:, 0])-.34, np.abs(P[:, 1])-.20), np.abs(P[:, 2])-.19)-.022*np.sin(P[:, 0]*90+3*np.sin(P[:, 2]*31))*np.sin(P[:, 2]*70+2*np.sin(P[:, 1]*40+P[:, 0]*25))-.03).o; W = T3(x, y, z+.215*e) @ Matrix.Rotation(g, 4, 'Z') @ Matrix.Scale(e, 4); q.matrix_world = W
    for a in (-.15, .15):
        for c, t in (((a, 0, .226), (.016, .46, .010)), ((a, -.232, 0), (.016, .010, .45))): o = caja((0, 0, 0), t, M['rojo']); o.matrix_world = W @ T3(*c)
    pajas([(W @ Vector((R0.uniform(-.36, .36), -.225, R0.uniform(-.2, .2)))) for _ in range(90)], .07, 1.)
R0 = random.Random(9)
def pajas(P, L, alza=.12):      # hebras sueltas en una sola malla
    m = Malla()
    for p in P: a = R0.uniform(0, 6.28); d = V3(math.cos(a), math.sin(a), R0.uniform(-alza, alza)); l = L*R0.uniform(.5, 1.3); q = np.array([-d[1], d[0], 0])*.0014; b = np.array(p); u = np.linspace(-.5, .5, 4)[:, None]; c = b+d*l*u+q*8*(u**2); m.mas(np.stack([c-q, c+np.array([0, 0, .0015]), c+q], 1).reshape(-1, 3), rejilla(4, 3), np.zeros((12, 3)))
    return poner('pajas', m.a_mesh('pajas', M['paja_h']))
def gallinero(ponedoras=True, claro=lambda x, y: False):
    """Por dentro: tablas, ventana con malla, nidos con huevos, palos para dormir, pacas y paja en el piso. La camara esta del lado abierto."""
    M['paja_f'] = m_liso('paja_f', (.50, .33, .09), (.80, .60, .23), 60, .85); M['paja_h'] = liso('paja_h', (.80, .60, .24), .7); M['piso_g'] = m_liso('piso_g', (.17, .095, .045), (.30, .18, .085), 9, .95); M['huevo'] = liso('huevo', (.86, .66, .48), .45, .2); M['hueco_n'] = liso('hueco_n', (.10, .055, .028), .9)
    tb = [m_liso(f'tabla{i}', a, b, 8, .8) for i, (a, b) in enumerate((((.20, .105, .045), (.33, .19, .09)), ((.25, .14, .065), (.38, .23, .115)), ((.17, .088, .038), (.29, .165, .078))))]; PY = 1.80; R = random.Random(4); sin = []
    c = Campo(PY+.4, llano=6., patio=.01, relieve=.2); c.adornos(500, arboles=30, yuca=60, cerca=None); caja((0, -1.1, -.05), (7.5, 5.9, .1), M['piso_g'], bis=.01)
    vx0, vx1, vz0, vz1 = .30, 1.30, 1.18, 2.02
    for i in range(-15, 16):      # pared del fondo, con la ventana
        x = i*.165; dentro = vx0 < x < vx1
        for z0, z1 in (((0, vz0), (vz1, 3.0)) if dentro else ((0, 3.0),)): caja((x, PY+R.uniform(-.006, .006), (z0+z1)/2), (.158, .04, z1-z0), tb[R.randrange(3)], bis=.12)
    caja((0, PY+.045, .59), (5.2, .02, 1.17), M['hueco_n']); caja((0, PY+.045, 2.55), (5.2, .02, 1.0), M['hueco_n']); caja((-1.18, PY+.046, 1.5), (2.8, .02, 3), M['hueco_n']); caja((2.0, PY+.045, 1.5), (1.3, .02, 3), M['hueco_n'])
    for q, t in (((.80, PY-.03, vz0), (1.18, .12, .075)), ((.80, PY-.03, vz1), (1.18, .12, .075)), ((vx0-.02, PY-.03, 1.6), (.07, .10, .90)), ((vx1+.02, PY-.03, 1.6), (.07, .10, .90)), ((.80, PY-.02, 1.6), (.045, .06, .86))): caja(q, t, M['blanco'], bis=.1)
    ml = Malla()      # malla de gallinero
    for k in range(-10, 22):
        for g in (-1, 1):
            a = np.array([vx0+k*.085, PY+.01, vz0]); b = a+np.array([g*.50, 0, .84]); u = np.linspace(0, 1, 30)[:, None]; p = a+(b-a)*u; ok = (p[:, 0] > vx0) & (p[:, 0] < vx1)
            if ok.sum() > 3: tubo(ml, p[ok], .0022, 5)
    poner('malla', ml.a_mesh('malla', M['metal']))
    for g in (-1, 1):
        for i in range(24): o = caja((g*2.45, PY-.08-.165*i, 1.5), (.04, .158, 3.0), tb[R.randrange(3)], bis=.12); sin.append(o)
    for x in (-1.72, 1.72): caja((x, PY-.09, 1.5), (.13, .13, 3.0), tb[0], bis=.1); o = barra((x, PY-.09, 2.05), (x*.72, PY-.09, 2.62), .045, tb[0]); sin.append(o)
    caja((0, PY-.09, 2.68), (5.0, .15, .15), tb[0], bis=.1); caja((0, PY-.06, .62), (5.0, .06, .10), tb[1], bis=.1)
    for j in range(3): sin.append(caja((0, PY-.55-.6*j, 2.78), (5.0, .10, .13), tb[0], bis=.1))
    # nidos a la izquierda
    NX, NZ, w = -.92, .86, .40
    for i in range(3): x = NX+(i-1)*w; caja((x, PY-.13, NZ+.20), (w-.03, .10, .36), M['hueco_n'], bis=.02); pajas([(x+R.uniform(-.17, .17), PY-.36+R.uniform(-.07, .16), NZ+.045+R.uniform(0, .05)) for _ in range(150)], .10, .35); n = bolita('cama', (.175, .17, .055), M['paja_f'], 4); n.location = (x, PY-.32, NZ+.02)
    for i in range(4): caja((NX+(i-1.5)*w, PY-.28, NZ+.19), (.028, .40, .42), tb[1], bis=.1)
    caja((NX, PY-.28, NZ-.015), (3*w+.03, .42, .03), tb[1], bis=.1); caja((NX, PY-.49, NZ+.03), (3*w+.03, .025, .09), tb[2], bis=.1); o = caja((NX, PY-.27, NZ+.42), (3*w+.10, .52, .03), tb[0], bis=.1); o.rotation_euler[0] = .18
    for x, y, z in ((NX+.35, -.41, .085), (NX+.43, -.39, .085), (NX+.39, -.35, .095)): h = bolita('huevo', (.026, .026, .034), M['huevo'], 3); h.location = (x, PY+y, NZ+z); h.rotation_euler = (.9, R.uniform(-1, 1), 0)
    if ponedoras: g = Gallina(M, BLANCA); g.posar(T3(NX, PY-.27, NZ-.09) @ Matrix.Rotation(.25, 4, 'Z') @ Matrix.Scale(.82, 4), 0., .10, .2); h = Gallina(M, NEGRA); h.posar(T3(NX-w, PY-.27, NZ-.09) @ Matrix.Rotation(-.3, 4, 'Z') @ Matrix.Scale(.80, 4), 0., .05, -.2)
    # palos para dormir y pacas a la derecha
    for j in range(3): barra((1.36, PY-.20-.20*j, .98-.27*j), (2.35, PY-.20-.20*j, .98-.27*j), .022, M['mango'])
    fardo(.80, PY-.36, 0, .06); fardo(.92, PY-.36, .43, -.10, .92); fardo(-1.95, .80, 0, 1.3); fardo(1.95, .55, 0, -1.2)
    fl = torno('farol', [(0, 0), (.055, 0), (.055, .03), (.045, .035), (.045, .13), (.055, .135), (.03, .18), (0, .185)], M['metal']); fl.location = (-.18, PY-.13, 1.72); v = torno('luzf', [(.047, .037), (.047, .128)], llama_m('luzf', (1., .62, .20), 1.6)); v.location = fl.location; barra((-.18, PY-.13, 1.90), (-.18, PY-.13, 2.05), .005, M['metal']); barra((-.18, PY, 2.05), (-.18, PY-.15, 2.05), .010, M['metal'])
    pajas([(x, y, .004) for x, y in ((R.uniform(-2.4, 2.4), R.uniform(-2.2, 1.7)) for _ in range(9000)) if not claro(x, y)], .062, .03); pajas([(x, y, .010+.015*R.random()) for x, y in ((R.uniform(-2.4, 2.4), 1.72-1.0*R.random()**2) for _ in range(4500))], .075, .12)
    for o in sin: o.visible_shadow = False
ROJA, BLANCA, NEGRA, DORADA = (.50, .15, .03), (.80, .72, .58), (.085, .050, .040), (.68, .40, .11)
