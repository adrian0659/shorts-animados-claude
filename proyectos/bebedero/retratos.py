"""Retratos de los personajes para comparar.  python3 retratos.py v1|v2 quien salida.png [muestras escala]"""
import sys, os; AQ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQ, AQ+'/..', AQ+'/../biogas']
import comun; from comun import *
if sys.argv[1] == 'v2': from personajes2 import *
Q = sys.argv[2]; piso = caja((0, 3, -.05), (14, 14, .1), m_liso('fon', (.16, .30, .10), (.20, .36, .12), 5, .9), bis=.01); T = 0.
cad = {}
if Q in ('campesino', 'cuerpo'): p = Campesino(M)
elif Q in ('senora', 'nino', 'nina'): p = Persona(M, Q)
elif Q == 'gallina': p = Gallina(M)
elif Q == 'perro': p = Perro(M)
elif Q == 'parpado': p = Campesino(M)
if Q in ('gallina', 'perro'): p.posar(Matrix.Rotation(.75, 4, 'Z'), .3); camara(0, 0, .28 if Q == 'gallina' else .42, .66 if Q == 'gallina' else 1.05, 0, 6, 8)
elif Q == 'cuerpo': actuar(p, 0, 0, sonrie=.8, cejas=.5); camara(0, 0, .92, 2.15, 0, 4, 8)
else: actuar(p, 0, 0, cabeza=(0, 0, .28), sonrie=.8, cejas=.5, mira=(.1, 0), cierra=1. if Q == 'parpado' else 0., manos=[((.34, -.34, 1.12), (0, 0, 1)), None]); camara(0.04, 0, 1.36, .98, 0, 3, 8)
preparar(int((sys.argv+[24])[4]) if len(sys.argv) > 4 else 24, int(sys.argv[5]) if len(sys.argv) > 5 else 60); sc.render.resolution_y = 1350
bpy.context.view_layer.update(); sc.render.filepath = os.path.abspath(sys.argv[3]); bpy.ops.render.render(write_still=True)
