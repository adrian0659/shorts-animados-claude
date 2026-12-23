"""Mide todos los cuadros sin renderizar: manos unidas, brazos fuera del cuerpo, munecas sin quebrar y sin tirones."""
import sys, os; os.chdir(os.path.dirname(os.path.abspath(__file__))); t = open('prueba.py').read(); i = t.index("sal = f\"{AQUI}")
t = t[:i].replace('__file__', repr(os.path.abspath('prueba.py')))
exec(t); PT = {'D': [], 'I': []}; R = {k: [] for k in ('D', 'I')}
for f in range(N):
    estado(f)
    for l, (a, c_, m, Hp, an) in camp.brazos.items():
        inv = Hp.inverted(); pts = [inv @ c_.lerp(m, u) for u in np.linspace(0, 1, 7)]      # del codo a la muneca
        d = min(math.hypot(p.x/.175, (p.y-.005)/.150) if .72 < p.z < 1.2 else 9 for p in pts); PT[l].append(min(range(7), key=lambda i: math.hypot(pts[i].x/.175, (pts[i].y-.005)/.150) if .72 < pts[i].z < 1.2 else 9)); R[l].append((d, math.degrees(an), a.copy(), c_.copy(), m.copy()))
for l, nom in (('D', 'izquierdo'), ('I', 'derecho')):
    q = R[l]; mal = [(round(k/FPS, 2), round(x[0], 2), PT[l][k]) for k, x in enumerate(q) if x[0] < 1.10]; mu = [(round(k/FPS, 2), round(x[1])) for k, x in enumerate(q) if x[1] > 62]
    print('BRAZO', nom, '| entra al cuerpo:', mal[::3] or 'no', '| muneca quebrada:', mu[::3] or 'no')
    for i_, n_ in ((3, 'codo'), (4, 'muneca')): v = [(q[k][i_]-q[k-1][i_]) for k in range(1, N)]; ac = [(round((k+1)/FPS, 2), round((v[k]-v[k-1]).length, 3)) for k in range(1, len(v)) if (v[k]-v[k-1]).length > .03]; print('  ', n_, 'paso max', round(max(x.length for x in v), 3), 'tirones', ac or 'no')
print('alcance max', max(max(a[1], a[2] if a[0] < 4.25 else 0) for a in AL))
