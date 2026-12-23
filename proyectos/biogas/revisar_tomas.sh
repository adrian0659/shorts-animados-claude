#!/bin/bash
# fotos de revision:  bash revisar_tomas.sh salida.png "toma:.1,.5,.9 toma2:.5"
rm -f salida/fotos/[a-h][0-9]_*.png salida/fotos/[def]_*.png
echo $2 | tr ' ' '\n' | xargs -P 3 -I{} bash -c 'x={}; timeout 250 python3 -W ignore escenas.py ${x%%:*} --foto ${x##*:} --muestras 5 --escala 40 2>&1 | grep -E "rror|File .*(escenas|comun|personajes)|line [0-9]+" | sed "s/^/${x%%:*} /"'
python3 - "$1" <<'P'
import sys,glob
from PIL import Image,ImageDraw
f=sorted(glob.glob('salida/fotos/[a-h]*.png')); n=min(len(f),5); h=-(-len(f)//n); o=Image.new('RGB',(n*380,h*676))
for i,x in enumerate(f): im=Image.open(x).convert('RGB').resize((380,676)); ImageDraw.Draw(im).text((8,8),x.split('/')[-1],fill='red'); o.paste(im,(i%n*380,i//n*676))
o.save(sys.argv[1])
P
