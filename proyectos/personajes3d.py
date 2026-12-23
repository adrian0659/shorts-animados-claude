"""Personajes de caricatura 3D hechos por codigo: vaca y campesino, con esqueleto propio (sin modelos descargados).
Cada cuerpo se esculpe con formas que se funden (campo de distancia) y se deforma con pesos por hueso.
Reposo: miran hacia -Y (la camara), X a la derecha de la imagen, Z arriba."""
from campo3d import *
from mathutils import Matrix, Quaternion
from skimage.measure import marching_cubes
V3 = lambda *p: np.array(p, float)

# ---------- escultura ----------
def cono(P, a, b, r1, r2):
    a, b = np.array(a, float), np.array(b, float); d = b-a; h = np.clip((P-a)@d/max(d@d, 1e-9), 0, 1)
    return np.linalg.norm(P-a-h[:, None]*d, axis=1)-(r1+(r2-r1)*h)
def elip(P, c, r, R=None):
    q = P-np.array(c, float); q = q@np.array(R) if R is not None else q; r = np.array(r, float)
    k = np.linalg.norm(q/r, axis=1); g = np.linalg.norm(q/r**2, axis=1); return k*(k-1)/np.maximum(g, 1e-6)
def funde(d, k):
    o = d[0]
    for x in d[1:]: h = np.clip(.5+.5*(o-x)/k, 0, 1); o = o*(1-h)+x*h-k*h*(1-h)
    return o
def C(hu, a, b, r1, r2=None): return hu, lambda P: cono(P, a, b, r1, r1 if r2 is None else r2), np.minimum(a, b)-max(r1, r2 or 0), np.maximum(a, b)+max(r1, r2 or 0)
def S(hu, c, r, R=None): r = (r,)*3 if np.isscalar(r) else r; m = max(r); return hu, lambda P: elip(P, c, r, R), np.array(c)-m, np.array(c)+m
class Pieza:
    """Malla esculpida + pesos por hueso."""
    def __init__(s, nombre, formas, ma, k=.05, celda=.012, extra=None, suav=.022, pesos=None):
        lo = np.min([f[2] for f in formas], 0)-.06; hi = np.max([f[3] for f in formas], 0)+.06; n = np.ceil((hi-lo)/celda).astype(int)+1
        ej = [lo[i]+celda*np.arange(n[i]) for i in range(3)]; G = np.stack(np.meshgrid(*ej, indexing='ij'), -1).reshape(-1, 3)
        d = np.empty(len(G))
        for a in range(0, len(G), 400000): P = G[a:a+400000]; q = funde([f[1](P) for f in formas], k); d[a:a+400000] = extra(P, q) if extra else q
        v, t, *_ = marching_cubes(d.reshape(n), 0); v = v*celda+lo; s.v = v
        formas = pesos or formas; D = np.stack([f[1](v) for f in formas], 1); D -= D.min(1, keepdims=True); W = np.exp(-D/suav); s.hu = sorted({f[0] for f in formas})
        s.w = np.stack([sum(W[:, i] for i, f in enumerate(formas) if f[0] == h) for h in s.hu], 1); s.w /= s.w.sum(1, keepdims=True)
        me = bpy.data.meshes.new(nombre); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(len(t)*3); me.loops.foreach_set('vertex_index', t[:, ::-1].ravel().astype(np.int32))
        me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(len(t), dtype=np.int32)*3); me.update(calc_edges=True)
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.shade_smooth()
        me.attributes.new('dat', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', v.astype(np.float32).ravel()); me.materials.append(ma); s.o = poner(nombre, me)
    def posar(s, H):
        M_ = np.stack([np.array(H[h]) for h in s.hu]); p = np.c_[s.v, np.ones(len(s.v))]; q = np.einsum('vh,hij,vj->vi', s.w, M_[:, :3], p); s.o.data.vertices.foreach_set('co', q.astype(np.float32).ravel()); s.o.data.update()
def bolita(nombre, r, ma, sub=4):
    me = bpy.data.meshes.new(nombre); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); r = (r,)*3 if np.isscalar(r) else r
    for v in bm.verts: v.co = Vector([a*b for a, b in zip(v.co, r)])
    bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(ma); return poner(nombre, me)
def torno(nombre, perfil, ma, n=72, onda=0.):      # gira un perfil (r, z)
    m = Malla(); an = np.linspace(0, 2*math.pi, n, endpoint=False); p = np.array(perfil, float)
    v = np.stack([p[:, :1]*np.cos(an), p[:, :1]*np.sin(an), p[:, 1:]+onda*np.clip((p[:, :1]-.2)/.14, 0, 1)*np.cos(2*an+math.pi)], -1).reshape(-1, 3)
    m.mas(v, rejilla(len(p), n, True), v); return poner(nombre, m.a_mesh(nombre, ma))
def mparpado(nombre, r, ma):
    me = bpy.data.meshes.new(nombre); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=24, radius=r); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context='VERTS')
    bm.to_mesh(me); bm.free(); me.shade_smooth(); me.materials.append(ma); o = poner(nombre, me); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = r*.09; so.offset = 1; return o
class Ojo:
    def __init__(s, p, r, mats, giro=0., iris=.56):      # giro: hacia donde mira en reposo (alrededor de Z)
        s.B = Matrix.Translation(p) @ Matrix.Rotation(giro, 4, 'Z'); s.r = r
        s.b = bolita('ojo', r, mats['blanco_ojo']); s.i = bolita('iris', (r*iris, r*.28, r*iris), mats['iris']); s.p = bolita('pupila', (r*iris*.66, r*.24, r*iris*.66), mats['pupila']); s.l = bolita('brillo', r*.15, mats['brillo'], 2)
        s.a = mparpado('parpado', r*1.06, mats['parpado']); s.c = mparpado('parpado2', r*1.05, mats['parpado'])
    def posar(s, H, mira=(0, 0), cierra=0., cans=0.):    # mira: (lado, arriba) en radianes; cierra 0..1
        W = H @ s.B; E_ = W @ Matrix.Rotation(mira[0], 4, 'Z') @ Matrix.Rotation(-mira[1], 4, 'X'); r = s.r; s.b.matrix_world = E_
        s.i.matrix_world = E_ @ Matrix.Translation((0, -r*.80, 0)); s.p.matrix_world = E_ @ Matrix.Translation((0, -r*.88, 0)); s.l.hide_render = cierra > .3; s.l.matrix_world = W @ Matrix.Translation((r*.26, -r*1.02, r*.30))
        a = math.radians(-48+22*cans+(100-22*cans)*cierra); s.a.matrix_world = W @ Matrix.Rotation(a, 4, 'X'); s.c.matrix_world = W @ Matrix.Rotation(math.radians(48-30*cierra), 4, 'X') @ Matrix.Rotation(math.pi, 4, 'Y')

# ---------- huesos ----------
def en_eje(o, R): o = Vector(o); return Matrix.Translation(o) @ R.to_4x4() @ Matrix.Translation(-o)
def eu(x=0, y=0, z=0): return (Matrix.Rotation(z, 3, 'Z') @ Matrix.Rotation(y, 3, 'Y') @ Matrix.Rotation(x, 3, 'X'))
def base(d, n): d = Vector(d).normalized(); n = Vector(n); n = (n-d*n.dot(d)).normalized(); return Matrix((d, n, d.cross(n))).transposed()
def lleva(o0, d0, n0, o1, d1, n1): return Matrix.Translation(o1) @ (base(d1, n1) @ base(d0, n0).transposed()).to_4x4() @ Matrix.Translation(-Vector(o0))
def ik(a, c, l1, l2, polo):          # articulacion del medio (codo o rodilla) doblada hacia polo
    a, c, polo = Vector(a), Vector(c), Vector(polo); v = c-a; d = min(max(v.length, abs(l1-l2)+.01), (l1+l2)*.998); u = v.normalized(); x = (l1*l1-l2*l2+d*d)/(2*d); p = polo-u*polo.dot(u); p.normalize()
    return a+u*x+p*math.sqrt(max(l1*l1-x*x, 0)), a+u*d

# ---------- materiales ----------
def tela(nombre, c1, c2=None, cuadros=0, rug=.85):
    m, nt, b = mat(nombre); L = nt.links.new; a = nodo(nt, 'ShaderNodeAttribute', attribute_name='dat').outputs['Vector']
    n = ruido(nt, 28, 3, a); c = mezcla(nt, 1., c1, rampa(nt, n, [(.3, (.80,)*3), (.7, (1.12,)*3)]), 'MULTIPLY')
    if cuadros:
        s = nt.nodes.new('ShaderNodeSeparateXYZ'); L(a, s.inputs[0])
        for e, gr in ((0, .30), (2, .30), (0, .07), (2, .07)):
            w = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L(s.outputs[e], w.inputs[0]); w.inputs[1].default_value = cuadros; w.inputs[2].default_value = 50+(.0 if gr > .1 else .5)
            f = nodo(nt, 'ShaderNodeMath', operation='FRACT'); L(w.outputs[0], f.inputs[0]); q = nodo(nt, 'ShaderNodeMath', operation='LESS_THAN'); L(f.outputs[0], q.inputs[0]); q.inputs[1].default_value = gr
            k = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY'); L(q.outputs[0], k.inputs[0]); k.inputs[1].default_value = .55 if gr > .1 else .8; c = mezcla(nt, k.outputs[0], c, c2 if gr > .1 else (.80, .74, .56))
    L(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rug; b.inputs['Sheen Weight'].default_value = .25; return m
def liso(nombre, c, rug=.5, capa=0.):
    m, nt, b = mat(nombre); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Coat Weight'].default_value = capa; return m
def m_piel(c, rubor=()):       # rubor: (centro, radio, color)
    m, nt, b = mat('piel'); L = nt.links.new; a = nodo(nt, 'ShaderNodeAttribute', attribute_name='dat').outputs['Vector']; o = mezcla(nt, 1., c, rampa(nt, ruido(nt, 14, 2, a), [(.3, (.92,)*3), (.7, (1.06,)*3)]), 'MULTIPLY')
    for p, r, k in rubor:
        d = nodo(nt, 'ShaderNodeVectorMath', operation='DISTANCE'); L(a, d.inputs[0]); d.inputs[1].default_value = p; o = mezcla(nt, rampa(nt, d.outputs['Value'], [(r*.35, (.65,)*3), (r, (0,)*3)]), o, k)
    L(o, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .52; b.inputs['Subsurface Weight'].default_value = .0; return m
def m_vaca():
    m, nt, b = mat('vaca'); L = nt.links.new; a = nodo(nt, 'ShaderNodeAttribute', attribute_name='dat').outputs['Vector']; s = nt.nodes.new('ShaderNodeSeparateXYZ'); L(a, s.inputs[0])
    mp = nodo(nt, 'ShaderNodeMapping'); mp.inputs['Location'].default_value = (3.35, .9, 1.7); L(a, mp.inputs[0]); n = ruido(nt, 2.6, 1.5, mp.outputs[0], .4)
    c = mezcla(nt, rampa(nt, n, [(.535, (0, 0, 0)), (.548, (1, 1, 1))]), (.84, .81, .75), (.050, .038, .034))
    # frente blanca, parche alrededor de cada ojo y hocico rosado
    def cerca(p, r, f): d = nodo(nt, 'ShaderNodeVectorMath', operation='DISTANCE'); L(a, d.inputs[0]); d.inputs[1].default_value = p; return rampa(nt, d.outputs['Value'], [(r*f, (1, 1, 1)), (r, (0, 0, 0))])
    c = mezcla(nt, cerca((0, -1.03, 1.42), .40, .97), c, (.84, .81, .75)); c = mezcla(nt, cerca((.20, -1.03, 1.50), .175, .95), c, (.050, .038, .034)); c = mezcla(nt, cerca((0, -1.33, 1.17), .235, .78), c, (.78, .40, .36))
    L(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62; b.inputs['Sheen Weight'].default_value = .2; return m
def m_comunes():
    return dict(blanco_ojo=liso('blanco_ojo', (.86, .86, .84), .12, 1.), pupila=liso('pupila', (.004,)*3, .08, 1.), brillo=m_brillo(), cuerno=liso('cuerno', (.66, .54, .36), .45), pezuna=liso('pezuna', (.055, .042, .036), .5), rosa=liso('rosa', (.76, .40, .36), .55), oscuro=liso('oscuro', (.07, .02, .02), .6))
def m_brillo(): m, e = m_luz('brillo', (1, 1, 1)); e.inputs[1].default_value = 1.6; return m

# ---------- vaca ----------
class Vaca:
    ORI = dict(cuerpo=(0, .1, .95), cuello=(0, -.46, 1.06), cabeza=(0, -.90, 1.40), quijada=(0, -1.06, 1.27), orejaD=(.17, -.93, 1.55), orejaI=(-.17, -.93, 1.55))
    def __init__(s, M):
        mv = m_vaca(); lados = (-1, 1); hocico = eu(-.62)
        f = [C('cuerpo', (0, .52, .93), (0, -.34, .93), .35, .33), S('cuerpo', (0, .08, .80), (.36, .52, .30)), S('cuerpo', (0, -.40, 1.02), (.25, .24, .28)), S('cuerpo', (0, .60, 1.08), (.26, .24, .20)),
             C('cuello', (0, -.50, 1.06), (0, -.84, 1.32), .23, .17), S('cuello', (0, -.62, .94), (.10, .20, .16)),
             S('cabeza', (0, -.98, 1.46), (.205, .20, .20)), C('cabeza', (0, -1.05, 1.40), (0, -1.27, 1.24), .165, .125), S('cabeza', (0, -1.30, 1.20), (.165, .115, .105))]
        for x in lados:
            f += [C(f'del{x}', (x*.19, -.38, .80), (x*.19, -.40, .42), .135, .085), C(f'del{x}', (x*.19, -.40, .42), (x*.19, -.40, .10), .078, .078), C(f'tras{x}', (x*.20, .60, .86), (x*.21, .56, .56), .20, .125), C(f'tras{x}', (x*.21, .58, .52), (x*.21, .63, .36), .095, .075), C(f'tras{x}', (x*.21, .63, .36), (x*.21, .60, .10), .072, .078)]
        s.piezas = [Pieza('vaca', f, mv, .07, .014, suav=.05)]
        s.piezas.append(Pieza('quijada', [S('quijada', (0, -1.24, 1.13), (.125, .125, .062)), C('quijada', (0, -1.02, 1.27), (0, -1.20, 1.14), .10, .075)], mv, .05, .010))
        for x, h in ((1, 'orejaD'), (-1, 'orejaI')): R = eu(0, x*.30, x*.15); s.piezas.append(Pieza('oreja', [S(h, (x*.30, -.93, 1.52), (.155, .035, .075), R)], mv, .03, .008)); s.piezas.append(Pieza('oreja2', [S(h, (x*.31, -.956, 1.517), (.115, .020, .050), R)], M['rosa'], .03, .007))
        s.piezas.append(Pieza('cuernos', [g for x in lados for g in (C('cabeza', (x*.10, -.92, 1.62), (x*.17, -.92, 1.70), .036, .028), C('cabeza', (x*.17, -.92, 1.70), (x*.175, -.93, 1.79), .028, .010))], M['cuerno'], .02, .007))
        s.piezas.append(Pieza('pezunas', [C(f'{q}{x}', (x*(.19 if q == 'del' else .21), y, .085), (x*(.19 if q == 'del' else .21), y-.02, .035), .088, .100) for x in lados for q, y in (('del', -.40), ('tras', .60))], M['pezuna'], .02, .010, extra=lambda P, d: np.maximum(d, -P[:, 2]+.002)))
        s.piezas.append(Pieza('ubre', [S('cuerpo', (0, .34, .56), (.17, .19, .13))]+[C('cuerpo', (x*.075, .30+.13*k, .47), (x*.08, .30+.13*k, .405), .026, .020) for x in lados for k in (0, 1)], M['rosa'], .03, .010))
        mo = dict(M, iris=liso('iris_v', (.10, .045, .02), .12, 1.), parpado=liso('parpado_v', (.30, .20, .17), .6))
        s.ojos = [Ojo((x*.128, -1.115, 1.515), .068, mo, x*.42, .74) for x in lados]
        s.fijos = []
        for x in lados: o = bolita('narina', (.026, .014, .034), M['oscuro'], 3); s.fijos.append((o, 'cabeza', Matrix.Translation((x*.068, -1.402, 1.235)) @ eu(-.35, 0, x*.35).to_4x4()))
        o = bolita('mechon', (.075, .055, .075), liso('mechon', (.045, .033, .028), .9), 4)
        for v in o.data.vertices: v.co *= 1+.22*noise.noise(v.co*30)+.12*noise.noise(v.co*75)
        s.fijos.append((o, 'cabeza', Matrix.Translation((0, -.985, 1.665)))); s.cola = poner('cola', bpy.data.meshes.new('cola')); s.mv = mv
        s.pasto = Malla(); rg = random.Random(3)
        for _ in range(46):
            x = rg.uniform(-.17, .17); sg = 1 if x > 0 else -1; u = np.linspace(0, 1, 6); L = rg.uniform(.10, .20); q = np.stack([x+sg*L*.75*u+rg.uniform(-.02, .02)*u, -1.33+.10*abs(x)-.05*u, 1.158-L*rg.uniform(.35, .9)*u**2+rg.uniform(-.008, .008)], 1); w = (.0065*(1-u)+.0008)[:, None]
            s.pasto.mas(np.stack([q-w*V3(0, .5, 1), q+w*V3(0, .5, 1)], 1).reshape(-1, 3), rejilla(6, 2), np.zeros((12, 3)))
        s.bocado = poner('bocado', s.pasto.a_mesh('bocado', M['pasto'])); s.fijos.append((s.bocado, 'quijada', Matrix()))
    def posar(s, raiz, t, cuello=(0, 0, 0), cabeza=(0, 0, 0), mastica=0., oreja=(0, 0), mira=(0, 0), cierra=0., respira=0., bocado=1.):
        """cuello y cabeza: (agacha, ladea, gira) en radianes"""
        O = s.ORI; H = {}; H['cuerpo'] = raiz @ Matrix.Translation((0, 0, .008*respira)); H['cuello'] = H['cuerpo'] @ en_eje(O['cuello'], eu(*cuello)); H['cabeza'] = H['cuello'] @ en_eje(O['cabeza'], eu(*cabeza))
        a = t*2*math.pi*1.55; H['quijada'] = H['cabeza'] @ Matrix.Translation((.020*mastica*math.sin(a), 0, 0)) @ en_eje(O['quijada'], eu(.10*mastica*(1+math.cos(a)), 0, .05*mastica*math.sin(a)))
        for h, g, x in (('orejaD', oreja[0], 1), ('orejaI', oreja[1], -1)): H[h] = H['cabeza'] @ en_eje(O[h], eu(0, x*g, 0))
        for x in (-1, 1):
            for q in ('del', 'tras'): H[f'{q}{x}'] = raiz
        for p in s.piezas: p.posar(H)
        for o, h, m0 in s.fijos: o.matrix_world = H[h] @ m0
        s.bocado.hide_render = bocado < .05; s.bocado.scale = s.bocado.scale*1
        for o in s.ojos: o.posar(H['cabeza'], mira, cierra, .55)
        m = Malla(); u = np.linspace(0, 1, 22); w = math.sin(t*2.6); lat = .30*u**1.5*np.sin(t*2.6-1.6*u)
        P = np.stack([lat, .80+.10*np.sin(math.pi*u*.9), 1.08-.72*u+.05*np.sin(math.pi*u)], 1); r = np.where(u < .74, .030-.014*u, .020+.050*np.sin(math.pi*np.clip((u-.74)/.26, 0, 1))**.8); r[-1] = .003
        d = np.repeat(P, 1, 0); tubo(m, P, r, 12); m.a[0] = np.where(np.repeat(u, 12)[:, None] > .72, V3(.20, -1.03, 1.50), V3(0, -1.03, 1.42)); q = s.cola.data; s.cola.data = m.a_mesh('cola', s.mv); bpy.data.meshes.remove(q); s.cola.matrix_world = raiz
        return H

# ---------- campesino ----------
class Campesino:
    HO, CO, MU = .27, .26, .078            # largo de brazo y antebrazo
    def __init__(s, M, piel=(.56, .30, .17)):
        s.brazos = {}; s.H1 = V3(.185, 0, 1.13); d = V3(.72, 0, -.69); d /= np.linalg.norm(d); s.K1 = s.H1+d*s.HO; s.W1 = s.K1+d*s.CO; s.dir = d
        s.P1 = V3(.105, 0, .70); s.R1 = V3(.120, -.01, .385); s.T1 = V3(.125, 0, .085)
        esp = lambda p, x: (p[0]*x, p[1], p[2]); s.tor = tor = [C('pecho', (0, .01, .93), (0, .01, 1.09), .165, .165), S('pecho', (0, .0, 1.10), (.215, .135, .115)), S('cadera', (0, -.015, .82), (.185, .165, .15))]
        mang = [g for x, l in ((1, 'D'), (-1, 'I')) for g in (C('brazo'+l, esp(s.H1, x), esp(s.K1, x), .078, .064), C('ante'+l, esp(s.K1, x), esp(s.K1+d*s.CO*.80, x), .062, .054))]
        camisa = tela('camisa', (.70, .33, .035), (.34, .10, .02), 11.); jean = tela('jean', (.055, .125, .27)); cuero = liso('bota', (.10, .042, .018), .38, .3); pi = m_piel(piel, [((x*.095, -.165, 1.385), .075, (.66, .22, .15)) for x in (-1, 1)]+[((0, -.225, 1.42), .06, (.66, .24, .16))])
        s.piezas = [Pieza('camisa', tor+mang, camisa, .05, .010, lambda P, d: np.maximum(d, .86-P[:, 2]), .03)]
        def peto(P, dd):       # overol: pantalon + pechera y tirantes que siguen el pecho
            t = funde([f[1](P) for f in tor], .05)-.018; x, y, z = P.T; ax = np.abs(x)
            pech = np.maximum(t, np.maximum(ax-.118, np.maximum(z-1.105, np.maximum(.80-z, y-.02)))); tir = np.maximum(t, np.maximum(np.abs(ax-.100)-.021, 1.0-z)); bajo = np.maximum(t, z-.915); esc = np.maximum(t, np.maximum(ax-(.118-.35*(z-.9)), np.maximum(z-1.10, np.maximum(.8-z, -y))))
            return np.minimum(np.minimum(np.minimum(dd, pech), np.minimum(tir, esc)), bajo)
        s.piezas.append(Pieza('overol', [S('cadera', (0, -.01, .79), (.198, .178, .145))]+[g for x, l in ((1, 'D'), (-1, 'I')) for g in (C('muslo'+l, esp(s.P1, x), esp(s.R1, x), .108, .082), C('pierna'+l, esp(s.R1, x), esp(s.T1+V3(0, 0, .10), x), .080, .078))]+[C('pecho', (0, .01, .95), (0, .01, 1.08), .13, .13)], jean, .035, .009, peto, .03, tor+[g for x, l in ((1, 'D'), (-1, 'I')) for g in (C('muslo'+l, esp(s.P1, x), esp(s.R1, x), .108, .082), C('pierna'+l, esp(s.R1, x), esp(s.T1+V3(0, 0, .10), x), .080, .078))]))
        s.piezas.append(Pieza('botas', [g for x, l in ((1, 'D'), (-1, 'I')) for g in (C('pie'+l, esp(s.T1+V3(0, .01, .16), x), esp(s.T1, x), .074, .066), S('pie'+l, esp(s.T1+V3(0, -.055, -.022), x), (.072, .135, .066)))], cuero, .04, .009, lambda P, d: np.maximum(d, .004-P[:, 2])))
        s.piezas.append(Pieza('munecas', [C('ante'+l, esp(s.K1+d*s.CO*.6, x), esp(s.W1, x), .044, .037) for x, l in ((1, 'D'), (-1, 'I'))], m_piel(piel), .01, .007))
        s.piezas.append(Pieza('botones', [S('pecho', (x*.098, -.165, 1.085), (.017, .012, .017)) for x in (-1, 1)], liso('boton', (.75, .55, .18), .25), .005, .004))
        # cabeza
        s.CZ = V3(0, 0, 1.24); f = [S('cabeza', (0, .0, 1.44), (.180, .180, .185)), S('cabeza', (0, -.025, 1.345), (.150, .150, .115)), C('cabeza', (0, .02, 1.14), (0, .0, 1.28), .072, .075)]+[S('cabeza', (x*.095, -.115, 1.375), (.062, .062, .055)) for x in (-1, 1)]+[S('cabeza', (0, -.200, 1.405), (.050, .062, .046)), S('cabeza', (0, -.13, 1.275), (.060, .055, .045))]
        s.piezas.append(Pieza('cara', f, pi, .035, .007)); s.piezas.append(Pieza('orejas', [S('cabeza', (x*.188, .010, 1.415), (.026, .040, .056)) for x in (-1, 1)], pi, .02, .006))
        pelo = liso('pelo', (.030, .017, .011), .6); f = [g for x in (-1, 1) for g in (C('cabeza', (x*.012, -.212, 1.352), (x*.075, -.200, 1.338), .030, .024), C('cabeza', (x*.075, -.200, 1.338), (x*.128, -.160, 1.350), .024, .006))]; s.piezas.append(Pieza('bigote', f, pelo, .02, .005))
        s.piezas.append(Pieza('cabello', [S('cabeza', (0, .025, 1.45), (.188, .178, .180))], pelo, .02, .008, lambda P, d: np.maximum(d, np.maximum(np.maximum(-P[:, 1]-.045, P[:, 2]-1.54), 1.36-P[:, 2]))))
        s.boca = Pieza('boca', [C('cabeza', (-.045, -.172, 1.305), (0, -.188, 1.292), .009, .013), C('cabeza', (0, -.188, 1.292), (.045, -.172, 1.305), .013, .009)], M['oscuro'], .008, .004); s.piezas.append(s.boca)
        verde = tela('panuelo', (.06, .36, .05)); s.piezas.append(Pieza('panuelo', [S('pecho', (0, .0, 1.205), (.118, .115, .042)), S('pecho', (0, -.120, 1.150), (.058, .024, .062))], verde, .03, .007))
        paja = tela('paja', (.74, .54, .24), rug=.8); s.sombrero = torno('sombrero', [(.004, .205), (.05, .207), (.095, .198), (.125, .172), (.142, .120), (.176, .030), (.186, .008), (.23, .000), (.29, -.004), (.335, .002), (.342, .008), (.335, .013), (.29, .008), (.23, .012), (.190, .016)], paja, onda=.030)
        s.cinta = torno('cinta', [(.1780, .002), (.1935, .004), (.1920, .028), (.1790, .066), (.1660, .068)], verde); T = Matrix.Translation((0, .012, 1.534)) @ eu(.05).to_4x4(); s.fijos = [(s.sombrero, 'cabeza', T), (s.cinta, 'cabeza', T)]
        mo = dict(M, iris=liso('iris_c', (.13, .055, .02), .12, 1.), parpado=pi); s.ojos = [Ojo((x*.070, -.142, 1.455), .044, mo, x*.10, .60) for x in (-1, 1)]
        s.cejas = [Pieza('ceja', [C('cabeza', (x*.040, -.190, 1.503), (x*.105, -.166, 1.505), .011, .008)], pelo, .01, .005) for x in (-1, 1)]
        # mano cerrada: el mango pasa por el eje Z local, el antebrazo llega desde -X
        g = [S('m', (-.034, 0, 0), (.036, .034, .050)), C('m', (-.078, 0, 0), (-.045, 0, 0), .037, .036)]
        for k in range(4):
            z = (k-1.5)*.025; an = np.radians([165, 95, 25, -45, -110]); p = [(.034*math.cos(a)*1.1, .034*math.sin(a), z) for a in an]; g += [C('m', p[i], p[i+1], .0145, .0135) for i in range(4)]
        g += [C('m', (-.040, -.022, .030), (-.005, -.046, .048), .016, .015), C('m', (-.005, -.046, .048), (.026, -.040, .040), .015, .013)]
        s.manos = [Pieza('mano', g, m_piel(piel), .010, .0045) for _ in (0, 1)]
    def tronco(s, cadera, giro, torso):
        G = Matrix.Rotation(giro, 3, 'Z'); c = Matrix.Translation(cadera) @ (G @ eu(torso[0]*.35, torso[1]*.35, torso[2]*.15)).to_4x4() @ Matrix.Translation((0, 0, -.74))
        return c, c @ en_eje((0, 0, .86), eu(torso[0]*.65, torso[1]*.65, torso[2]*.85))
    def posar(s, cadera, giro, torso, cabeza, pies, manos, mira=(0, 0), cierra=0., cejas=0., sonrie=0., raiz=None, cabezon=1., sentado=False, punta=(0, 0)):
        """cadera: posicion; giro: hacia donde mira; torso y cabeza: (agacha, ladea, gira); pies: [D, I] en el mundo; manos: [(punto, eje del mango)] D, I"""
        G = Matrix.Rotation(giro, 3, 'Z'); H = {}; H['cadera'] = Matrix.Translation(cadera) @ (G @ eu(torso[0]*.35, torso[1]*.35, torso[2]*.15)).to_4x4() @ Matrix.Translation((0, 0, -.74))
        H['pecho'] = H['cadera'] @ en_eje((0, 0, .86), eu(torso[0]*.65, torso[1]*.65, torso[2]*.85)); H['cabeza'] = H['pecho'] @ en_eje(s.CZ, eu(*cabeza)) @ Matrix.Translation(s.CZ) @ Matrix.Scale(cabezon, 4) @ Matrix.Translation(-Vector(s.CZ)); RZ = raiz or Matrix(); F = G @ Vector((0, -1, 0))
        for x, l, pie, (mano, eje) in ((1, 'D', pies[0], manos[0]), (-1, 'I', pies[1], manos[1])):
            e = lambda p: Vector((p[0]*x, p[1], p[2])); a = H['cadera'] @ e(s.P1); tob = Vector(pie)+Vector((0, 0, .085)); r, tob = ik(a, tob, (s.R1-s.P1).dot(s.R1-s.P1)**.5, np.linalg.norm(s.T1-s.R1), F+G @ Vector((x*(.10 if sentado else .35), 0, 0))+Vector((0, 0, .6 if sentado else 0))); n0 = Vector((0, -1, 0)); nv = lambda v: v.cross(G @ Vector((1, 0, 0))) if sentado else F      # sentado: el muslo puede quedar horizontal
            H['muslo'+l] = lleva(e(s.P1), e(s.R1)-e(s.P1), n0, a, r-a, nv(r-a)); H['pierna'+l] = lleva(e(s.R1), e(s.T1)-e(s.R1), n0, r, tob-r, nv(tob-r)); H['pie'+l] = Matrix.Translation(tob) @ (G @ eu(punta[0 if x > 0 else 1], 0, x*(.08 if sentado else .35))).to_4x4() @ Matrix.Translation(-e(s.T1))
            a = H['pecho'] @ e(s.H1); mano = Vector(mano); eje = Vector(eje).normalized(); zh = eje if eje.z > 0 else -eje; orto = lambda f: (f-zh*f.dot(zh)).normalized(); xh = orto(mano-a)
            polo = H['pecho'].to_3x3() @ Vector((1.25, .25, -.40) if x > 0 else (-.75, .55, -.55))
            for _ in range(8): c, mu = ik(a, mano-xh*s.MU, s.HO, s.CO, polo); xh = (xh+orto(mu-c)).normalized()
            c, mu = ik(a, mano-xh*s.MU, s.HO, s.CO, polo); n = polo; s.brazos[l] = (a, c, mu, H['pecho'].copy(), (mu-c).angle(xh))
            H['brazo'+l] = lleva(e(s.H1), e(s.K1)-e(s.H1), Vector((0, 1, 0)), a, c-a, n); H['ante'+l] = lleva(e(s.K1), e(s.W1)-e(s.K1), Vector((0, 1, 0)), c, mu-c, n)
            yh = zh.cross(xh); Hm = Matrix((xh, yh, zh)).transposed().to_4x4(); Hm.translation = mu+xh*s.MU; s.manos[0 if x > 0 else 1].posar({'m': RZ @ Hm @ (Matrix.Scale(-1, 4, (0, 1, 0)) if x > 0 else Matrix())})
        for h in H: H[h] = RZ @ H[h]
        for p in s.piezas: p.posar(H)
        for o, h, m0 in s.fijos: o.matrix_world = H[h] @ m0
        for o in s.ojos: o.posar(H['cabeza'], mira, cierra, .25-.2*cejas)
        for p in s.cejas: p.posar({'cabeza': H['cabeza'] @ Matrix.Translation((0, -.003*cejas, -.006+.010*cejas))})
        if hasattr(s, 'labio'):
            Q = {'cabeza': H['cabeza'] @ en_eje((0, -.18, 1.312), Matrix.Diagonal((.80+.25*sonrie, 1, .42+.63*sonrie)))}
            for p in (s.boca, s.labio, s.dien): p.posar(Q)
        else: s.boca.posar({'cabeza': H['cabeza'] @ en_eje((0, -.18, 1.297), Matrix.Diagonal((1+.35*sonrie, 1, 1+1.3*sonrie)))})
        return H

class Persona(Campesino):
    """Senora, nino y nina: mismo esqueleto del campesino con otra ropa y peinado."""
    def __init__(s, M, tipo, piel=(.60, .34, .20)):
        s.brazos = {}; s.H1 = V3(.170, 0, 1.12); d = V3(.72, 0, -.69); d /= np.linalg.norm(d); s.K1 = s.H1+d*s.HO; s.W1 = s.K1+d*s.CO; s.dir = d; s.P1 = V3(.095, 0, .70); s.R1 = V3(.105, -.01, .385); s.T1 = V3(.110, 0, .085); s.CZ = V3(0, 0, 1.24)
        esp = lambda p, x: (p[0]*x, p[1], p[2]); L = ((1, 'D'), (-1, 'I')); falda = tipo != 'nino'; pi = m_piel(piel, [((x*.095, -.165, 1.385), .080, (.74, .25, .18)) for x in (-1, 1)])
        col = dict(senora=((.62, .055, .10), (.62, .055, .10)), nino=((.10, .42, .62), (.20, .15, .09)), nina=((.86, .62, .10), (.52, .16, .50)))[tipo]; ropa = tela('ropa', col[0], (.92, .88, .80), 7. if tipo == 'nino' else 0); baja = tela('baja', col[1])
        tor = [C('pecho', (0, .01, .93), (0, .01, 1.09), .140, .142), S('pecho', (0, 0, 1.10), (.195, .125, .105)), S('cadera', (0, -.01, .84), (.165, .15, .13))]+([S('pecho', (x*.068, -.085, 1.055), (.078, .070, .072)) for x in (-1, 1)] if tipo == 'senora' else [])
        mang = [C('brazo'+l, esp(s.H1, x), esp(s.H1+d*.155, x), .078, .080) for x, l in L]; s.piezas = [Pieza('blusa', tor+mang, ropa, .05, .010, (lambda P, q: np.maximum(q, .845-P[:, 2])) if tipo == 'nino' else None, .03)]
        s.piezas.append(Pieza('brazos', [g for x, l in L for g in (C('brazo'+l, esp(s.H1+d*.165, x), esp(s.K1, x), .046, .046), C('ante'+l, esp(s.K1, x), esp(s.W1, x), .047, .037))], pi, .03, .008, None, .03))
        if falda:
            fa = [C('cadera', (0, -.005, .86), (0, -.005, .72), .155, .185), C('cadera', (0, -.005, .72), (0, -.01, .46), .185, .235)]; pl = lambda P, q: np.maximum(np.maximum(q-.010*np.sin(11*np.arctan2(P[:, 1], P[:, 0]))*np.clip((.8-P[:, 2])/.3, 0, 1), .40-P[:, 2]), P[:, 2]-.90)
            s.piezas.append(Pieza('falda', fa, baja, .05, .011, pl, .05)); s.piezas.append(Pieza('piernas', [g for x, l in L for g in (C('muslo'+l, esp(s.P1, x), esp(s.R1, x), .075, .062), C('pierna'+l, esp(s.R1, x), esp(s.T1, x), .060, .045))], pi, .03, .009))
        else: s.piezas.append(Pieza('pantalon', [S('cadera', (0, -.01, .80), (.175, .16, .13))]+[g for x, l in L for g in (C('muslo'+l, esp(s.P1, x), esp(s.R1, x), .098, .078), C('pierna'+l, esp(s.R1, x), esp(s.T1+V3(0, 0, .08), x), .076, .072))], baja, .035, .010, None, .03))
        if tipo == 'senora':
            def dela(P, q): a = np.abs(P[:, 0]); return np.maximum(np.maximum(q-.018, np.maximum(a-(.150+.05*np.clip(.8-P[:, 2], 0, 1)), P[:, 1]+.01)), np.maximum(.50-P[:, 2], P[:, 2]-.93))
            s.piezas.append(Pieza('delantal', fa+[S('cadera', (0, -.01, .84), (.165, .15, .13))], tela('delantal', (.86, .83, .74)), .05, .009, dela, .05))
        s.piezas.append(Pieza('zapatos', [S('pie'+l, esp(s.T1+V3(0, -.045, -.025), x), (.058, .115, .055)) for x, l in L]+[C('pie'+l, esp(s.T1+V3(0, .01, .03), x), esp(s.T1, x), .050, .050) for x, l in L], liso('zapato', (.16, .05, .03), .4, .3), .03, .009, lambda P, q: np.maximum(q, .004-P[:, 2])))
        f = [S('cabeza', (0, .0, 1.44), (.178, .178, .183)), S('cabeza', (0, -.028, 1.345), (.138, .142, .105)), C('cabeza', (0, .02, 1.10), (0, .0, 1.28), .060, .064)]+[S('cabeza', (x*.090, -.115, 1.372), (.060, .060, .052)) for x in (-1, 1)]+[S('cabeza', (0, -.190, 1.400), (.028, .036, .026)), S('cabeza', (0, -.130, 1.268), (.048, .045, .036))]
        s.fcara = f; s.piezas += [Pieza('cara', f, pi, .035, .007), Pieza('orejas', [S('cabeza', (x*.184, .010, 1.415), (.024, .036, .050)) for x in (-1, 1)], pi, .02, .006)]
        pelo = liso('pelo_p', (.040, .020, .012), .45); lim = {'senora': 1.33, 'nina': 1.33, 'nino': 1.40}[tipo]; f = [S('cabeza', (0, .020, 1.455), (.200, .192, .200))]; ex = lambda P, q: np.maximum(q, np.maximum(np.minimum(-P[:, 1]-.055, 1.555-.35*np.abs(P[:, 0])-P[:, 2]), lim-P[:, 2]))
        s.piezas.append(Pieza('cabello', f, pelo, .02, .008, ex))
        if tipo == 'senora': s.piezas += [Pieza('mono', [S('cabeza', (0, .090, 1.655), (.092, .088, .080))], pelo, .02, .008), Pieza('aretes', [S('cabeza', (x*.200, -.005, 1.352), (.017,)*3) for x in (-1, 1)], liso('arete', (.85, .62, .15), .2), .005, .005)]
        if tipo == 'nina': s.piezas += [Pieza('colitas', [g for x in (-1, 1) for g in (S('cabeza', (x*.235, .04, 1.47), (.060, .062, .066)), S('cabeza', (x*.275, .05, 1.385), (.052, .054, .080)))], pelo, .03, .008), Pieza('lazos', [S('cabeza', (x*.195, .035, 1.500), (.028, .040, .040)) for x in (-1, 1)], liso('lazo', (.80, .10, .16), .5), .01, .006)]
        if tipo == 'nino': s.piezas.append(Pieza('copete', [C('cabeza', (.02, -.12, 1.60), (-.05, -.17, 1.635), .050, .022), C('cabeza', (.05, -.08, 1.63), (.03, -.10, 1.69), .040, .014)], pelo, .03, .007))
        sup = lambda P: funde([q[1](P) for q in s.fcara], .035)
        def zona(aw, z0, al, gr, marco=0.):      # franja de la piel entre dos arcos (sonrisa)
            def g(P, q): u = P[:, 0]/aw; c = z0+3.2*P[:, 0]**2; return np.maximum(np.maximum(np.abs(sup(P))-gr, np.maximum(P[:, 2]-c-marco, c-al*np.clip(1-u*u, 0, 1)-marco-P[:, 2])), np.maximum(np.abs(P[:, 0])-aw-marco, P[:, 1]+.05))
            return g
        caj = [S('cabeza', (0, -.16, 1.315), .075)]; labio = liso('labio', (.60, .07, .08), .4) if tipo == 'senora' else liso('labio_n', (.42, .13, .09), .5)
        s.boca = Pieza('boca', caj, M['oscuro'], .01, .0032, zona(.052, 1.316, .036, .0050)); s.labio = Pieza('labio', caj, labio, .01, .0032, zona(.052, 1.316, .036, .0034, .0065)); s.dien = Pieza('dientes', caj, M['blanco_ojo'], .01, .0030, zona(.043, 1.3145, .012, .0066))
        mo = dict(M, iris=liso('iris_p', (.15, .065, .025), .12, 1.), parpado=pi); s.ojos = [Ojo((x*.068, -.140, 1.450), .047, mo, x*.10, .64) for x in (-1, 1)]; s.fijos = []
        s.cejas = [Pieza('ceja', [C('cabeza', (x*.042, -.178, 1.520), (x*.100, -.156, 1.522), .008, .006)], pelo, .01, .0045) for x in (-1, 1)]
        if tipo == 'senora': s.piezas.append(Pieza('pestanas', [C('cabeza', (x*.108, -.158, 1.470), (x*.128, -.160, 1.488), .0055, .003) for x in (-1, 1)], pelo, .004, .003))
        g = [S('m', (-.034, 0, 0), (.036, .034, .050)), C('m', (-.078, 0, 0), (-.045, 0, 0), .037, .036)]
        for k in range(4):
            z = (k-1.5)*.025; an = np.radians([165, 95, 25, -45, -110]); p = [(.034*math.cos(a)*1.1, .034*math.sin(a), z) for a in an]; g += [C('m', p[i], p[i+1], .0145, .0135) for i in range(4)]
        g += [C('m', (-.040, -.022, .030), (-.005, -.046, .048), .016, .015), C('m', (-.005, -.046, .048), (.026, -.040, .040), .015, .013), C('m', (-.01, 0, -.030), (-.01, 0, .030), .028, .028)]; s.manos = [Pieza('mano', g, m_piel(piel), .010, .0045) for _ in (0, 1)]

class Perro:
    def __init__(s, M):
        pe = m_piel((.60, .34, .13), [((0, -.50, .53), .16, (.90, .84, .72)), ((0, -.26, .30), .19, (.90, .84, .72))]+[((x*.08, y, .02), .12, (.90, .84, .72)) for x in (-1, 1) for y in (-.17, .22)])
        f = [C('cuerpo', (0, .20, .37), (0, -.15, .39), .108, .125), S('cuerpo', (0, -.21, .40), (.105, .09, .13)), C('cabeza', (0, -.20, .46), (0, -.29, .58), .090, .095), S('cabeza', (0, -.33, .63), (.130, .120, .118)), C('cabeza', (0, -.39, .59), (0, -.51, .565), .074, .056)]
        for x in (-1, 1):
            for q, y in (('d', -.17), ('t', .20)): f += [C(f'{q}{x}', (x*.078, y, .32), (x*.078, y+(.02 if q == 't' else 0), .05), .056 if q == 'd' else .066, .040), S(f'{q}{x}', (x*.078, y-.025, .035), (.046, .062, .036))]
        s.piezas = [Pieza('perro', f, pe, .05, .010, lambda P, q: np.maximum(q, .002-P[:, 2]), .035), Pieza('cola_p', [C('cola', (0, .28, .42), (0, .38, .54), .034, .030), C('cola', (0, .38, .54), (0, .37, .66), .030, .016)], pe, .03, .008), Pieza('orejas_p', [g for x in (-1, 1) for g in (S(f'oreja{x}', (x*.130, -.300, .665), (.030, .055, .050)), S(f'oreja{x}', (x*.155, -.305, .580), (.024, .050, .085)))], liso('oreja_p', (.24, .11, .04), .7), .03, .008), Pieza('collar', [S('cabeza', (0, -.232, .497), (.128, .126, .026), eu(.64))], liso('collar', (.06, .40, .06), .5), .01, .006), Pieza('lengua', [S('cabeza', (.0, -.525, .515), (.026, .034, .012), eu(.5))], M['rosa'], .01, .004)]
        s.nariz = bolita('nariz', (.030, .024, .022), M['pupila'], 3); s.ojos = [Ojo((x*.058, -.425, .665), .034, dict(M, iris=liso('iris_d', (.10, .04, .015), .12, 1.), parpado=pe), x*.2, .72) for x in (-1, 1)]
    def posar(s, raiz, t, cabeza=(0, 0, 0), mira=(0, 0), cierra=0., feliz=1.):
        H = {k: raiz for k in ('cuerpo', 'd1', 'd-1', 't1', 't-1')}; H['cuerpo'] = raiz @ Matrix.Translation((0, 0, .004*math.sin(t*9))); H['cabeza'] = H['cuerpo'] @ en_eje((0, -.20, .46), eu(*cabeza)); H['cola'] = H['cuerpo'] @ en_eje((0, .27, .41), eu(0, .55*feliz*math.sin(t*17), 0))
        for x in (-1, 1): H[f'oreja{x}'] = H['cabeza'] @ en_eje((x*.12, -.30, .70), eu(0, x*(-.06+.08*math.sin(t*9+x)), 0))
        for p in s.piezas: p.posar(H)
        s.nariz.matrix_world = H['cabeza'] @ Matrix.Translation((0, -.563, .592))
        for o in s.ojos: o.posar(H['cabeza'], mira, cierra, .2)

class Gallina:
    def __init__(s, M, col=(.50, .15, .03)):
        pl = tela('pluma', col); cr = liso('cresta', (.72, .03, .03), .45); na = liso('pico', (.90, .48, .05), .4)
        s.piezas = [Pieza('gallina', [S('cuerpo', (0, .02, .215), (.110, .150, .110)), C('cuerpo', (0, .12, .25), (0, .22, .38), .070, .030), C('cuerpo', (0, .12, .24), (0, .25, .32), .060, .026), C('cabeza', (0, -.08, .265), (0, -.125, .385), .066, .046), S('cabeza', (0, -.13, .405), (.052, .055, .052))], pl, .05, .008, None, .03), Pieza('alas', [S('cuerpo', (x*.100, .040, .225), (.026, .105, .066), eu(.25)) for x in (-1, 1)], tela('ala', tuple(.6*c for c in col)), .02, .007),
                    Pieza('cresta', [S('cabeza', (0, -.155+.035*k, .462+.010*(k == 1)), (.012, .022, .026)) for k in range(3)]+[S('cabeza', (0, -.178, .358), (.012, .014, .026))], cr, .012, .005), Pieza('pico', [C('cabeza', (0, -.175, .402), (0, -.220, .392), .018, .004)], na, .005, .004), Pieza('patas', [g for x in (-1, 1) for g in ([C('patas', (x*.045, .01, .13), (x*.045, .01, .015), .011, .009)]+[C('patas', (x*.045, .01, .012), (x*.045+dx, -.055, .008), .008, .005) for dx in (-.03, 0, .03)])], na, .008, .005)]
        s.ojos = [Ojo((x*.043, -.160, .418), .015, dict(M, iris=M['pupila'], parpado=pl), x*1.0, .7) for x in (-1, 1)]
    def posar(s, raiz, t, pica=0., gira=0.):
        H = {'patas': raiz, 'cuerpo': raiz @ en_eje((0, .02, .15), eu(.75*pica))}; H['cabeza'] = H['cuerpo'] @ en_eje((0, -.06, .26), eu(.95*pica, 0, gira))
        for p in s.piezas: p.posar(H)
        for o in s.ojos: o.posar(H['cabeza'], (0, 0), 0., .1)
