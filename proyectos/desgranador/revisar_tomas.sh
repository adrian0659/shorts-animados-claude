#!/bin/bash
# fotos de revision:  bash revisar_tomas.sh salida.png "toma:.1,.5,.9 toma2:.5"
mkdir -p salida/fotos; rm -f salida/fotos/*.png
echo $2 | tr ' ' '\n' | xargs -P 3 -I{} bash -c 'x={}; timeout 250 python3 -W ignore escenas.py ${x%%:*} --foto ${x##*:} --muestras 5 --escala 35 2>&1 | grep -E "rror|File .*(escenas|comun|personajes|piezas)|line [0-9]+" | sed "s/^/${x%%:*} /"'
python3 - "$1" <<'P'
import sys,glob
from PIL import Image,ImageDraw
f=sorted(glob.glob('salida/fotos/*.png')); n=min(len(f),6); h=-(-len(f)//n); o=Image.new('RGB',(n*330,h*587))
for i,x in enumerate(f): im=Image.open(x).convert('RGB').resize((330,587)); ImageDraw.Draw(im).text((8,8),x.split('/')[-1],fill='red'); o.paste(im,(i%n*330,i//n*587))
o.save(sys.argv[1])
P
