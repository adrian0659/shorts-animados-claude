"""Tiempo de cada palabra de la voz (Whisper) -> palabras.json. Correr dentro de audio/."""
import json,wave,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small',compute_type='int8',cpu_threads=2); R={}
for i in range(1,9):
    w=wave.open(f'guia{i}.wav');r=w.getframerate();x=np.frombuffer(w.readframes(10**9),np.int16).astype('float32')/32768
    y=np.interp(np.arange(0,len(x)/r,1/16000),np.arange(len(x))/r,x).astype('float32')
    s,_=m.transcribe(y,language='es',word_timestamps=True,beam_size=1);R[i]=[(z.word.strip(),round(z.start,2),round(z.end,2)) for q in s for z in q.words];print(i,' '.join(z[0] for z in R[i]))
json.dump(R,open('palabras.json','w'),ensure_ascii=False)
