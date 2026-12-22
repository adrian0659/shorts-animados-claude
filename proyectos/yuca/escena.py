"""Gancho de 7 s: una estaca de yuca entra en la tierra, brota y forma yucas.
Todo procedural (sin texturas externas). Uso:
  python3 escena.py --foto 0,60,167 --escala 50 --muestras 16
  python3 escena.py --todo --escala 67 --muestras 24      (retoma donde quedo)
"""
import bpy, math, random, sys, os, time, argparse
import numpy as np
from mathutils import Vector, noise
AQUI = os.path.dirname(os.path.abspath(__file__))
FPS, N = 24, 168
ap = argparse.ArgumentParser()
ap.add_argument('--foto', default=''); ap.add_argument('--todo', action='store_true')
ap.add_argument('--escala', type=int, default=50); ap.add_argument('--muestras', type=int, default=16)
ap.add_argument('--salida', default='')
ap.add_argument('--parte', default='0/1', help='i/n: reparte los cuadros entre n procesos')
A = ap.parse_args(); PI, PN = map(int, A.parte.split('/'))

def suave(x, a=0., b=1.):
    x = np.clip((x-a)/(b-a), 0, 1); return x*x*(3-2*x)

# ---------- mallas ----------
class Malla:
    def __init__(s): s.v, s.f, s.a, s.n = [], [], [], 0
    def mas(s, v, f, a):
        s.v.append(np.asarray(v, float)); s.f.append(np.asarray(f, int)+s.n); s.a.append(np.asarray(a, float)); s.n += len(v)
    def a_mesh(s, nombre, mat):
        me = bpy.data.meshes.new(nombre)
        if s.n:
            v = np.concatenate(s.v); f = np.concatenate(s.f); a = np.concatenate(s.a)
            me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
            me.loops.add(len(f)*4); me.loops.foreach_set('vertex_index', f.ravel().astype(np.int32))
            me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(len(f), dtype=np.int32)*4)
            me.update(calc_edges=True)
            me.shade_smooth()
            at = me.attributes.new('dat', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', a.ravel())
        me.materials.append(mat); return me

def rejilla(nu, nv, cerrar=False):
    i, j = np.meshgrid(np.arange(nu-1), np.arange(nv if cerrar else nv-1), indexing='ij')
    k = (j+1) % nv
    return np.stack([i*nv+j, i*nv+k, (i+1)*nv+k, (i+1)*nv+j], -1).reshape(-1, 4)

def tubo(m, P, R, lados=8, c=0.):
    P = np.asarray(P, float); n = len(P); R = np.broadcast_to(R, n)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)+1e-9
    ref = np.array([0.13, 1., 0.21]) if abs(T[0][1]) < .8 else np.array([1., .1, .2])
    U = np.cross(T, ref); U /= np.linalg.norm(U, axis=1, keepdims=True)+1e-9; W = np.cross(T, U)
    an = np.linspace(0, 2*math.pi, lados, endpoint=False)
    V = P[:, None]+R[:, None, None]*(np.cos(an)[None, :, None]*U[:, None]+np.sin(an)[None, :, None]*W[:, None])
    s = np.repeat(np.linspace(0, 1, n), lados)
    m.mas(V.reshape(-1, 3), rejilla(n, lados, True), np.stack([s, np.tile(an/6.2832, n), np.full(n*lados, c)], 1))

def hoja_base(lob=7, ns=9):
    """Hoja palmeada de yuca, tamano 1, pegada en el origen y abierta hacia +X."""
    V, F, D, k = [], [], [], 0
    for q in range(lob):
        t = (q/(lob-1)-.5)*2; ang = t*2.15; L = 1-.45*abs(t)**1.6
        s = np.linspace(0, 1, ns); w = .125*L*(np.sin(math.pi*s**1.25)**.8+.05*(1-s))
        for lado in (-1, 0, 1):
            x = s*L; y = w*lado; z = .055*abs(lado)*np.sin(math.pi*s)-.32*(s*L)**2+.05*s
            V.append(np.stack([x*math.cos(ang)-y*math.sin(ang), x*math.sin(ang)+y*math.cos(ang), z], 1))
            D.append(np.stack([s, np.full(ns, abs(lado)), np.zeros(ns)], 1))
        g = np.arange(ns-1)
        for l in (0, 1):
            F.append(np.stack([k+l*ns+g, k+l*ns+g+1, k+(l+1)*ns+g+1, k+(l+1)*ns+g], 1))
        k += 3*ns
    return np.concatenate(V), np.concatenate(F), np.concatenate(D)
HV, HF, HD = hoja_base()

def planta(tallo, pec, hojas, base, H, edad, sem, n=16, tam=.17, t=0., r0=.011, inc=(0, 0)):
    if edad <= 0: return
    rg = random.Random(sem); fase = rg.random()*6
    def eje(z):
        z = np.asarray(z, float)
        viento = .012*np.sin(t*2.1+fase)*(z/max(H, .01))**2
        return np.stack([base[0]+inc[0]*z*(1-.5*z/H)+.012*np.sin(z*9+fase)+viento-.012*math.sin(fase),
                         base[1]+inc[1]*z+.01*np.cos(z*8+fase)-.01*math.cos(fase), base[2]+z], -1)
    h = max(H*edad, .004); zz = np.linspace(0, h, 14)
    tubo(tallo, eje(zz), r0*(.35+.65*edad)*(1-.62*zz/h), 9)
    for i in range(n):
        fr = (i+1)/(n+1); nace = fr*.86
        tm = float(suave(edad, nace, nace+.30))
        if tm <= .01: continue
        vieja = 1-.25*fr
        p = eje(min(H*fr, h)); az = i*2.39996+fase; L = (.16+.09*rg.random())*tm*vieja*tam/.17
        d = np.array([math.cos(az), math.sin(az), 0]); el = .85-.35*(1-fr)+.25*(1-tm)
        s = np.linspace(0, 1, 7)[:, None]
        pp = p+d*L*s*math.cos(el)*1.25+np.array([0, 0, 1])*L*(s*math.sin(el)*1.25-.28*s**2)
        tubo(pec, pp, .0023*(.4+.6*tm)*np.linspace(1.3, .8, 7), 5)
        ta = tam*(.8+.35*rg.random())*tm*vieja
        # abre como sombrilla: al nacer los lobulos van cerrados
        V = HV.copy(); V[:, 2] -= (1-tm)*.9*np.hypot(HV[:, 0], HV[:, 1]); V *= ta
        cab = -.28+.5*(rg.random()-.5)+.05*math.sin(t*2.7+i); ro = .5*(rg.random()-.5)
        cx, sx = math.cos(ro), math.sin(ro); V = np.stack([V[:, 0], V[:, 1]*cx-V[:, 2]*sx, V[:, 1]*sx+V[:, 2]*cx], 1)
        c, q = math.cos(cab), math.sin(cab); V = np.stack([V[:, 0]*c-V[:, 2]*q, V[:, 1], V[:, 0]*q+V[:, 2]*c], 1)
        c, q = math.cos(az), math.sin(az); V = np.stack([V[:, 0]*c-V[:, 1]*q, V[:, 0]*q+V[:, 1]*c, V[:, 2]], 1)
        D = HD.copy(); D[:, 2] = .5*rg.random()+.5*(1-tm if edad < 1 else fr*.6)
        hojas.mas(V+pp[-1], HF, D)

# ---------- materiales ----------
def mat(nombre):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree
    return m, nt, nt.nodes['Principled BSDF']
def nodo(nt, tipo, **k):
    n = nt.nodes.new(tipo)
    for a, b in k.items():
        if a in n.inputs: n.inputs[a].default_value = b
        else: setattr(n, a, b)
    return n
def rampa(nt, ent, paradas):
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(paradas): e.new(.5)
    for q, (p, c) in zip(e, paradas): q.position = p; q.color = (*c, 1)
    nt.links.new(ent, r.inputs[0]); return r.outputs[0]
def mezcla(nt, f, a, b, modo='MIX'):
    n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = modo
    for i, x in ((0, f), (6, a), (7, b)):
        if isinstance(x, (float, int)): n.inputs[i].default_value = x
        elif isinstance(x, tuple): n.inputs[i].default_value = (*x, 1)
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[2]
def relieve(nt, b, *caps):
    prev = None
    for alt, dist, f in caps:
        n = nodo(nt, 'ShaderNodeBump', Distance=dist, Strength=f); nt.links.new(alt, n.inputs['Height'])
        if prev: nt.links.new(prev, n.inputs['Normal'])
        prev = n.outputs[0]
    nt.links.new(prev, b.inputs['Normal'])
def ruido(nt, esc, det=6, coord=None, rug=.6):
    n = nodo(nt, 'ShaderNodeTexNoise', Scale=esc, Detail=det, Roughness=rug)
    if coord: nt.links.new(coord, n.inputs['Vector'])
    return n.outputs[0]
def dat(nt):
    a = nodo(nt, 'ShaderNodeAttribute', attribute_name='dat'); s = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(a.outputs['Vector'], s.inputs[0]); return s.outputs

def m_tierra():
    m, nt, b = mat('tierra'); L = nt.links.new
    co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    s = nt.nodes.new('ShaderNodeSeparateXYZ'); L(co, s.inputs[0])
    n1 = ruido(nt, 5, 8, co); n2 = ruido(nt, 38, 9, co, .7); n3 = ruido(nt, 190, 5, co, .7)
    z = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L(n1, z.inputs[0]); z.inputs[1].default_value = .30; L(s.outputs[2], z.inputs[2])
    # perfil: capa oscura con materia organica arriba, arcilla rojiza abajo
    mr = nodo(nt, 'ShaderNodeMapRange'); L(z.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = -.45; mr.inputs[2].default_value = .28
    base = rampa(nt, mr.outputs[0], [(0, (.30, .125, .042)), (.42, (.25, .10, .035)), (.66, (.115, .052, .022)), (1, (.085, .043, .021))])
    gr = rampa(nt, n2, [(.28, (.30, .27, .25)), (.5, (.85, .85, .85)), (.72, (1.45, 1.4, 1.3))])
    c = mezcla(nt, 1., base, gr, 'MULTIPLY')
    v = nodo(nt, 'ShaderNodeTexVoronoi', Scale=24.); L(co, v.inputs['Vector'])
    pi = rampa(nt, v.outputs['Distance'], [(.10, (1, 1, 1)), (.15, (0, 0, 0))])
    sel = nt.nodes.new('ShaderNodeSeparateColor'); L(v.outputs['Color'], sel.inputs[0])
    so = nodo(nt, 'ShaderNodeMath', operation='GREATER_THAN'); L(sel.outputs[0], so.inputs[0]); so.inputs[1].default_value = .86
    mu = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY'); L(pi, mu.inputs[0]); L(so.outputs[0], mu.inputs[1])
    L(mezcla(nt, mu.outputs[0], c, (.42, .34, .26)), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .2
    relieve(nt, b, (n2, .022, 1.), (n3, .005, .9), (mu.outputs[0], .006, 1.)); return m
def m_estaca():
    m, nt, b = mat('estaca'); d = dat(nt); co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    mp = nodo(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, .22); nt.links.new(co, mp.inputs[0])
    n = ruido(nt, 210, 7, mp.outputs[0], .7); n2 = ruido(nt, 45, 4, co)
    c = rampa(nt, n, [(.3, (.17, .115, .062)), (.5, (.40, .31, .19)), (.75, (.60, .50, .34))])
    c = mezcla(nt, 1., c, rampa(nt, n2, [(.35, (.72, .78, .6)), (.65, (1.1, 1.05, 1.))]), 'MULTIPLY')
    c = mezcla(nt, d[2], c, (.80, .72, .50)); nt.links.new(c, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .75; relieve(nt, b, (n, .0022, .9)); return m
def m_yuca():
    m, nt, b = mat('yuca'); d = dat(nt); co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    n = ruido(nt, 60, 8, co, .7); n2 = ruido(nt, 330, 5, co, .7)
    cm = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(d[0], cm.inputs[0]); an = ruido(nt, 45, 3, cm.outputs[0])
    c = rampa(nt, n, [(.3, (.13, .058, .026)), (.52, (.33, .165, .08)), (.72, (.56, .34, .19))])
    c = mezcla(nt, 1., c, rampa(nt, an, [(.36, (.5, .45, .42)), (.48, (1, 1, 1))]), 'MULTIPLY')
    c = mezcla(nt, d[2], (.78, .66, .46), c)            # raiz joven clara -> cascara cafe
    nt.links.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .68
    b.inputs['Subsurface Weight'].default_value = .0
    relieve(nt, b, (n, .004, .7), (an, .003, .8), (n2, .0012, .7)); return m
def m_liso(nombre, c1, c2, esc=60, rug=.5):
    m, nt, b = mat(nombre); co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    nt.links.new(rampa(nt, ruido(nt, esc, 4, co), [(.35, c1), (.65, c2)]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = rug; return m
def m_hoja():
    m, nt, b = mat('hoja'); d = dat(nt); L = nt.links.new
    c = rampa(nt, d[2], [(0, (.028, .115, .018)), (.5, (.065, .22, .025)), (1, (.20, .42, .05))])
    c = mezcla(nt, rampa(nt, d[1], [(.0, (.85,)*3), (.12, (0, 0, 0))]), c, (.34, .45, .13))
    w = nodo(nt, 'ShaderNodeTexWave', Scale=1.); cm = nt.nodes.new('ShaderNodeCombineXYZ')
    q = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L(d[0], q.inputs[0]); q.inputs[1].default_value = 4.; L(d[1], q.inputs[2])
    L(q.outputs[0], cm.inputs[0]); L(cm.outputs[0], w.inputs['Vector'])
    L(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .42
    relieve(nt, b, (w.outputs['Fac'], .0012, .5))
    tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); L(mezcla(nt, 1., c, (1.7, 1.9, .7), 'MULTIPLY'), tr.inputs[0])
    mx = nodo(nt, 'ShaderNodeMixShader'); mx.inputs[0].default_value = .36
    L(b.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface']); return m
def m_luz(nombre, col):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nodo(nt, 'ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = 0
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m, e

# ---------- escena fija ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def poner(nombre, me):
    o = bpy.data.objects.new(nombre, me); sc.collection.objects.link(o); return o
M = dict(tierra=m_tierra(), estaca=m_estaca(), yuca=m_yuca(), hoja=m_hoja(),
         tallo=m_liso('tallo', (.10, .20, .045), (.23, .33, .10), 40), pec=m_liso('pec', (.36, .045, .03), (.42, .16, .05), 30),
         raiz=m_liso('raiz', (.62, .47, .29), (.86, .74, .53), 90, .6), pasto=m_liso('pasto', (.07, .17, .022), (.19, .30, .05), 3, .7),
         seca=m_liso('seca', (.23, .13, .055), (.42, .29, .14), 20, .8), piedra=m_liso('piedra', (.20, .16, .13), (.42, .36, .30), 30, .8),
         blanco=m_liso('blanco', (.80, .79, .74), (.86, .85, .80)), negro=m_liso('negro', (.03,)*3, (.04,)*3))
M['brillo'], EMI = m_luz('brillo', (1., .36, .02))

def loma(x):  # camellon donde se siembra; se repite cada metro
    return .085*math.exp(-(((x+.5) % 1-.5)/.20)**2)
def fr(p, e, o=5): return noise.fractal(Vector(p)*e, 1., 2., o)
def suelo_z(x, y): return loma(x)+.022*fr((x, y, 3), 7)+.012*fr((x, y, 9), 28, 3)
BASE = suelo_z(0, .02)            # z del suelo donde entra la estaca
FONDO = BASE-.145                 # punta de abajo de la estaca ya sembrada

def hacer_suelo():
    m = Malla(); X = np.linspace(-1.7, 1.7, 480)
    ys = np.concatenate([2.6*np.linspace(1, 0, 150)**1.7]); zs = np.linspace(0, 1, 230)[1:]
    V = []
    for y in ys:
        for x in X: V.append((x, y+(.012*fr((x, 0, 5), 14, 3) if y < .1 else 0), suelo_z(x, y)))
    for q in zs:
        for x in X:
            z0 = suelo_z(x, 0); z = z0-q*1.15
            y = .012*fr((x, 0, 5), 14, 3)*(1-min(q*8, 1))-.045*fr((x, 1.3, z*.75), 5)-.016*abs(fr((x, 7, z), 26, 4))-.012*min(q*14, 1)
            r = math.hypot(x, 0)
            if z > FONDO-.02 and r < .034: y = max(y, math.sqrt(max(.027**2-x*x, 0))*min((z-FONDO+.02)/.02, 1))   # media cana del hueco
            else: y = min(y, .012)
            V.append((x, y, z))
    n = len(ys)+len(zs); m.mas(V, rejilla(n, len(X))[:, ::-1], np.zeros((len(V), 3)))
    poner('suelo', m.a_mesh('suelo', M['tierra']))
hacer_suelo()
def cara_y(x, z):   # superficie aproximada del corte
    return -.045*fr((x, 1.3, z*.75), 5)-.016*abs(fr((x, 7, z), 26, 4))-.012

def fondo():
    m = Malla(); s = 45.
    G = [(x, y, -.03+(0 if y < 26 else .0009*(y-26)**2)) for y in np.linspace(2.4, 90, 40) for x in np.linspace(-s, s, 30)]
    m.mas(G, rejilla(40, 30)[:, ::-1], np.zeros((len(G), 3))); poner('campo', m.a_mesh('campo', M['pasto']))
    cm, nt, b = mat('cerro'); co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    nt.links.new(rampa(nt, ruido(nt, .5, 8, co, .7), [(.35, (.10, .19, .14)), (.65, (.20, .32, .19))]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = 1
    for k, (d, h) in enumerate(((95, 9), (150, 21))):
        m = Malla(); X = np.linspace(-110, 110, 160); V = []
        for q in np.linspace(0, 1, 14):
            for x in X: V.append((x, d+q*25, q*max(1, h*(.75+.8*fr((x*.02, k*7, 0), 1, 5)))+.6*fr((x, q*9, k), .5, 3)))
        m.mas(V, rejilla(14, 160)[:, ::-1], np.zeros((len(V), 3))); poner('cerro', m.a_mesh('cerro', cm))
    # cultivo de yuca en hileras (4 plantas repetidas como instancias)
    var = []
    for k in range(4):
        a, p, h = Malla(), Malla(), Malla()
        for j in range(2): planta(a, p, h, (0, 0, 0), (.80+.09*k), 1., 50+k*3+j, 24, .20, r0=.015, inc=(.25*(1-2*j), .1))
        var.append((a.a_mesh('vt', M['tallo']), p.a_mesh('vp', M['pec']), h.a_mesh('vh', M['hoja'])))
    rg = random.Random(4)
    for fila in range(-9, 10):
        for j in range(17):
            y = 2.7+j*1.0+rg.uniform(-.12, .12); x = fila+rg.uniform(-.07, .07)
            if abs(fila) == 0 and y < 5: continue
            if abs(x) > 1.6+.42*y: continue
            e = rg.uniform(.8, 1.12); r = rg.uniform(0, 6.28)
            for me in var[rg.randrange(4)]:
                o = poner('mata', me); o.location = (x, y, loma(x) if y < 2.6 else 0); o.scale = (e,)*3; o.rotation_euler = (0, 0, r)
    # arboles lejanos: copas de bolas
    ic = bpy.data.meshes.new('copa'); import bmesh; bm = bmesh.new()
    for _ in range(9):
        r0 = bmesh.ops.create_icosphere(bm, subdivisions=5, radius=rg.uniform(1.1, 2.))['verts']
        c = Vector((rg.uniform(-2, 2), rg.uniform(-1.4, 1.4), rg.uniform(2.6, 5)))
        for v in r0: v.co = v.co*(1+.30*noise.noise(v.co*1.7+c)+.22*noise.noise(v.co*5+c)+.16*noise.noise(v.co*13+c))+c
    bm.to_mesh(ic); bm.free(); ic.shade_smooth(); ic.materials.append(m_liso('copa', (.030, .085, .022), (.10, .19, .045), 6, .8))
    for _ in range(46):
        o = poner('arbol', ic); y = rg.uniform(30, 62); o.location = (rg.uniform(-.7, .7)*y, y, 0); o.scale = (rg.uniform(.45, .85),)*3; o.rotation_euler[2] = rg.uniform(0, 6)
    # hojarasca, terrones y maleza en primer plano
    tm = Malla()
    for _ in range(16):
        a = rg.uniform(0, 6.28); L = rg.uniform(.03, .08); s_ = np.linspace(0, 1, 5); w = .0022*(1-s_)+.0002
        c = np.stack([np.cos(a)*L*.5*s_**2, np.sin(a)*L*.5*s_**2, L*s_], 1)+np.array([rg.uniform(-.012, .012), rg.uniform(-.012, .012), 0]); pe = np.array([-math.sin(a), math.cos(a), 0])
        tm.mas(np.stack([c-pe*w[:, None], c+pe*w[:, None]], 1).reshape(-1, 3), rejilla(5, 2), np.zeros((10, 3)))
    mata = tm.a_mesh('mata', M['pasto'])
    h = Malla(); s_ = np.linspace(0, 1, 7); w = .22*np.sin(math.pi*s_)
    h.mas(np.stack([np.stack([s_, l*w, .12*np.sin(3*s_)+.1*abs(l)*w], 1) for l in (-1, 0, 1)], 1).reshape(-1, 3), rejilla(7, 3), np.zeros((21, 3)))
    seca = h.a_mesh('seca', M['seca'])
    pi = bpy.data.meshes.new('terron'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
    for v in bm.verts: v.co *= 1+.45*noise.noise(v.co*1.7)
    bm.to_mesh(pi); bm.free(); pi.shade_smooth(); pi2 = pi.copy(); pi.materials.append(M['tierra']); pi2.materials.append(M['piedra'])
    for k in range(1500):
        x = rg.uniform(-1.6, 1.6); y = .02+2.4*rg.random()**1.6; z = suelo_z(x, y); q = rg.random()
        if q < .25:
            if abs(x) < .16 and y < .2: continue
            o = poner('m', mata); o.scale = (rg.uniform(.5, 1.2),)*3
        elif q < .5: o = poner('h', seca); o.scale = (rg.uniform(.02, .055),)*3; z += .004
        else: o = poner('t', pi if q < .93 else pi2); o.scale = (rg.uniform(.003, .013),)*3
        o.location = (x, y, z); o.rotation_euler = (rg.uniform(-.3, .3), rg.uniform(-.3, .3), rg.uniform(0, 6.28))
    # piedras metidas en el corte
    for _ in range(34):
        x = rg.uniform(-.9, .9); z = rg.uniform(-.85, -.02)
        if abs(x) < .36 and z > -.36: continue
        o = poner('p', pi2); e = rg.uniform(.006, .022); o.scale = (e*1.3, e*.7, e); o.location = (x, cara_y(x, z), z); o.rotation_euler = (0, rg.uniform(-.6, .6), 0)
fondo()

# regla de 20 cm clavada en el corte
def regla():
    x0, z1 = .082, BASE+.055
    def caja(cx, cy, cz, sx, sy, sz, ma):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, cz)); o = bpy.context.object; o.scale = (sx, sy, sz); o.data.materials.append(ma); return o
    global REGLA
    P = [caja(x0, -.052, z1-.1, .026, .004, .206, M['blanco'])]
    for k in range(21):
        a = .012 if k % 5 == 0 else .007; P.append(caja(x0-.013+a/2, -.0545, z1-k*.01, a, .0012, .0014, M['negro']))
    for k in (0, 10, 20):
        cu = bpy.data.curves.new('n', 'FONT'); cu.body = str(k); cu.size = .0085; cu.align_x = 'LEFT'; cu.align_y = 'CENTER'; cu.materials.append(M['negro'])
        o = poner('n', cu); P.append(o); o.location = (x0+.0025, -.0548, z1-k*.01); o.rotation_euler = (math.pi/2, 0, 0)
    REGLA = [(o, o.location.copy()) for o in P]
regla()

# cielo, sol
w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); L = nt.links.new
co = nt.nodes.new('ShaderNodeTexCoord').outputs['Generated']; s = nt.nodes.new('ShaderNodeSeparateXYZ'); L(co, s.inputs[0])
az = rampa(nt, s.outputs[2], [(0, (.55, .74, .90)), (.12, (.24, .50, .84)), (.5, (.06, .20, .56))])
mp = nodo(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 2.6); L(co, mp.inputs[0])
nb = rampa(nt, ruido(nt, 4.2, 10, mp.outputs[0], .55), [(.50, (0, 0, 0)), (.64, (1, 1, 1))])
som = rampa(nt, ruido(nt, 9, 8, mp.outputs[0]), [(.3, (.72, .78, .86)), (.6, (1.05, 1.04, 1.02))])
bg = nodo(nt, 'ShaderNodeBackground'); L(mezcla(nt, nb, az, som), bg.inputs[0]); bg.inputs[1].default_value = .95
o = nt.nodes.new('ShaderNodeOutputWorld'); L(bg.outputs[0], o.inputs[0])
sl = bpy.data.lights.new('sol', 'SUN'); sl.energy = 4.6; sl.angle = .02; sl.color = (1, .93, .80); so = poner('sol', sl)
so.rotation_euler = (Vector((0, 0, 0))-Vector((-.62, -.85, 1.05))).to_track_quat('-Z', 'Y').to_euler()

# ---------- lo que se mueve ----------
LE = .20; RE = .0135; NUD = [.022, .052, .083, .114, .150, .180]   # nudos desde abajo
YUCAS = [(-1, .30, .30, .031, 0), (1, .33, .42, .034, 0), (-1, .20, .85, .027, 0), (1, .22, 1.0, .029, 0), (-1, .25, .08, .022, 1), (1, .20, .02, .020, 1)]
moviles = {k: poner('mov_'+k, bpy.data.meshes.new(k)) for k in ('estaca', 'yuca', 'raiz', 'tallo', 'pec', 'hoja', 'brillo', 'polvo')}

def estado(f):
    t = f/FPS; K = {k: Malla() for k in moviles}
    baja = 1-(1-min(max((t+.12)/1.0, 0), 1))**3          # entra rapido y frena
    zb = FONDO+.20*(1-baja); xs = .02*(1-baja); yE = -.004
    # estaca con nudos y cicatrices
    z = np.linspace(0, LE, 110); R = np.full(110, RE)
    for n_ in NUD: R += .0024*np.exp(-((z-n_)/.0042)**2)
    P = np.stack([xs+(z-.07)*.06*(1-baja), np.full(110, yE), zb+z], 1); tubo(K['estaca'], P, R, 24)
    for e in (0, -1):
        tubo(K['estaca'], np.array([P[e], P[e]+[0, 0, .0004*(1 if e else -1)], P[e]+[0, 0, .0005*(1 if e else -1)]]), np.array([R[e], R[e]*.97, .0002]), 24, 1.)
    # nudos que despiertan
    for i, n_ in enumerate(NUD):
        lado = 1 if i % 2 else -1; t0 = 1.15+.13*i; br = suave(t, t0, t0+.25)*(1-suave(t, t0+.7, t0+1.3)); c = np.array([lado*(RE+.0015), yE-.006, zb+n_])
        ye = float(suave(t, t0, t0+.7))
        if ye > 0: tubo(K['raiz' if i < 4 else 'tallo'], c+np.linspace(0, 1, 6)[:, None]*np.array([lado*.007, -.002, .007 if i > 3 else -.002])*ye, .0034*ye*np.array([1, 1.1, 1, .8, .5, .05]), 8)
        if br > .01:
            an = np.linspace(0, 2*math.pi, 41); r = .0185+.004*(1-br)
            tubo(K['brillo'], np.stack([xs+r*1.1*np.cos(an), yE+r*1.1*np.sin(an), np.full(41, zb+n_)], 1), 0.0007*float(br), 6)
    # raices finas
    rg = random.Random(11)
    for k in range(46):
        lado = 1 if k % 2 else -1; n_ = NUD[rg.randrange(4)] if k > 13 else .002
        g = float(suave(t, 1.9+rg.random()*.7, 3.6+rg.random()*1.2)); Lr = rg.uniform(.06, .24); a = rg.uniform(-.25, 1.35); q = rg.uniform(0, 9)
        if g < .02: continue
        s_ = np.linspace(0, g, 16); x = lado*(.010+Lr*s_*math.cos(a)); zz = zb+n_-Lr*(s_*math.sin(a)+.35*s_**2)+.010*np.sin(s_*9+q)*s_
        y = np.array([min(cara_y(u, v), -.006) for u, v in zip(x, zz)])*np.clip(s_*5, 0, 1)-.002-.009*np.clip(s_*3, 0, 1)
        tubo(K['raiz'], np.stack([x+.006*np.sin(s_*13+q)*s_, y, zz], 1), .0013*(1.05-s_/max(g, .01)*.85), 5)
    # yucas: primero raiz delgada, luego engordan
    for i, (lado, Ly, a, Rm, alto) in enumerate(YUCAS):
        g = float(suave(t, 2.0+.1*i, 3.6+.1*i)); en = float(suave(t, 3.3+.13*i, 6.1+.1*i))
        if g < .02: continue
        s_ = np.linspace(0, 1, 60)*g; x = lado*(.007+Ly*(s_*math.cos(a)+.04*np.sin(s_*5+i)*s_))
        zz = zb+(.052 if alto else .003)-Ly*(s_*math.sin(a)+.22*s_**2)
        perf = np.clip(np.sin(math.pi*np.clip((s_-.10)/.86, 0, 1)**.72), 0, 1)**.62
        R = .0019+(Rm*perf*(1+.10*np.sin(s_*17+i*2)+.05*np.sin(s_*41+i)))*en; R *= np.clip((g-s_)/.05, .12, 1)
        y = np.array([min(cara_y(u, v), -.004) for u, v in zip(x[::6], zz[::6])]); y = np.interp(s_, s_[::6], y)
        y = np.convolve(np.pad(y, 4, 'edge'), np.ones(9)/9, 'valid')*np.clip(s_*5, 0, 1)-.35*R-.011*np.clip(s_*3, 0, 1)*(1-.5*en)
        tubo(K['yuca'], np.stack([x, y, zz], 1), R, 26, float(suave(en, .05, .6)))
    # brotes y hojas
    for (n_, lado, H, sem, r, n) in ((NUD[5], 1, .66, 7, .0095, 17), (NUD[4], -1, .47, 21, .0075, 13)):
        ed = float(suave(t, 1.9 if lado > 0 else 2.15, 6.9))**.9
        planta(K['tallo'], K['pec'], K['hoja'], (lado*(RE+.002), yE-.004, zb+n_), H, ed, sem, n, .150, t, r, (.30*lado, .05))
    # terrones que saltan al clavar
    rg = random.Random(5)
    for k in range(46):
        tt = t-.05-rg.random()*.45; vx = rg.uniform(-.32, .32); vz = rg.uniform(.3, .85); r = rg.uniform(.0014, .0048)
        if tt < 0: continue
        zz = BASE+.004+vz*tt-4.9*tt*tt
        if zz < BASE-.02 and tt > .05: continue
        c = np.array([xs+.02*np.sign(vx)+vx*tt, -.012-.09*rg.random()*tt*3, zz]); tubo(K['polvo'], c+np.linspace(-1, 1, 6)[:, None]*np.array([0, 0, r]), r*np.array([.1, .8, 1, .95, .7, .1]), 7)
    MA = dict(polvo='tierra')
    for k, ob in moviles.items():
        vj = ob.data; ob.data = K[k].a_mesh(k, M[MA.get(k, k)]); bpy.data.meshes.remove(vj)
    EMI.inputs[1].default_value = 2.6
    for o, l in REGLA:      # la regla se retira antes de que engorden las yucas
        q = float(suave(t, 2.7, 3.4)); o.location = l+Vector((.5*q, -.02*q, 0)); o.hide_render = q > .98
    camara(t)

cd = bpy.data.cameras.new('cam'); cam = poner('cam', cd); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.lens = 42
cd.dof.use_dof = True; cd.dof.aperture_fstop = 1.6; cd.clip_end = 500
def camara(t):
    a = float(suave(t, 1.3, 5.9)); alto = .50*(1.50/.50)**a*(1-.05*suave(t, 0, 1.6))+.03*suave(t, 6.2, 7.4)   # alto visible en metros
    g = math.radians(-15+24*t/7); mira = Vector((0, 0, BASE-.02+.21*a)); d = alto*42/24
    el = math.radians(4.5+.5*a); cam.location = mira+Vector((math.sin(g)*math.cos(el), -math.cos(g)*math.cos(el), math.sin(el)))*d
    cam.rotation_euler = (mira-cam.location).to_track_quat('-Z', 'Y').to_euler(); cd.dof.focus_distance = d-.02

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; c = sc.cycles
c.samples = A.muestras; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_denoising = True
c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 1; c.transmission_bounces = 2; c.caustics_reflective = c.caustics_refractive = False
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = A.escala
if PN > 1: sc.render.threads_mode = 'FIXED'; sc.render.threads = max(1, os.cpu_count()//PN)
sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = .35
sc.render.image_settings.file_format = 'PNG'
sal = A.salida or os.path.join(AQUI, 'salida', 'cuadros' if A.todo else 'fotos'); os.makedirs(sal, exist_ok=True)
for f in (range(PI, N, PN) if A.todo else [int(x) for x in A.foto.split(',') if x]):
    ruta = os.path.join(sal, f'{f:04d}.png')
    if A.todo and os.path.exists(ruta): continue
    t0 = time.time(); estado(f); t1 = time.time(); sc.render.filepath = ruta+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(ruta+'.tmp.png', ruta)
    print(f'CUADRO {f} armado {t1-t0:.1f}s render {time.time()-t1:.1f}s', flush=True)
