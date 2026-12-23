"""Prueba de 7 s: la vaca come y el campesino recoge el estiercol.
  python3 prueba.py --foto 0,.3,.6     fotos de revision      |     python3 prueba.py --todo     (retoma donde quedo)"""
import os, sys, time, argparse
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from personajes3d import *
ap = argparse.ArgumentParser(); ap.add_argument('--foto', default=''); ap.add_argument('--todo', action='store_true'); ap.add_argument('--muestras', type=int, default=10); ap.add_argument('--escala', type=int, default=50); A = ap.parse_args()
FPS, N = 24, 168; sc = bpy.context.scene; rg = random.Random(5)
M = m_comunes(); M.update(tierra=m_tierra(True), pasto=m_liso('pasto', (.07, .17, .022), (.19, .30, .05), 3, .7), madera=m_liso('madera', (.20, .11, .05), (.36, .22, .11), 9, .8), piedra=m_liso('piedra', (.20, .18, .16), (.45, .41, .36), 14, .75), tallo=m_liso('tallo', (.10, .20, .045), (.23, .33, .10), 40), pec=m_liso('pec', (.36, .045, .03), (.42, .16, .05), 30), hoja=m_hoja(False),
         caca=m_liso('caca', (.070, .040, .014), (.135, .080, .028), 16, .42), metal=liso('metal', (.52, .55, .58), .28), balde=liso('balde', (.03, .20, .52), .32, .3), mango=m_liso('mango', (.42, .25, .11), (.60, .39, .19), 20, .6), pared=m_liso('pared', (.74, .66, .50), (.84, .76, .60), 8, .9), teja=m_liso('teja', (.46, .11, .045), (.62, .19, .08), 9, .8))
M['metal'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.

# ---------- terreno ----------
YC = -.78                                    # donde se corta la tierra
def patio(x, y): return float(suave(math.hypot((x-.0)/1.25, (y-.25)/.95)+.16*fr((x, y, 4), 2.1, 3), .75, 1.05))      # 0 = tierra pisada, 1 = pasto
def zs(x, y): return .035*fr((x, y, 0), .9, 3)*float(suave(math.hypot(x, y-.3), 1.0, 2.6))+.010*fr((x, y, 3), 7, 3)*(1-.5*patio(x, y))+.9*float(suave(y, 5, 26))*2.6+.05*max(y-26, 0)
def terreno():
    m = Malla(); X = np.linspace(-2.6, 2.6, 330); Z = np.linspace(0, 1.75, 105); v, d = [], []
    for h in Z:
        for x in X:
            e = min(h/.03, 1); bo = .10*fr((x, 1.3, h), 1.6, 5)+.03*abs(fr((x, 7, h), 11, 4)); v.append((x, YC+bo*e-.02*e+.035*(1-e), zs(x, YC+.035*(1-e))-h)); d.append((-h, 0, 0))
    m.mas(v, rejilla(105, 330)[:, ::-1], d); Y = np.r_[np.linspace(YC+.035, 2.6, 170), 2.6+88*np.linspace(.02, 1, 60)**2]; v, d = [], []; X2 = np.linspace(-1, 1, 330)
    for y in Y:
        for u in X2: x = u*(2.6+max(y-1.5, 0)*.9); v.append((x, y, zs(x, y))); d.append((.0, patio(x, y) if y < 4 else 1, 0))
    m.mas(v, rejilla(len(Y), 330)[:, ::-1], d); poner('tierra', m.a_mesh('tierra', M['tierra']))
def instancias():
    ic = bpy.data.meshes.new('copa'); bm = bmesh.new()
    for _ in range(9):
        r0 = bmesh.ops.create_icosphere(bm, subdivisions=5, radius=rg.uniform(1.1, 2.))['verts']; c = Vector((rg.uniform(-2, 2), rg.uniform(-1.4, 1.4), rg.uniform(2.6, 5)))
        for q in r0: q.co = q.co*(1+.30*noise.noise(q.co*1.7+c)+.22*noise.noise(q.co*5+c)+.16*noise.noise(q.co*13+c))+c
    bm.to_mesh(ic); bm.free(); ic.shade_smooth(); ic.materials.append(m_liso('copa', (.030, .085, .022), (.10, .19, .045), 6, .8))
    for _ in range(46): y = rg.uniform(20, 58); x = rg.uniform(-.5, .5)*y; o = poner('arbol', ic); o.location = (x, y, zs(x, y)-.3); o.scale = (rg.uniform(.4, .8),)*3; o.rotation_euler[2] = rg.uniform(0, 6)
    var = []
    for k in range(3):
        a, p, h = Malla(), Malla(), Malla()
        for j in range(2): planta(a, p, h, (0, 0, 0), .75+.12*k, 1., 80+k*3+j, 18, .21, r0=.014, inc=(.3*(1-2*j), .1))
        var.append((a.a_mesh('vt', M['tallo']), p.a_mesh('vp', M['pec']), h.a_mesh('vh', M['hoja'])))
    for _ in range(70):
        y = rg.uniform(3.7, 9); x = rg.uniform(-1, 1)*(1.0+.40*y); e = rg.uniform(.8, 1.35); r = rg.uniform(0, 6.28)
        for me in var[rg.randrange(3)]: o = poner('mata', me); o.location = (x, y, zs(x, y)); o.scale = (e,)*3; o.rotation_euler = (0, 0, r)
    tm = Malla()
    for _ in range(18):
        a = rg.uniform(0, 6.28); L = rg.uniform(.05, .13); s_ = np.linspace(0, 1, 5); w = .0034*(1-s_)+.0003
        c = np.stack([np.cos(a)*L*.5*s_**2, np.sin(a)*L*.5*s_**2, L*s_], 1)+np.array([rg.uniform(-.02, .02), rg.uniform(-.02, .02), 0]); pe = np.array([-math.sin(a), math.cos(a), 0]); tm.mas(np.stack([c-pe*w[:, None], c+pe*w[:, None]], 1).reshape(-1, 3), rejilla(5, 2), np.zeros((10, 3)))
    mata = tm.a_mesh('mata', M['pasto']); pi = bpy.data.meshes.new('pi'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
    for q in bm.verts: q.co *= 1+.40*noise.noise(q.co*1.3)+.06*noise.noise(q.co*6)
    bm.to_mesh(pi); bm.free(); pi.shade_smooth(); pi.materials.append(M['piedra']); k = 0
    while k < 3600:
        x = rg.uniform(-2.7, 2.7); y = YC+.03+4.4*rg.random()**1.25
        if patio(x, y) < rg.uniform(.35, .9): continue
        o = poner('m', mata); o.scale = (rg.uniform(.6, 1.2),)*3; o.location = (x, y, zs(x, y)); o.rotation_euler[2] = rg.uniform(0, 6); k += 1
    for _ in range(120):
        x = rg.uniform(-1.6, 1.6); h = rg.uniform(.08, 1.5); e = rg.uniform(.008, .034); o = poner('p', pi); o.scale = (e*1.3, e*.7, e); bo = .10*fr((x, 1.3, h), 1.6, 5)+.03*abs(fr((x, 7, h), 11, 4)); o.location = (x, YC+bo-.02, zs(x, YC)-h); o.rotation_euler = (0, rg.uniform(-.6, .6), 0)
def barra(p, q, r, ma, r2=None, n=12): m = Malla(); u = np.linspace(0, 1, 6)[:, None]; tubo(m, np.array(p)*(1-u)+np.array(q)*u, np.linspace(r, r2 or r, 6), n); return poner('b', m.a_mesh('b', ma))
def caja(c, t, ma, giro=0):
    me = bpy.data.meshes.new('k'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for q in bm.verts: q.co = Vector([a*b for a, b in zip(q.co, t)])
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(t)*.14, segments=2, affect='EDGES'); bm.to_mesh(me); bm.free(); me.materials.append(ma); o = poner('k', me); o.location = c; o.rotation_euler[2] = giro; return o
terreno(); instancias()
for x in np.arange(-3.4, 3.5, .85): caja((x, 3.15, .52), (.10, .10, 1.12), M['madera'], rg.uniform(-.1, .1))       # cerca de madera
for z in (.40, .84): caja((0, 3.08, z), (7, .035, .11), M['madera'])
def casa(x, y):
    z = zs(x, y); caja((x, y, z+1.2), (3.6, 2.6, 2.4), M['pared']); caja((x-.7, y-1.32, z+.95), (.8, .06, 1.9), M['madera']); caja((x+.8, y-1.32, z+1.4), (.95, .06, .8), M['madera']); caja((x+.8, y-1.36, z+1.4), (.78, .04, .63), M['balde'])
    for s_ in (-1, 1): o = caja((x, y+s_*.82, z+2.85), (4.2, 1.95, .12), M['teja']); o.rotation_euler = (s_*-.55, 0, 0)
casa(-3.0, 12.)
# comedero con pasto cortado
CO = Vector((.70, .04, 0)); GC = .20; Rc = Matrix.Translation(CO) @ Matrix.Rotation(GC, 4, 'Z')
for c, t in (((0, 0, .20), (.62, .34, .04)), ((0, -.17, .29), (.66, .035, .22)), ((0, .17, .29), (.66, .035, .22)), ((-.315, 0, .29), (.035, .34, .22)), ((.315, 0, .29), (.035, .34, .22)), ((-.24, 0, .09), (.05, .30, .19)), ((.24, 0, .09), (.05, .30, .19))): o = caja((0, 0, 0), t, M['madera']); o.matrix_world = Rc @ Matrix.Translation(c)
m = Malla()
for _ in range(900):
    p = np.array([rg.uniform(-.28, .28), rg.uniform(-.13, .13), rg.uniform(.30, .43)]); a = rg.uniform(0, 6.28); L = rg.uniform(.08, .20); u = np.linspace(0, 1, 5)[:, None]; d = np.array([math.cos(a), .5*math.sin(a), rg.uniform(-.1, .75)]); q = p+d*L*u-np.array([0, 0, 1])*L*.55*u**2; w = .005*(1-u)+.0006; e = np.array([-math.sin(a), math.cos(a), .3])
    m.mas(np.stack([q-e*w, q+e*w], 1).reshape(-1, 3), rejilla(5, 2), np.zeros((10, 3)))
poner('heno', m.a_mesh('heno', M['pasto'])).matrix_world = Rc

# ---------- estiercol, pala y balde ----------
def plasta(nombre, r, pisos, sem):
    f = [S('m', (.012*math.sin(k*2+sem), .012*math.cos(k*2+sem), r*(.16+.27*k)), (r*(1-.27*k), r*(.94-.27*k), r*.24)) for k in range(pisos)]
    p = Pieza(nombre, f, M['caca'], r*.06, r*.055, lambda P, d: d-r*.030*np.sin(9*np.arctan2(P[:, 1], P[:, 0])+P[:, 2]*40/r*.1+sem)*np.clip(np.hypot(P[:, 0], P[:, 1])/r, 0, 1)); return p.o
PM = Vector((.25, -.30, 0)); PB = Vector((-.165, -.60, 0))
monton = plasta('monton', .175, 3, 1); monton.location = PM; o2 = plasta('monton2', .085, 2, 3); o2.location = (.44, -.50, 0); trozo = plasta('trozo', .115, 2, 2); sobra = plasta('sobra', .11, 1, 5); sobra.location = PM+Vector((.05, .02, 0))
bal = torno('balde', [(.0, .012), (.105, .012), (.108, .0), (.118, .004), (.150, .285), (.162, .287), (.162, .302), (.146, .304), (.140, .285), (.112, .03), (.0, .026)], M['balde']); bal.location = PB
mz = torno('mezcla', [(.0, .0), (.07, .004), (.139, -.004)], M['caca']); asa = Malla(); a_ = np.linspace(0, math.pi, 24); tubo(asa, np.stack([.158*np.cos(a_), -.10*np.sin(a_), .285-.115*np.sin(a_)], 1), .005, 8); asa = poner('asa', asa.a_mesh('asa', M['metal'])); asa.location = PB
LP = 1.12                                    # pala: punta en el origen, mango hacia +Z, cara util hacia -Y
def hacer_pala():
    m = Malla(); U = np.linspace(-1, 1, 17); Q = np.linspace(0, 1, 18); v = []
    for lado in (1, -1):
        for q in Q:
            an = .108*(.42+.58*min(q/.42, 1)**.6)*(1-.10*q)
            for u in U: v.append((an*u, -.040*u*u*(.4+.6*q)+.022*math.sin(math.pi*q)+lado*-.0025, .27*q+.035*u*u*(1-q)))
    f = rejilla(18, 17); m.mas(v[:306], f, v[:306]); m.mas(v[306:], f[:, ::-1], v[306:]); h = poner('hoja', m.a_mesh('hoja', M['metal'])); c = barra((0, .004, .23), (0, .004, .42), .021, M['metal'], .018); g = barra((0, .004, .40), (0, .004, LP-.03), .0165, M['mango']); t = barra((-.062, .004, LP-.02), (.062, .004, LP-.02), .017, M['mango']); return [h, c, g, t]
pala = hacer_pala()
moscas = [bolita('mosca', (.008, .006, .006), M['pupila'], 2) for _ in range(3)]
rl = bpy.data.lights.new('relleno', 'SUN'); rl.energy = .9; rl.angle = .5; rl.color = (1, .95, .88); rl.use_shadow = False; poner('relleno', rl).rotation_euler = (math.radians(78), 0, math.radians(-8))      # luz suave de frente: aclara la cara bajo el sombrero
vaca = Vaca(M); camp = Campesino(M); cielo()
def hornear_cielo():
    ruta = AQUI+'/salida/cielo.exr'; os.makedirs(AQUI+'/salida', exist_ok=True)
    if not os.path.exists(ruta):
        c0 = bpy.data.cameras.new('pan'); c0.type = 'PANO'; c0.panorama_type = 'EQUIRECTANGULAR'; po = poner('pan', c0); po.rotation_euler = (math.pi/2, 0, -math.pi/2); sc.camera = po; oc = [o for o in sc.collection.objects if o.type != 'CAMERA' and not o.hide_render]
        for o in oc: o.hide_render = True
        sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 3072, 1536; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.filepath = ruta; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(po)
        for o in oc: o.hide_render = False
    nt = sc.world.node_tree; bg = [n for n in nt.nodes if n.type == 'BACKGROUND'][0]; im = nt.nodes.new('ShaderNodeTexEnvironment'); im.image = bpy.data.images.load(ruta); nt.links.new(im.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.; sc.world.cycles.sampling_method = 'NONE'
hornear_cielo()

# ---------- actuacion ----------
def cl(t, *ks):      # claves (tiempo, valor) con curva suave que no frena en los puntos de paso
    T_ = np.array([k[0] for k in ks], float); Y_ = np.array([np.atleast_1d(k[1]) for k in ks], float); i = int(np.clip(np.searchsorted(T_, t, 'right')-1, 0, len(T_)-2)); h = T_[i+1]-T_[i]; u = float(np.clip((t-T_[i])/h, 0, 1))
    def pend(j):
        if j in (0, len(T_)-1): return Y_[0]*0
        a, b = (Y_[j]-Y_[j-1])/(T_[j]-T_[j-1]), (Y_[j+1]-Y_[j])/(T_[j+1]-T_[j]); return np.where(a*b > 0, 2*a*b/(a+b+1e-12), 0)
    r = (2*u**3-3*u**2+1)*Y_[i]+(u**3-2*u**2+u)*h*pend(i)+(-2*u**3+3*u**2)*Y_[i+1]+(u**3-u**2)*h*pend(i+1); return r if len(r) > 1 else float(r[0])
# punta de la pala, direccion del mango, y hacia donde mira la cara util
PUNTA = ((0, (-.04, -.34, .10)), (.55, (-.05, -.34, .14)), (1.05, (.18, -.32, .035)), (1.45, (.345, -.30, .030)), (1.75, (.345, -.32, .075)), (2.35, (.32, -.46, .50)), (3.05, (-.08, -.70, .55)), (3.75, (-.08, -.70, .53)), (4.30, (-.38, -.62, .36)), (4.95, (-.73, -.28, .02)), (7, (-.73, -.28, .02)))
EJE = ((0, (-.45, .06, 1)), (.55, (-.47, .06, 1)), (1.05, (-.80, .06, .66)), (1.45, (-.86, .08, .52)), (1.75, (-.92, .08, .38)), (2.35, (-.93, .28, .24)), (3.05, (-.64, .62, .34)), (3.75, (-.64, .62, .36)), (4.30, (-.28, .36, .88)), (4.95, (.04, .03, 1)), (7, (.04, .03, 1)))
GIRA = ((0, 0), (3.15, 0), (3.52, 2.1), (3.85, 2.1), (4.4, 0), (7, 0))
T_CAE = 3.42; AL = []
def estado(f):
    t = f/FPS; B = Vector(cl(t, *PUNTA)); e = Vector(cl(t, *EJE)).normalized(); cara = Vector((0, 0, 1))-e*e.z
    q = float(suave(abs(e.z), .93, .995)); cara = (cara.normalized()*(1-q)+Vector((0, -1, 0))*q) if cara.length > 1e-3 else Vector((0, -1, 0)); y = -(cara-e*cara.dot(e)).normalized(); x = y.cross(e); R = Matrix((x, y, e)).transposed() @ Matrix.Rotation(cl(t, *GIRA), 3, 'Z')
    P = Matrix.Translation(B) @ R.to_4x4()
    for o in pala: o.matrix_world = P
    # campesino
    cad = cl(t, (0, (-.36, .10, .715)), (.55, (-.37, .10, .72)), (1.05, (-.33, .09, .60)), (1.45, (-.27, .08, .555)), (1.75, (-.30, .09, .58)), (2.35, (-.37, .10, .70)), (3.05, (-.36, .08, .69)), (3.75, (-.36, .08, .685)), (4.5, (-.37, .10, .715)), (7, (-.37, .10, .725)))
    gi = cl(t, (0, .22), (.55, .25), (1.2, .42), (1.75, .42), (2.35, .32), (3.05, -.06), (3.75, -.08), (4.7, .08), (7, .14))
    tor = cl(t, (0, (.05, 0, 0)), (.55, (.02, 0, .05)), (1.05, (.36, .10, .12)), (1.45, (.48, .20, .16)), (1.75, (.42, .16, .16)), (2.35, (.08, 0, .1)), (3.05, (.16, 0, 0)), (3.75, (.20, 0, 0)), (4.7, (.02, 0, 0)), (5.6, (0, -.03, .05)), (7, (0, -.03, .05)))
    cab = cl(t, (0, (.05, 0, .25)), (.5, (.08, 0, .25)), (1.05, (.05, 0, .1)), (1.6, (-.02, 0, .1)), (2.35, (.08, 0, .1)), (3.05, (.10, 0, .12)), (3.75, (.12, 0, .12)), (4.6, (0, 0, .1)), (5.3, (-.05, .05, .62)), (6.1, (-.05, .07, .62)), (6.5, (-.02, .04, .0)), (7, (-.02, .04, -.02)))
    res = math.sin(t*2.2); cad = (cad[0], cad[1], cad[2]+.003*res)
    # manos sobre el mango: la de arriba al final, la otra se desliza a donde alcance
    um = cl(t, (0, .58), (1.05, .54), (1.45, .52), (1.75, .50), (2.35, .48), (3.05, .47), (3.75, .47), (4.4, .56), (7, .56)); ua = .91; suelta = float(suave(t, 4.15, 5.15))
    # las manos siempre alcanzan: se deslizan un poco por el mango y, si falta, cuerpo y pala se acercan
    def agarra(h, nom, lo, hi): return min(np.linspace(lo, hi, 140), key=lambda u: (u-nom)**2+90*max((B+e*(LP*u)-h).length-.535, 0)**2)
    cad = Vector(cad)
    for _ in range(12):
        pe = camp.tronco(cad, gi, tor)[1]; h1, h2 = pe @ Vector((-.185, 0, 1.13)), pe @ Vector((.185, 0, 1.13)); u1 = agarra(h1, ua, .5, .92); u2 = agarra(h2, um, .34, max(u1-.15, .35)); m1 = B+e*(LP*u1); m2 = B+e*(LP*u2)
        r = sum(((m-h).normalized()*max((m-h).length-.55, 0)*k_ for m, h, k_ in ((m1, h1, 1), (m2, h2, 1-suelta))), Vector((0, 0, 0)))
        if r.length < .002: break
        k = 1. if t < 2.1 else 1-.7*float(suave(t, 2.0, 2.7)); cad += r*k*.6; B = B-r*(1-k)*.6
    for o in pala: o.matrix_world = Matrix.Translation(B-P.translation) @ P
    AL.append((round(t, 2), round((m1-h1).length, 2), round((m2-h2).length, 2), m1.copy(), m2.copy(), cad.copy()))
    P = Matrix.Translation(B-P.translation) @ P
    # estiercol: montoncito, trozo en la pala, caida y salpicadura
    k = float(suave(t, 1.30, 1.75)); monton.scale = (1-.55*k, 1-.45*k, 1-.72*k); monton.location = PM+Vector((.05*k, 0, 0)); sobra.hide_render = k < .3
    en = P @ Matrix.Translation((0, -.020, .135)) @ eu(math.pi/2).to_4x4(); trozo.hide_render = t < 1.32 or t > T_CAE+.30; g = float(suave(t, 1.32, 1.70))
    if t < T_CAE: trozo.matrix_world = en @ Matrix.Diagonal((.86*g+.01, 1.0*g+.01, .95*g+.01, 1))
    else: u = t-T_CAE; p0 = en.translation; z = max(p0.z-.5*9.8*u*u-.1*u, .10); trozo.matrix_world = Matrix.Translation(Vector((PB.x, PB.y, 0))*min(u/.16, 1)+Vector((p0.x, p0.y, 0))*(1-min(u/.16, 1))+Vector((0, 0, z))) @ eu(1.2+3*u, .5*u, 0).to_4x4() @ Matrix.Diagonal((.86, .95, .95, 1))
    lle = float(suave(t, T_CAE+.24, T_CAE+.36)); mz.location = PB+Vector((0, 0, .135+.075*lle+.012*lle*math.exp(-5*max(t-T_CAE-.34, 0))*math.sin(26*(t-T_CAE-.34)))); ra = .80+.12*lle; mz.scale = (ra, ra, 1)
    tb = .010*math.exp(-7*max(t-T_CAE-.26, 0))*math.sin(40*(t-T_CAE-.26))*(t > T_CAE+.26); bal.rotation_euler = asa.rotation_euler = (0, tb*4, 0)
    pis = lambda T_: max([math.exp(-((t-c)/.055)**2) for c in T_]); ci = pis((.62, 2.55, 4.75, 6.35)); mir = cl(t, (0, (.15, -.25)), (.9, (.1, -.45)), (3.0, (.05, -.42)), (4.0, (.05, -.45)), (4.9, (.2, 0)), (5.3, (.38, .05)), (6.1, (.38, .05)), (6.45, (0, 0)), (7, (0, 0)))
    Hc, Hp = camp.tronco(cad, gi, tor); cad_ = Hc @ Vector((.232, -.050, .850))+Vector((.04, -.16, 0))*math.sin(math.pi*suelta); ej_ = (Hc.to_3x3() @ Vector((-.25, -.90, .35))).normalized()      # la izquierda suelta el mango y va a la cintura
    camp.posar(cad, gi, tor, cab, [(-.185, .06, 0), (-.56, .13, 0)], [(m2.lerp(cad_, suelta), e.lerp(ej_, suelta)), (m1, e)], mir, ci, cl(t, (0, 0), (5.2, 0), (5.7, 1), (7, .8)), cl(t, (0, .05), (4.6, .05), (5.5, .55), (7, .6)))
    # vaca: come del comedero, levanta la cabeza masticando y mira al campesino
    baja = cl(t, (0, 1), (.9, 1), (1.9, 0), (7, 0)); mas = cl(t, (0, .7), (1.2, .5), (1.9, 1), (5.2, 1), (5.5, .15), (6.3, .15), (6.6, 1), (7, 1)); vol = cl(t, (0, 0), (4.5, 0), (5.2, 1), (7, 1)); ro = .04*math.sin(t*9.7)*mas
    ore = [.10*math.sin(t*1.7+q)+.55*max([math.exp(-((t-c)/.06)**2)*math.sin((t-c)*40) for c in cs], key=abs) for q, cs in ((0, (1.55, 3.3, 5.45)), (1, (2.5, 5.40)))]
    ci = max([math.exp(-((t-c)/.07)**2) for c in (.75, 2.3, 4.55, 6.0)]); vaca.posar(Matrix.Translation((.27, 1.36, 0)) @ Matrix.Rotation(.24, 4, 'Z'), t, (.62*baja+.02*math.sin(t*1.3), 0, -.10*vol), (.30*baja+ro-.05*vol, .10*vol, -.18-.42*vol), mas, ore, (-.22*vol+.1*(1-vol), -.25*baja-.05), ci, math.sin(t*1.9))
    for i, o in enumerate(moscas): w = t*(3.1+i*.7)+i*2.1; o.location = PM+Vector((.16*math.sin(w)+.05*math.sin(3.3*w), .10*math.cos(1.3*w), .30+.07*math.sin(2.1*w+i)))
    # camara: de cerca a la vaca, se abre a la accion y termina en los dos
    alto, cx, cz = cl(t, (0, (2.30, .56, 1.00)), (.30, (2.34, .55, .98)), (1.30, (3.40, .14, .76)), (2.4, (3.45, .10, .78)), (3.8, (3.40, .06, .76)), (5.2, (3.20, .02, .90)), (7, (3.05, .02, .95)))
    mi = Vector((cx, .15, cz)); an = math.radians(cl(t, (0, 5), (3.5, -3), (7, 4))); el = math.radians(7); d = alto*48/24; cam.location = mi+Vector((math.sin(an)*math.cos(el), -math.cos(an)*math.cos(el), math.sin(el)))*d; cam.rotation_euler = (mi-cam.location).to_track_quat('-Z', 'Y').to_euler(); cd.dof.focus_distance = d-.05
cd = bpy.data.cameras.new('cam'); cam = poner('cam', cd); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.lens = 48; cd.dof.use_dof = True; cd.dof.aperture_fstop = 1.6
sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = A.muestras; c.use_adaptive_sampling = True; c.adaptive_threshold = .08; c.use_denoising = True; c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transparent_max_bounces = 8; c.caustics_reflective = c.caustics_refractive = False
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, A.escala; sc.render.use_persistent_data = True; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = .3; sc.render.image_settings.file_format = 'PNG'
sal = f"{AQUI}/salida/{'prueba' if A.todo else 'fotos'}"; os.makedirs(sal, exist_ok=True)
for f in (range(N) if A.todo else [min(int(float(x)*FPS), N-1) for x in A.foto.split(',') if x]):      # --foto en segundos
    ruta = f'{sal}/{f:04d}.png'
    if A.todo and os.path.exists(ruta): continue
    t0 = time.time(); estado(f); sc.render.filepath = ruta+'.tmp.png'; bpy.ops.render.render(write_still=True); os.replace(ruta+'.tmp.png', ruta); print(f'CUADRO {f}/{N} {time.time()-t0:.1f}s', AL[-1][:3], flush=True)
