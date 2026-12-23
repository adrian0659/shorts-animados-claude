"""Desgranador: tubo con tornillos, mazorca grano por grano, manos con guantes y balde."""
import os, sys
AQUI_D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(AQUI_D), 'biogas'))
import comun; from comun import *
comun.CULTIVO = 'maiz'; M['espiga'] = m_liso('espiga', (.44, .38, .12), (.66, .55, .20), 30)
# ---------- medidas (metros, tamano real) ----------
RI, RE, LT = .0385, .0430, .20          # tubo de 3 pulgadas: radio interior, exterior y largo (una cuarta)
CABO = .086                             # pedazo sin granos que agarra la mano
NT, RTO, ZTO = 8, .0172, -.022          # tornillos: cuantos se dibujan, radio que dejan libre, altura desde la boca
ROL, LG, NF, NA_ = .0140, .150, 14, 27  # olote: radio; largo con granos; hileras; granos por hilera
ZM = .70                                # altura de la mesa
M['grano'] = m_liso('grano', (.86, .43, .020), (.96, .62, .06), 70, .30); M['grano'].node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .5
M['pvc'] = liso('pvc', (.82, .85, .86), .32, .4); M['guante'] = m_liso('guante', (.62, .36, .10), (.78, .50, .18), 90, .85); M['puno'] = liso('puno', (.12, .24, .52), .85)
M['acero'] = liso('acero', (.20, .21, .23), .30); M['acero'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .8
def m_olote():
    m, nt, b = mat('olote'); co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']; v = nodo(nt, 'ShaderNodeTexVoronoi', Scale=230.); nt.links.new(co, v.inputs['Vector'])
    nt.links.new(rampa(nt, v.outputs['Distance'], [(.05, (.42, .20, .10)), (.45, (.66, .44, .26)), (.8, (.80, .62, .42))]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; relieve(nt, b, (v.outputs['Distance'], .003, .9)); return m
def m_tubo_claro():      # transparente de frente, blanco en el filo
    m, nt, b = mat('tubo_claro'); b.inputs['Base Color'].default_value = (.80, .90, .96, 1); b.inputs['Roughness'].default_value = .10
    lw = nodo(nt, 'ShaderNodeLayerWeight', Blend=.35); nt.links.new(rampa(nt, lw.outputs['Facing'], [(.0, (.06,)*3), (.55, (.13,)*3), (.92, (.75,)*3)]), b.inputs['Alpha']); return m
M['olote'] = m_olote(); M['claro'] = m_tubo_claro()
perf = lambda u: np.clip(1-(np.abs(u-.42)/.62)**3.2, .25, 1)      # la mazorca se afina hacia la punta (u=0 abajo)

class Tubo_:
    """Boca de arriba en el origen; el tubo baja hasta -LT. s.t: [(tornillo, cabeza, angulo)]"""
    def __init__(s, claro=True, largo=LT, torn=True):
        s.L = largo; ma = M['claro' if claro else 'pvc']; s.o = [giro('tubo', [(RI, -largo+.002), (RE, -largo+.002), (RE, -.002), (RI, -.002)], ma)]; s.t = []
        s.o += [giro('filo', [(RI-.0002, z-.0022), (RE+.0002, z-.0022), (RE+.0002, z+.0022), (RI-.0002, z+.0022)], M['pvc']) for z in (-.0022, -largo+.0022)]
        for k in range(NT if torn else 0):
            a = (k+.5)/NT*2*math.pi; m = Malla(); r = np.linspace(0, RE+.001-RTO, 90); rr = .0031+.0007*np.sin(r*2*math.pi/.0024); rr *= np.clip(r/.008, .10, 1); tubo(m, np.stack([r, 0*r, 0*r], 1), rr, 14); o = poner('tornillo', m.a_mesh('tornillo', M['acero']))
            c = torno('cabeza', [(0, 0), (.0056, 0), (.0056, .0012), (.0042, .0030), (0, .0036)], M['acero'], 20); s.t.append((o, c, a))
    def pon(s, W, fuera=0., ver=None):      # fuera: cuanto sale cada tornillo (numero o lista); ver: cuantos se ven
        for o in s.o: o.matrix_world = W
        for i, (o, c, a) in enumerate(s.t):
            f = fuera[i] if hasattr(fuera, '__len__') else fuera; B = W @ T3(0, 0, ZTO) @ Matrix.Rotation(a, 4, 'Z') @ T3(RTO+f, 0, 0) @ Matrix.Rotation(f*900, 4, 'X'); o.matrix_world = B; c.matrix_world = B @ T3(RE-RTO+.0002, 0, 0) @ Matrix.Rotation(math.pi/2, 4, 'Y'); o.hide_render = c.hide_render = ver is not None and i >= ver

def malla_grano(nombre='grano'):
    me = bpy.data.meshes.new(nombre); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
    for v in bm.verts:      # X hacia afuera: ancho y plano afuera, angosto donde se pega
        x, y, z = v.co; q = lambda c: math.copysign(abs(c)**.62, c); x, y, z = q(x), q(y), q(z); w = .74+.26*x; v.co = (x*.0052*(1-.10*(y*y)), y*.0046*w, z*.0031*(.86+.14*x))
    bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(M['grano']); return me

class Mazorca:
    """Eje Z; z=0 es la punta de abajo, los granos van de 0 a LG y arriba queda el cabo."""
    def __init__(s, sem=3):
        g = np.random.default_rng(sem); u = np.linspace(0, 1, 60); m = Malla(); z = -.006+u*(LG+CABO); r = ROL*np.where(z < LG*.42, np.clip(perf(np.clip(z/LG, 0, 1)), .3, 1), np.interp(z, [LG*.42, LG, LG+CABO], [1, .88, .80])); r[0] = .001; r[1] = ROL*.35; r[-1] = .001; tubo(m, np.stack([0*z, 0*z, z], 1), r, 28); s.ol = poner('olote', m.a_mesh('olote', M['olote'])); me = malla_grano(); s.g = []; s.a, s.z, s.r, s.e = [], [], [], []
        for h in range(NF):
            for k in range(NA_):
                zz = (k+.5+.30*(h % 2))/NA_*LG; p = float(perf(zz/LG)); s.a.append((h+.10*math.sin(zz*60))/NF*2*math.pi+g.normal(0, .02)); s.z.append(zz); s.r.append(ROL*(max(p, .3) if zz < LG*.42 else 1-.12*(zz/LG-.42)/.58)+.0040); s.e.append((.55+.45*p)*g.uniform(.94, 1.05)); s.g.append(poner('g', me))
        s.a, s.z, s.r, s.e = map(np.array, (s.a, s.z, s.r, s.e)); s.n = len(s.a)
    def pon(s, W, sin=None, ver=True):      # mazorca quieta; sin: mascara de los granos que ya no tiene
        s.ol.matrix_world = W; s.ol.hide_render = not ver
        for j, o in enumerate(s.g):
            o.hide_render = not ver or (sin is not None and bool(sin[j])); o.matrix_world = W @ T3(s.r[j]*math.cos(s.a[j]), s.r[j]*math.sin(s.a[j]), s.z[j]) @ Matrix.Rotation(s.a[j], 4, 'Z') @ Matrix.Scale(s.e[j], 4)

def guante(R, dedo=False, ma='guante'):
    """Mano con guante que rodea un cilindro de radio R (eje Z). El antebrazo llega desde -X. dedo: senala con el indice hacia -Z."""
    q = R+.0135; g = [S('m', (-q-.006, 0, 0), (.021, .036, .046)), C('m', (-q-.050, 0, 0), (-q-.016, 0, 0), .034, .037)]
    for k in range(4):
        z = (k-1.5)*.0235; an = np.radians(np.linspace(168, -62-8*math.sin(k), 7)); P = [(q*math.cos(a), q*math.sin(a), z) for a in an]
        if dedo and k == 0: g += [C('m', (-q*.6, .012, -.030), (.004, .010, -.048), .0145, .0140), C('m', (.004, .010, -.048), (.010, .006, -.092), .0140, .0120)]; continue
        g += [C('m', P[i], P[i+1], .0135-.0004*i, .0131-.0004*i) for i in range(6)]
    an = np.radians(np.linspace(-172, -122, 4)); P = [(q*1.05*math.cos(a), q*1.05*math.sin(a), .020+.006*i) for i, a in enumerate(an)]; g += [C('m', P[i], P[i+1], .0155-.0008*i, .0150-.0008*i) for i in range(3)]; p = Pieza('guante', g, M[ma], .007, .0032); p.q = q; return p
def brazo(R, ma='guante'):      # guante suelto con puno y manga, para los primeros planos
    g = guante(R, ma=ma); q = g.q; return [g.o, Pieza('puno', [C('m', (-q-.082, 0, 0), (-q-.055, 0, 0), .043, .039)], M[ma], .004, .004).o, Pieza('manga', [C('m', (-q-.42, 0, 0), (-q-.075, 0, 0), .062, .044)], M['puno'], .004, .006).o]
def enguanta(p, D=.0165, I=.0165):      # cambia las manos de un personaje por guantes; D, I: radio de lo que agarra (en su escala)
    for i, R in enumerate((D, I)): bpy.data.objects.remove(p.manos[i].o); p.manos[i] = guante(R)
def mueve(L, W):
    for o in L: o.matrix_world = W

def radio_balde(EB, z): return EB*(.112+.11*(z/EB-.03))      # radio por dentro a la altura z sobre el fondo
def monton(x, y, piso, RB, n, alto=.017, sem=4, e=1.):      # granos quietos en el balde
    rn = np.random.default_rng(sem); me = malla_grano(); R = RB-.007*e; L = []
    for _ in range(n): r = R*math.sqrt(rn.random()); a = rn.uniform(0, 6.283); o = poner('mg', me); o.matrix_world = T3(x+r*math.cos(a), y+r*math.sin(a), piso+alto*(1-(r/RB)**2)-rn.uniform(0, .009*e)) @ eu(*rn.uniform(0, 6.283, 3)).to_4x4() @ Matrix.Scale(e, 4); L.append(o)
    d = torno('fondo', [(0, alto-.006*e), (R*.7, alto*.5-.006*e), (R*.98, -.006*e)], M['grano']); d.location = (x, y, piso); return L+[d]

class Desgrane:
    """Una mazorca que se mete girando en un tubo parado (boca en ZR) y suelta los granos en un balde."""
    P_, G_ = .62, .43
    def __init__(s, X, Y, ZB, piso, RB, K0, NG, D, largo=LT, sem=3, entra=.5, eg=1., grav=3.4, inc=.60, lado=-1.1, desde=(0, 0, .26)):
        s.__dict__.update(X=X, Y=Y, ZB=ZB, ZR=ZB+largo, piso=piso, K0=K0, NG=NG, D=D, entra=entra, eg=eg, inc=inc, lado=lado, desde=desde); s.mz = mz = Mazorca(sem); s.ZI, s.ZF = s.ZR+ZTO+.004, s.ZR+ZTO-LG-.004; s.CAE = K0+NG*s.P_-(s.P_-s.G_)+.10
        s.dt = dt = 1/FPS/8; NP = int((D-K0)/dt)+2; s.NP = NP; rn = np.random.default_rng(8+sem); ts = K0+np.arange(NP)*dt; ZP = np.array([s.ZI+(s.ZF-s.ZI)*s.giro(t)[1] for t in ts]); s.AP = AP = np.array([s.giro(t)[0] for t in ts]); paso = 2*math.pi/NT; n = mz.n; s.sue = sue = np.full(n, NP)
        for j in range(n):
            b = ZP+mz.z[j] < s.ZR+ZTO+.0015
            if b.any(): i0 = np.argmax(b); f = np.floor((AP+mz.a[j])/paso-.5); q = np.nonzero(f[i0:] > f[i0])[0]; sue[j] = i0+(q[0] if len(q) else 0)
        p, v, rot, w = np.zeros((n, 3)), np.zeros((n, 3)), np.zeros((n, 3)), rn.normal(0, 9, (n, 3)); fijo = np.zeros(n, bool); bot = np.zeros(n, int); s.HP, s.HR = [], []; R = RB-.007*eg
        for i in range(NP):
            q_ = np.nonzero(sue == i)[0]
            if len(q_): a = AP[i]+mz.a[q_]; d = np.stack([np.cos(a), np.sin(a), 0*a], 1); q = np.stack([-np.sin(a), np.cos(a), 0*a], 1); p[q_] = d*mz.r[q_, None]+np.array([0, 0, 1])*(ZP[i]+mz.z[q_])[:, None]; v[q_] = d*rn.uniform(.10, .22, (len(q_), 1))+q*rn.uniform(.03, .16, (len(q_), 1))-np.array([0, 0, .10])
            c = (sue <= i) & ~fijo; v[c, 2] -= grav*dt; p[c] += v[c]*dt; rot[c] += w[c]*dt; r = np.hypot(p[:, 0], p[:, 1]); den = c & (p[:, 2] > ZB-.002)
            for lim, sg in ((RI-.0055, 1), (ROL+.0055, -1)):
                k = den & ((r-lim)*sg > 0)
                if k.any(): u = p[k, :2]/r[k, None]; p[k, :2] = u*lim; vn = (v[k, :2]*u).sum(1, keepdims=True); v[k, :2] -= 1.45*vn*u*(vn*sg > 0)
            fu = c & (p[:, 2] <= ZB); r = np.hypot(p[:, 0], p[:, 1]); k = fu & (r > R)
            if k.any(): u = p[k, :2]/r[k, None]; p[k, :2] = u*R; v[k, :2] *= .3
            pi = piso+.017*np.clip(1-(r/RB)**2, 0, 1)+.0035; k = fu & (p[:, 2] < pi)
            if k.any(): p[k, 2] = pi[k]; bot[k] += 1; v[k, 2] *= -.28; v[k, :2] = v[k, :2]*.6+rn.normal(0, .05, (k.sum(), 2)); w[k] *= .5; fijo |= k & (bot > 2)
            if i % 2 == 0: s.HP.append(p.astype(np.float32)); s.HR.append(rot.astype(np.float32))
    def giro(s, t):      # angulo de la mazorca, avance 0-1, angulo de la muneca
        k = min(max((t-s.K0)/s.P_, 0), s.NG-1e-6); i = int(k); u = (k-i)*s.P_; e = sv(u, 0, s.G_); r = sv(u, s.G_, s.P_) if i < s.NG-1 else 0; return math.radians(118)*(i+e), (i+e)/s.NG, math.radians(-59+118*(e-r))
    def pos(s, t):      # matriz de la mazorca, centro del puno, angulo de la muneca
        a, f, m = s.giro(t); z = s.ZI+(s.ZF-s.ZI)*f; q0 = 1-sv(t, s.K0-s.entra, s.K0-.03); o0 = [c*q0**(1.6 if i < 2 else .7) for i, c in enumerate(s.desde)]; W = T3(s.X+o0[0], s.Y+o0[1], z+o0[2]); z += o0[2]; zm = z+LG+CABO+.002+.16*sv(t, s.CAE-.02, s.CAE+.5)
        if t > s.CAE:
            u = t-s.CAE; z = s.ZF-1.3*u*u-.03*u; zf = s.piso+.012; tc = s.CAE+(-.03+math.sqrt(.03**2+2*2.6*(s.ZF-zf)))/2.6; z = max(z, zf); v = max(t-tc, 0); inc = s.inc*(1-math.exp(-v*6)*math.cos(v*13))*min(v*6, 1); eje = Vector((math.cos(s.lado), math.sin(s.lado), 0)); q = .034*sv(v, 0, .3); W = T3(s.X-eje.x*q, s.Y-eje.y*q, z) @ Matrix.Rotation(inc, 4, Vector((0, 0, 1)).cross(eje))
        return W @ Matrix.Rotation(a, 4, 'Z'), Vector((s.X+o0[0], s.Y+o0[1], zm)), m
    def pon(s, t, ver=True):
        mz = s.mz; W, c, m = s.pos(t); i = max(round((t-s.K0)/s.dt), 0); k = min(i//2, len(s.HP)-1); mz.ol.matrix_world = W; mz.ol.hide_render = not ver
        for j, o in enumerate(mz.g):
            o.hide_render = not ver
            if t < s.K0 or s.sue[j] > i: o.matrix_world = W @ T3(mz.r[j]*math.cos(mz.a[j]), mz.r[j]*math.sin(mz.a[j]), mz.z[j]) @ Matrix.Rotation(mz.a[j], 4, 'Z') @ Matrix.Scale(mz.e[j], 4)
            else: x = s.HP[k][j]; e = s.eg if x[2] < s.ZB else 1.; o.matrix_world = T3(s.X+float(x[0]), s.Y+float(x[1]), float(x[2])) @ eu(*map(float, s.HR[k][j])).to_4x4() @ Matrix.Rotation(s.AP[s.sue[j]]+mz.a[j], 4, 'Z') @ Matrix.Scale(mz.e[j]*e, 4)
        return c, m

# ---------- herramientas ----------
class Junto:      # varias piezas que se mueven como una
    def __init__(s, *L): s.o = [(o, o.matrix_basis.copy()) for o in L]
    def pon(s, W, ver=True):
        for o, b in s.o: o.matrix_world = W @ b; o.hide_render = not ver
RX, RY = Matrix.Rotation(math.pi/2, 4, 'X'), Matrix.Rotation(math.pi/2, 4, 'Y')
def taladro():
    """La broca apunta a +X con la punta en el origen; el mango baja (-Z)."""
    M['taladro'] = liso('taladro', (.90, .30, .02), .38, .4); q = lambda x0, x1, r0, r1, ma: barra((x0, 0, 0), (x1, 0, 0), r0, M[ma], r1, 20)
    L = [q(-.055, 0, .0032, .0022, 'acero'), q(-.090, -.055, .018, .011, 'acero'), q(-.215, -.088, .036, .030, 'taladro'), q(-.222, -.212, .030, .034, 'negro')]
    m = caja((0, 0, 0), (.044, .040, .130), M['taladro'], bis=.25); m.matrix_basis = T3(-.172, 0, -.085) @ Matrix.Rotation(.16, 4, 'Y'); b = caja((0, 0, 0), (.080, .055, .040), M['negro'], bis=.2); b.matrix_basis = T3(-.184, 0, -.160); g = caja((0, 0, 0), (.012, .016, .030), M['negro'], bis=.3); g.matrix_basis = T3(-.146, 0, -.050); return Junto(*L, m, b, g)
def serrucho():
    """Hoja a lo largo de Y (de 0 a -.40), dientes hacia -Z, mango en +Y."""
    me = bpy.data.meshes.new('hoja_s'); bm = bmesh.new(); nd = 44; y = np.linspace(0, -.42, nd*2+1); ab = [bm.verts.new((0, v, -.006*(i % 2))) for i, v in enumerate(y)]; ar = [bm.verts.new((0, v, .095+.10*v)) for v in y]
    for i in range(nd*2): bm.faces.new((ab[i], ab[i+1], ar[i+1], ar[i]))
    bm.to_mesh(me); bm.free(); me.materials.append(M['metal']); o = poner('hoja_s', me); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .003; so.offset = 0
    m = [barra((0, .02, .005), (0, .055, .10), .015, M['mango']), barra((0, -.02, .012), (0, .03, .008), .014, M['mango']), barra((0, -.02, .088), (0, .06, .100), .014, M['mango'])]; return Junto(o, *m)
def lija(L=.12, A=.09):      # hoja apenas curvada
    m = Malla(); u = np.linspace(-1, 1, 24); v = np.array([[x*L/2, y*A/2, .006*x*x+.003*abs(x)**3+d] for d in (0, .0012) for x in u for y in (-1, 1)]); m.mas(v[:48], rejilla(24, 2), np.zeros((48, 3))); m.mas(v[48:], rejilla(24, 2)[:, ::-1], np.zeros((48, 3))); M['lija'] = m_liso('lija', (.34, .13, .05), (.50, .22, .09), 420, .95); return poner('lija', m.a_mesh('lija', M['lija']))
def abierta(ma='guante'):      # mano abierta: dedos hacia +X, palma hacia +-Y
    g = [S('m', (.005, 0, 0), (.046, .020, .044)), C('m', (-.078, 0, 0), (-.035, 0, 0), .036, .034)]
    for k in range(4): z = (k-1.5)*.0235; L = (.060, .072, .070, .054)[k]; g += [C('m', (.040, 0, z), (.040+L, -.004, z*1.45), .0140, .0120)]
    return Pieza('abierta', g+[C('m', (-.010, 0, -.034), (.026, -.006, -.076), .0155, .0130)], M[ma], .009, .0032)
def gira_muneca(p):      # permite girar la muneca D o I por fuera del esqueleto: p.tw = [D, I]
    p.tw = [0., 0.]
    for i in (0, 1):
        f = p.manos[i].posar; p.manos[i].posar = lambda H, f=f, i=i: f({'m': H['m'] @ Matrix.Rotation(p.tw[i], 4, 'Z')})
def grano_roto():      # dos mitades con el centro blanco
    M['miga'] = liso('miga', (.92, .86, .68), .8); L = []
    for g in (1, -1):
        me = malla_grano('roto'); me.materials.append(M['miga']); bm = bmesh.new(); bm.from_mesh(me); n = Vector((.35, 1, .2))*g; r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0, 0, 0), plane_no=n, clear_outer=True); e = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
        for f in bmesh.ops.holes_fill(bm, edges=e)['faces']: f.material_index = 1; f.smooth = False
        bm.to_mesh(me); bm.free(); L.append(poner('roto', me))
    return L
