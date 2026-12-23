"""Hoja de personajes: revisa vaca y campesino de cerca."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
from personajes3d import *
import time; t0 = time.time(); sc = bpy.context.scene
M = m_comunes(); M['pasto'] = m_liso('pasto', (.07, .17, .022), (.19, .30, .05), 3, .7)
v = Vaca(M); print('vaca', time.time()-t0); c = Campesino(M); print('camp', time.time()-t0)
v.posar(Matrix.Translation((1.0, .3, 0)) @ Matrix.Rotation(.62, 4, 'Z'), .3, mastica=1., cabeza=(0, 0, -.35))
c.posar((-.55, 0, .74), .25, (0, 0, 0), (0, 0, 0), [(-.40, 0, 0), (-.70, 0, 0)], [((-.18, -.32, .86), (0, 0, 1)), ((-.72, -.33, .95), (0, 0, 1))], sonrie=.6)
m = Malla(); m.mas([(-9, -9, 0), (9, -9, 0), (-9, 9, 0), (9, 9, 0)], rejilla(2, 2)[:, ::-1], np.zeros((4, 3))); poner('p', m.a_mesh('p', M['pasto']))
cielo(); cd = bpy.data.cameras.new('c'); cam = poner('c', cd); sc.camera = cam; cd.lens = 55
def ver(d, mira, n, rx=900, ry=900): mira = Vector(mira); cam.location = Vector(d); cam.rotation_euler = (mira-cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_x, sc.render.resolution_y = rx, ry; sc.render.filepath = sys.argv[1]+f'/{n}.png'; bpy.ops.render.render(write_still=True)
sc.render.engine = 'CYCLES'; k = sc.cycles; k.samples = 16; k.use_denoising = True; k.max_bounces = 3; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = .3
ver((0.2, -5.2, 1.5), (.25, 0, .85), 'h1', 1200, 900); ver((-.35, -1.7, 1.5), (-.55, 0, 1.35), 'h2'); ver((1.3, -3.0, 1.6), (1.4, -.5, 1.3), 'h3'); print('fin', time.time()-t0)
