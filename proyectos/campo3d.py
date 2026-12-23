"""Piezas 3D de campo para reutilizar entre videos: mallas, plantas, materiales y cielo (Blender por codigo)."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, noise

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

def maiz(tallo, espiga, hojas, base, H, sem, n=11):
    """Mata de maiz: tallo recto, hojas largas que se doblan, espiga arriba y una mazorca."""
    rg = random.Random(sem); b = np.array(base, float); inc = np.array([rg.uniform(-.05, .05), rg.uniform(-.05, .05), 1.]); eje = lambda z: b+inc*z
    zz = np.linspace(0, H, 12); tubo(tallo, np.array([eje(z) for z in zz]), .017*(1-.55*zz/H), 9); giro0 = rg.uniform(0, 3.14)
    for i in range(n):
        f = (i+.8)/n; p = eje(H*(.10+.84*f)); az = giro0+math.pi*i+rg.uniform(-.45, .45); L = H*(.36+.20*math.sin(math.pi*f))*rg.uniform(.85, 1.1); s = np.linspace(0, 1, 13); el = 1.15-.15*f; c = rg.uniform(1.0, 1.5)
        r = L*s*math.cos(el*.75); z = L*(math.sin(el)*s-c*.62*s**2); d = np.array([math.cos(az), math.sin(az), 0]); q = np.array([-math.sin(az), math.cos(az), 0]); w = .030*(H/1.5)*np.clip(s*7+.45, 0, 1)*(1-s**2.4)**.8+.0008; V, D = [], []; tw = rg.uniform(-.5, .5); tono = rg.uniform(.25, .75)
        for l in (-1, 0, 1): a = tw*s; V.append(p+r[:, None]*d+z[:, None]*V_Z+(l*w)[:, None]*(np.cos(a)[:, None]*q+np.sin(a)[:, None]*V_Z)+(abs(l)*w*.35)[:, None]*V_Z); D.append(np.stack([s, np.full(13, abs(l)*1.), np.full(13, tono)], 1))
        g = np.arange(12); hojas.mas(np.concatenate(V), np.concatenate([np.stack([l*13+g, l*13+g+1, (l+1)*13+g+1, (l+1)*13+g], 1) for l in (0, 1)]), np.concatenate(D))
    for k in range(7): a = k*2.4; u = np.linspace(0, 1, 6)[:, None]; tubo(espiga, eje(H)+u*np.array([.07*math.cos(a)*(k > 0), .07*math.sin(a)*(k > 0), .20-.05*(k > 0)])*(H/1.5), .0065*(1-.6*u[:, 0]), 6)
    a = giro0+.8; u = np.linspace(0, 1, 9)[:, None]; tubo(espiga, eje(H*.50)+u*np.array([.09*math.cos(a), .09*math.sin(a), .19])*(H/1.5), .027*np.sin(np.pi*(.12+.84*u[:, 0]))**.7*(H/1.5), 9)
V_Z = np.array([0., 0., 1.])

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

def m_tierra(prof=False):
    m, nt, b = mat('tierra'); L = nt.links.new
    co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    s = nt.nodes.new('ShaderNodeSeparateXYZ'); L(co, s.inputs[0])
    n1 = ruido(nt, 5, 8, co); n2 = ruido(nt, 38, 9, co, .7); n3 = ruido(nt, 190, 5, co, .7)
    z = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L(n1, z.inputs[0]); z.inputs[1].default_value = .30; L(dat(nt)[0] if prof else s.outputs[2], z.inputs[2])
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
    c = mezcla(nt, mu.outputs[0], c, (.42, .34, .26))
    if prof: c = mezcla(nt, dat(nt)[1], c, rampa(nt, n2, [(.3, (.035, .10, .015)), (.65, (.13, .25, .045))]))   # cubierta de pasto
    L(c, b.inputs['Base Color'])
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
def m_hoja(relieve_fino=True):
    m, nt, b = mat('hoja'); d = dat(nt); L = nt.links.new
    c = rampa(nt, d[2], [(0, (.028, .115, .018)), (.5, (.065, .22, .025)), (1, (.20, .42, .05))])
    c = mezcla(nt, rampa(nt, d[1], [(.0, (.85,)*3), (.12, (0, 0, 0))]), c, (.34, .45, .13))
    w = nodo(nt, 'ShaderNodeTexWave', Scale=1.); cm = nt.nodes.new('ShaderNodeCombineXYZ')
    q = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L(d[0], q.inputs[0]); q.inputs[1].default_value = 4.; L(d[1], q.inputs[2])
    L(q.outputs[0], cm.inputs[0]); L(cm.outputs[0], w.inputs['Vector'])
    L(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .42
    if relieve_fino: relieve(nt, b, (w.outputs['Fac'], .0012, .5))
    tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); L(mezcla(nt, 1., c, (1.7, 1.9, .7), 'MULTIPLY'), tr.inputs[0])
    mx = nodo(nt, 'ShaderNodeMixShader'); mx.inputs[0].default_value = .36
    L(b.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface']); return m
def m_luz(nombre, col):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nodo(nt, 'ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = 0
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m, e

def poner(nombre, me):
    o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o); return o
def fr(p, e, o=5): return noise.fractal(Vector(p)*e, 1., 2., o)

def cielo(luz=.95, sol=4.6, dir_sol=(-.62, -.85, 1.05)):
    sc = bpy.context.scene
    w = bpy.data.worlds.new('cielo'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); L = nt.links.new
    co = nt.nodes.new('ShaderNodeTexCoord').outputs['Generated']; s = nt.nodes.new('ShaderNodeSeparateXYZ'); L(co, s.inputs[0])
    az = rampa(nt, s.outputs[2], [(0, (.55, .74, .90)), (.12, (.24, .50, .84)), (.5, (.06, .20, .56))])
    mp = nodo(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 2.6); L(co, mp.inputs[0])
    nb = rampa(nt, ruido(nt, 4.2, 10, mp.outputs[0], .55), [(.50, (0, 0, 0)), (.64, (1, 1, 1))])
    som = rampa(nt, ruido(nt, 9, 8, mp.outputs[0]), [(.3, (.72, .78, .86)), (.6, (1.05, 1.04, 1.02))])
    bg = nodo(nt, 'ShaderNodeBackground'); L(mezcla(nt, nb, az, som), bg.inputs[0]); bg.inputs[1].default_value = luz
    o = nt.nodes.new('ShaderNodeOutputWorld'); L(bg.outputs[0], o.inputs[0])
    sl = bpy.data.lights.new('sol', 'SUN'); sl.energy = sol; sl.angle = .02; sl.color = (1, .93, .80); so = poner('sol', sl)
    so.rotation_euler = (Vector((0, 0, 0))-Vector(dir_sol)).to_track_quat('-Z', 'Y').to_euler()
