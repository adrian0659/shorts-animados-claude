"""Junta cuadros en una hoja para revisarlos.  python3 hoja.py salida.png a.png b.png ..."""
import sys; from PIL import Image
I = [Image.open(x).convert('RGB') for x in sys.argv[2:]]; w, h = I[0].size; s = Image.new('RGB', (w*len(I), h)); [s.paste(a, (i*w, 0)) for i, a in enumerate(I)]; s.save(sys.argv[1])
