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
    """Boca de arriba en el origen; el tubo baja hasta -LT."""
    def __init__(s, claro=True):
        s.o = []
        s.o.append(giro('tubo', [(RI, -LT+.002), (RE, -LT+.002), (RE, -.002), (RI, -.002)], M['claro' if claro else 'pvc']))
        for z in (-.0022, -LT+.0022): s.o.append(giro('filo', [(RI-.0002, z-.0022), (RE+.0002, z-.0022), (RE+.0002, z+.0022), (RI-.0002, z+.0022)], M['pvc']))
        for k in range(NT):
            a = (k+.5)/NT*2*math.pi; m = Malla(); r = np.linspace(RTO, RE+.001, 90); rr = .0031+.0007*np.sin((r-RTO)*2*math.pi/.0024); rr *= np.clip((r-RTO)/.008, .10, 1); d = np.array([math.cos(a), math.sin(a), 0]); tubo(m, r[:, None]*d+np.array([0, 0, ZTO]), rr, 14); s.o.append(poner('tornillo', m.a_mesh('tornillo', M['acero'])))
            c = torno('cabeza', [(0, 0), (.0056, 0), (.0056, .0012), (.0042, .0030), (0, .0036)], M['acero'], 20); c.matrix_basis = T3(*(d*(RE+.0002)+np.array([0, 0, ZTO]))) @ Vector((0, 0, 1)).rotation_difference(Vector(d)).to_matrix().to_4x4(); s.o.append(c)
        s.b = [o.matrix_basis.copy() for o in s.o]
    def pon(s, W):
        for o, b in zip(s.o, s.b): o.matrix_world = W @ b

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

def guante(R, abre=0.):
    """Mano con guante que rodea un cilindro de radio R (eje Z). El antebrazo llega desde -X."""
    q = R+.0135; g = [S('m', (-q-.006, 0, 0), (.021, .036, .046)), C('m', (-q-.050, 0, 0), (-q-.016, 0, 0), .034, .037)]
    for k in range(4):
        z = (k-1.5)*.0235; an = np.radians(np.linspace(168, -62-8*math.sin(k)+abre, 7)); P = [(q*math.cos(a), q*math.sin(a), z) for a in an]; g += [C('m', P[i], P[i+1], .0135-.0004*i, .0131-.0004*i) for i in range(6)]
    an = np.radians(np.linspace(-172, -122, 4)); P = [(q*1.05*math.cos(a), q*1.05*math.sin(a), .020+.006*i) for i, a in enumerate(an)]; g += [C('m', P[i], P[i+1], .0155-.0008*i, .0150-.0008*i) for i in range(3)]
    ma = Pieza('guante', g, M['guante'], .007, .0032).o; pu = Pieza('puno', [C('m', (-q-.082, 0, 0), (-q-.055, 0, 0), .043, .039)], M['guante'], .004, .004).o; br = Pieza('manga', [C('m', (-q-.42, 0, 0), (-q-.075, 0, 0), .062, .044)], M['puno'], .004, .006).o; return [ma, pu, br]
