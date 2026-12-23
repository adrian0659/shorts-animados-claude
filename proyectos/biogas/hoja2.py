"""Hoja de personajes nuevos."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from personajes3d import *
sc = bpy.context.scene; M = m_comunes(); M['pasto'] = m_liso('pasto', (.07, .17, .022), (.19, .30, .05), 3, .7)
def quieto(p, x, y, giro, esc=1., cab=1., manos=None, **k):
    ra = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(giro, 4, 'Z') @ Matrix.Scale(esc, 4); p.posar((0, 0, .735), 0, (0, 0, 0), (0, 0, 0), [(.12, 0, 0), (-.12, 0, 0)], manos or [((.27, -.06, .57), (0, -1, .1)), ((-.27, -.06, .57), (0, -1, .1))], raiz=ra, cabezon=cab, **k)
se = Persona(M, 'senora'); no = Persona(M, 'nino'); na = Persona(M, 'nina'); pe = Perro(M); ga = Gallina(M)
quieto(se, -.75, 0, .1, sonrie=.6, cejas=.6); quieto(no, -.05, -.1, 0, .66, 1.28, sonrie=.8, cejas=.8); quieto(na, .45, -.1, -.1, .60, 1.30, sonrie=.8, cejas=.8); pe.posar(Matrix.Translation((1.0, -.1, 0)) @ Matrix.Rotation(-.55, 4, 'Z'), .3, (0, .15, .3)); ga.posar(Matrix.Translation((1.45, -.3, 0)) @ Matrix.Rotation(-.8, 4, 'Z'), 0)
m = Malla(); m.mas([(-9, -9, 0), (9, -9, 0), (-9, 9, 0), (9, 9, 0)], rejilla(2, 2)[:, ::-1], np.zeros((4, 3))); poner('p', m.a_mesh('p', M['pasto']))
cielo(); cd = bpy.data.cameras.new('c'); cam = poner('c', cd); sc.camera = cam; cd.lens = 60
sc.render.engine = 'CYCLES'; k = sc.cycles; k.samples = 12; k.use_denoising = True; k.max_bounces = 3; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = .3
mi = Vector((.35, 0, .82)); cam.location = (.35, -4.9, 1.35); cam.rotation_euler = (mi-cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_x, sc.render.resolution_y = 1700, 1150; sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
