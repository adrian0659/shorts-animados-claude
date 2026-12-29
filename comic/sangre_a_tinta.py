"""Pasa a tinta oscura la sangre rojo-naranja que sin_sangre.py no cubre (340° a 16°). Uso: sangre_a_tinta.py pagina.jpg ...  (crea la copia con una s al final del nombre)"""
import sys, numpy as np
from PIL import Image
def f(src,dst,h1=17,smin=.62):
    im=Image.open(src).convert('RGB'); a=np.asarray(im.convert('HSV')).astype('f4')/255
    h,s,v=a[...,0],a[...,1],a[...,2]; hc=np.where(h>.5,h-1,h)*360
    r=np.clip((hc+28)/6,0,1)*np.clip((h1-hc)/3,0,1)*np.clip((s-smin)/.1,0,1)*np.clip((v-.12)/.08,0,1)
    x=np.asarray(im).astype('f4'); y=(x@np.array([.3,.45,.25],'f4'))[...,None]*np.array([.5,.48,.66],'f4')
    Image.fromarray((x*(1-r[...,None])+y*r[...,None]).clip(0,255).astype('u1')).save(dst,quality=95)
for r in sys.argv[1:]:
    f(r, r[:-4]+'s.jpg')
