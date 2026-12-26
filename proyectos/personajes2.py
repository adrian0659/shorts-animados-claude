"""Personajes mejorados (version 2): manos con dedos, pelo con mechones, ojos con pestanas, ropa con detalles, plumas y pelaje.
Se usa despues de comun:  from comun import *; from personajes2 import *   (mismos nombres que la version 1; los videos viejos no cambian)"""
import personajes3d as p1, comun as _c
from comun import *
SUP = lambda F, k: (lambda P: funde([q[1](P) for q in F], k))

# ---------- materiales ----------
def grano(m, esc=170, dist=.0016, f=.5, est=None):      # relieve fino pegado al cuerpo
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nodo(nt, 'ShaderNodeAttribute', attribute_name='dat').outputs['Vector']
    if est: mp = nodo(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = est; nt.links.new(a, mp.inputs[0]); a = mp.outputs[0]
    relieve(nt, b, (ruido(nt, esc, 3, a), dist, f)); return m
def piel2(c, rubor=(), sss=.10):
    m = p1.m_piel(c, rubor); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1., .35, .2); b.inputs['Subsurface Scale'].default_value = .025; b.inputs['Roughness'].default_value = .46; return m
def m_iris(c, r):
    m, nt, b = mat('iris2'); L = nt.links.new; co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']; mp = nodo(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 0, 1); L(co, mp.inputs[0]); d = nodo(nt, 'ShaderNodeVectorMath', operation='LENGTH'); L(mp.outputs[0], d.inputs[0])
    k = rampa(nt, d.outputs['Value'], [(r*.55, tuple(min(q*2.6, 1) for q in c)), (r*.80, tuple(q*1.5 for q in c)), (r*.90, tuple(q*.30 for q in c)), (r, tuple(q*.12 for q in c))]); s = nt.nodes.new('ShaderNodeSeparateXYZ'); L(co, s.inputs[0]); mr = nodo(nt, 'ShaderNodeMapRange'); L(s.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = r*.8; mr.inputs[2].default_value = -r*.8
    L(mezcla(nt, 1., k, rampa(nt, mr.outputs[0], [(0, (.55,)*3), (1, (1.5,)*3)]), 'MULTIPLY'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .1; b.inputs['Coat Weight'].default_value = 1.; return m
def m_pluma(nombre, c1, c2, punta, rug=.6):      # dat: (a lo largo 0..1, a lo ancho -1..1, tono)
    m, nt, b = mat(nombre); d = dat(nt); L = nt.links.new; c = rampa(nt, d[2], [(0, c1), (1, c2)]); c = mezcla(nt, rampa(nt, d[0], [(.55, (0, 0, 0)), (1, (.75,)*3)]), c, punta)
    w = nodo(nt, 'ShaderNodeMath', operation='ABSOLUTE'); L(d[1], w.inputs[0]); c = mezcla(nt, rampa(nt, w.outputs[0], [(.05, (.35,)*3), (.16, (0, 0, 0))]), c, tuple(min(1, q*1.9+.03) for q in c2)); L(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rug; b.inputs['Sheen Weight'].default_value = .2; return m
def m_paja():
    m = tela('paja2', (.74, .52, .22), rug=.75); nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new; s = nt.nodes.new('ShaderNodeSeparateXYZ'); L(nodo(nt, 'ShaderNodeAttribute', attribute_name='dat').outputs['Vector'], s.inputs[0])
    def op(o, a, q=None):
        n = nodo(nt, 'ShaderNodeMath', operation=o)
        for i, x in enumerate((a, q)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L(x, n.inputs[i])
        return n.outputs[0]
    an = op('ARCTAN2', s.outputs[1], s.outputs[0]); r = op('SQRT', op('ADD', op('MULTIPLY', s.outputs[0], s.outputs[0]), op('MULTIPLY', s.outputs[1], s.outputs[1]))); q = op('SUBTRACT', r, s.outputs[2]); h = op('MULTIPLY', op('SINE', op('MULTIPLY', an, 64.)), op('SINE', op('MULTIPLY', q, 330.))); h01 = op('ADD', op('MULTIPLY', h, .5), .5)
    c = b.inputs['Base Color'].links[0].from_socket; L(mezcla(nt, 1., c, rampa(nt, h01, [(.1, (.66, .60, .52)), (.6, (1.05,)*3)]), 'MULTIPLY'), b.inputs['Base Color']); relieve(nt, b, (h01, .004, .8)); return m

# ---------- ojos ----------
class Ojo2(Ojo):
    """Ojo con iris de color, dos brillos y linea de pestanas en el borde del parpado."""
    def __init__(s, p, r, mats, giro=0., iris=.56, linea=.055, color=(.13, .055, .02), rizo=0):
        super().__init__(p, r, mats, giro, iris); s.i.data.materials[0] = m_iris(color, r*iris); s.l2 = bolita('brillo2', r*.075, mats['brillo'], 2); neg = liso('pestana', (.018, .010, .008), .5)
        m = Malla(); a = np.linspace(math.radians(172), math.radians(368), 40); u = np.sin(np.linspace(0, math.pi, 40)); tubo(m, np.stack([r*1.10*np.cos(a), r*1.10*np.sin(a), 0*a], 1), r*linea*(.35+.65*u**.6), 8)
        for k in range(rizo): q = math.radians((205+9*k) if giro < 0 else (335-9*k)); d = np.array([math.cos(q), math.sin(q), 0]); v = np.linspace(0, 1, 7)[:, None]; tubo(m, d*r*1.08+v*d*r*.52+v**2*np.array([0, 0, r*.42]), r*.062*(1-.85*v[:, 0]), 7)
        s.pe = poner('pestanas', m.a_mesh('pestanas', neg)); m = Malla(); tubo(m, np.stack([r*1.075*np.cos(a), r*1.075*np.sin(a), 0*a], 1), r*.028*(.3+.7*u), 6); s.pe2 = poner('borde', m.a_mesh('borde', liso('borde', (.30, .12, .07), .6)))
    def posar(s, H, mira=(0, 0), cierra=0., cans=0.):
        super().posar(H, mira, cierra, cans); s.pe.matrix_world = s.a.matrix_world; s.pe2.matrix_world = s.c.matrix_world; s.pe2.hide_render = cierra > .8; s.l2.hide_render = cierra > .3; s.l2.matrix_world = H @ s.B @ Matrix.Translation((-s.r*.24, -s.r*1.02, -s.r*.22))

# ---------- manos ----------
class Mano:
    """Mano de cuatro dedos y pulgar que se abre y se cierra. El mango pasa por Z; el antebrazo llega desde -X; la palma mira a -Y."""
    def __init__(s, piel, e=1.):
        s.cierre = 1.; g = [S('m', (-.034, .014, 0), (.040, .021, .050)), S('m', (-.050, .008, .018), (.030, .024, .030)), C('m', (-.082, 0, 0), (-.050, .004, 0), .036, .034)]; s.D = []
        for k in range(4):
            z = (k-1.5)*.0268; L = (.030, .025, .021) if k in (1, 2) else (.028, .022, .019); f = (k-1.5)*.10; p = [np.array([-.004, .022, z])]
            for i, l in enumerate(L): an = math.radians((-6, -16, -28)[i]); p.append(p[-1]+l*np.array([math.cos(an)*math.cos(f), math.sin(an), math.sin(f)]))
            c = [np.array([-.004, .032, z*.92])]
            for i, l in enumerate(L): an = math.radians((-22, -100, -178)[i]); c.append(c[-1]+l*np.array([math.cos(an), math.sin(an), 0])*1.12)
            s.D.append((f'd{k}', p, c)); r = (.0140, .0134, .0126, .0112)
            g += [C(f'd{k}{i}', p[i], p[i+1], r[i], r[i+1]) for i in range(3)]
        p = [np.array(q) for q in ((-.046, -.004, .034), (-.022, -.016, .062), (.004, -.022, .080))]; c = [np.array(q) for q in ((-.046, -.004, .030), (-.018, -.036, .040), (.014, -.040, .026))]; s.D.append(('p', p, c)); g += [C(f'p{i}', p[i], p[i+1], (.0165, .0150, .0125)[i], (.0150, .0125)[i]) for i in range(2)]
        un = liso('una', (.80, .50, .40), .35, .3); s.z = Pieza('mano', g, piel, .0055, .0038, None, .0035)
        s.u = Pieza('unas', [S(f'd{k}2', p[3]+np.array([-.002, .0095, 0]), (.0085, .0038, .0072)) for k, (n, p, c) in enumerate(s.D[:4])]+[S('p1', s.D[4][1][2]+np.array([-.001, .010, .004]), (.0085, .0045, .0075))], un, .002, .0025, None, .002)
    def posar(s, H):
        W = H['m']; k = s.cierre; Q = {'m': W}
        for n, p, c in s.D:
            a = Vector(p[0]).lerp(Vector(c[0]), k)
            for i in range(len(p)-1):
                d0 = Vector(p[i+1]-p[i]); d1 = Vector(c[i+1]-c[i]); q = Quaternion().slerp(d0.rotation_difference(d1), k); Q[f'{n}{i}'] = W @ Matrix.Translation(a) @ q.to_matrix().to_4x4() @ Matrix.Translation(-Vector(p[i])); a = a+q @ d0
        s.z.posar(Q); s.u.posar(Q)

# ---------- plumas y pelaje ----------
def cubre(pz, ma, filas, sem=1, veces=1.):
    """Laminas (plumas o pelo) pegadas a la superficie de una Pieza. filas: lista de (filtro(P), cantidad, largo, ancho, levanta, flujo(P))."""
    from scipy.spatial import cKDTree
    R = np.random.default_rng(sem); me = pz.o.data; V = pz.v; N = np.zeros(len(V)*3); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3); VV, FF, AA, WW, n0 = [], [], [], [], 0; ns, nw = 6, 3; s_ = np.linspace(0, 1, ns); w_ = np.array([-1, 0, 1.])
    for fil, cant, la, an, lev, flujo in filas:
        I = np.where(fil(V))[0]; sep = math.sqrt(len(I)*(np.linalg.norm(V[me.polygons[0].vertices[0]]-V[me.polygons[0].vertices[1]])**2)*.8/max(cant, 1))*.62; R.shuffle(I); tr, ya = [], np.zeros(len(V), bool); T_ = cKDTree(V[I])
        for i in I:
            if ya[i]: continue
            tr.append(i); ya[I[T_.query_ball_point(V[i], sep)]] = True
        for i in tr:
            p, n = V[i], N[i]; f = np.array(flujo(p), float); f = f-n*(f@n); f /= np.linalg.norm(f)+1e-9; l = np.cross(n, f); g = R.normal(0, .13); f, l = f*math.cos(g)+l*math.sin(g), l*math.cos(g)-f*math.sin(g); L = la*R.uniform(.85, 1.18); w = an*R.uniform(.9, 1.1)*np.sin(np.pi*np.clip(.13+.80*s_, 0, 1))**.62*(1-.25*s_)
            c = p-n*.003+f*(L*s_)[:, None]+n*(lev*L*(s_-.45*s_**2)*1.6)[:, None]; q = (c[:, None]+l*(w[:, None]*w_[None])[..., None]-n*(.30*w[:, None]*np.abs(w_)[None])[..., None]).reshape(-1, 3); ton = np.clip(R.normal(.5, .24), 0, 1); VV.append(q); FF.append(rejilla(ns, nw)+n0); n0 += len(q)
            AA.append(np.stack([np.repeat(s_, nw), np.tile(w_, ns), np.full(ns*nw, ton)], 1)); WW.append(np.repeat(pz.w[i][None], ns*nw, 0))
    return lamina(np.concatenate(VV), np.concatenate(FF), np.concatenate(AA), np.concatenate(WW), pz.hu, ma)
def lamina(v, f, a, w, hu, ma):
    m = Malla(); m.mas(v, f, a); z = Pieza.__new__(Pieza); z.v, z.w, z.hu = v, w, hu; z.o = poner('lamina', m.a_mesh('lamina', ma)); z.o.data.shade_smooth(); return z
def pluma_larga(eje, nor, an, hueso, ton):      # pluma grande por una curva
    P = np.array(eje, float); n = np.array(nor, float); T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; l = np.cross(n, T_); l /= np.linalg.norm(l, axis=1)[:, None]; k = len(P); s_ = np.linspace(0, 1, k); w = an*np.sin(np.pi*np.clip(.10+.80*s_, 0, 1))**.5; w_ = np.array([-1, -.5, 0, .5, 1.])
    q = (P[:, None]+l[:, None]*(w[:, None]*w_[None])[..., None]-n*(.25*w[:, None]*np.abs(w_)[None])[..., None]).reshape(-1, 3); return q, rejilla(k, 5), np.stack([np.repeat(s_, 5), np.tile(w_, k), np.full(5*k, ton)], 1), hueso
def junta(L_, hu, ma):
    V, F, A, W, n = [], [], [], [], 0
    for q, f, a, h in L_: V.append(q); F.append(f+n); A.append(a); n += len(q); w = np.zeros((len(q), len(hu))); w[:, hu.index(h)] = 1; W.append(w)
    return lamina(np.concatenate(V), np.concatenate(F), np.concatenate(A), np.concatenate(W), hu, ma)

# ---------- gente ----------
def mechones(cx, cy, amp=.0065, n1=17, n2=43, giro=1.6):      # surcos que salen de la coronilla
    def g(P): a = np.arctan2(P[:, 1]-cy, P[:, 0]-cx)+giro*(1.65-P[:, 2]); return amp*(np.abs(np.sin(a*n1*.5+.6*np.sin(P[:, 2]*22)))-.55)+amp*.45*np.sin(a*n2+1.1*np.sin(P[:, 2]*31))
    return g
def sonrisa(s, z0, aw, al, labio):
    sup = SUP(s.fcara, .035)
    def zona(aw, z0, al, gr, marco=0.):
        def g(P, q): u = P[:, 0]/aw; c = z0+3.2*P[:, 0]**2; return np.maximum(np.maximum(np.abs(sup(P))-gr, np.maximum(P[:, 2]-c-marco, c-al*np.clip(1-u*u, 0, 1)-marco-P[:, 2])), np.maximum(np.abs(P[:, 0])-aw-marco, P[:, 1]+.05))
        return g
    caj = [S('cabeza', (0, -.16, z0), .085)]; s.boca = Pieza('boca', caj, M['oscuro'], .01, .003, zona(aw, z0, al, .0050)); s.labio = Pieza('labio', caj, labio, .01, .003, zona(aw, z0, al, .0034, .0060)); s.dien = Pieza('dientes', caj, M['blanco_ojo'], .01, .0028, zona(aw*.84, z0-.0015, al*.36, .0066))
    lg = caj+[]; s.leng = Pieza('lengua', [S('cabeza', (0, -.150, z0-al*.86), (aw*.50, .048, al*.30))], M['rosa'], .005, .003, lambda P, q: np.maximum(q, np.maximum(sup(P)-.0062, (z0+3.2*P[:, 0]**2-al*np.clip(1-(P[:, 0]/aw)**2, 0, 1))-P[:, 2])))
class Mejora:
    """Lo comun de las personas nuevas."""
    def quita(s, *ns):
        for p in [p for p in s.piezas if p.o.name.split('.')[0] in ns]: s.piezas.remove(p); bpy.data.objects.remove(p.o)
    def cambia(s, *os):
        for o in os: bpy.data.objects.remove(o)
    def ojos_nuevos(s, x, y, z, r, iris, pi, linea, color, rizo=0):
        for o in s.ojos: s.cambia(o.b, o.i, o.p, o.l, o.a, o.c)
        s.ojos = [Ojo2((q*x, y, z), r, dict(M, iris=M['pupila'], parpado=pi), q*.10, iris, linea, color, rizo) for q in (-1, 1)]
    def cejas_nuevas(s, pts, r, ma):
        for p in s.cejas: s.cambia(p.o)
        rs = [r*.80, r*1.15, r, r*.35]; pel = lambda P, q: q-.0016*np.sin(P[:, 0]*520+P[:, 2]*330)
        s.cejas = [Pieza('ceja', [C('cabeza', (q*pts[i][0], *pts[i][1:]), (q*pts[i+1][0], *pts[i+1][1:]), rs[i], rs[i+1]) for i in range(3)], ma, .008, .0035, pel) for q in (-1, 1)]
    def manos_nuevas(s, piel):
        for p in s.manos: s.cambia(p.o)
        s.manos = [Mano(piel), Mano(piel)]
    def posar(s, *a, abre=(0, 0), **k):
        for m, q in zip(s.manos, abre): m.cierre = 1-q
        H = super().posar(*a, **k); so = k.get('sonrie', 0.); s.leng.posar({'cabeza': H['cabeza'] @ en_eje((0, -.18, 1.312), Matrix.Diagonal((.80+.25*so, 1, .42+.63*so)))}); s.leng.o.hide_render = so < .25; return H

class Campesino2(Mejora, Campesino):
    def __init__(s, M_=None, piel=(.56, .30, .17)):
        super().__init__(M, piel); tor = s.tor; ptor = SUP(tor, .05); s.quita('cara', 'orejas', 'bigote', 'cabello', 'boca', 'munecas', 'botones', 'panuelo')
        pi = piel2(piel, [((x*.100, -.150, 1.380), .080, (.70, .22, .14)) for x in (-1, 1)]+[((0, -.245, 1.405), .062, (.72, .25, .16))]+[((x*.195, .0, 1.41), .05, (.66, .24, .15)) for x in (-1, 1)]); pm = piel2(piel)
        f = [S('cabeza', (0, .0, 1.44), (.180, .180, .185)), S('cabeza', (0, -.025, 1.340), (.152, .150, .112)), C('cabeza', (0, .02, 1.14), (0, .0, 1.28), .074, .078)]+[S('cabeza', (x*.098, -.118, 1.372), (.064, .062, .054)) for x in (-1, 1)]+[S('cabeza', (0, -.206, 1.402), (.048, .060, .043)), S('cabeza', (0, -.13, 1.262), (.056, .054, .040))]+[S('cabeza', (x*.036, -.190, 1.392), (.024, .030, .022)) for x in (-1, 1)]+[S('cabeza', (x*.070, -.150, 1.507), (.055, .034, .018)) for x in (-1, 1)]; s.fcara = f
        ar = lambda P, q: q+.0030*np.exp(-((np.abs(P[:, 0])-.150)/.022)**2)*np.exp(-((P[:, 1]+.10)/.05)**2)*np.exp(-((P[:, 2]-1.450)/.026)**2)*(1+np.sin(P[:, 2]*420))      # patas de gallo
        s.piezas.append(Pieza('cara', f, pi, .032, .006, ar)); s.piezas.append(Pieza('orejas', [S('cabeza', (x*.190, .010, 1.415), (.025, .040, .057)) for x in (-1, 1)], pi, .02, .005, lambda P, q: np.maximum(q, .010-np.linalg.norm((P-np.where(P[:, :1] > 0, 1, -1)*V3(.216, 0, 0)-V3(0, -.006, 1.417))/V3(1, 1.3, 2.1), axis=1)*1.)))
        pelo = grano(liso('pelo2', (.034, .019, .012), .50), 90, .004, .8, (1, 1, .12)); bi = [g for x in (-1, 1) for g in (C('cabeza', (x*.010, -.216, 1.356), (x*.060, -.212, 1.337), .026, .027), C('cabeza', (x*.060, -.212, 1.337), (x*.115, -.176, 1.338), .025, .014), C('cabeza', (x*.115, -.176, 1.338), (x*.148, -.142, 1.360), .013, .004))]
        s.piezas.append(Pieza('bigote', bi, pelo, .014, .0036, lambda P, q: q-.0032*np.sin(np.abs(P[:, 0])*70+(P[:, 2]-1.34)*430)))
        me = mechones(0, .02, .005); s.piezas.append(Pieza('cabello', [S('cabeza', (0, .025, 1.45), (.190, .180, .182))], pelo, .02, .0065, lambda P, d: np.maximum(d-me(P), np.maximum(np.maximum(-P[:, 1]-.040, P[:, 2]-1.545), 1.345+.12*np.clip(-P[:, 1]+.02, 0, 1)-P[:, 2]))))
        s.piezas.append(Pieza('munecas', [C('ante'+l, V3((s.K1+d_*s.CO*.6)[0]*x, *(s.K1+d_*s.CO*.6)[1:]), V3(s.W1[0]*x, *s.W1[1:]), .044, .037) for x, l in ((1, 'D'), (-1, 'I')) for d_ in (s.dir,)], pm, .01, .007))
        mg = [C('ante'+l, V3((s.K1+s.dir*s.CO*.70)[0]*x, *(s.K1+s.dir*s.CO*.70)[1:]), V3((s.K1+s.dir*s.CO*.80)[0]*x, *(s.K1+s.dir*s.CO*.80)[1:]), .062, .061) for x, l in ((1, 'D'), (-1, 'I'))]; corte = lambda P: np.abs((np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1)-(s.K1+s.dir*s.CO*.80))@s.dir)-.026
        s.piezas.append(Pieza('punos', mg, grano(tela('puno', (.60, .27, .03)), 210), .01, .006, lambda P, q: np.maximum(q, corte(P))))
        # overol: costuras claras, bolsillo, botones de metal y tirantes
        jean = grano(tela('jean2', (.050, .115, .26)), 260, .0016, .7); hilo = liso('hilo', (.80, .48, .12), .6); bols = lambda P, m: np.maximum(np.abs(P[:, 0])-.066+m, np.maximum(P[:, 2]-1.030+m, .925+m-P[:, 2]+.25*np.abs(P[:, 0])))
        s.piezas.append(Pieza('bolsillo', [S('pecho', (0, -.15, .98), .11)], jean, .01, .0045, lambda P, q: np.maximum(np.abs(ptor(P)-.021)-.0065, np.maximum(bols(P, 0), P[:, 1]+.03))))
        raya = lambda d: np.where(np.sin(d*620) > -.35, 0, .01)
        s.piezas.append(Pieza('costura', [S('pecho', (0, -.15, .98), .13)], hilo, .01, .0032, lambda P, q: np.maximum(np.abs(ptor(P)-.0275)-.0024, np.maximum(np.maximum(np.minimum(np.abs(bols(P, .007))-.0019, np.maximum(np.abs(P[:, 2]-1.010)-.0019, bols(P, .004))), raya(P[:, 0]+P[:, 2])), P[:, 1]+.03))))
        s.piezas.append(Pieza('costura2', [S('pecho', (0, -.12, 1.03), (.15, .12, .12))], hilo, .01, .0032, lambda P, q: np.maximum(np.abs(ptor(P)-.0190)-.0022, np.maximum(np.maximum(np.abs(np.maximum(np.abs(P[:, 0])-.118, P[:, 2]-1.105)+.008)-.0019, np.maximum(raya(P[:, 0]+P[:, 2]), .925-P[:, 2])), P[:, 1]+.03))))
        s.piezas.append(Pieza('botones', [S('pecho', (x*.099, -.168, 1.083), (.019, .010, .019)) for x in (-1, 1)], M['metal'], .005, .0035, lambda P, q: np.maximum(q, .0062-np.hypot(np.abs(P[:, 0])-.099, P[:, 2]-1.083)+(P[:, 1]+.172)*1.)))
        for p in s.piezas:
            n = p.o.name.split('.')[0]
            if n == 'overol': p.o.data.materials[0] = jean
            if n == 'camisa': grano(p.o.data.materials[0], 210, .0015, .6)
        verde = grano(tela('panuelo2', (.05, .32, .045)), 200, .0015, .6); s.piezas.append(Pieza('panuelo', [S('pecho', (0, .0, 1.200), (.122, .118, .036)), S('pecho', (0, .0, 1.222), (.108, .106, .026)), S('pecho', (0, -.128, 1.182), (.026, .022, .022))]+[C('pecho', (x*.008, -.136, 1.172), (x*.042, -.150, 1.118), .012, .024) for x in (-1, 1)], verde, .012, .0055, lambda P, q: q-.0035*np.sin(np.arctan2(P[:, 1], P[:, 0])*4+P[:, 2]*190)*(P[:, 2] > 1.165)))
        s.piezas.append(Pieza('suelas', [S('pie'+l, V3((s.T1[0])*x, s.T1[1]-.055, .016), (.077, .141, .024)) for x, l in ((1, 'D'), (-1, 'I'))], liso('suela', (.035, .020, .013), .7), .01, .007, lambda P, q: np.maximum(np.maximum(q, .002-P[:, 2]), P[:, 2]-.030)))
        paja = m_paja(); s.cambia(s.sombrero, s.cinta); pf = [(.004, .196), (.040, .200), (.085, .204), (.116, .192), (.136, .160), (.148, .110), (.176, .030), (.188, .010), (.23, .001), (.29, -.004), (.338, .004), (.346, .011), (.338, .017), (.29, .009), (.23, .013), (.190, .018)]; s.sombrero = torno('sombrero', pf, paja, 160, onda=.032)
        for v in s.sombrero.data.vertices: x, y, z = v.co; v.co.z -= .034*math.exp(-(x/.045)**2)*float(np.clip((z-.13)/.06, 0, 1))*(1-.5*math.exp(-((y-.10)/.06)**2)); v.co.x *= 1-.10*float(np.clip((z-.10)/.09, 0, 1))*math.exp(-((y+.10)/.07)**2)
        s.cinta = torno('cinta', [(.1790, .010), (.1935, .010), (.1905, .030), (.1790, .064), (.1660, .066)], grano(tela('cinta2', (.05, .32, .045)), 200)); T = Matrix.Translation((0, .012, 1.534)) @ eu(.05).to_4x4(); s.fijos = [(s.sombrero, 'cabeza', T), (s.cinta, 'cabeza', T)]
        s.ojos_nuevos(.070, -.142, 1.452, .046, .60, pi, .060, (.16, .070, .025)); s.cejas_nuevas([(.030, -.200, 1.505), (.062, -.194, 1.520), (.098, -.170, 1.517), (.126, -.142, 1.500)], .0115, pelo); s.manos_nuevas(pm); sonrisa(s, 1.306, .058, .046, liso('labio_c', (.40, .15, .10), .5))

class Persona2(Mejora, Persona):
    def __init__(s, M_, tipo, piel=(.60, .34, .20)):
        super().__init__(M, tipo, piel); s.tipo = tipo; nino = tipo != 'senora'; s.quita('cara', 'orejas', 'cabello', 'mono', 'copete', 'colitas', 'pestanas', 'lazos'); s.cambia(s.boca.o, s.labio.o, s.dien.o)
        peca = [((x*(.075+.030*a), -.178+.022*a, 1.392+dz), .0052, (.42, .17, .07)) for x in (-1, 1) for a, dz in ((0, .004), (.7, .010), (1.3, -.004), (.4, -.014), (1.0, -.020))] if nino else []
        pi = piel2(piel, [((x*.100, -.150, 1.375), .082, (.80, .27, .19)) for x in (-1, 1)]+[((0, -.225, 1.400), .040, (.74, .28, .19)), ((-.19, 0, 1.41), .05, (.70, .28, .19)), ((.19, 0, 1.41), .05, (.70, .28, .19))]+peca); pm = piel2(piel); mej = (.068, .062, .056) if nino else (.060, .058, .050)
        f = [S('cabeza', (0, .0, 1.44), (.182, .180, .185) if nino else (.176, .178, .183)), S('cabeza', (0, -.028, 1.342), (.142, .142, .100) if nino else (.132, .142, .106)), C('cabeza', (0, .02, 1.10), (0, .0, 1.28), .062, .066)]+[S('cabeza', (x*.093, -.115, 1.370), mej) for x in (-1, 1)]+[S('cabeza', (0, -.196, 1.402), (.026, .034, .024) if nino else (.024, .036, .025)), S('cabeza', (0, -.130, 1.262 if nino else 1.258), (.042, .045, .032))]; s.fcara = f
        s.piezas.append(Pieza('cara', f, pi, .035, .006)); s.piezas.append(Pieza('orejas', [S('cabeza', (x*.186, .010, 1.415), (.024, .037, .052)) for x in (-1, 1)], pi, .02, .005))
        c = dict(senora=(.040, .019, .011), nino=(.050, .024, .012), nina=(.058, .026, .012))[tipo]; pelo = grano(liso('pelo3', c, .38, .25), 80, .004, .8, (1, 1, .12)); hx = lambda pts, rs: [C('cabeza', pts[i], pts[i+1], rs[i], rs[i+1]) for i in range(len(pts)-1)]
        if tipo == 'nino':      # copete despeinado hacia un lado
            me = mechones(.02, .05, .0075, 15, 41); s.piezas.append(Pieza('cabello', [S('cabeza', (0, .022, 1.460), (.198, .190, .198))], pelo, .02, .0062, lambda P, q: np.maximum(q-me(P), np.maximum(np.minimum(-P[:, 1]-.045, 1.575-P[:, 2]), 1.385-.10*np.clip(P[:, 1], 0, 1)-P[:, 2]))))
            R = random.Random(4); g = []
            for i in range(11): u = i/10; x0 = .115-.21*u; x1 = x0-.055-.030*R.random(); g += hx([(x0, -.085-.050*math.sin(math.pi*u), 1.618-.05*(2*u-1)**2), ((x0+x1)/2, -.155-.030*math.sin(math.pi*u), 1.622-.075*(2*u-1)**2+.012*R.random()), (x1, -.160-.028*math.sin(math.pi*u), 1.560-.040*(2*u-1)**2-.020*R.random())], (.034, .026, .005))
            for a, b, h in ((.03, .06, .062), (-.03, .07, .050), (.07, .03, .040)): g += hx([(a, b, 1.625), (a*1.2+.012, b+.012, 1.655+h*.5), (a*1.5+.040, b+.004, 1.655+h)], (.030, .018, .004))
            for x in (-1, 1): g += hx([(x*.183, -.040, 1.480), (x*.186, -.062, 1.430), (x*.176, -.066, 1.385)], (.022, .016, .004))
            s.piezas.append(Pieza('copete', g, pelo, .010, .0055, lambda P, q: q-.0022*np.sin(P[:, 0]*210+P[:, 2]*150)))
        else:
            me = mechones(.0, .10 if tipo == 'senora' else .05, .0060, 19, 47, .5); s.piezas.append(Pieza('cabello', [S('cabeza', (0, .020, 1.455), (.198, .191, .198))], pelo, .02, .0062, lambda P, q: np.maximum(q-me(P), np.maximum(np.minimum(-P[:, 1]-.050, 1.565-.9*np.abs(P[:, 0]+(.05 if tipo == 'nina' else .04))**1.3-P[:, 2]), 1.335-P[:, 2]))))
            g = []
            for x in (-1, 1): g += hx([(-.045, -.120, 1.628), (-.045+x*.070, -.168, 1.590), (x*.150-.01, -.130, 1.515), (x*.186, -.070, 1.430)], (.016, .026, .022, .008))+hx([(x*.182, -.055, 1.45), (x*.190, -.075, 1.39), (x*.176, -.088, 1.345)], (.016, .010, .003))
            s.piezas.append(Pieza('fleco', g, pelo, .012, .0055, lambda P, q: q-.0022*np.sin(P[:, 2]*260+np.abs(P[:, 0])*160)))
            if tipo == 'senora':
                def nudo(P, q): d = P-V3(0, .085, 1.665); a = np.arctan2(d[:, 1], d[:, 0]); e = np.arctan2(d[:, 2], np.hypot(d[:, 0], d[:, 1])); return q-.0060*np.sin(5*a+9*e)-.0018*np.sin(26*a+44*e)
                s.piezas += [Pieza('mono', [S('cabeza', (0, .085, 1.665), (.094, .090, .080))], pelo, .02, .0065, nudo), Pieza('liga', [S('cabeza', (0, .070, 1.612), (.075, .072, .020))], liso('liga', (.80, .10, .16), .5), .01, .006), Pieza('flor', [S('cabeza', (.150+.030*math.cos(a), -.070, 1.590+.030*math.sin(a)), (.019, .012, .019)) for a in np.arange(5)*2*math.pi/5+.3], liso('petalo', (.92, .82, .30), .5), .006, .0045), Pieza('flor2', [S('cabeza', (.150, -.080, 1.590), (.015, .012, .015))], liso('centro', (.85, .30, .05), .5), .004, .004)]
            else:      # trenzas con mono de tela
                tr = [];  mo = []
                for x in (-1, 1):
                    for i in range(5): z = 1.405-.050*i; w = .034-.003*i; tr += [S('cabeza', (x*(.222+.012*i)+.013*(-1)**i, .030, z), (w, w*.95, .036)), S('cabeza', (x*(.222+.012*i)-.013*(-1)**i, .024, z-.022), (w, w*.95, .036))]
                    tr.append(C('cabeza', (x*.275, .028, 1.165), (x*.285, .026, 1.110), .022, .010)); tr.append(C('cabeza', (x*.165, .030, 1.44), (x*.220, .030, 1.425), .045, .034))
                    for sg in (-1, 1): mo.append(S('cabeza', (x*.274+sg*.030, .012, 1.178), (.028, .014, .021), eu(0, sg*.4)))
                    mo.append(S('cabeza', (x*.274, .006, 1.178), (.013, .016, .014)))
                s.piezas += [Pieza('trenzas', tr, pelo, .008, .0060, lambda P, q: q-.0018*np.sin(P[:, 2]*330+np.abs(P[:, 0])*230)), Pieza('lazos', mo, liso('lazo', (.80, .10, .16), .5), .006, .005)]
        # ropa
        tor = [C('pecho', (0, .01, .93), (0, .01, 1.09), .140, .142), S('pecho', (0, 0, 1.10), (.195, .125, .105)), S('cadera', (0, -.01, .84), (.165, .15, .13))]; pt = SUP(tor, .05); L_ = ((1, 'D'), (-1, 'I')); ba = s.H1+s.dir*.155; mg = [C('brazo'+l, V3(s.H1[0]*x, *s.H1[1:]), V3(ba[0]*x, *ba[1:]), .078, .080) for x, l in L_]; proy = lambda P: (np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1)-s.H1)@s.dir
        for p in s.piezas:
            n = p.o.name.split('.')[0]
            if n in ('blusa', 'baja', 'pantalon', 'falda', 'delantal'): grano(p.o.data.materials[0], 210, .0015, .6)
            if n == 'brazos': p.o.data.materials[0] = pm
        cp = dict(senora=(.88, .84, .76), nino=(.88, .85, .78), nina=(.90, .86, .78))[tipo]; bor = grano(tela('borde_r', cp), 200)
        s.piezas.append(Pieza('dobladillo', [C('brazo'+l, V3((ba-s.dir*.02)[0]*x, *(ba-s.dir*.02)[1:]), V3((ba+s.dir*.05)[0]*x, *(ba+s.dir*.05)[1:]), .0815, .0815) for x, l in L_], bor, .01, .006, lambda P, q: np.maximum(np.maximum(q, np.abs(proy(P)-.205)-.017), .062-np.linalg.norm(np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1)-s.H1-proy(P)[:, None]*s.dir, axis=1))))
        cu = [S('pecho', (x*.052, -.088, 1.172), (.054, .040, .020), eu(-.62, x*.42, x*.38)) for x in (-1, 1)]+[S('pecho', (0, .008, 1.188), (.100, .096, .024))]; s.piezas.append(Pieza('cuello_r', cu, bor, .008, .0050, lambda P, q: np.maximum(q, .062-np.hypot(P[:, 0], P[:, 1]-.012))))
        if tipo != 'nina': s.piezas.append(Pieza('botones', [S('pecho', (0, -.130-.012*math.sin((1.12-z)*9), z), (.0105, .008, .0105)) for z in ((1.09, 1.02, .95) if tipo == 'nino' else (1.09,))], liso('boton2', (.92, .88, .78), .3, .5), .004, .0035))
        if tipo == 'nino': s.piezas.append(Pieza('cinturon', [C('cadera', (0, -.004, .848), (0, -.004, .872), .150, .150)], liso('cinto', (.13, .055, .022), .45), .01, .006, lambda P, q: np.maximum(pt(P)-.012, np.abs(P[:, 2]-.852)-.016)))
        pelC = pelo; s.ojos_nuevos(.070, -.140, 1.448, .053 if nino else .049, .66, pi, .058 if not nino else .048, (.17, .075, .028) if tipo != 'nina' else (.15, .085, .030), 4 if tipo == 'senora' else (3 if tipo == 'nina' else 0))
        s.cejas_nuevas([(.036, -.186, 1.524), (.062, -.180, 1.535), (.095, -.160, 1.533), (.120, -.136, 1.518)], .0075 if tipo == 'nino' else .0058, pelo); s.manos_nuevas(pm); sonrisa(s, 1.318, .056, .042, liso('labio2', (.62, .10, .10), .35) if tipo == 'senora' else liso('labio3', (.50, .19, .14), .5))

# ---------- animales ----------
class Gallina2(Gallina):
    """Gallina con plumas de verdad: cuello, pecho, alas por capas y cola en abanico."""
    ALA = {1: (.088, -.055, .262), -1: (-.088, -.055, .262)}
    def __init__(s, M_=None, col=(.50, .15, .03), sem=1):
        super().__init__(M, col)
        for p in s.piezas: bpy.data.objects.remove(p.o)
        for o in s.ojos:
            for q in (o.b, o.i, o.p, o.l, o.a, o.c): bpy.data.objects.remove(q)
        c = np.array(col); osc = tuple(c*.45); cla = tuple(np.clip(c*1.45+.03, 0, 1)); pun = tuple(np.clip(c*1.9+.07, 0, .9)); fo = liso('fondo_p', tuple(c*.6), .8); cr = grano(liso('cresta2', (.70, .025, .025), .40, .2), 120, .003, .6); na = liso('pico2', (.88, .46, .06), .35, .3); pat = grano(liso('pata2', (.86, .46, .07), .5), 140, .003, .8, (1, 1, 2.5))
        cu = [S('cuerpo', (0, .015, .218), (.106, .145, .104)), S('cuerpo', (0, -.055, .215), (.088, .085, .090)), C('cuerpo', (0, .11, .245), (0, .180, .315), .070, .036), C('cabeza', (0, -.075, .270), (0, -.125, .385), .064, .043), S('cabeza', (0, -.130, .408), (.049, .053, .048))]; mus = [S('cuerpo', (x*.050, .010, .140), (.040, .048, .048)) for x in (-1, 1)]
        s.b = Pieza('gallina', cu+mus, fo, .045, .0065, None, .03); mp = m_pluma('pluma1', osc, cla, pun); mo = m_pluma('pluma2', tuple(c*.22), tuple(c*.75), tuple(c*1.2)); mc = m_pluma('pluma3', tuple(c*.9), tuple(np.clip(c*1.8+.05, 0, .95)), tuple(np.clip(c*2.3+.10, 0, .95)))
        cab = lambda P: (P[:, 2] > .372) & (P[:, 1] > -.172); cue = lambda P: (P[:, 2] > .285) & (P[:, 2] <= .385) & (P[:, 1] < .02); cpo = lambda P: ~((P[:, 2] > .285) & (P[:, 1] < .02)) & (P[:, 2] > .098)
        atras = lambda p: (0, 1.0, -.55-1.2*max(-p[1], 0)*4); s.lam = [cubre(s.b, mp, [(cpo, 420, .050, .0165, .16, atras)], sem), cubre(s.b, mc, [(cue, 210, .046, .0088, .10, lambda p: (0, .35, -1)), (cab, 230, .017, .0052, .12, lambda p: (0, .8, -.6))], sem+1)]
        al = []; R = random.Random(sem)      # alas: primarias, secundarias y coberteras
        for x in (-1, 1):
            h = f'ala{x}'; n = (x, -.05, .22)
            for i in range(7): u = i/6; a = np.array([x*(.106+.004*u), -.010+.055*u, .275-.040*u]); d = np.array([x*.012, .175-.012*i, -.020-.105*u]); v = np.linspace(0, 1, 9)[:, None]; al.append(pluma_larga(a+v*d+np.array([-x*.022, 0, 0])*v**2, n, .0165, h, .10+.12*(i % 3)))
            for i in range(8): u = i/7; a = np.array([x*(.113+.003*math.sin(3*u)), -.045+.050*u, .285-.090*u+.02*math.sin(3*u)]); d = np.array([x*.010, .115, -.030-.035*u]); v = np.linspace(0, 1, 8)[:, None]; al.append(pluma_larga(a+v*d+np.array([-x*.012, 0, 0])*v**2, n, .0170, h, .45+.15*(i % 3)))
            for j in range(3):
                for i in range(6-j): u = (i+.5*j)/5; a = np.array([x*(.119-.002*j), -.070+.030*j+.012*math.sin(3*u), .290-.105*u]); d = np.array([x*.004, .058, -.020]); v = np.linspace(0, 1, 6)[:, None]; al.append(pluma_larga(a+v*d+np.array([-x*.008, 0, 0])*v**2, n, .0155, h, R.uniform(.5, 1)))
        s.fal = Pieza('ala_f', [S(f'ala{x}', (x*.098, .020, .238), (.018, .080, .056), eu(.25)) for x in (-1, 1)], fo, .02, .007); s.al = junta(al, s.fal.hu, mp); co = []
        for j, (n_, L, w) in enumerate(((9, .165, .0215), (7, .125, .0215), (5, .085, .0195))):
            for i in range(n_): u = 2*i/(n_-1)-1; v = np.linspace(0, 1, 10)[:, None]; a = np.array([.026*u, .165-.010*j, .300-.010*abs(u)-.004*j]); d = np.array([.052*u, .40-.10*abs(u), 1.0-.42*abs(u)]); d /= np.linalg.norm(d); co.append(pluma_larga(a+v*d*L*(1-.10*abs(u))+v**2*np.array([.030*u, .055, -.018]), np.array([.85*np.sign(u+1e-6)*abs(u)**.5+.0, .70, -.25]) if abs(u) > .05 else (.35, .8, -.3), w, 'cuerpo', (.05 if j == 0 else .35)+.12*(i % 3)))
        s.co = junta(co, ['cuerpo'], mo)
        s.dem = [Pieza('cresta', [S('cabeza', (0, -.168+.021*k, .458+(.004, .015, .017, .010, .0)[k]), (.0085, .0130, (.015, .021, .023, .019, .013)[k])) for k in range(5)]+[S('cabeza', (0, -.135, .448), (.0085, .046, .012))], cr, .006, .0036), Pieza('barbas', [S('cabeza', (x*.012, -.170, .350), (.0095, .0130, .024)) for x in (-1, 1)]+[S('cabeza', (x*.030, -.152, .398), (.021, .026, .022)) for x in (-1, 1)], cr, .006, .0036),
                 Pieza('pico', [C('cabeza', (0, -.172, .406), (0, -.205, .398), .0165, .0085), C('cabeza', (0, -.205, .398), (0, -.218, .386), .0085, .003)], na, .004, .003), Pieza('pico_b', [C('pico_b', (0, -.170, .391), (0, -.203, .386), .0110, .0035)], liso('pico3', (.70, .34, .05), .4), .004, .003),
                 Pieza('patas', [g for x in (-1, 1) for g in ([C(f'pata{x}', (x*.045, .010, .118), (x*.045, .014, .018), .0105, .0088), C(f'pata{x}', (x*.045, .016, .012), (x*.045, .048, .007), .0075, .004)]+[C(f'pata{x}', (x*.045, .012, .013), (x*.045+dx, -.052+.010*(dx != 0), .0075), .0092, .0062) for dx in (-.032, 0, .032)])], pat, .006, .0042), Pieza('unas_g', [C(f'pata{x}', (x*.045+dx, -.052+.010*(dx != 0), .0075), (x*.045+dx*1.25, -.066+.010*(dx != 0), .004), .0052, .0015) for x in (-1, 1) for dx in (-.032, 0, .032)], M['cuerno'], .002, .0026)]
        pp = liso('parpado_g', (.66, .16, .07), .5); s.ojos = [Ojo2((x*.0425, -.150, .420), .0175, dict(M, iris=M['pupila'], parpado=pp), x*1.02, .74, .075, (.42, .17, .02)) for x in (-1, 1)]
    def posar(s, raiz, t, pica=0., gira=0., ala=0., abre=0., paso=(0, 0), ladea=0., cierra=None, mira=(0, 0), cabeza=0.):
        """pica 0..1 agacha y picotea; ala 0..1 abre las alas; abre: pico; paso: giro de cada pata; cabeza: estira el cuello"""
        H = {'cuerpo': raiz @ en_eje((0, .02, .15), eu(.75*pica))}; H['cabeza'] = H['cuerpo'] @ en_eje((0, -.06, .26), eu(.95*pica, ladea, gira)) @ Matrix.Translation((0, -.010*cabeza, .018*cabeza)); H['pico_b'] = H['cabeza'] @ en_eje((0, -.165, .395), eu(-.0+.42*abre))
        for x, g in zip((1, -1), paso): H[f'pata{x}'] = raiz @ en_eje((x*.045, .01, .13), eu(g))
        for x in (-1, 1): H[f'ala{x}'] = H['cuerpo'] @ en_eje(s.ALA[x], eu(0, -x*(1.15*ala), 0) @ eu(0, 0, x*.30*ala))
        for p in [s.b, s.fal, s.al, s.co]+s.lam+s.dem: p.posar(H)
        c = cierra if cierra is not None else parp(t % 2.7, 1.3)
        for o in s.ojos: o.posar(H['cabeza'], mira, c, .1)
        return H

class Perro2(Perro):
    def __init__(s, M_=None):
        super().__init__(M); b = s.piezas[0]; cl_ = (.90, .82, .68); m = m_pluma('pelaje', (.40, .20, .065), (.66, .38, .15), (.78, .50, .24)); m2 = m_pluma('pelaje2', (.70, .60, .46), (.92, .86, .74), (.95, .90, .80)); mo = m_pluma('pelaje3', (.13, .055, .018), (.27, .125, .045), (.34, .17, .07))
        P1 = np.array([0, -.50, .53]); P2 = np.array([0, -.26, .30]); blanco = lambda P: (np.linalg.norm(P-P1, axis=1) < .125) | (np.linalg.norm(P-P2, axis=1) < .135) | (P[:, 2] < .085); car = lambda P: P[:, 1] < -.36; ojo = lambda P: np.min([np.linalg.norm(P-V3(x*.058, -.440, .665), axis=1) for x in (-1, 1)], 0) < .040; nar = lambda P: np.linalg.norm(P-V3(0, -.565, .592), axis=1) < .030
        fl = lambda p: (p[0]*.6, .9, -.7 if p[1] > -.30 else -.15+(p[2]-.6)*2)
        s.lam = [cubre(b, m, [(lambda P: ~blanco(P) & ~car(P) & (P[:, 2] > .05), 1500, .036, .0060, .17, fl), (lambda P: ~blanco(P) & car(P) & ~ojo(P) & ~nar(P), 420, .020, .0042, .12, fl)], 3), cubre(b, m2, [(lambda P: blanco(P) & ~car(P) & (P[:, 2] > .03), 520, .036, .0060, .20, fl), (lambda P: blanco(P) & car(P) & ~ojo(P) & ~nar(P), 420, .016, .0040, .10, fl)], 4),
                 cubre(s.piezas[1], m, [(lambda P: P[:, 2] > .43, 260, .052, .0060, .28, lambda p: (0, .25, 1))], 5), cubre(s.piezas[2], mo, [(lambda P: P[:, 2] > 0, 420, .034, .0058, .10, lambda p: (0, .05, -1))], 6)]
        bpy.data.objects.remove(s.nariz); s.nariz = bolita('nariz', (.034, .026, .024), M['pupila'], 4)
        for o in s.ojos:
            for q in (o.b, o.i, o.p, o.l, o.a, o.c): bpy.data.objects.remove(q)
        pp = liso('parpado_d', (.40, .21, .08), .6); s.ojos = [Ojo2((x*.058, -.428, .665), .038, dict(M, iris=M['pupila'], parpado=pp), x*.2, .76, .07, (.13, .055, .018)) for x in (-1, 1)]
        s.piezas.append(Pieza('placa', [S('cabeza', (0, -.345, .418), (.020, .008, .022))], liso('placa', (.90, .62, .12), .25), .004, .004)); s.piezas.append(Pieza('cejas_d', [C('cabeza', (x*.040, -.438, .718), (x*.078, -.418, .716), .0085, .006) for x in (-1, 1)], liso('ceja_d', (.20, .09, .03), .7), .004, .004))
        s.piezas.append(Pieza('boca_d', [C('cabeza', (x*.004, -.552, .555), (x*.030, -.532, .540), .0045, .0045) for x in (-1, 1)]+[C('cabeza', (x*.030, -.532, .540), (x*.058, -.478, .552), .0045, .003) for x in (-1, 1)], M['oscuro'], .003, .0028)); n = len(s.piezas); s.piezas += s.lam

def actuar(p, *a, manos=None, abre=None, **k):      # la mano que cuelga va abierta y relajada
    if abre is None: abre = tuple(.72 if (manos is None or manos[i] is None) else 0. for i in (0, 1))
    return _c.actuar(p, *a, manos=manos, abre=abre, **k)
Campesino, Persona, Gallina, Perro = Campesino2, Persona2, Gallina2, Perro2
