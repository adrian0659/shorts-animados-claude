"""Ariete, escena 3 (7 s): la bomba en corte. El agua acelera, cierra la valvula de golpe y el empujon abre la segunda.
  python3 escena3.py --foto 20,100,130 --muestras 12
  python3 escena3.py --todo --parte 0/2     (retoma donde quedo)
"""
import os, sys, time, argparse
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI))
from campo3d import *
FPS, N = 24, 168
ap = argparse.ArgumentParser()
ap.add_argument('--foto', default=''); ap.add_argument('--todo', action='store_true')
ap.add_argument('--escala', type=int, default=50); ap.add_argument('--muestras', type=int, default=14); ap.add_argument('--parte', default='0/1')
A = ap.parse_args(); PI, PN = map(int, A.parte.split('/'))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene

# ---------- fisica del ciclo (integrada a 480 Hz) ----------
T1, T2, T3 = 5.12, 5.24, 6.45          # se cierra la 1 / abre la 2 / se cierra la 2
tt = np.arange(0, 7.2, 1/480)
va = np.where(tt < T1, .10+1.45*np.clip((tt-1.2)/(T1-1.2), 0, 1)**1.7, 0)          # velocidad hacia la valvula 1 (m/s)
vb = np.where((tt > T2) & (tt < T3), .62*(1-(tt-T2)/(T3-T2))**.7, 0)               # empujon hacia la valvula 2
SA, SB = np.cumsum(va)/480, np.cumsum(vb)/480
en = lambda arr, t: float(np.interp(t, tt, arr))

# ---------- materiales ----------
def metal(nombre, col, rug, esc=60):
    m, nt, b = mat(nombre); co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']; n = ruido(nt, esc, 6, co)
    nt.links.new(rampa(nt, n, [(.3, tuple(.62*c for c in col)), (.65, col)]), b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = 1; nt.links.new(rampa(nt, n, [(.3, (rug+.18,)*3), (.7, (rug,)*3)]), b.inputs['Roughness'])
    relieve(nt, b, (n, .0008, .35)); return m
M = dict(tierra=m_tierra(), tallo=m_liso('tallo', (.10, .20, .045), (.23, .33, .10), 40), pec=m_liso('pec', (.36, .045, .03), (.42, .16, .05), 30), hoja=m_hoja(),
         pasto=m_liso('pasto', (.07, .17, .022), (.19, .30, .05), 3, .7), piedra=m_liso('piedra', (.20, .18, .16), (.45, .41, .36), 14, .75),
         acero=metal('acero', (.56, .60, .64), .30), laton=metal('laton', (.88, .60, .22), .22), goma=m_liso('goma', (.02,)*3, (.035,)*3, 50, .6),
         corte=m_liso('corte', (.62, .64, .66), (.74, .76, .78), 40, .55), cemento=m_liso('cemento', (.42, .40, .37), (.60, .58, .54), 45, .9),
         madera=m_liso('madera', (.20, .11, .05), (.34, .20, .10), 12, .8), tanque=m_liso('tanque', (.03, .16, .42), (.04, .20, .50), 3, .4))
def m_agua():
    """Agua translucida; el frente de presion la tine de naranja y viaja aguas arriba."""
    m, nt, b = mat('agua'); L = nt.links.new; co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']; s = nt.nodes.new('ShaderNodeSeparateXYZ'); L(co, s.inputs[0])
    val = [nodo(nt, 'ShaderNodeValue') for _ in range(2)]
    di = nodo(nt, 'ShaderNodeMath', operation='SUBTRACT'); L(s.outputs[0], di.inputs[0]); L(val[0].outputs[0], di.inputs[1])
    mr = nodo(nt, 'ShaderNodeMapRange'); L(di.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = .07
    p = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY'); L(mr.outputs[0], p.inputs[0]); L(val[1].outputs[0], p.inputs[1])
    # el agua que ya paso la valvula 1 no tiene presion
    ar = nodo(nt, 'ShaderNodeMath', operation='GREATER_THAN'); L(s.outputs[2], ar.inputs[0]); ar.inputs[1].default_value = .115+.150-.002
    iz = nodo(nt, 'ShaderNodeMath', operation='LESS_THAN'); L(s.outputs[0], iz.inputs[0]); iz.inputs[1].default_value = .10
    iz2 = nodo(nt, 'ShaderNodeMath', operation='GREATER_THAN'); L(s.outputs[0], iz2.inputs[0]); iz2.inputs[1].default_value = -.06
    y1 = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY'); L(ar.outputs[0], y1.inputs[0]); L(iz.outputs[0], y1.inputs[1]); y2 = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY'); L(y1.outputs[0], y2.inputs[0]); L(iz2.outputs[0], y2.inputs[1])
    no = nodo(nt, 'ShaderNodeMath', operation='SUBTRACT'); no.inputs[0].default_value = 1; L(y2.outputs[0], no.inputs[1]); p0 = p; p = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY'); L(p0.outputs[0], p.inputs[0]); L(no.outputs[0], p.inputs[1])
    c = mezcla(nt, p.outputs[0], (.035, .30, .62), (1., .20, .01)); L(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .08
    L(c, b.inputs['Emission Color']); q = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L(p.outputs[0], q.inputs[0]); q.inputs[1].default_value = .35; q.inputs[2].default_value = .10; L(q.outputs[0], b.inputs['Emission Strength'])
    tr = nodo(nt, 'ShaderNodeBsdfTransparent'); L(mezcla(nt, p.outputs[0], (.50, .80, .97), (1., .55, .22)), tr.inputs[0])
    mx = nodo(nt, 'ShaderNodeMixShader'); mx.inputs[0].default_value = .50; L(tr.outputs[0], mx.inputs[1]); L(b.outputs[0], mx.inputs[2]); L(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return m, val
M['agua'], PRES = m_agua()
def m_gota(nombre, col, alfa, emi):
    m, nt, b = mat(nombre); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = .08; b.inputs['Alpha'].default_value = alfa
    b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emi; return m
M['gota'] = m_gota('gota', (.72, .88, .97), .75, .12); M['estela'] = m_gota('estela', (.86, .96, 1.), .9, .55)
def m_rio():
    m, nt, b = mat('rio'); L = nt.links.new; co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']; mp = nodo(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.2, 8, 1); L(co, mp.inputs[0])
    n = ruido(nt, 2.6, 6, mp.outputs[0]); L(rampa(nt, n, [(.4, (.05, .17, .17)), (.62, (.12, .30, .30)), (.75, (.75, .85, .86))]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .07
    relieve(nt, b, (n, .035, .8)); return m, mp
M['rio'], RIO = m_rio()
M['aro'], EMI = m_luz('aro', (1., .36, .02)); M['golpe'], EMG = m_luz('golpe', (1., .75, .35))

# ---------- bomba en corte (booleanas) ----------
ZB, R1, W = .115, .046, .008          # eje del cuerpo, radio interior, pared
X2 = .235                              # posicion de la valvula 2
S1, S2 = ZB+.150, ZB+.085              # asientos
def prim(p, q, r, seg=56):
    p, q = Vector(p), Vector(q); d = q-p; bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d.length)
    me = bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free(); o = poner('c', me); o.matrix_world = Matrix.Translation((p+q)/2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); return o
def bola(p, r):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=56, v_segments=28, radius=r); me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); o = poner('b', me); o.location = p; return o
def caja(c, t, ma=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); me = bpy.data.meshes.new('k'); bm.to_mesh(me); bm.free(); o = poner('k', me); o.location = c; o.scale = t
    if ma: me.materials.append(ma)
    return o
def bul(a, b, op):
    m = a.modifiers.new('x', 'BOOLEAN'); m.object = b; m.operation = op; m.solver = 'MANIFOLD'; bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get())); a.modifiers.clear(); a.data = me; bpy.data.objects.remove(b); return a
def unir(l):
    a = l[0]
    for b in l[1:]: bul(a, b, 'UNION')
    return a
from mathutils import Matrix
CODO = Vector((-.23, 0, ZB)); LEJ = Vector((-1.9, 0, ZB+.62)); FIN = Vector((X2+.17, 0, 1.3)); CO2 = Vector((X2, 0, ZB+.335)); R3 = .021
def interior(e):   # e = holgura: 0 agua/hueco
    return [prim(CODO, (X2, 0, ZB), R1-e), bola(CODO, R1-e), prim(CODO, LEJ, R1-e-.0003), bola((X2, 0, ZB), R1-e-.0002),
            prim((0, 0, ZB), (0, 0, S1-.004), R1-e-.0004), prim((0, 0, S1-.03), (0, 0, S1+.02), .031-e), prim((0, 0, S1+.0085), (0, 0, S1+.045+(.02 if e == 0 else -.012)), R1-e-.0006),
            prim((X2, 0, ZB), (X2, 0, S2-.004), R1-e-.0005), prim((X2, 0, S2-.03), (X2, 0, S2+.03), .026-e), prim((X2, 0, S2+.0085), (X2, 0, ZB+.235), .040-e),
            prim((X2, 0, ZB+.2), CO2, R3-e), bola(CO2, R3-e+.0002), prim(CO2, FIN, R3-e-.0002)]
def bomba():
    ext = [prim(CODO, (X2, 0, ZB), R1+W), bola(CODO, R1+W+.002), prim(CODO, LEJ, R1+W-.0005), bola((X2, 0, ZB), R1+W+.001), prim((0, 0, ZB), (0, 0, S1+.045), R1+W+.0007),
           prim((X2, 0, ZB), (X2, 0, ZB+.243), R1+W-.0008), prim((X2, 0, ZB+.21), CO2, R3+W-.002), bola(CO2, R3+W), prim(CO2, FIN, R3+W-.0025)]
    # bridas
    d = (LEJ-CODO).normalized()
    ext += [prim(CODO+d*.05, CODO+d*.062, .078), prim(CODO+d*.0635, CODO+d*.0755, .078), prim((0, 0, S1-.004), (0, 0, S1+.0065), .080), prim((0, 0, S1-.017), (0, 0, S1-.0055), .080),
            prim((X2, 0, S2-.004), (X2, 0, S2+.0065), .077), prim((X2, 0, S2-.017), (X2, 0, S2-.0055), .077), prim((X2, 0, ZB+.262), (X2, 0, ZB+.29), .036, 6)]
    e = unir(ext); i = unir(interior(0)); bul(e, i, 'DIFFERENCE'); bul(e, caja((0, -.5, .5), (6, 1, 4)), 'DIFFERENCE')
    me = e.data; me.materials.clear(); me.materials.append(M['acero']); me.materials.append(M['corte']); me.shade_smooth(); me.set_sharp_from_angle(angle=.55)
    mw = e.matrix_world.copy(); mz = mw.to_3x3()
    for p in me.polygons:
        if (mz @ p.normal).y < -.98 and abs((mw @ p.center).y) < .0004: p.material_index = 1; p.use_smooth = False
    a = unir(interior(.0009)); bul(a, caja((0, -.4985, .5), (6, 1, 4)), 'DIFFERENCE'); a.data.materials.clear(); a.data.materials.append(M['agua']); a.data.shade_smooth(); a.data.set_sharp_from_angle(angle=.55)
    a.matrix_world = a.matrix_world   # el material usa coordenadas de objeto: se hornean
    a.data.transform(a.matrix_world); a.matrix_world = Matrix()
    # tornillos de las bridas (solo atras del corte)
    for (cx, z, r) in ((0, S1, .068), (X2, S2, .066)):
        for k in range(5):
            an = math.pi*(k+.5)/5
            for (z0, z1, rr) in ((z-.026, z+.017, .0042), (z+.0066, z+.0135, .0082), (z-.0235, z-.0172, .0082)):
                o = prim((cx+r*math.cos(an), r*math.sin(an), z0), (cx+r*math.cos(an), r*math.sin(an), z1), rr, 6 if rr > .005 else 16); o.data.materials.append(M['laton'])
bomba()

# valvulas (enteras, para que se lean). Origen: cara de la goma
def valvula(nombre, r, arriba, largo):
    ps = []; s = 1 if arriba else -1
    for (z0, z1, rr, ma, sg) in ((0, -s*.006, r, 'goma', 48), (-s*.006, -s*.013, r*.94, 'laton', 48), (-s*.013, -s*.021, r*.34, 'laton', 6), (0, s*.006, r*.40, 'laton', 6), (0, s*largo, .0044, 'acero', 20)):
        o = prim((0, 0, z0), (0, 0, z1), rr, sg); o.data.materials.append(M[ma]); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=.6); ps.append(o)
    if arriba:   # contrapeso con tuercas
        for (z0, z1, rr, sg) in ((largo-.030, largo-.012, .021, 40), (largo-.040, largo-.0305, .010, 6), (largo-.0115, largo-.003, .010, 6)):
            o = prim((0, 0, z0), (0, 0, z1), rr, sg); o.data.materials.append(M['laton']); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=.6); ps.append(o)
    return [(o, o.matrix_world.copy()) for o in ps]
V1 = valvula('v1', .040, True, .150); V2 = valvula('v2', .034, False, .040)
# guia del vastago de la valvula 1
for a in (0, math.pi/2):
    o = caja((0, .012 if a else 0, S1+.062), (.112 if not a else .012, .012 if not a else .10, .006), M['acero'])
# base de cemento y abrazaderas
caja((.06, .03, .018), (.62, .27, .05), M['cemento'])
for x in (-.13, .115): caja((x, .03, .055), (.03, .10, .035), M['madera'])

# ---------- terreno ----------
def riz(y): return float(suave(y, .42, .60)*(1-suave(y, 1.35, 1.6)))
def suelo_z(x, y): return .020*fr((x, y, 3), 5)+.008*fr((x, y, 9), 26, 3)-.16*riz(y+.08*math.sin(x*2.2))-.004
def suelo():
    m = Malla(); X = np.linspace(-1.9, 1.9, 420); ys = 2.7*np.linspace(1, 0, 170)**1.5-.135; zs = np.linspace(0, 1, 170)[1:]; V = []
    bor = [.014*fr((x, 0, 5), 14, 3) for x in X]
    for y in ys:
        for x, b in zip(X, bor): V.append((x, y+(b if y < -.03 else 0), suelo_z(x, y)))
    for q in zs:
        for x, b in zip(X, bor):
            z = suelo_z(x, -.135)-q*1.1; V.append((x, -.135+b*(1-min(q*8, 1))-.04*fr((x, 1.3, z*.75), 5)-.015*abs(fr((x, 7, z), 26, 4))-.010*min(q*14, 1), z))
    m.mas(V, rejilla(len(ys)+len(zs), len(X))[:, ::-1], np.zeros((len(V), 3))); poner('suelo', m.a_mesh('suelo', M['tierra']))
    r = Malla(); G = [(x, y, -.075) for y in np.linspace(.3, 1.8, 6) for x in np.linspace(-3, 3, 6)]; r.mas(G, rejilla(6, 6)[:, ::-1], np.zeros((36, 3))); poner('rio', r.a_mesh('rio', M['rio']))
suelo()
def fondo():
    m = Malla(); s = 60.
    def zc(x, y): return -.02+2.6*float(suave(y, 5, 26))+.05*max(y-26, 0)+.25*fr((x*.1, y*.1, 2), 1, 3)*float(suave(y, 4, 12))
    Y = 2.45+90*np.linspace(0, 1, 60)**2; X = np.linspace(-s, s, 60)
    m.mas([(x, y, zc(x, y)) for y in Y for x in X], rejilla(60, 60)[:, ::-1], np.zeros((3600, 3))); poner('campo', m.a_mesh('campo', M['pasto']))
    rg = random.Random(8)
    ic = bpy.data.meshes.new('copa'); bm = bmesh.new()
    for _ in range(9):
        r0 = bmesh.ops.create_icosphere(bm, subdivisions=5, radius=rg.uniform(1.1, 2.))['verts']; c = Vector((rg.uniform(-2, 2), rg.uniform(-1.4, 1.4), rg.uniform(2.6, 5)))
        for v in r0: v.co = v.co*(1+.30*noise.noise(v.co*1.7+c)+.22*noise.noise(v.co*5+c)+.16*noise.noise(v.co*13+c))+c
    bm.to_mesh(ic); bm.free(); ic.shade_smooth(); ic.materials.append(m_liso('copa', (.030, .085, .022), (.10, .19, .045), 6, .8))
    for _ in range(60):
        y = rg.uniform(20, 60); x = rg.uniform(-.6, .6)*y
        if abs(x-2.3) < 3 and y < 30: continue
        o = poner('arbol', ic); o.location = (x, y, zc(x, y)-.3); o.scale = (rg.uniform(.4, .8),)*3; o.rotation_euler[2] = rg.uniform(0, 6)
    # tanque en la loma: a donde sube el agua
    x, y = 2.1, 15.; z = zc(x, y)
    for a in (-.55, .55):
        for b in (-.55, .55): caja((x+a, y+b, z+.7), (.12, .12, 1.6), M['madera'])
    caja((x, y, z+1.5), (1.5, 1.5, .1), M['madera']); o = prim((x, y, z+1.55), (x, y, z+2.75), .66); o.data.materials.append(M['tanque']); o = prim((x, y, z+2.75), (x, y, z+2.9), .45); o.data.materials.append(M['tanque'])
    # matas en la otra orilla, pasto y piedras
    var = []
    for k in range(3):
        a, p, h = Malla(), Malla(), Malla()
        for j in range(2): planta(a, p, h, (0, 0, 0), .60+.10*k, 1., 80+k*3+j, 18, .19, r0=.012, inc=(.3*(1-2*j), .1))
        var.append((a.a_mesh('vt', M['tallo']), p.a_mesh('vp', M['pec']), h.a_mesh('vh', M['hoja'])))
    for _ in range(85):
        y = rg.uniform(2.0, 9); x = rg.uniform(-1, 1)*(1.0+.40*y); e = rg.uniform(.7, 1.2); r = rg.uniform(0, 6.28)
        for me in var[rg.randrange(3)]: o = poner('mata', me); o.location = (x, y, zc(x, y) if y > 2.5 else 0); o.scale = (e,)*3; o.rotation_euler = (0, 0, r)
    tm = Malla()
    for _ in range(18):
        a = rg.uniform(0, 6.28); L = rg.uniform(.03, .09); s_ = np.linspace(0, 1, 5); w = .0022*(1-s_)+.0002
        c = np.stack([np.cos(a)*L*.5*s_**2, np.sin(a)*L*.5*s_**2, L*s_], 1)+np.array([rg.uniform(-.014, .014), rg.uniform(-.014, .014), 0]); pe = np.array([-math.sin(a), math.cos(a), 0])
        tm.mas(np.stack([c-pe*w[:, None], c+pe*w[:, None]], 1).reshape(-1, 3), rejilla(5, 2), np.zeros((10, 3)))
    pasto = tm.a_mesh('mata', M['pasto']); pi = bpy.data.meshes.new('pi'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    for v in bm.verts: v.co *= 1+.40*noise.noise(v.co*1.3)+.06*noise.noise(v.co*6)
    bm.to_mesh(pi); bm.free(); pi.shade_smooth(); pi.materials.append(M['piedra'])
    for _ in range(1500):
        x = rg.uniform(-1.7, 1.7); y = -.12+2.6*rg.random()**1.3
        if riz(y) > .25 or (-.27 < x < .39 and y < .18): continue
        o = poner('m', pasto); o.scale = (rg.uniform(.5, 1.15),)*3; o.location = (x, y, suelo_z(x, y)); o.rotation_euler[2] = rg.uniform(0, 6)
    for _ in range(150):   # piedras del cauce
        x = rg.uniform(-1.7, 1.7); y = rg.choice((rg.gauss(.50, .05), rg.gauss(1.5, .08), rg.uniform(.6, 1.4))); e = rg.uniform(.02, .075)
        o = poner('p', pi); o.scale = (e*1.3, e, e*.75); o.location = (x, y, max(suelo_z(x, y), -.10)+e*.15); o.rotation_euler = (0, 0, rg.uniform(0, 6))
    for _ in range(40):    # piedritas en el corte de tierra
        x = rg.uniform(-.9, .9); z = rg.uniform(-.85, -.05); e = rg.uniform(.005, .018)
        o = poner('p', pi); o.scale = (e*1.3, e*.7, e); o.location = (x, -.135-.04*fr((x, 1.3, z*.75), 5)-.015*abs(fr((x, 7, z), 26, 4))-.010, z); o.rotation_euler = (0, rg.uniform(-.6, .6), 0)
fondo(); cielo()

# ---------- lo que se mueve ----------
mov = {k: poner('mov_'+k, bpy.data.meshes.new(k)) for k in ('estela', 'gota', 'aro', 'golpe')}
for k in ('aro', 'golpe', 'estela'): mov[k].visible_shadow = False
def camino(ps, n=400):   # polilinea con esquinas redondeadas, por longitud de arco
    P = np.array(ps, float); Q = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        r = .035; u = b+(a-b)/np.linalg.norm(a-b)*r; w = b+(c-b)/np.linalg.norm(c-b)*r; s = np.linspace(0, 1, 9)[:, None]; Q += list((1-s)**2*u+2*s*(1-s)*b+s**2*w)
    Q.append(P[-1]); Q = np.array(Q); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; s = np.linspace(0, L[-1], n)
    return s, np.stack([np.interp(s, L, Q[:, i]) for i in range(3)], 1)
u0 = np.array(CODO)+(np.array(LEJ)-np.array(CODO))*.35
CA = camino([u0, CODO, (0, 0, ZB), (0, 0, S1-.034)]); CB = camino([u0, CODO, (X2, 0, ZB), CO2, np.array(CO2)+(np.array(FIN)-np.array(CO2))*.7])
RG = np.random.default_rng(3)
def radio(P):  # radio libre en cada punto del camino
    r = np.full(len(P), R1); arr = P[:, 2] > ZB+.05; b = arr & (P[:, 0] > X2-.03)
    r[b & (np.abs(P[:, 2]-S2) < .014)] = .024; r[b & (P[:, 2] > S2+.014)] = .038; r[b & (P[:, 2] > ZB+.225)] = R3; return r
EA = dict(f=RG.random(190), l=RG.uniform(-.9, .9, 190), y=RG.random(190), r=RG.uniform(.0009, .0021, 190))
EB = dict(f=RG.random(150), l=RG.uniform(-.85, .85, 150), y=RG.random(150), r=RG.uniform(.0009, .0019, 150))
def estelas(m, C, E, S, v, vis):
    s, P = C; LT = s[-1]
    for f, l, y, r in zip(E['f'], E['l'], E['y'], E['r']):
        c = (f*LT+S*(1-.35*l*l)) % LT; lg = .006+.050*v; q = np.linspace(max(c-lg, 0), c, 6)
        p = np.stack([np.interp(q, s, P[:, i]) for i in range(3)], 1); d = np.gradient(p, axis=0) if lg > 1e-4 and q[-1]-q[0] > 1e-4 else np.tile([1., 0, 0], (6, 1)); d /= np.linalg.norm(d, axis=1, keepdims=True)+1e-9
        if not vis(p[-1]): continue
        ra = radio(p)-.004; no = np.stack([-d[:, 2], np.zeros(6), d[:, 0]], 1); p = p+no*(l*ra)[:, None]; p[:, 1] = .0025+.6*y*ra*math.sqrt(1-l*l)
        tubo(m, p, r*np.array([.15, .6, .9, 1, .85, .2])*(1 if v > .02 else 1.2), 6)
# salpicaduras: nacen segun el caudal que sale por la valvula 1
NG = 9000; GT = RG.uniform(-.4, 7, NG); GQ = np.interp(GT, tt, va, left=.1); keep = RG.random(NG) < .06+.94*(GQ/1.55); GT, GQ = GT[keep], GQ[keep]; n = len(GT)
GA = RG.uniform(0, 2*math.pi, n); GR = RG.uniform(.030, .050, n); GU = (.25+.95*GQ/1.55)*RG.uniform(.55, 1.25, n); GH = (.12+.42*GQ/1.55)*RG.uniform(.4, 1.3, n); GS = RG.uniform(.0009, .0036, n)*(.7+.3*GQ/1.55)
BOCA = S1+.046
def estado(f):
    t = f/FPS; v, w = en(va, t), en(vb, t); K = {k: Malla() for k in mov}
    ab1 = 1-float(suave(t, T1-.10, T1)); ab1 = ab1-.0*w; tiem = .0012*math.sin(t*70)*min(v, 1.2)*ab1
    z1 = S1-.0045-.030*ab1+tiem-.004*float(suave(v, .5, 1.5))*-1*ab1
    z2 = S2+.0072+.026*float(suave(t, T2-.04, T2+.07)*(1-suave(t, T3-.12, T3)))
    for L_, x, z in ((V1, 0, z1), (V2, X2, z2)):
        for o, m0 in L_: o.matrix_world = Matrix.Translation((x, 0, z)) @ m0
    estelas(K['estela'], CA, EA, en(SA, t), v, lambda p: t < T1+.02 or p[0] < -.02)
    estelas(K['estela'], CB, EB, en(SB, t), w, lambda p: p[0] > .06 or t > T1)
    # agua que rebosa por la valvula 1
    q = min(v/1.55, 1)*ab1
    if q > .02:
        an = np.linspace(-.35, math.pi+.35, 90); s_ = np.linspace(0, 1, 16); al = .010+.050*q; V = []
        for s in s_:
            r = .012+.036*min(s*2.2, 1)+(.010+.075*q)*max(s-.42, 0)**1.0; z = BOCA-.012+al*math.sin(min(s*2.4, 1.57))-(.05+.16*q)*max(s-.45, 0)**1.6
            on = np.array([noise.noise(Vector((math.cos(a)*2.4, math.sin(a)*2.4, s*2.4-t*6))) for a in an]); V += list(np.stack([(r+.012*on*s)*np.cos(an), (r+.012*on*s)*np.sin(an), z+.020*on*(.3+q)*(.4+s)], 1))
        K['gota'].mas(V, rejilla(16, 90), np.zeros((len(V), 3)))
    e = t-GT; vivo = (e > 0) & (e < .6)
    for i in np.where(vivo)[0]:
        z = BOCA+.012+GU[i]*e[i]-4.9*e[i]**2
        if z < .012: continue
        d = np.array([math.cos(GA[i])*GH[i], math.sin(GA[i])*GH[i], GU[i]-9.8*e[i]]); c = np.array([math.cos(GA[i])*(GR[i]+GH[i]*e[i]), math.sin(GA[i])*(GR[i]+GH[i]*e[i]), z]); sp = np.linalg.norm(d); d = d/(sp+1e-6)*GS[i]*(1+.55*sp)
        tubo(K['gota'], c+np.linspace(-1, 1, 6)[:, None]*d, GS[i]*np.array([.12, .75, 1, .95, .65, .1]), 7)
    # aros que presentan las dos valvulas
    for x, z, r, t0 in ((0, z1-.004, .058, .30), (X2, z2+.003, .056, .85)):
        b = float(suave(t, t0, t0+.18)*(1-suave(t, t0+.75, t0+1.05)))
        if b > .02: a = np.linspace(0, 6.2832, 61); r *= 1.25-.25*b; tubo(K['aro'], np.stack([x+r*np.cos(a), np.full(61, -.055), z+r*np.sin(a)], 1), .0024*b, 8)
    # destello del golpe
    g = t-T1
    if 0 <= g < .30:
        for k in range(2):
            a = np.linspace(0, 6.2832, 61); r = .045+(.30-.10*k)*g; tubo(K['golpe'], np.stack([r*np.cos(a), np.full(61, -.052), S1-.005+r*np.sin(a)], 1), .0035*(1-g/.30), 8)
    for k, ob in mov.items(): vj = ob.data; ob.data = K[k].a_mesh(k, M[k]); bpy.data.meshes.remove(vj)
    EMI.inputs[1].default_value = 2.6; EMG.inputs[1].default_value = 4.
    PRES[0].outputs[0].default_value = .05-1.6*max(g, 0) if g > 0 else 9.; PRES[1].outputs[0].default_value = float(suave(g, 0, .05)*(1-suave(t, T3-.10, T3+.14))) if g > 0 else 0.
    RIO.inputs['Location'].default_value = (-.9*t, 0, .25*t)
    camara(t, g)
cd = bpy.data.cameras.new('cam'); cam = poner('cam', cd); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.lens = 42; cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.; cd.clip_end = 500
def camara(t, g):
    alto = 1.06-.20*float(suave(t, 1., 5.0))+.10*float(suave(t, T1, 6.8)); an = math.radians(-13+20*t/7); el = math.radians(7)
    te = .006*math.exp(-9*g)*math.sin(g*95) if g > 0 else 0.
    mira = Vector((.095, 0, .195+.02*float(suave(t, T1, 6.8))+te)); d = alto*42/24
    cam.location = mira+Vector((math.sin(an)*math.cos(el), -math.cos(an)*math.cos(el), math.sin(el)))*d; cam.rotation_euler = (mira-cam.location).to_track_quat('-Z', 'Y').to_euler(); cd.dof.focus_distance = d-.02

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; c = sc.cycles
c.samples = A.muestras; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_denoising = True
c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 10; c.caustics_reflective = c.caustics_refractive = False
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, A.escala
if PN > 1: sc.render.threads_mode = 'FIXED'; sc.render.threads = max(1, os.cpu_count()//PN)
sc.render.use_persistent_data = True; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = .3; sc.render.image_settings.file_format = 'PNG'
sal = os.path.join(AQUI, 'salida', 'cuadros3' if A.todo else 'fotos3'); os.makedirs(sal, exist_ok=True)
for f in (range(PI, N, PN) if A.todo else [int(x) for x in A.foto.split(',') if x]):
    ruta = os.path.join(sal, f'{f:04d}.png')
    if A.todo and os.path.exists(ruta): continue
    t0 = time.time(); estado(f); sc.render.filepath = ruta+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(ruta+'.tmp.png', ruta); print(f'CUADRO {f} {time.time()-t0:.1f}s', flush=True)
