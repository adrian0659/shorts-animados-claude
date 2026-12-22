"""Bomba de ariete: las 8 escenas del short, todo por codigo.
  python3 escenas.py --escena 4 --foto 0,.5,.9 --muestras 6
  python3 escenas.py --escena 4 --todo          (retoma donde quedo)
Los tiempos salen de la duracion de audio/guiaN.wav
"""
import os, sys, time, argparse, wave
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI))
from campo3d import *
from mathutils import Matrix
FPS = 24
ap = argparse.ArgumentParser(); ap.add_argument('--escena', type=int, required=True)
ap.add_argument('--foto', default=''); ap.add_argument('--todo', action='store_true'); ap.add_argument('--muestras', type=int, default=8)
ap.add_argument('--escala', type=int, default=50); ap.add_argument('--parte', default='0/1')
A = ap.parse_args(); PI, PN = map(int, A.parte.split('/')); E = A.escena
_w = wave.open(f'{AQUI}/audio/guia{E}.wav'); DUR = _w.getnframes()/_w.getframerate()+(.45 if E == 8 else .06); N = round(DUR*FPS)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene

# ---------- ciclos de la bomba: (empieza, cierra 1, abre 2, cierra 2, velocidad maxima) ----------
def serie(t0, per, v=1.5, hasta=99): return [(t0+k*per, t0+k*per+.62*per, t0+k*per+.66*per, t0+k*per+.90*per, v) for k in range(int((hasta-t0)/per)+1)]
D = DUR
CIC = {1: serie(-.35, .95, 1.5, D+1), 2: serie(-.4, 1., 1.3, D+1),
       3: [(-1., .80*D, .82*D, D+.5, 1.55)],
       4: [(-3., -.02, .30*D, .55*D, 1.5)]+serie(.63*D, .95, 1.5, D+1),
       5: [(-1, .06*D, .07*D, .09*D, .5), (.13*D, .17*D, .18*D, .20*D, .7), (.22*D, .26*D, .27*D, .29*D, .9)]+serie(.31*D, .9, 1.5, D+1),
       6: serie(-.4, .9, 1.5, D+1), 7: serie(-.2, 1.15, 1.5, D+1), 8: serie(-.3, 1.0, 1.5, D+1)}[E]
tt = np.arange(-1, D+1.2, 1/480); va = np.zeros_like(tt); vb = np.zeros_like(tt); ab1 = np.zeros_like(tt); ab2 = np.zeros_like(tt); pre = np.zeros_like(tt)
for (a, b, c_, d, vm) in CIC:
    m = (tt >= a) & (tt < b); u = np.clip((tt-a)/(b-a), 0, 1); base = .10 if E == 3 else .05
    va[m] = (base+(vm-base)*(np.clip((tt-1.0)/(b-1.0), 0, 1)**1.7 if E == 3 else u**1.5))[m]
    ab1 = np.maximum(ab1, suave(tt, a-.02, a+.10)*(1-suave(tt, b-.09, b)))
    m = (tt >= c_) & (tt < d); vb[m] = (.65*vm/1.5*(1-(tt-c_)/(d-c_))**.7)[m]
    ab2 = np.maximum(ab2, suave(tt, c_-.03, c_+.06)*(1-suave(tt, d-.10, d))); pre = np.maximum(pre, suave(tt, b, b+(.05 if E != 4 or b > 0 else .09*D))*(1-suave(tt, d-.08, d+.10)))
AIRE = E >= 7                          # con camara de aire el chorro sale parejo
TCAM = .60*D if E == 6 else (-9 if AIRE else 99)      # cuando cae la camara de aire (escena 6)
vd = np.where(tt > TCAM+.35, .20, vb) # velocidad en el tubo que sube
SA, SB, SD = np.cumsum(va)/480, np.cumsum(vb)/480, np.cumsum(vd)/480
en = lambda arr, t: float(np.interp(t, tt, arr))
def golpe(t): return min([t-b for (_, b, *_r) in CIC if t >= b] or [9.])
def mv(t, a, b): return float(suave(t, a*D, b*D))

# ---------- materiales ----------
def metal(nombre, col, rug, esc=60):
    m, nt, b = mat(nombre); co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']; n = ruido(nt, esc, 6, co)
    nt.links.new(rampa(nt, n, [(.3, tuple(.62*c for c in col)), (.65, col)]), b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = 1; nt.links.new(rampa(nt, n, [(.3, (rug+.18,)*3), (.7, (rug,)*3)]), b.inputs['Roughness'])
    relieve(nt, b, (n, .0008, .35)); return m
M = dict(tierra=m_tierra(True), tallo=m_liso('tallo', (.10, .20, .045), (.23, .33, .10), 40), pec=m_liso('pec', (.36, .045, .03), (.42, .16, .05), 30), hoja=m_hoja(False),
         pasto=m_liso('pasto', (.07, .17, .022), (.19, .30, .05), 3, .7), piedra=m_liso('piedra', (.20, .18, .16), (.45, .41, .36), 14, .75),
         acero=metal('acero', (.56, .60, .64), .30), laton=metal('laton', (.88, .60, .22), .22), goma=m_liso('goma', (.02,)*3, (.035,)*3, 50, .6),
         corte=m_liso('corte', (.62, .64, .66), (.74, .76, .78), 40, .55), cemento=m_liso('cemento', (.42, .40, .37), (.60, .58, .54), 45, .9),
         madera=m_liso('madera', (.20, .11, .05), (.34, .20, .10), 12, .8), tanque=m_liso('tanque', (.03, .16, .42), (.04, .20, .50), 3, .4), rojo=m_liso('rojo', (.62, .03, .02), (.72, .05, .03)), blanco=m_liso('blanco', (.80, .79, .74), (.86, .85, .80)), negro=m_liso('negro', (.03,)*3, (.04,)*3), manguera=m_liso('manguera', (.025, .03, .03), (.05, .055, .055), 30, .5), pared=m_liso('pared', (.74, .66, .50), (.84, .78, .64), 8, .9), teja=m_liso('teja', (.42, .11, .05), (.58, .19, .08), 9, .8), resorte=m_liso('resorte', (.95, .62, .04), (1., .70, .08), 20, .35))
def m_agua():
    """Agua translucida; el frente de presion la tine de naranja y viaja aguas arriba."""
    m, nt, b = mat('agua'); L = nt.links.new; co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']; s = nt.nodes.new('ShaderNodeSeparateXYZ'); L(co, s.inputs[0])
    val = [nodo(nt, 'ShaderNodeValue') for _ in range(3)]
    di = nodo(nt, 'ShaderNodeMath', operation='SUBTRACT'); L(s.outputs[0], di.inputs[0]); L(val[0].outputs[0], di.inputs[1])
    mr = nodo(nt, 'ShaderNodeMapRange'); L(di.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = .07
    p = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY'); L(mr.outputs[0], p.inputs[0]); L(val[1].outputs[0], p.inputs[1])
    # el agua que ya paso la valvula 1 no tiene presion
    ar = nodo(nt, 'ShaderNodeMath', operation='GREATER_THAN'); L(s.outputs[2], ar.inputs[0]); ar.inputs[1].default_value = .115+.150-.002
    iz = nodo(nt, 'ShaderNodeMath', operation='LESS_THAN'); L(s.outputs[0], iz.inputs[0]); iz.inputs[1].default_value = .10
    iz2 = nodo(nt, 'ShaderNodeMath', operation='GREATER_THAN'); L(s.outputs[0], iz2.inputs[0]); iz2.inputs[1].default_value = -.06
    y1 = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY'); L(ar.outputs[0], y1.inputs[0]); L(iz.outputs[0], y1.inputs[1]); y2 = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY'); L(y1.outputs[0], y2.inputs[0]); L(iz2.outputs[0], y2.inputs[1])
    no = nodo(nt, 'ShaderNodeMath', operation='SUBTRACT'); no.inputs[0].default_value = 1; L(y2.outputs[0], no.inputs[1]); p0 = p; p = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY'); L(p0.outputs[0], p.inputs[0]); L(no.outputs[0], p.inputs[1])
    # el tubo que sube se tine solo cuando abre la valvula 2, y se apaga con la altura
    a2 = nodo(nt, 'ShaderNodeMath', operation='GREATER_THAN'); L(s.outputs[2], a2.inputs[0]); a2.inputs[1].default_value = .115+.085+.004
    d2 = nodo(nt, 'ShaderNodeMath', operation='GREATER_THAN'); L(s.outputs[0], d2.inputs[0]); d2.inputs[1].default_value = .15
    r2 = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY'); L(a2.outputs[0], r2.inputs[0]); L(d2.outputs[0], r2.inputs[1])
    al = nodo(nt, 'ShaderNodeMapRange'); L(s.outputs[2], al.inputs[0]); al.inputs[1].default_value = .34; al.inputs[2].default_value = .75; al.inputs[3].default_value = 1; al.inputs[4].default_value = 0
    fu = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY'); L(al.outputs[0], fu.inputs[0]); L(val[2].outputs[0], fu.inputs[1])
    mz = nodo(nt, 'ShaderNodeMix'); L(r2.outputs[0], mz.inputs[0]); mz.inputs[2].default_value = 1; L(fu.outputs[0], mz.inputs[3])
    p1 = p; p = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY'); L(p1.outputs[0], p.inputs[0]); L(mz.outputs[0], p.inputs[1])
    c = mezcla(nt, p.outputs[0], (.035, .30, .62), (1., .20, .01)); L(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .08
    L(c, b.inputs['Emission Color']); q = nodo(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); L(p.outputs[0], q.inputs[0]); q.inputs[1].default_value = .35; q.inputs[2].default_value = .10; L(q.outputs[0], b.inputs['Emission Strength'])
    tr = nodo(nt, 'ShaderNodeBsdfTransparent'); L(mezcla(nt, p.outputs[0], (.50, .80, .97), (1., .55, .22)), tr.inputs[0])
    mx = nodo(nt, 'ShaderNodeMixShader'); mx.inputs[0].default_value = .50; L(tr.outputs[0], mx.inputs[1]); L(b.outputs[0], mx.inputs[2]); L(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    return m, val
M['agua'], PRES = m_agua()
def m_gota(nombre, col, alfa, emi):
    m, nt, b = mat(nombre); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = .08; b.inputs['Alpha'].default_value = alfa
    b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emi; return m
M['gota'] = m_gota('gota', (.72, .88, .97), .62, .10); M['estela'] = m_gota('estela', (.86, .96, 1.), .9, .55)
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
CODO = Vector((-.23, 0, ZB)); LEJ = Vector((-1.32, 0, .885)); R3 = .021
ZS = ZB+.185; ZT = ZB+.243            # salida lateral y techo de la caja de la valvula 2
SUBE = [Vector((X2, 0, ZS)), Vector((.355, 0, ZS)), Vector((.60, 0, 3.0)), Vector((1.0, 0, 3.0)), Vector((1.0, 0, 2.90))]
RC, HC = .052, .46                    # camara de aire: radio y alto
def interior(e, abierta):
    l = [prim(CODO, (X2, 0, ZB), R1-e), bola(CODO, R1-e), prim(CODO, LEJ+(LEJ-CODO)*.03*(1 if e == 0 else 0), R1-e-.0003), bola((X2, 0, ZB), R1-e-.0002),
         prim((0, 0, ZB), (0, 0, S1-.004), R1-e-.0004), prim((0, 0, S1-.03), (0, 0, S1+.02), .031-e), prim((0, 0, S1+.0085), (0, 0, S1+.045+(.02 if e == 0 else -.012)), R1-e-.0006),
         prim((X2, 0, ZB), (X2, 0, S2-.004), R1-e-.0005), prim((X2, 0, S2-.03), (X2, 0, S2+.03), .026-e), prim((X2, 0, S2+.0085), (X2, 0, ZT+(.02 if abierta and e == 0 else -.010)), .042-e)]
    for k, (p, q) in enumerate(zip(SUBE, SUBE[1:])):
        fin = q+Vector((0, 0, -.02)) if k == 3 and e == 0 else q
        l += [prim(p, fin, R3-e-.0001*k)]+([bola(q, R3-e+.0002-.0001*k)] if k < 3 else [])
    return l
def pintar(e):
    me = e.data; me.materials.clear(); me.materials.append(M['acero']); me.materials.append(M['corte']); me.shade_smooth(); me.set_sharp_from_angle(angle=.55); mw = e.matrix_world.copy(); mz = mw.to_3x3()
    for p in me.polygons:
        if (mz @ p.normal).y < -.98 and abs((mw @ p.center).y) < .0004: p.material_index = 1; p.use_smooth = False
def bomba(abierta):
    ext = [prim(CODO, (X2, 0, ZB), R1+W), bola(CODO, R1+W+.002), prim(CODO, LEJ, R1+W-.0005), bola((X2, 0, ZB), R1+W+.001), prim((0, 0, ZB), (0, 0, S1+.045), R1+W+.0007), prim((X2, 0, ZB), (X2, 0, ZT), R1+W-.0008)]
    for k, (p, q) in enumerate(zip(SUBE, SUBE[1:])): ext += [prim(p, q, R3+W-.002-.0002*k)]+([bola(q, R3+W-.001-.0002*k)] if k < 3 else [])
    d = (LEJ-CODO).normalized()
    ext += [prim(CODO+d*.05, CODO+d*.062, .078), prim(CODO+d*.0635, CODO+d*.0755, .078), prim((0, 0, S1-.004), (0, 0, S1+.0065), .080), prim((0, 0, S1-.017), (0, 0, S1-.0055), .080),
            prim((X2, 0, S2-.004), (X2, 0, S2+.0065), .077), prim((X2, 0, S2-.017), (X2, 0, S2-.0055), .077), prim((X2+.056, 0, ZS), (X2+.078, 0, ZS), .034, 6)]
    e = unir(ext); i = unir(interior(0, abierta)); bul(e, i, 'DIFFERENCE'); bul(e, caja((0, -.5, 1.5), (8, 1, 6)), 'DIFFERENCE'); pintar(e); return e
def agua_bomba():
    a = unir(interior(.0009, False)); bul(a, caja((0, -.4985, 1.5), (8, 1, 6)), 'DIFFERENCE'); a.data.materials.clear(); a.data.materials.append(M['agua']); a.data.shade_smooth(); a.data.set_sharp_from_angle(angle=.55)
    a.data.transform(a.matrix_world); a.matrix_world = Matrix()
BA = bomba(False); BB = bomba(True) if E in (6, 7, 8) else None; agua_bomba()
for (cx, z, r) in ((0, S1, .068), (X2, S2, .066)):
    for k in range(5):
        an = math.pi*(k+.5)/5
        for (z0, z1, rr) in ((z-.026, z+.017, .0042), (z+.0066, z+.0135, .0082), (z-.0235, z-.0172, .0082)):
            o = prim((cx+r*math.cos(an), r*math.sin(an), z0), (cx+r*math.cos(an), r*math.sin(an), z1), rr, 6 if rr > .005 else 16); o.data.materials.append(M['laton'])
def corte_cil(p, q, r, w, tapa):   # media cascara de cilindro (tanque, camara de aire)
    e = prim(p, q, r+w); i = prim(Vector(p)+Vector((0, 0, w if tapa != 'arriba' else -.02)), Vector(q)+Vector((0, 0, .02 if tapa != 'arriba' else -w)), r); bul(e, i, 'DIFFERENCE'); bul(e, caja((p[0], -.5, (p[2]+q[2])/2), (3, 1, 4)), 'DIFFERENCE'); pintar(e); return e
CAM = []
if E in (6, 7, 8):
    c1 = corte_cil((X2, 0, ZT-.004), (X2, 0, ZT+HC), RC, W, 'arriba'); c2 = prim((X2, 0, ZT+HC-.002), (X2, 0, ZT+HC+.016), .034, 6); c2.data.materials.append(M['laton']); CAM = [(o, o.matrix_world.copy()) for o in (c1, c2)]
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

# manometro entre las dos valvulas
XM, ZM = .117, ZB+.135
o = prim((XM, .02, ZB+.05), (XM, .02, ZM), .007, 16); o.data.materials.append(M['laton'])
for (y0, y1, r, ma) in ((.006, .03, .040, 'laton'), (.004, .0065, .036, 'blanco'), (.0005, .0045, .004, 'negro')): o = prim((XM, y0, ZM), (XM, y1, ZM), r, 48); o.data.materials.append(M[ma])
for k in range(9):
    a = math.radians(220-32.5*k); o = caja((XM+.029*math.cos(a), .0034, ZM+.029*math.sin(a)), (.010, .001, .0024 if k < 6 else .0045), M['negro' if k < 6 else 'rojo']); o.rotation_euler = (0, -a, 0)
AGUJA = caja((0, 0, 0), (.027, .0012, .0032), M['rojo'])

# ---------- terreno: quebrada un metro arriba, valle con la bomba, loma con tanque y casa ----------
NIV, LOMA = 1.0, 2.2
XP = [-3.4, -1.36, -1.26, -1.17, -1.09, -1.02, -.36, -.28, .47, .55, .79, .88, 3.6]; ZP = [.70, .70, .76, 1.03, 1.05, .74, .03, 0, 0, .10, LOMA-.08, LOMA, LOMA+.05]
def perfil(x): return np.interp(x, XP, ZP)
def riz(x, y): return float(suave(y, .42, .60)*(1-suave(y, 1.35, 1.6))*(1 if -.7 < x < .45 else 0))
def suelo_z(x, y):
    h = float(perfil(x)); h *= 1-float(suave(y, 1.0, 1.9) if x < 0 else suave(y, 2.0, 3.0))
    lim = 1 if abs(x) < .3 else .8
    return h+.020*lim*fr((x, y, 3), 5)+.008*fr((x, y, 9), 26, 3)-.16*riz(x+.05*math.sin(y*5), y)-.004
def suelo():
    m = Malla(); X = np.unique(np.r_[np.linspace(-4.6, 4.9, 480), np.linspace(-.5, .7, 240), np.linspace(.46, .9, 70)]); ys = 3.1*np.linspace(1, 0, 130)**1.6-.135; zs = np.linspace(0, 1, 230)[1:]**1.25; V, Dt = [], []
    bor = [.014*fr((x, 0, 5), 14, 3) for x in X]
    for y in ys:
        for x, b in zip(X, bor):
            V.append((x, y+(b if y < -.03 else 0), suelo_z(x, y))); g = float(suave(abs(x-.1), .36, .62)+suave(y, 1.5, 2.1)); g = min(g, 1)*(0 if x < -1.2 and y < 1.2 else 1); Dt.append((0, min(max(g*(.75+1.2*fr((x, y, 1), 6, 3)), 0), 1), 0))
    for q in zs:
        for x, b in zip(X, bor):
            h = suelo_z(x, -.135); z = h-q*(h+3.6); V.append((x, -.135+b*(1-min(q*8, 1))-.04*fr((x, 1.3, z*.75), 5)-.015*abs(fr((x, 7, z), 26, 4))-.010*min(q*14, 1), z)); Dt.append((z-h, 0, 0))
    m.mas(V, rejilla(len(ys)+len(zs), len(X))[:, ::-1], np.array(Dt)); poner('suelo', m.a_mesh('suelo', M['tierra']))
    r = Malla(); G = [(x, y, -.075) for y in np.linspace(.3, 1.8, 6) for x in np.linspace(-.9, .6, 6)]; r.mas(G, rejilla(6, 6)[:, ::-1], np.zeros((36, 3))); poner('rio', r.a_mesh('rio', M['rio']))
    p = Malla(); G = [(x, y, NIV) for y in np.linspace(-.118, 1.5, 8) for x in np.linspace(-4.6, -1.13, 8)]; p.mas(G, rejilla(8, 8)[:, ::-1], np.zeros((64, 3))); poner('poza', p.a_mesh('poza', M['rio']))
    p = Malla(); G = [(x, -.120, z) for z in np.linspace(.62, NIV, 5) for x in np.linspace(-4.6, -1.13, 8)]; p.mas(G, rejilla(5, 8), np.zeros((40, 3))); poner('pozaf', p.a_mesh('pozaf', M['agua']))
suelo()
# tanque en corte y casa en la loma
XT, ZT0 = 1.09, LOMA+.05; RT, HT = .235, .56
caja((XT, .12, ZT0-.03), (.62, .62, .07), M['cemento']); tq = corte_cil((XT, 0, ZT0), (XT, 0, ZT0+HT), RT, .013, 'abajo'); tq.data.materials[0] = M['tanque']
def casa():
    x, y, z = 1.72, 1.15, LOMA
    caja((x, y, z+.32), (1.0, .8, .72), M['pared']); caja((x-.18, y-.405, z+.23), (.20, .02, .46), M['madera']); caja((x+.22, y-.405, z+.38), (.24, .02, .22), M['tanque']); caja((x+.22, y-.41, z+.38), (.27, .012, .25), M['madera'])
    for s in (-1, 1): o = caja((x, y+s*.25, z+.80), (1.2, .62, .045), M['teja']); o.rotation_euler = (s*-.55, 0, 0)
casa()
def fondo():
    m = Malla(); s = 60.
    def zc(x, y): return -.02+2.6*float(suave(y, 5, 26))+.05*max(y-26, 0)+.25*fr((x*.1, y*.1, 2), 1, 3)*float(suave(y, 4, 12))
    Y = 2.75+90*np.linspace(0, 1, 60)**2; X = np.linspace(-s, s, 60)
    m.mas([(x, y, zc(x, y)) for y in Y for x in X], rejilla(60, 60)[:, ::-1], np.zeros((3600, 3))); poner('campo', m.a_mesh('campo', M['pasto']))
    rg = random.Random(8)
    ic = bpy.data.meshes.new('copa'); bm = bmesh.new()
    for _ in range(9):
        r0 = bmesh.ops.create_icosphere(bm, subdivisions=5, radius=rg.uniform(1.1, 2.))['verts']; c = Vector((rg.uniform(-2, 2), rg.uniform(-1.4, 1.4), rg.uniform(2.6, 5)))
        for v in r0: v.co = v.co*(1+.30*noise.noise(v.co*1.7+c)+.22*noise.noise(v.co*5+c)+.16*noise.noise(v.co*13+c))+c
    bm.to_mesh(ic); bm.free(); ic.shade_smooth(); ic.materials.append(m_liso('copa', (.030, .085, .022), (.10, .19, .045), 6, .8))
    for _ in range(60):
        y = rg.uniform(20, 60); x = rg.uniform(-.6, .6)*y
        o = poner('arbol', ic); o.location = (x, y, zc(x, y)-.3); o.scale = (rg.uniform(.4, .8),)*3; o.rotation_euler[2] = rg.uniform(0, 6)
    # matas en la otra orilla, pasto y piedras
    var = []
    for k in range(3):
        a, p, h = Malla(), Malla(), Malla()
        for j in range(2): planta(a, p, h, (0, 0, 0), .60+.10*k, 1., 80+k*3+j, 18, .19, r0=.012, inc=(.3*(1-2*j), .1))
        var.append((a.a_mesh('vt', M['tallo']), p.a_mesh('vp', M['pec']), h.a_mesh('vh', M['hoja'])))
    for _ in range(85):
        y = rg.uniform(2.1, 9); x = rg.uniform(-1, 1)*(1.0+.40*y); e = rg.uniform(.7, 1.2); r = rg.uniform(0, 6.28)
        for me in var[rg.randrange(3)]: o = poner('mata', me); o.location = (x, y, max(zc(x, y), suelo_z(x, y)) if y < 3 else zc(x, y)); o.scale = (e,)*3; o.rotation_euler = (0, 0, r)
    tm = Malla()
    for _ in range(18):
        a = rg.uniform(0, 6.28); L = rg.uniform(.03, .09); s_ = np.linspace(0, 1, 5); w = .0022*(1-s_)+.0002
        c = np.stack([np.cos(a)*L*.5*s_**2, np.sin(a)*L*.5*s_**2, L*s_], 1)+np.array([rg.uniform(-.014, .014), rg.uniform(-.014, .014), 0]); pe = np.array([-math.sin(a), math.cos(a), 0])
        tm.mas(np.stack([c-pe*w[:, None], c+pe*w[:, None]], 1).reshape(-1, 3), rejilla(5, 2), np.zeros((10, 3)))
    pasto = tm.a_mesh('mata', M['pasto']); pi = bpy.data.meshes.new('pi'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    for v in bm.verts: v.co *= 1+.40*noise.noise(v.co*1.3)+.06*noise.noise(v.co*6)
    bm.to_mesh(pi); bm.free(); pi.shade_smooth(); pi.materials.append(M['piedra'])
    for _ in range(3400):
        x = rg.uniform(-2.8, 2.9); y = -.12+2.6*rg.random()**1.3
        if riz(x, y) > .25 or (-1.30 < x < .42 and y < .18) or (x < -1.1 and y < 1.5) or (abs(x-XT) < .33 and y < .45) or (abs(x-1.72) < .55 and .7 < y < 1.6): continue
        if .46 < x < .85 and rg.random() < .3: continue
        o = poner('m', pasto); o.scale = (rg.uniform(.5, 1.15),)*3; o.location = (x, y, suelo_z(x, y)); o.rotation_euler[2] = rg.uniform(0, 6)
    for _ in range(75):   # piedras del cauce
        x = rg.uniform(-.62, .42); y = rg.choice((rg.gauss(.50, .05), rg.gauss(1.5, .08), rg.uniform(.6, 1.4))); e = rg.uniform(.02, .075)
        o = poner('p', pi); o.scale = (e*1.3, e, e*.75); o.location = (x, y, max(suelo_z(x, y), -.10)+e*.15); o.rotation_euler = (0, 0, rg.uniform(0, 6))
    for _ in range(130):    # piedritas en el corte de tierra
        x = rg.uniform(-2., 2.); z = float(perfil(x))-rg.uniform(.05, 1.3)
        if x < -1.1 and z > .6: continue
        e = rg.uniform(.005, .018)
        o = poner('p', pi); o.scale = (e*1.3, e*.7, e); o.location = (x, -.135-.04*fr((x, 1.3, z*.75), 5)-.015*abs(fr((x, 7, z), 26, 4))-.010, z); o.rotation_euler = (0, rg.uniform(-.6, .6), 0)
fondo(); cielo()
def hornear_cielo():   # el cielo por formula es lento: se pasa a una imagen una sola vez
    ruta = AQUI+'/salida/cielo.exr'; os.makedirs(AQUI+'/salida', exist_ok=True)
    if not os.path.exists(ruta):
        c0 = bpy.data.cameras.new('pan'); c0.type = 'PANO'; c0.panorama_type = 'EQUIRECTANGULAR'; po = poner('pan', c0); po.rotation_euler = (math.pi/2, 0, -math.pi/2); sc.camera = po
        oc = [o for o in sc.collection.objects if o.type != 'CAMERA' and not o.hide_render]
        for o in oc: o.hide_render = True
        sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 3072, 1536; sc.render.image_settings.file_format = 'OPEN_EXR'
        tmp = f'{ruta}.{os.getpid()}.exr'; sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); os.replace(tmp, ruta); bpy.data.objects.remove(po)
        for o in oc: o.hide_render = False
    nt = sc.world.node_tree; bg = [n for n in nt.nodes if n.type == 'BACKGROUND'][0]; im = nt.nodes.new('ShaderNodeTexEnvironment'); im.image = bpy.data.images.load(ruta); nt.links.new(im.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.; sc.world.cycles.sampling_method = 'NONE'; return bg
FONDO = hornear_cielo(); SOL = bpy.data.objects['sol']

# ---------- accesorios de cada escena ----------
def texto(s, p, tam, ma, giro=0.):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = tam; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = tam*.06; cu.materials.append(M[ma]); o = poner('t', cu); o.location = p; o.rotation_euler = (math.pi/2, 0, giro); return o
def vara(x, y, z0, n, r, paso):   # vara de medir roja y blanca, n tramos
    l = []
    for k in range(n): o = prim((x, y, z0+k*paso), (x, y, z0+(k+1)*paso), r, 24); o.data.materials.append(M['rojo' if k % 2 == 0 else 'blanco']); l.append(o)
    return l
def escala_z(l, z0, q):   # crece desde el suelo
    for o, m0 in l: o.matrix_world = Matrix.Translation((0, 0, z0)) @ Matrix.Scale(max(q, .001), 4, (0, 0, 1)) @ Matrix.Translation((0, 0, -z0)) @ m0; o.hide_render = q < .01
def crece(o, q, s=1.): o.scale = (max(q, .001)*s,)*3; o.hide_render = q < .02
X = {}
if E == 2:
    X['vara'] = [(o, o.matrix_world.copy()) for o in vara(-.50, -.21, 0, 10, .013, .1)]; X['un'] = texto('1 m', (-.31, -.22, .62), .15, 'blanco')
    X['linea'] = [caja((-1.12+.068*k, -.21, NIV), (.040, .010, .010), M['resorte']) for k in range(9)]
    d = (LEJ-CODO); X['sop'] = []
    for f_ in (.24, .50, .74):
        p = CODO+d*f_; zz = float(perfil(p.x))-.10
        for dx in (-.075, .075): o = prim((p.x+dx, -.075, zz-.02), (p.x-dx*.55, -.075, p.z+.10), .013, 12); o.data.materials.append(M['madera']); X['sop'].append((o, o.matrix_world.copy(), f_))
    X['x'] = [caja((-.72, -.33, .47), (.40, .02, .055), M['rojo']) for _ in range(2)]
    for o, a in zip(X['x'], (.785, -.785)): o.rotation_euler = (0, a, 0)
    X['x'][1].location.y -= .004
if E == 5:
    X['v1'] = [(o, o.matrix_world.copy()) for o in vara(-1.75, -.4, 0, 1, .09, 1.)]; X['v7'] = [(o, o.matrix_world.copy()) for o in vara(2.75, -.4, 0, 7, .10, 1.)]
    X['t1'] = texto('1 m', (-1.75, -.42, 1.50), .70, 'blanco'); X['t7'] = texto('7 m', (1.70, -.42, 6.2), 1.05, 'blanco')
    X['bol'] = []
    for k in range(10): o = bola((0, 0, 0), .042); o.data.materials.append(M['agua']); o.data.shade_smooth(); X['bol'].append(o)
    X['t10'] = texto('1 de cada 10', (.03, -.30, .985), .085, 'blanco')
    X['fle'] = [caja((0, 0, 0), (.030, .02, .085), M['resorte']), prim((0, 0, 0), (0, 0, .055), .001, 3)]
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0, radius2=.042, depth=.055); me = bpy.data.meshes.new('pu'); bm.to_mesh(me); bm.free(); me.materials.append(M['resorte']); bpy.data.objects.remove(X['fle'][1]); X['fle'][1] = poner('pu', me)

# ---------- lo que se mueve ----------
mov = {k: poner('mov_'+k, bpy.data.meshes.new(k)) for k in ('estela', 'gota', 'aro', 'golpe', 'agua', 'resorte', 'manguera', 'goma')}
for k in ('aro', 'golpe', 'estela'): mov[k].visible_shadow = False
def camino(ps, n=400):   # polilinea con esquinas redondeadas, por longitud de arco
    P = np.array(ps, float); Q = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        r = .035; u = b+(a-b)/np.linalg.norm(a-b)*r; w = b+(c-b)/np.linalg.norm(c-b)*r; s = np.linspace(0, 1, 9)[:, None]; Q += list((1-s)**2*u+2*s*(1-s)*b+s**2*w)
    Q.append(P[-1]); Q = np.array(Q); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; s = np.linspace(0, L[-1], n)
    return s, np.stack([np.interp(s, L, Q[:, i]) for i in range(3)], 1)
u0 = np.array(LEJ)
CA = camino([u0, CODO, (0, 0, ZB), (0, 0, S1-.034)]); CB = camino([u0, CODO, (X2, 0, ZB), (X2, 0, ZS+.02)]); CD = camino(SUBE)
RG = np.random.default_rng(3)
def radio(P):  # radio libre en cada punto del camino
    r = np.full(len(P), R1); arr = P[:, 2] > ZB+.05; b = arr & (P[:, 0] > X2-.03)
    r[b & (np.abs(P[:, 2]-S2) < .014)] = .024; r[b & (P[:, 2] > S2+.014)] = .038; r[P[:, 0] > X2+.045] = R3; return r
EA = dict(f=RG.random(520), l=RG.uniform(-.9, .9, 520), y=RG.random(520), r=RG.uniform(.0009, .0021, 520))
EB = dict(f=RG.random(420), l=RG.uniform(-.85, .85, 420), y=RG.random(420), r=RG.uniform(.0009, .0019, 420)); ED = dict(f=RG.random(260), l=RG.uniform(-.8, .8, 260), y=RG.random(260), r=RG.uniform(.0010, .0022, 260))
GRUESO = 1.
def estelas(m, C, E, S, v, vis):
    s, P = C; LT = s[-1]
    for f, l, y, r in zip(E['f'], E['l'], E['y'], E['r']):
        c = (f*LT+S*(1-.35*l*l)) % LT; lg = .006+.050*v; q = np.linspace(max(c-lg, 0), c, 6)
        p = np.stack([np.interp(q, s, P[:, i]) for i in range(3)], 1); d = np.gradient(p, axis=0) if lg > 1e-4 and q[-1]-q[0] > 1e-4 else np.tile([1., 0, 0], (6, 1)); d /= np.linalg.norm(d, axis=1, keepdims=True)+1e-9
        if not vis(p[-1]): continue
        ra = radio(p)-.004; no = np.stack([-d[:, 2], np.zeros(6), d[:, 0]], 1); p = p+no*(l*ra)[:, None]; p[:, 1] = .0025+.6*y*ra*math.sqrt(1-l*l)
        tubo(m, p, GRUESO*r*np.array([.15, .6, .9, 1, .85, .2])*(1 if v > .02 else 1.2), 6)
# salpicaduras: nacen segun el caudal que sale por la valvula 1
NG = int(1700*(D+.6)); GT = RG.uniform(-.6, D, NG); GQ = np.interp(GT, tt, va); keep = RG.random(NG) < .05+.95*np.clip(GQ/1.55, 0, 1); GT, GQ = GT[keep], np.clip(GQ[keep], 0, 1.55); n = len(GT)
GA = RG.uniform(0, 2*math.pi, n); GR = RG.uniform(.022, .050, n); GU = (.25+.95*GQ/1.55)*RG.uniform(.45, 1.25, n); GH = (.12+.42*GQ/1.55)*RG.uniform(.3, 1.3, n); GS = RG.uniform(.0009, .0034, n)*(.7+.3*GQ/1.55)
BOCA = S1+.046
def media(m, x, r, z0, z1, onda=0., t=0.):   # medio cilindro de agua con la cara en el corte
    an = np.linspace(0, math.pi, 40); V = []
    for r_, z in ((r, z0), (r, z1), (r*.5, z1), (0, z1)): V += list(np.stack([x+r_*np.cos(an), .002+r_*np.sin(an), np.full(40, z)+(onda*np.sin(9*np.cos(an)*r_/r+t*9) if z == z1 else 0)], 1))
    m.mas(V, rejilla(4, 40), np.zeros((160, 3)))
    xs = np.linspace(-r, r, 30); m.mas(np.concatenate([np.stack([x+xs, np.full(30, .002), np.full(30, z0)], 1), np.stack([x+xs, np.full(30, .002), z1+onda*np.sin(9*xs/r+t*9)], 1)]), rejilla(2, 30), np.zeros((60, 3)))
def nivel_aire(t):     # altura del agua dentro de la camara (fraccion)
    base = .34
    if E == 8: base = .34+.50*mv(t, .02, .24)-.50*mv(t, .30, .38)
    if E == 6: base = .02+.32*float(suave(t, TCAM+.35, TCAM+1.1))
    osc = 0.
    for (_a, b, c_, d, _v) in CIC: osc = max(osc, float(suave(t, c_, c_+.16)*(1-suave(t, d-.05, d+.45))))
    return base+.17*osc*(1 if t > TCAM+.3 else 0)*(1-.7*mv(t, .1, .24)*(1-mv(t, .30, .36)) if E == 8 else 1)

def estado(f):
    global GRUESO
    t = f/FPS; v, w, ws = en(va, t), en(vb, t), en(vd, t); a1, a2, p = en(ab1, t), en(ab2, t), en(pre, t); g = golpe(t); K = {k: Malla() for k in mov}
    alto, mx, mz, giro, elev = camara(t, g); GRUESO = min(max(alto/1.0, 1), 3.2)
    z1 = S1-.0045-.030*a1+.0012*math.sin(t*70)*min(v, 1.2)*a1+.004*float(suave(v, .5, 1.5))*a1; z2 = S2+.0072+.026*a2
    for L_, x, z in ((V1, 0, z1), (V2, X2, z2)):
        for o, m0 in L_: o.matrix_world = Matrix.Translation((x, 0, z)) @ m0
    an = math.radians(220-250*min(.12+.06*v+.80*p*(.9+.1*math.sin(t*40)), 1)); AGUJA.location = (XM+.011*math.cos(an), .0015, ZM+.011*math.sin(an)); AGUJA.rotation_euler = (0, -an, 0)
    abre = a1 > .02
    estelas(K['estela'], CA, EA, en(SA, t)+en(SB, t), max(v, w), lambda q: abre or q[0] < -.02)
    estelas(K['estela'], CB, EB, en(SB, t), w, lambda q: q[0] > .06)
    estelas(K['estela'], CD, ED, en(SD, t), ws, lambda q: True)
    # agua que rebosa por la valvula 1: domo corto y muchas gotas
    q = min(v/1.55, 1)*a1
    if q > .02:
        ang = np.linspace(-.25, math.pi+.25, 110); s_ = np.linspace(0, 1, 14); al = .008+.040*q; V = []
        for s in s_:
            r = .008+.046*s**.8+.022*q*s**3; z = BOCA-.012+al*math.sin(min(s*2.6, 2.75)); on = np.array([noise.fractal(Vector((math.cos(a)*3.2, math.sin(a)*3.2, s*3-t*7)), 1., 2., 3) for a in ang])
            V += list(np.stack([(r+.010*on*s)*np.cos(ang), (r+.010*on*s)*np.sin(ang), z+.016*on*(.3+q)*(.3+s)], 1))
        K['gota'].mas(V, rejilla(14, 110), np.zeros((len(V), 3)))
    if alto < 3.2:
        e = t-GT; vivo = (e > 0) & (e < .6)
        for i in np.where(vivo)[0]:
            z = BOCA+.012+GU[i]*e[i]-4.9*e[i]**2
            if z < .012: continue
            d = np.array([math.cos(GA[i])*GH[i], math.sin(GA[i])*GH[i], GU[i]-9.8*e[i]]); c = np.array([math.cos(GA[i])*(GR[i]+GH[i]*e[i]), math.sin(GA[i])*(GR[i]+GH[i]*e[i]), z]); sp = np.linalg.norm(d); d = d/(sp+1e-6)*GS[i]*(1+.55*sp)
            tubo(K['gota'], c+np.linspace(-1, 1, 6)[:, None]*d, min(GRUESO, 1.6)*GS[i]*np.array([.12, .75, 1, .95, .65, .1]), 6)
    # tanque: chorro de llegada y nivel que sube
    niv = {1: .25+.30*t/D, 6: .45, 8: .30+.66*mv(t, .55, .98)}.get(E, .35+.1*t/D)*HT*.93; media(K['agua'], XT, RT-.002, ZT0+.014, ZT0+.014+niv, .006, t)
    lleg = np.clip(np.interp(t-.10-np.linspace(0, .22, 12), tt, vd)/.65, 0, 1) if not (AIRE or t > TCAM+.5) else np.full(12, .42)
    if lleg.max() > .03:
        z_ = np.linspace(2.905, ZT0+.014+niv, 12); tubo(K['agua'], np.stack([1.0+.006*np.sin(z_*30+t*20), np.full(12, .004), z_], 1), .003+.017*lleg**.7*(1 if lleg.max() > .5 or AIRE else .8)*(lleg > .02), 12)
        rg = random.Random(f)
        for _ in range(int(26*lleg[-1])): r = rg.uniform(.003, .008); c = np.array([1.0+rg.gauss(0, .045), .01+abs(rg.gauss(0, .04)), ZT0+.014+niv+rg.uniform(0, .06)]); tubo(K['gota'], c+np.linspace(-1, 1, 5)[:, None]*np.array([0, 0, r]), r*np.array([.1, .8, 1, .8, .1]), 6)
    # destello del golpe
    if g < .28 and E in (1, 3, 4, 6):
        for k in range(2): a = np.linspace(0, 6.2832, 61); r = .045+(.30-.10*k)*g; tubo(K['golpe'], np.stack([r*np.cos(a), np.full(61, -.052), S1-.005+r*np.sin(a)], 1), .0035*(1-g/.28)*min(GRUESO, 2), 8)
    def aro(x, z, r, a, b, y=-.055):
        h = float(suave(t, a*D, a*D+.18)*(1-suave(t, b*D-.2, b*D)))
        if h > .02: q_ = np.linspace(0, 6.2832, 61); r *= 1.25-.25*h; tubo(K['aro'], np.stack([x+r*np.cos(q_), np.full(61, y), z+r*np.sin(q_)], 1), .0024*h*GRUESO, 8)
    ESC.get(E, lambda *_: None)(t, K, aro)
    if CAM:
        q = 1-float(suave(t, TCAM, TCAM+.35))**1.5 if E == 6 else 0.
        for o, m0 in CAM: o.matrix_world = Matrix.Translation((0, 0, .75*q)) @ m0; o.hide_render = E == 6 and t < TCAM-.02
        if E == 8:
            q = mv(t, .27, .31)*(1-mv(t, .47, .51)); CAM[1][0].matrix_world = Matrix.Translation((.10*q, 0, .20*q)) @ CAM[1][1]
        puesta = E != 6 or t >= TCAM+.35; BB.hide_render = not puesta; BA.hide_render = puesta
        if puesta:
            na = nivel_aire(t); z0 = ZT-.006; z1_ = z0+max(na, .01)*(HC-W); media(K['agua'], X2, RC-.001, z0, z1_, .0012, t); aire(t, K, z1_, ZT+HC-W)
    for k, ob in mov.items(): vj = ob.data; ob.data = K[k].a_mesh(k, M[k]); bpy.data.meshes.remove(vj)
    EMI.inputs[1].default_value = 2.6; EMG.inputs[1].default_value = 4.
    PRES[0].outputs[0].default_value = max(.05-1.6*g, -1.02); PRES[1].outputs[0].default_value = p; PRES[2].outputs[0].default_value = a2
    RIO.inputs['Location'].default_value = (-.9*t, 0, .25*t)

def aire(t, K, z, techo):   # aire: resorte que se aprieta (7), neumatico (8), motas
    if E == 7 or (E == 6 and t > TCAM+.5):
        s = np.linspace(0, 1, 150); a = s*2*math.pi*6; r = .030*np.clip(np.minimum(s, 1-s)*18, .35, 1); tubo(K['resorte'], np.stack([X2+r*np.cos(a), .004+.6*r*(1+np.sin(a))*.6, z+.006+(techo-z-.010)*s], 1), .0036*(mv(t, .12, .2) if E == 7 else 0)+1e-5, 8)
    if E == 8:
        q = mv(t, .30, .44)
        if t > .27*D:
            c = z+.055+(1-q)*.62; h = .20*(1-.12*float(suave(nivel_aire(t), .36, .5))); s = np.linspace(0, 1, 26); r = .034*np.clip(np.sin(math.pi*np.clip(s, .02, .98)), 0, 1)**.35*(1+.06*np.sin(s*60)); c = min(c, techo-h-.004) if q > .95 else c
            tubo(K['goma'], np.stack([X2+.004*np.sin(s*5), np.full(26, .036), c+h*s], 1), r, 24)
    rg = random.Random(2)
    for k in range(26):
        u = rg.random(); x = X2+rg.uniform(-.043, .043); zz = z+.008+(techo-z-.014)*u; r = .0014
        if techo-z > .02: tubo(K['estela'], np.array([[x, .006, zz-r], [x, .006, zz], [x, .006, zz+r]]), r*np.array([.2, 1, .2]), 6)

def e2(t, K, aro):
    q = mv(t, .06, .20); escala_z(X['vara'], 0, q)
    for k, o in enumerate(X['linea']): o.hide_render = mv(t, .16, .30)*9.1 < k+.5
    crece(X['un'], mv(t, .20, .27))
    for o, m0, f_ in X['sop']: h = 1-mv(t, .42+.06*f_, .47+.06*f_); o.matrix_world = Matrix.Translation((0, 0, .5*h)) @ m0; o.hide_render = h > .98
    s = (t/D-.50)/.16      # brillo que recorre el tubo recto
    if 0 < s < 1:
        d = LEJ-CODO; c = LEJ-d*s; n = np.array([-d.z, 0, d.x])/d.length; a = np.linspace(0, 6.2832, 41); tubo(K['aro'], np.array(c)+np.outer(np.cos(a)*.085, n)+np.outer(np.sin(a)*.085, [0, 1, 0]), .006, 8)
    h = mv(t, .70, .77)
    if h > .02:
        s = np.linspace(0, 1, 70); P0, P1 = np.array([-1.16, -.27, .96]), np.array([-.20, -.27, .13]); P = P0+(P1-P0)*s[:, None]; P[:, 2] -= (.17+.02*math.sin(t*5))*np.sin(math.pi*s)*h+.02*np.sin(s*14); P[:, 1] = -.27
        b = (1-((t-.72*D)/1.0) % 1); tubo(K['manguera'], P, (.036+.030*np.exp(-((s-b)/.07)**2))*h, 16)
    for o in X['x']: crece_x = mv(t, .82, .87); o.scale = (.40*max(crece_x, .001), .02, .055); o.hide_render = crece_x < .02
def e3(t, K, aro): aro(0, S1-.035, .058, .05, .22); aro(X2, S2+.005, .056, .13, .30)
def e4(t, K, aro): aro(XM, ZM, .050, .10, .30); aro(X2, S2+.02, .058, .31, .47); aro(0, S1-.02, .058, .62, .76)
def e5(t, K, aro):
    pu = [c_ for c_ in CIC[1:4]]; q = max(float(suave(t, a-.28, a-.05)*(1-suave(t, a+.10, a+.25))) for a, *_ in pu) if t < .36*D else 0; baja = max(float(suave(t, a-.12, a+.06)) if t < a+.3 else 0 for a, *_ in pu)
    z = S1+.185+.05*(1-baja)
    X['fle'][0].location = (0, -.03, z+.095); X['fle'][1].location = (0, -.03, z+.026)
    X['fle'][0].scale = (.030*max(q, .001), .02, .085*max(q, .001)); crece(X['fle'][1], q); X['fle'][0].hide_render = q < .02
    ve = mv(t, .41, .47)*(1-mv(t, .67, .70)); escala_z(X['v1'], 0, ve); escala_z(X['v7'], 0, mv(t, .47, .58)*(1-mv(t, .67, .70))); crece(X['t1'], ve); crece(X['t7'], mv(t, .56, .60)*(1-mv(t, .66, .69)))
    ap_ = mv(t, .73, .79); su = mv(t, .82, .90); vu = mv(t, .90, .985)
    for k, o in enumerate(X['bol']):
        x = .10+(k % 5-2)*.105; zz = .64+.115*(k//5); o.hide_render = ap_ < .02
        if k == 9: x += .125*min(vu*2.2, 1); zz += .75*max(vu-.4, 0)**1.3; o.scale = (ap_*(1+.25*su*(1-vu)),)*3
        else: x -= 1.1*vu; zz -= .35*vu*vu; o.scale = (ap_,)*3
        o.location = (x, -.30, zz)
    crece(X['t10'], mv(t, .80, .85))
def e6(t, K, aro): aro(1.0, 2.80, .13, .10, .30, -.10); aro(X2+.067, ZS, .050, .40, .55); aro(CODO.x-.05, ZB+.035, .10, .38, .55)
def e7(t, K, aro): aro(1.0, 2.80, .13, .74, .97, -.10)
def e8(t, K, aro):
    n = mv(t, .62, .98); SOL.data.energy = 4.6*(1-.45*n); SOL.data.color = (1, .93-.33*n, .80-.55*n); FONDO.inputs[1].default_value = 1-.45*n
ESC = {2: e2, 3: e3, 4: e4, 5: e5, 6: e6, 7: e7, 8: e8}

# ---------- camara: (fraccion del tiempo, alto visible, x, z, giro en grados) ----------
ANCHO = (5.8, .24, 1.55)
TOMAS = {1: [(0, .98, .10, .19, -8), (.16, .95, .10, .19, -6), (.62, *ANCHO, 3), (1, 5.6, .24, 1.55, 7)],
         2: [(0, 2.35, -.62, .56, -9), (.40, 2.15, -.66, .55, -3), (1, 2.02, -.68, .52, 7)],
         3: [(0, 1.06, .115, .175, -12), (.72, .90, .115, .20, 3), (1, .98, .125, .20, 9)],
         4: [(0, .86, .115, .215, 9), (.28, .78, .13, .235, 5), (.45, .82, .16, .26, 0), (.60, .92, .115, .20, -5), (1, 1.0, .11, .19, -11)],
         5: [(0, .92, .08, .24, -11), (.34, .98, .09, .22, -4), (.47, 12.0, .35, 3.5, 0), (.66, 12.2, .35, 3.55, 3), (.76, 1.75, .10, .57, 5), (1, 1.68, .10, .60, 11)],
         6: [(0, 1.25, 1.0, 2.62, -7), (.30, 1.18, 1.0, 2.62, -3), (.44, 1.0, .11, .20, 2), (.56, 1.04, .12, .22, 5), (.68, 1.36, .14, .36, 7), (1, 1.28, .15, .37, 11)],
         7: [(0, 1.18, .16, .37, -9), (.55, .98, .17, .40, 2), (.66, 1.0, .17, .42, 3), (.80, 1.20, 1.0, 2.62, 5), (1, 1.14, 1.0, 2.62, 9)],
         8: [(0, 1.12, .16, .38, 9), (.30, 1.18, .16, .40, 4), (.52, 1.06, .16, .38, -1), (.60, 1.12, .16, .37, -2), (.88, *ANCHO, -6), (1, 5.6, .24, 1.56, -8)]}[E]
cd = bpy.data.cameras.new('cam'); cam = poner('cam', cd); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.lens = 42; cd.dof.use_dof = True; cd.clip_end = 500
def camara(t, g):
    u = min(t/D, 1); k = max(i for i, s in enumerate(TOMAS[:-1]) if u >= s[0]-1e-9); a, b = TOMAS[k], TOMAS[k+1]; q = (u-a[0])/(b[0]-a[0]); q = q*q*(3-2*q) if abs(math.log(b[1]/a[1])) > .25 or abs(b[3]-a[3]) > .5 else q
    alto = a[1]*(b[1]/a[1])**q; x, z, gi = (a[i]+(b[i]-a[i])*q for i in (2, 3, 4))
    if (E == 5 and k in (2, 4)) or (E == 1 and k == 1) or (E == 8 and k == 4): f_ = (alto-a[1])/(b[1]-a[1]) if abs(b[1]-a[1]) > .01 else q; x, z = a[2]+(b[2]-a[2])*f_, a[3]+(b[3]-a[3])*f_
    te = .006*math.exp(-9*g)*math.sin(g*95)*min(alto, 1.3)*(0 if alto > 3 else 1)*(.5 if AIRE else 1)*(1.8 if E == 6 else 1); el = math.radians(7 if alto < 1.6 else 5); an = math.radians(gi); mira = Vector((x, 0, z+te)); d = alto*42/24
    cam.location = mira+Vector((math.sin(an)*math.cos(el), -math.cos(an)*math.cos(el), math.sin(el)))*d; cam.rotation_euler = (mira-cam.location).to_track_quat('-Z', 'Y').to_euler(); cd.dof.focus_distance = d-.02; cd.dof.aperture_fstop = 2.*max(1., alto**.5)
    return alto, x, z, gi, el

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; c = sc.cycles
c.samples = A.muestras; c.use_adaptive_sampling = True; c.adaptive_threshold = .1; c.use_denoising = True
c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 10; c.caustics_reflective = c.caustics_refractive = False
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, A.escala
if PN > 1: sc.render.threads_mode = 'FIXED'; sc.render.threads = max(1, os.cpu_count()//PN)
sc.render.use_persistent_data = True; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = .3; sc.render.image_settings.file_format = 'PNG'
sal = os.path.join(AQUI, 'salida', f'e{E}' if A.todo else 'fotos'); os.makedirs(sal, exist_ok=True)
for f in (range(PI, N, PN) if A.todo else [min(int(float(x)*N), N-1) for x in A.foto.split(',') if x]):   # --foto en fracciones 0..1
    ruta = os.path.join(sal, f'{f:04d}.png' if A.todo else f'e{E}_{f:04d}.png')
    if A.todo and os.path.exists(ruta): continue
    t0 = time.time(); estado(f); sc.render.filepath = ruta+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(ruta+'.tmp.png', ruta); print(f'CUADRO {E}:{f}/{N} {time.time()-t0:.1f}s', flush=True)
