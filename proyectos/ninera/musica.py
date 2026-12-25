"""Musica original de telenovela (pizzicato, bajo, cuerdas) y golpes en los cortes. Uso: musica.py salida.wav dur corte1 corte2 ..."""
import sys, numpy as np, wave
SR=48000; out=sys.argv[1]; D=float(sys.argv[2]); cuts=[float(x) for x in sys.argv[3:]]
N=int(D*SR); L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(7)
f=lambda m:440*2**((m-69)/12)
def add(t,s,g,pan=0.):
    i=int(t*SR)
    if i>=N: return
    s=s[:N-i]; L[i:i+len(s)]+=s*g*(1-pan)**.5; R[i:i+len(s)]+=s*g*(1+pan)**.5
def pluck(m,d=.7):
    t=np.arange(int(d*SR))/SR
    return sum(np.sin(2*np.pi*f(m)*k*t)*np.exp(-t*(5+3.5*k))/k**1.2 for k in range(1,8))*np.minimum(1,t/.003)
def strings(m,d):
    t=np.arange(int(d*SR))/SR; s=0
    for det in(-.07,0,.06):
        ph=2*np.pi*f(m+det)*t+.15*np.sin(2*np.pi*5.2*t+det*30)
        s=s+sum(np.sin(k*ph)/k**1.8 for k in range(1,9))
    return s/3*np.minimum(1,t/.5)*np.minimum(1,(d-t)/.5)
def boom():
    t=np.arange(int(1.6*SR))/SR
    return np.sin(2*np.pi*(45*t+9*(1-np.exp(-t*9))))*np.exp(-t*3)
beat=60/96; bar=4*beat
ch=[(45,(57,60,64)),(41,(57,60,65)),(38,(57,62,65)),(40,(56,59,64))]
t=0;b=0
while t<D-1:
    r,c=ch[b%4]; pat=[c[0],c[1],c[2],c[1]+12,c[2],c[1],c[0]+12,c[1]]
    for i,m in enumerate(pat):
        add(t+i*beat/2+rng.normal(0,.004),pluck(m),.10*(1.2 if i%4==0 else .85),(-.4,.4)[i%2])
    add(t,pluck(r,1.2),.22); add(t+2*beat,pluck(r,1.2),.16)
    for j,m in enumerate(c): add(t,strings(m,bar+.4),.035,(-.5,0,.5)[j])
    t+=bar;b+=1
for c in cuts:
    add(c,boom(),.5)
    for j,m in enumerate((45,52,57,60,63)): add(c,strings(m,2.2)*np.exp(-np.arange(int(2.2*SR))/SR*1.3),.09,(j-2)*.25)
fade=np.ones(N); k=int(.6*SR); fade[-k:]=np.linspace(1,0,k)
x=np.stack([L,R],1)*fade[:,None]; x=x/np.abs(x).max()*.7
w=wave.open(out,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype('<i2').tobytes())
