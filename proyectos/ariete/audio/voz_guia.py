"""Voz provisional (Piper, gratis), un WAV por escena. python3 voz_guia.py modelo.onnx [length_scale]"""
import re, sys, wave
from piper import PiperVoice, SynthesisConfig
g = open('../guion.md').read().split('## Voz')[1].split('## Escenas')[0]
fr = [re.sub(r'^\d+\. ', '', l) for l in g.strip().splitlines() if re.match(r'\d+\. ', l)]
v = PiperVoice.load(sys.argv[1]); c = SynthesisConfig(length_scale=float(sys.argv[2]) if len(sys.argv) > 2 else 1.); t = 0
for i, f in enumerate(fr, 1):
    with wave.open(f'{sys.argv[3] if len(sys.argv)>3 else "guia"}{i}.wav', 'wb') as w: v.synthesize_wav(f, w, syn_config=c)
    w = wave.open(f'{sys.argv[3] if len(sys.argv)>3 else "guia"}{i}.wav'); d = w.getnframes()/w.getframerate(); t += d; print(i, round(d, 2), end=' | ')
print('total', round(t, 1))
