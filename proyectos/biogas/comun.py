"""Escenario del video de biogas: terreno, tanque con tapa flotante, cocina y objetos."""
import os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from personajes3d import *
FPS = 24; sc = bpy.context.scene; rg = random.Random(5); M = m_comunes()
M.update(tierra=m_tierra(True), pasto=m_liso('pasto', (.07, .17, .022), (.19, .30, .05), 3, .7), madera=m_liso('madera', (.20, .11, .05), (.36, .22, .11), 9, .8), piedra=m_liso('piedra', (.20, .18, .16), (.45, .41, .36), 14, .75), tallo=m_liso('tallo', (.10, .20, .045), (.23, .33, .10), 40), pec=m_liso('pec', (.36, .045, .03), (.42, .16, .05), 30), hoja=m_hoja(False),
         caca=m_liso('caca', (.070, .040, .014), (.135, .080, .028), 16, .42), mezcla=m_liso('mezcla', (.105, .070, .022), (.16, .11, .035), 7, .30), metal=liso('metal', (.52, .55, .58), .28), balde=liso('balde', (.03, .20, .52), .32, .3), mango=m_liso('mango', (.42, .25, .11), (.60, .39, .19), 20, .6), pared=m_liso('pared', (.74, .66, .50), (.84, .76, .60), 8, .9), teja=m_liso('teja', (.46, .11, .045), (.62, .19, .08), 9, .8),
         tapa=m_liso('tapa', (.62, .075, .028), (.72, .11, .04), 5, .38), cemento=m_liso('cemento', (.40, .38, .35), (.54, .52, .48), 18, .9), agua=liso('agua', (.10, .42, .62), .08, 1.), manguera=liso('manguera', (.88, .56, .03), .35, .3), negro=liso('negro', (.025, .025, .028), .3, .4), blanco=liso('blanco', (.86, .86, .82), .5), rojo=liso('rojo', (.68, .03, .03), .4), amarillo=liso('amarillo', (.86, .56, .03), .4), verde=liso('verde', (.05, .42, .06), .4), muro=m_liso('muro', (.30, .55, .52), (.35, .61, .57), 4, .9), piso=m_liso('piso', (.38, .20, .10), (.48, .27, .14), 6, .7), olla=liso('olla', (.70, .72, .74), .22, .5), espuma=liso('espuma', (.90, .93, .95), .35, .6), fosforo=liso('fosforo', (.70, .52, .30), .7))
for k in ('metal', 'olla'): M[k].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .9
def m_trans(nombre, c, alfa, luz=0.):
    m, nt, b = mat(nombre); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .15; b.inputs['Alpha'].default_value = alfa
    if luz: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = luz
    return m
M['burbuja'] = m_trans('burbuja', (.80, .95, .62), .62, .35); M['gas'] = m_trans('gas', (.72, .95, .50), .30, .35); M['jabon'] = m_trans('jabon', (.80, .92, 1.), .35, .15); M['humo'] = m_trans('humo', (.86, .90, .84), .30, .25)
def llama_m(n, c, f): m, e = m_luz(n, c); e.inputs[1].default_value = f; return m
M['azul'] = llama_m('azul', (.01, .10, .95), 1.0); M['azul2'] = llama_m('azul2', (.12, .50, 1.), 1.1); M['fuego'] = llama_m('fuego', (1., .16, .005), 1.0); M['fuego2'] = llama_m('fuego2', (1., .52, .03), 1.15)

def cl(t, *ks):
    T_ = np.array([k[0] for k in ks], float); Y_ = np.array([np.atleast_1d(k[1]) for k in ks], float); i = int(np.clip(np.searchsorted(T_, t, 'right')-1, 0, len(T_)-2)); h = T_[i+1]-T_[i]; u = float(np.clip((t-T_[i])/h, 0, 1))
    def pend(j):
        if j in (0, len(T_)-1): return Y_[0]*0
        a, b = (Y_[j]-Y_[j-1])/(T_[j]-T_[j-1]), (Y_[j+1]-Y_[j])/(T_[j+1]-T_[j]); return np.where(a*b > 0, 2*a*b/(a+b+1e-12), 0)
    r = (2*u**3-3*u**2+1)*Y_[i]+(u**3-2*u**2+u)*h*pend(i)+(-2*u**3+3*u**2)*Y_[i+1]+(u**3-u**2)*h*pend(i+1); return r if len(r) > 1 else float(r[0])
sv = lambda x, a, b: float(suave(x, a, b))
parp = lambda t, *cs: max([math.exp(-((t-c)/.06)**2) for c in cs])
T3 = lambda x, y, z: Matrix.Translation((x, y, z))

# ---------- formas ----------
def barra(p, q, r, ma, r2=None, n=12, nombre='b'):
    m = Malla(); u = np.linspace(0, 1, 6)[:, None]; tubo(m, np.array(p)*(1-u)+np.array(q)*u, np.linspace(r, r2 or r, 6), n); o = poner(nombre, m.a_mesh(nombre, ma)); return o
def caja(c, t, ma, giro=0, bis=.14):
    me = bpy.data.meshes.new('k'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for q in bm.verts: q.co = Vector([a*b for a, b in zip(q.co, t)])
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(t)*bis, segments=2, affect='EDGES'); bm.to_mesh(me); bm.free(); me.materials.append(ma); o = poner('k', me); o.location = c; o.rotation_euler[2] = giro; return o
def giro(nombre, perfil, ma, a0=0., a1=2*math.pi, n=72):      # solido: perfil cerrado (r, z) girado de a0 a a1; con caras de corte si no da la vuelta
    ent = abs(a1-a0-2*math.pi) < 1e-6; me = bpy.data.meshes.new(nombre); bm = bmesh.new(); an = np.linspace(a0, a1, n, endpoint=not ent); F = [[bm.verts.new((max(r, 1e-4)*math.cos(a), max(r, 1e-4)*math.sin(a), z)) for r, z in perfil] for a in an]; k = len(perfil)
    for i in range(n if ent else n-1):
        A_, B_ = F[i], F[(i+1) % n]
        for j in range(k): f = bm.faces.new((A_[j], B_[j], B_[(j+1) % k], A_[(j+1) % k])); f.smooth = True
    if not ent: bm.faces.new(F[0]); bm.faces.new(F[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(ma); o = poner(nombre, me); m = o.modifiers.new('e', 'EDGE_SPLIT'); m.split_angle = math.radians(40); return o
class Tubo:      # manguera o chorro que cambia en cada cuadro
    def __init__(s, nombre, ma, n=12): s.ma, s.n, s.no = ma, n, nombre; s.o = poner(nombre, bpy.data.meshes.new(nombre))
    def pon(s, P, r):
        m = Malla(); tubo(m, P, r, s.n); q = s.o.data; s.o.data = m.a_mesh(s.no, s.ma); bpy.data.meshes.remove(q)
def bez(*P, n=40):
    P = [np.array(p, float) for p in P]; u = np.linspace(0, 1, n)[:, None]; k = len(P)-1; return sum(math.comb(k, i)*(1-u)**(k-i)*u**i*P[i] for i in range(k+1))
def crom(P, n=60):      # curva suave por los puntos
    P = np.array(P, float); q = np.linspace(0, len(P)-1, n); return np.array([cl(x, *[(i, p) for i, p in enumerate(P)]) for x in q])
def plasta(nombre, r, pisos, sem):
    f = [S('m', (.012*math.sin(k*2+sem), .012*math.cos(k*2+sem), r*(.16+.27*k)), (r*(1-.27*k), r*(.94-.27*k), r*.24)) for k in range(pisos)]
    return Pieza(nombre, f, M['caca'], r*.06, r*.055, lambda P, d: d-r*.030*np.sin(9*np.arctan2(P[:, 1], P[:, 0])+P[:, 2]*40/r*.1+sem)*np.clip(np.hypot(P[:, 0], P[:, 1])/r, 0, 1)).o
class Balde:
    PF = [(.0, .012), (.105, .012), (.108, .0), (.118, .004), (.150, .285), (.162, .287), (.162, .302), (.146, .304), (.140, .285), (.112, .03), (.0, .026)]
    def __init__(s, ma, dentro=None):
        s.o = torno('balde', s.PF, ma); s.l = torno('liq', [(.0, .0), (.07, .003), (1., .0)], dentro) if dentro else None; a = Malla(); a_ = np.linspace(0, math.pi, 24); tubo(a, np.stack([.158*np.cos(a_), -.10*np.sin(a_), .285-.115*np.sin(a_)], 1), .005, 8); s.a = poner('asa', a.a_mesh('asa', M['metal']))
    def pon(s, W, nivel=.22, incl=0.):      # incl: cuanto se inclino el balde (el liquido queda horizontal)
        s.o.matrix_world = s.a.matrix_world = W
        if s.l: r = .112+.030*nivel/.285; s.l.hide_render = nivel < .02; s.l.matrix_world = W @ T3(0, 0, nivel) @ Matrix.Rotation(max(min(-incl*.45, .5), -.5), 4, 'X') @ Matrix.Diagonal((r, r*1.0, 1, 1))
class Fuego:      # corona de llamas
    def __init__(s, r, n, alto, m1, m2, ancho=.014):
        s.r, s.n, s.h = r, n, alto; pf = [(.0, 0), (.6, .05), (1., .25), (.72, .60), (.0, 1.)]; s.a = [torno('ll', pf, m1, 12) for _ in range(n)]; s.b = [torno('ll2', pf, m2, 12) for _ in range(n)]; s.w = ancho
    def pon(s, W, t, k=1.):
        for i in range(s.n):
            a = i/s.n*2*math.pi; h = s.h*k*(1+.16*math.sin(t*23+i*2.4)+.10*math.sin(t*37+i*5.1)); P = W @ T3(s.r*math.cos(a), s.r*math.sin(a), 0) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(.30*min(s.r*12, 1), 4, 'Y')
            for o, f in ((s.a[i], 1.), (s.b[i], .55)): o.hide_render = k < .03; o.matrix_world = P @ Matrix.Diagonal((s.w*f*(.5+.5*k), s.w*f*(.5+.5*k), max(h*f, 1e-4), 1))
class Bicho:      # bacteria de caricatura
    def __init__(s, col, r=.055, i=0):
        s.r = r; s.i = i; c = liso('bicho', col, .4, .4); s.pz = Pieza('bicho', [C('m', (-r*.7, 0, 0), (r*.7, 0, 0), r*.92, r*.92)]+[C('m', (r*1.35*math.cos(a)*1.15, 0, r*.8*math.sin(a)), (r*1.75*math.cos(a)*1.15, 0, r*1.35*math.sin(a)), r*.11, r*.08) for a in np.linspace(.35, 2*math.pi+.35, 9)[:-1]], c, r*.25, r*.09); s.o = s.pz.o
        s.ojos = [Ojo((x*r*.42, -r*.78, r*.34), r*.30, dict(M, iris=M['pupila'], parpado=c), x*.1, .62) for x in (-1, 1)]; s.b = bolita('bb', (r*.34, r*.16, r*.24), M['oscuro'], 3); s.d = bolita('bd', (r*.22, r*.06, r*.05), M['blanco_ojo'], 2)
    def pon(s, x, y, z, t):
        g = .16*math.sin(t*3.1+s.i*1.7); W = T3(x+.010*math.sin(t*2.3+s.i), y, z+.010*math.sin(t*3.7+s.i*2)) @ Matrix.Rotation(g, 4, 'Y'); s.o.matrix_world = W; m = .5+.5*math.sin(t*13+s.i*2)
        for o in s.ojos: o.posar(W, (.25*math.sin(t*1.6+s.i), -.1), parp((t+s.i*.37) % 2.1, 1.), 0)
        s.b.matrix_world = W @ T3(0, -s.r*.84, -s.r*.22) @ Matrix.Diagonal((1, 1, .35+.95*m, 1)); s.d.matrix_world = W @ T3(0, -s.r*.98, -s.r*(.18-.16*m)); s.d.hide_render = m < .25

# ---------- campo ----------
class Campo:
    def __init__(s, yc, hx=2.6, llano=1.0, patio=1., hueco=None, prof=1.75, relieve=1.):
        s.yc, s.ll, s.pa, s.rel = yc, llano, patio, relieve; m = Malla(); nx = int(330*hx/2.6); nz = int(105*prof/1.75); X = np.linspace(-hx, hx, nx); Z = np.linspace(0, prof, nz); v, d = [], []
        for h in Z:
            for x in X: e = min(h/.03, 1); v.append((x, yc+s.bulto(x, h)*e-.02*e+.035*(1-e), s.zs(x, yc+.035*(1-e))-h)); d.append((-h, 0, 0))
        v = np.array(v); f = rejilla(nz, nx)[:, ::-1]
        if hueco: f = f[~np.array([hueco(*p) for p in v[f].mean(1)])]
        m.mas(v, f, d); Y = np.r_[np.linspace(yc+.035, 2.6, 170), 2.6+88*np.linspace(.02, 1, 60)**2]; v, d = [], []
        for y in Y:
            for u in np.linspace(-1, 1, nx): x = u*(hx+max(y-1.5, 0)*.9); v.append((x, y, s.zs(x, y))); d.append((.0, s.patio(x, y) if y < 4 else 1, 0))
        v = np.array(v); f = rejilla(len(Y), nx)[:, ::-1]
        if hueco: f = f[~np.array([hueco(p[0], p[1], 0) for p in v[f].mean(1)])]
        m.mas(v, f, d); poner('tierra', m.a_mesh('tierra', M['tierra'])); s.hx = hx; s.hueco = hueco
    def bulto(s, x, h): return s.rel*(.10*fr((x, 1.3, h), 1.6, 5)+.03*abs(fr((x, 7, h), 11, 4)))
    def patio(s, x, y): return float(suave(math.hypot(x/(1.25*s.pa), (y-.25)/(.95*s.pa))+.16*fr((x, y, 4), 2.1, 3), .75, 1.05))
    def zs(s, x, y): return .035*fr((x, y, 0), .9, 3)*float(suave(math.hypot(x, y-.3), s.ll, s.ll+1.6))+.010*fr((x, y, 3), 7, 3)*(1-.5*s.patio(x, y))+.9*float(suave(y, 5, 26))*2.6+.05*max(y-26, 0)
    def adornos(s, matas=3600, arboles=46, yuca=70, cerca=3.15, libre=lambda x, y: False):
        ic = bpy.data.meshes.new('copa'); bm = bmesh.new()
        for _ in range(9):
            r0 = bmesh.ops.create_icosphere(bm, subdivisions=5, radius=rg.uniform(1.1, 2.))['verts']; c = Vector((rg.uniform(-2, 2), rg.uniform(-1.4, 1.4), rg.uniform(2.6, 5)))
            for q in r0: q.co = q.co*(1+.30*noise.noise(q.co*1.7+c)+.22*noise.noise(q.co*5+c)+.16*noise.noise(q.co*13+c))+c
        bm.to_mesh(ic); bm.free(); ic.shade_smooth(); ic.materials.append(m_liso('copa', (.030, .085, .022), (.10, .19, .045), 6, .8))
        for _ in range(arboles): y = rg.uniform(20, 58); x = rg.uniform(-.5, .5)*y; o = poner('arbol', ic); o.location = (x, y, s.zs(x, y)-.3); o.scale = (rg.uniform(.4, .8),)*3; o.rotation_euler[2] = rg.uniform(0, 6)
        var = []; mz = globals().get('CULTIVO') == 'maiz'
        for k in range(3):
            a, p, h = Malla(), Malla(), Malla()
            for j in range(2 if not mz else 3):
                if mz: maiz(a, p, h, (.26*(j-1), .10*math.sin(j*2+k), 0), 1.30+.12*((k+j) % 3), 80+k*3+j); continue
                planta(a, p, h, (0, 0, 0), .75+.12*k, 1., 80+k*3+j, 18, .21, r0=.014, inc=(.3*(1-2*j), .1))
            var.append((a.a_mesh('vt', M['tallo']), p.a_mesh('vp', M['espiga' if mz else 'pec']), h.a_mesh('vh', M['hoja'])))
        for _ in range(yuca):
            y = rg.uniform(3.7, 9); x = rg.uniform(-1, 1)*(1.0+.40*y); e = rg.uniform(.8, 1.35); r = rg.uniform(0, 6.28); v = var[rg.randrange(3)]
            if libre(x, y): continue
            for me in v: o = poner('mata', me); o.location = (x, y, s.zs(x, y)); o.scale = (e,)*3; o.rotation_euler = (0, 0, r)
        tm = Malla()
        for _ in range(18):
            a = rg.uniform(0, 6.28); L = rg.uniform(.05, .13); s_ = np.linspace(0, 1, 5); w = .0034*(1-s_)+.0003
            c = np.stack([np.cos(a)*L*.5*s_**2, np.sin(a)*L*.5*s_**2, L*s_], 1)+np.array([rg.uniform(-.02, .02), rg.uniform(-.02, .02), 0]); pe = np.array([-math.sin(a), math.cos(a), 0]); tm.mas(np.stack([c-pe*w[:, None], c+pe*w[:, None]], 1).reshape(-1, 3), rejilla(5, 2), np.zeros((10, 3)))
        mata = tm.a_mesh('mata', M['pasto']); pi = bpy.data.meshes.new('pi'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
        for q in bm.verts: q.co *= 1+.40*noise.noise(q.co*1.3)+.06*noise.noise(q.co*6)
        bm.to_mesh(pi); bm.free(); pi.shade_smooth(); pi.materials.append(M['piedra']); k = 0
        while k < matas:
            x = rg.uniform(-s.hx-.1, s.hx+.1); y = s.yc+.03+4.4*rg.random()**1.25
            if s.patio(x, y) < rg.uniform(.35, .9) or libre(x, y): k += .2; continue
            o = poner('m', mata); o.scale = (rg.uniform(.6, 1.2),)*3; o.location = (x, y, s.zs(x, y)); o.rotation_euler[2] = rg.uniform(0, 6); k += 1
        for _ in range(int(120*s.hx/2.6)):
            x = rg.uniform(-s.hx+1, s.hx-1); h = rg.uniform(.08, 1.5); e = rg.uniform(.008, .034)
            if s.hueco and any(s.hueco(x+q, s.yc, -h+w) for q in (-.05, .05) for w in (-.05, .05)): continue
            o = poner('p', pi); o.scale = (e*1.3, e*.7, e); o.location = (x, s.yc+s.bulto(x, h)-.02, s.zs(x, s.yc)-h); o.rotation_euler = (0, rg.uniform(-.6, .6), 0)
        if cerca:
            for x in np.arange(-5.1, 5.2, .85): caja((x, cerca, .52), (.10, .10, 1.12), M['madera'], rg.uniform(-.1, .1))
            for z in (.40, .84): caja((0, cerca-.07, z), (10.4, .035, .11), M['madera'])
    def casa(s, x, y):
        z = s.zs(x, y); caja((x, y, z+1.2), (3.6, 2.6, 2.4), M['pared'], bis=.02); caja((x-.7, y-1.32, z+.95), (.98, .05, 2.04), M['blanco'], bis=.1); caja((x-.7, y-1.34, z+.92), (.8, .06, 1.9), M['madera'], bis=.1); b = bolita('perilla', .04, M['amarillo'], 3); b.location = (x-.42, y-1.39, z+.95)
        caja((x+.8, y-1.32, z+1.4), (.98, .06, .92), M['blanco'], bis=.1); caja((x+.8, y-1.35, z+1.4), (.80, .04, .74), M['negro'], bis=.1)
        for g in (-1, 1): caja((x+.8+g*.66, y-1.35, z+1.4), (.34, .05, .92), M['verde'], bis=.1)
        caja((x+.8, y-1.40, z+.88), (1.1, .2, .06), M['madera'])
        for s_ in (-1, 1): o = caja((x, y+s_*.82, z+2.85), (4.2, 1.95, .12), M['teja']); o.rotation_euler = (s_*-.55, 0, 0)

# ---------- tanque ----------
RT, RM, ZT, ZF = .62, .74, .26, -1.36      # radio interior y exterior, borde, fondo
RD, HD_ = .565, .84                        # tapa
NIV = .06                                  # nivel de la mezcla
class Tanque:
    """z de la tapa: 0 = abajo (vacia), 1 = arriba (llena). corte: solo la mitad de atras."""
    def __init__(s, corte):
        a = (0., math.pi) if corte else (0., 2*math.pi); s.corte = corte
        s.muro = giro('muro_t', [(0, ZF-.12), (RM, ZF-.12), (RM, ZT), (RT, ZT), (RT, ZF), (0, ZF)], M['cemento'], *a)
        for z in ((ZT+.005,) if corte else (ZT+.005, .02)): giro('aro', [(RT-.012, z-.03), (RM+.02, z-.03), (RM+.02, z+.02), (RT-.012, z+.02)], M['cemento'], *a)
        s.liq = giro('liq', [(0, ZF+.002), (RT-.004, ZF+.002), (RT-.004, NIV), (0, NIV)], M['mezcla'], *a)
        e = .022; s.tapa = giro('tapa', [(0, HD_+.05), (RD, HD_), (RD, 0), (RD-e, 0), (RD-e, HD_-e), (0, HD_+.05-e)], M['tapa'], *a)
        s.ani = [giro('ani', [(RD-.002, z-.018), (RD+.014, z-.018), (RD+.014, z+.018), (RD-.002, z+.018)], M['tapa'], *a) for z in (HD_-.03, HD_*.5)]
        s.tubo = barra((0, .02, HD_+.03), (0, .02, HD_+.17), .022, M['metal']); s.codo = barra((-.03, .02, HD_+.17), (.12, .02, HD_+.17), .024, M['metal']); s.llave = barra((.05, .02, HD_+.19), (.05, .02, HD_+.235), .009, M['metal']); s.pal = caja((0, 0, 0), (.13, .022, .014), M['rojo'])
        for x in (-1, 1): caja((x*.90, .20, .62), (.075, .075, 2.0), M['metal'], bis=.1); caja((x*.735, .20, .36), (.30, .035, .035), M['metal'])
        caja((0, .20, 1.64), (1.88, .075, .075), M['metal'], bis=.1); s.guias = [caja((0, 0, 0), (.30, .03, .03), M['metal']) for _ in (0, 1)]
        if corte: s.gas = giro('gas', [(0, 0), (RD-e-.003, 0), (RD-e-.003, 1), (0, 1)], M['gas'], *a)
        s.man = Tubo('manguera', M['manguera'])
    def altura(s, k): return -.62+.60*k      # z del borde de abajo de la tapa
    def pon(s, k, abre=1., fin=(.90, .16, 1.30), t=0., tamb=0.):
        z = s.altura(k); W = T3(0, 0, z) @ Matrix.Rotation(tamb, 4, 'Y')
        for o in [s.tapa, s.tubo, s.codo, s.llave]+s.ani: o.matrix_world = W
        s.pal.matrix_world = W @ T3(.05, .02, HD_+.24) @ Matrix.Rotation(math.pi/2*(1-abre), 4, 'Z')
        for x, o in zip((-1, 1), s.guias): o.matrix_world = W @ T3(x*.72, .20, HD_-.04)
        if s.corte: s.gas.matrix_world = T3(0, .004, NIV) @ Matrix.Diagonal((1, 1, max(z+HD_-.03-NIV, .005), 1))
        a = W @ Vector((.12, .02, HD_+.17)); s.cima = z+HD_; P = bez(a, a+Vector((.30, 0, .04)), (fin[0]-.10, fin[1], max(fin[2]+.35, a.z)), fin); return P
def entrada(corte, x=-1.28, y=.0):
    """Caja de mezcla y tubo hasta el fondo. Devuelve la linea del tubo."""
    yy = .27 if corte else y; caja((x, yy, .235), (.56, .52, .47), M['cemento'], bis=.03) if 0 else None
    for c, t in (((0, .245, .25), (.58, .05, .50)), ((-.265, 0, .25), (.05, .50, .50)), ((.265, 0, .25), (.05, .50, .50)), ((0, 0, .06), (.55, .52, .10)), ((0, -.245, .25), (.58, .05, .50))): caja((x+c[0], yy+c[1], c[2]), t, M['cemento'], bis=.08)
    return np.array([[x+.0, .03, .10], [x+.02, .03, -.10], [x+.10, .03, -.32], [-.86, .03, -.80], [-.64, .03, -1.08], [-.50, .03, -1.20]])
def medio_tubo(P, r, ma, e=.014):      # canal: mitad de atras de un tubo
    P = crom(P, 60); T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); B = V3(0, 1, 0); N_ = np.cross(T_, B); m = Malla(); an = np.linspace(0, math.pi, 17)
    for rr, g in ((r, 1), (r+e, -1)): v = P[:, None]+rr*(np.cos(an)[None, :, None]*N_[:, None]+np.sin(an)[None, :, None]*B); f = rejilla(60, 17); m.mas(v.reshape(-1, 3), f[:, ::g], np.zeros((60*17, 3)))
    for an_ in (0, math.pi): v = np.stack([P+math.cos(an_)*r*N_, P+math.cos(an_)*(r+e)*N_], 1).reshape(-1, 3); m.mas(v, rejilla(60, 2), np.zeros((120, 3)))
    return poner('canal', m.a_mesh('canal', ma))

# ---------- cocina ----------
class Cocina:
    HM = .80      # alto del meson
    def __init__(s, solo_estufa=False):
        h = s.HM; caja((0, 1.0, -.05), (6, 4.4, .1), M['piso'], bis=.02)
        for c, t in (((-1.75, 1.75, 1.4), (3.1, .12, 2.9)), ((2.35, 1.75, 1.4), (2.6, .12, 2.9)), ((.42, 1.752, .55), (1.27, .11, 1.1)), ((.42, 1.752, 2.55), (1.27, .11, .7))): caja(c, t, M['muro'], bis=.02)
        for c, t in (((.42, 1.70, 1.09), (1.10, .16, .06)), ((.42, 1.70, 2.21), (1.10, .14, .06)), ((-.16, 1.70, 1.65), (.06, .14, 1.10)), ((1.00, 1.70, 1.65), (.06, .14, 1.10))): caja(c, t, M['blanco'], bis=.1)
        s.hojas = [caja((0, 0, 0), (.55, .04, 1.06), M['madera'], bis=.1) for _ in (0, 1)]; s.lis = [caja((0, 0, 0), (.45, .05, .05), M['amarillo']) for _ in range(4)]
        caja((-1.05, 1.62, 1.72), (.95, .20, .05), M['madera'])
        for i, x in enumerate((-1.36, -1.14, -.92, -.72)): o = torno('frasco', [(0, 0), (.06, 0), (.068, .02), (.068, .14), (.045, .17), (.045, .20), (0, .20)], [M['rojo'], M['amarillo'], M['verde'], M['blanco']][i]); o.location = (x, 1.60, 1.745)
        caja((0, 0, h-.03), (2.6, .66, .06), M['madera'], bis=.1); caja((0, .03, (h-.06)/2), (2.5, .56, h-.06), M['pared'], bis=.02)
        for x in (-.82, 0, .82): caja((x, -.255, .37), (.72, .03, .60), M['madera'], bis=.1); b = bolita('p', .022, M['amarillo'], 3); b.location = (x+.26, -.285, .56)
        caja((0, .0, h+.045), (.86, .46, .09), M['negro'], bis=.1); caja((0, .0, h+.093), (.82, .42, .008), M['metal']); s.xq = (-.20, .20)
        for x in s.xq:
            o = torno('quem', [(0, .0), (.055, 0), (.055, .022), (.040, .034), (0, .036)], M['negro']); o.location = (x, 0, h+.095)
            for a in range(4): q = caja((x+.085*math.cos(a*math.pi/2+.78), .085*math.sin(a*math.pi/2+.78), h+.125), (.10, .012, .05), M['negro'], a*math.pi/2+.78)
        for x in (-.30, -.10, .10, .30): o = torno('per', [(0, 0), (.022, 0), (.020, .02), (0, .022)], M['metal'], 24); o.matrix_world = T3(x, -.23, h+.045) @ Matrix.Rotation(math.pi/2, 4, 'X')
        s.fu = [Fuego(.056, 14, .060, M['azul'], M['azul2'], .0125) for _ in s.xq]
        P = crom([(1.35, .20, h+.02), (.95, .20, h+.03), (.72, .16, h+.05), (.44, .08, h+.05)], 40); s.m = Tubo('mang', M['manguera']); s.m.pon(P, .014); barra((.66, .145, h+.052), (.80, .175, h+.045), .022, M['metal']); barra((.73, .16, h+.05), (.73, .16, h+.10), .012, M['metal']); s.ll = caja((0, 0, 0), (.13, .024, .016), M['rojo'])
        s.olla = torno('olla', [(0, 0), (.125, 0), (.135, .012), (.138, .17), (.146, .176), (.146, .184), (.130, .182), (.128, .016), (0, .014)], M['olla']); s.sopa = torno('sopa', [(0, 0), (.129, 0)], liso('sopa', (.72, .30, .05), .25, .4)); s.asas = [caja((0, 0, 0), (.05, .07, .016), M['negro']) for _ in (0, 1)]
        s.trz = [bolita('trz', r, m, 3) for r, m in ((.020, M['verde']), (.024, M['amarillo']), (.022, M['rojo']), (.018, M['verde']), (.022, M['amarillo']))]; s.vap = [bolita('vap', 1, M['humo'], 3) for _ in range(9)]
    def pon(s, t, llama=(1, 0), ventana=1., abre=1., olla=True, vapor=1.):
        h = s.HM
        for f, x, k in zip(s.fu, s.xq, llama): f.pon(T3(x, 0, h+.120), t, k)
        s.ll.matrix_world = T3(.73, .16, h+.105) @ Matrix.Rotation(math.pi/2*(1-abre)-.1, 4, 'Z')
        for g, o in zip((-1, 1), s.hojas): W = T3(.42+g*.55, 1.62, 1.65) @ Matrix.Rotation(-g*1.95*ventana, 4, 'Z'); o.matrix_world = W @ T3(-g*.275, 0, 0); i = 0 if g < 0 else 2; s.lis[i].matrix_world = W @ T3(-g*.275, -.02, .36); s.lis[i+1].matrix_world = W @ T3(-g*.275, -.02, -.36)
        z = h+.152; x = s.xq[0]; s.co = V3(x, 0, z)
        for o in [s.olla, s.sopa]+s.asas+s.trz+s.vap: o.hide_render = not olla
        s.olla.location = (x, 0, z); s.sopa.location = (x, 0, z+.145)
        for g, o in zip((-1, 1), s.asas): o.location = (x+g*.165, 0, z+.15)
        for i, o in enumerate(s.trz): a = i*1.26+t*1.5; o.location = (x+.075*math.cos(a), .075*math.sin(a), z+.148+.004*math.sin(t*9+i*2))
        for i, o in enumerate(s.vap): u = (t*.55+i/9) % 1; o.hide_render = not olla or vapor < .1; e = (.018+.055*u)*min(u*6, 1)*(1-u)**.5; o.scale = (max(e, .001),)*3; o.location = (x+.05*math.sin(i*2.1+t*1.3)+.03*math.sin(u*7+i), .04*math.cos(i*1.7), z+.17+.50*u)

# ---------- actores ----------
def actuar(p, x, y, z=0., g=0., esc=1., cab=1., cad=(0, 0, 0), tor=(0, 0, 0), cabeza=(0, 0, 0), manos=None, mundo=True, pies=((.12, 0, 0), (-.12, 0, 0)), **k):
    """Persona parada en (x, y, z), girada g. manos: [(punto, eje)] D, I en el mundo; None = brazo colgando."""
    R = T3(x, y, z) @ Matrix.Rotation(g, 4, 'Z') @ Matrix.Scale(esc, 4); Ri = R.inverted(); ma = []
    for i, d in enumerate((1, -1)):
        m = manos[i] if manos else None
        if m is None: ma.append((Vector((d*.285+cad[0], -.05+cad[1], .57+cad[2])), Vector((0, -1, .1))))
        elif mundo: ma.append((Ri @ Vector(m[0]), Ri.to_3x3() @ Vector(m[1])))
        else: ma.append((Vector(m[0]), Vector(m[1])))
    kw = {} if isinstance(p, Campesino) and not isinstance(p, Persona) else {}
    return p.posar((cad[0], cad[1], .735+cad[2]), 0, tor, cabeza, [Vector(q) for q in pies], ma, raiz=R, cabezon=cab, **k, **kw)

# ---------- camara y render ----------
cd = bpy.data.cameras.new('cam'); cam = poner('cam', cd); cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.lens = 48; cd.dof.use_dof = True
def camara(cx, cy, cz, alto, an=0., el=7., fs=1.6, foco=0.):
    mi = Vector((cx, cy, cz)); an, el = math.radians(an), math.radians(el); d = alto*2; cam.location = mi+Vector((math.sin(an)*math.cos(el), -math.cos(an)*math.cos(el), math.sin(el)))*d; cam.rotation_euler = (mi-cam.location).to_track_quat('-Z', 'Y').to_euler(); cd.dof.focus_distance = d+foco; cd.dof.aperture_fstop = fs
def preparar(muestras, escala, tarde=False):
    cielo(.80, 3.6, (-1.0, -.75, .62)) if tarde else cielo(); sl = bpy.data.objects['sol'].data
    if tarde: sl.color = (1, .70, .40)
    rl = bpy.data.lights.new('relleno', 'SUN'); rl.energy = .9; rl.angle = .5; rl.color = (1, .95, .88); rl.use_shadow = False; poner('relleno', rl).rotation_euler = (math.radians(78), 0, math.radians(-8))
    ruta = f"{AQUI}/salida/cielo{'_t' if tarde else ''}.exr"; os.makedirs(AQUI+'/salida', exist_ok=True)
    if not os.path.exists(ruta):
        c0 = bpy.data.cameras.new('pan'); c0.type = 'PANO'; c0.panorama_type = 'EQUIRECTANGULAR'; po = poner('pan', c0); po.rotation_euler = (math.pi/2, 0, -math.pi/2); sc.camera = po; oc = [o for o in sc.collection.objects if o.type != 'CAMERA' and not o.hide_render]
        for o in oc: o.hide_render = True
        sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 3072, 1536; sc.render.image_settings.file_format = 'OPEN_EXR'; tmp = ruta[:-4]+f'_{os.getpid()}.exr'; sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); os.replace(tmp, ruta); bpy.data.objects.remove(po)
        for o in oc: o.hide_render = False
    nt = sc.world.node_tree; bg = [n for n in nt.nodes if n.type == 'BACKGROUND'][0]; im = nt.nodes.new('ShaderNodeTexEnvironment'); im.image = bpy.data.images.load(ruta); sal = im.outputs[0]
    if tarde: sal = mezcla(nt, 1., sal, (1.15, .86, .66), 'MULTIPLY')
    nt.links.new(sal, bg.inputs[0]); bg.inputs[1].default_value = 1.; sc.world.cycles.sampling_method = 'NONE'
    sc.camera = cam; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = muestras; c.use_adaptive_sampling = True; c.adaptive_threshold = .08; c.use_denoising = True; c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transparent_max_bounces = 8; c.caustics_reflective = c.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, escala; sc.render.use_persistent_data = True; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = .3; sc.render.image_settings.file_format = 'PNG'
