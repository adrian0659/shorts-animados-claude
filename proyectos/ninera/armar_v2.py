"""Version 2, contada por Renata. Uso: python3 armar_v2.py -> salida/la_ninera_v2.mp4"""
import json,subprocess as sp,re,os,tempfile
from concurrent.futures import ThreadPoolExecutor
os.makedirs('salida/seg',exist_ok=True)
def run(a):
    r=sp.run(a,capture_output=True,text=True)
    if r.returncode: raise SystemExit(' '.join(a)[:300]+'\n'+r.stderr[-900:])
    return r
W=json.load(open('tiempos.json')); D,R,L,N='D','R','L','N'
# tomas: (fuente, entrada, salida, duracion final, usa su audio)
T=[('01',3.75,5.35,1.70,0),('02',0,1.35,2.10,0),('02',1.35,10.0,8.65,1),
('01',4.9,5.95,1.75,0),('03',8.65,10.0,2.55,0),('03',0,8.65,8.65,1),
('04',1.9,5.5,3.75,0),('04',6.25,9.75,3.5,1),
('05',0,1.68,2.80,0),('05',1.74,2.55,2.15,0),('05',2.55,10.0,7.45,1),
('06',0.9,3.67,2.77,1),('contrato',0,0,5.75,0),('derrotado',0,0,4.45,0),('fin',0,0,3.9,0)]
st=[sum(x[3] for x in T[:i]) for i in range(len(T)+1)]; TOT=st[-1]
# narracion: (toma donde empieza, retraso, entrada, salida, frases)
NA=[(0,.1,0,3.45,['A las tres','de la mañana,','caché a mi esposo','con la niñera.'],[.07,.6,1.52,2.4]),
(3,.1,4.5,8.6,['No le grité.','Escondí el monitor','del bebé, para escuchar','sus planes.'],[4.63,5.68,6.56,7.88]),
(6,.1,9.45,13.05,['Querían robarme','todo mi dinero…','y escaparse juntos.'],[9.58,10.52,11.6]),
(8,.05,13.7,18.6,['Al día siguiente,','en el hotel,','él abrió la maleta','donde creía','que estaba mi dinero.'],[13.76,14.77,15.68,16.56,17.2]),
(12,.05,18.8,24.35,['¿Jefa? Sí.','A la niñera','la contraté yo,','para saber si mi esposo','me era fiel.'],[18.88,20.4,20.96,22.03,23.04]),
(13,.1,24.35,28.55,['Se quedó sin esposa,','sin amante…','y sin un solo peso.'],[24.45,25.87,26.72]),
(14,.1,28.6,30.8,['Y tú…','¿lo hubieras perdonado?'],[28.72,29.68])]
G=[('02',D,'¡Mi amor! El bebé estaba llorando.',0),('02',R,'Qué raro. El bebé está con mi mamá.',6),
('03',D,'Ya tengo los boletos. Tú, yo y toda la lana de mi esposa.',0),('03',L,'¿Y ella no sospecha?',13),('03',D,'Firmó sin leer.',17),
('04',R,'Ya cayó. Haz lo que acordamos.',3),('05',D,'¿Pañales? ¿Dónde está mi dinero?',0),('05',R,'Donde siempre estuvo. A mi nombre.',5),
('06',L,'Perdón, jefa. Se tardó en caer.',0)]
run(['ffmpeg','-v','error','-y','-ss','9.85','-i','clips/02.mp4','-frames:v','1','salida/seg/fin.png'])
def lufs(p): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',run(['ffmpeg','-hide_banner','-i',p,'-af','ebur128','-vn','-f','null','-']).stderr)[-1])
gn=-15.5-lufs('narracion_renata.flac'); gc={c:-16-lufs(f'clips/{c}.mp4') for c in('02','03','04','05','06')}
def seg(i):
    s,a,b,d,au=T[i]; o=f'salida/seg/{i:02d}.mkv'; nf=round((st[i]+d)*24)-round(st[i]*24)
    if os.path.exists(o) and '--reusar' in sp.sys.argv: return
    enc=['-frames:v',str(nf),'-an','-c:v','libx264','-crf','14','-preset','veryfast','-pix_fmt','yuv420p',o]
    if s in('contrato','derrotado','fin'):
        p='salida/seg/fin.png' if s=='fin' else f'imagenes/{s}.png'
        z={'contrato':'1.02+0.14*on/%d','derrotado':'1.18-0.15*on/%d','fin':'1.0+0.12*on/%d'}[s]%nf
        y='(ih-ih/zoom)*0.35' if s!='derrotado' else '(ih-ih/zoom)*0.5'
        run(['ffmpeg','-v','error','-y','-i',p,'-vf',f"scale=2160:3840:force_original_aspect_ratio=increase:flags=lanczos,crop=2160:3840,zoompan=z='{z}':x='(iw-iw/zoom)/2':y='{y}':d={nf}:s=1080x1920:fps=24"]+enc)
    else:
        k=d/(b-a); slow=f'setpts={k:.5f}*(PTS-STARTPTS),minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1:scd=none,' if k>1.08 else f'setpts={k:.5f}*(PTS-STARTPTS),fps=24,'
        run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',f'{b-a}','-i',f'clips/{s}.mp4','-vf',slow+'tpad=stop_mode=clone:stop_duration=1,scale=1080:1920:flags=lanczos,setsar=1']+enc)
with ThreadPoolExecutor(3) as ex: list(ex.map(seg,range(len(T))))
# Unir con el filtro concat: el demuxer concat alarga cada toma y atrasa la imagen respecto a la voz
M='salida/seg/todo.mp4'
run(['ffmpeg','-v','error','-y']+[y for i in range(len(T)) for y in('-i',f'salida/seg/{i:02d}.mkv')]+['-filter_complex',''.join(f'[{i}:v]setpts=N/24/TB[s{i}];' for i in range(len(T)))+''.join(f'[s{i}]' for i in range(len(T)))+f'concat=n={len(T)}:v=1:a=0,fps=24[v]','-map','[v]','-c:v','libx264','-crf','14','-preset','ultrafast','-pix_fmt','yuv420p',M]) if '--sin-musica' not in sp.sys.argv else None
ts=lambda t:f'{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}'
ev=[]; pop='{\\fad(50,0)\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}'
line=lambda a,b,s,x,l=0:ev.append(f'Dialogue: {l},{ts(a)},{ts(b)},{s},,0,0,0,,{x}')
for k,dl,a,b,fr,t0 in NA:
    z=st[k]+dl-a
    for j,x in enumerate(fr): line(z+t0[j],z+(t0[j+1] if j+1<len(fr) else b),N,pop+x)
for c,p,txt,k in G:
    i=next(i for i,x in enumerate(T) if x[0]==c and x[4]); z=st[i]-T[i][1]
    ws=txt.split(); tm=W[str(int(c))][k:k+len(ws)]; ch=[];cur=[]
    for q,w in enumerate(ws):
        cur.append(q)
        if len(cur)==3 or re.search(r'[.!?]$',w): ch.append(cur);cur=[]
    if cur: ch.append(cur)
    if len(ch)>1 and len(ch[-1])==1 and not re.search(r'[.!?]$',ws[ch[-2][-1]]): u=ch.pop(); ch[-1]+=u
    for j,q in enumerate(ch):
        e=tm[q[-1]][2]+.25
        if j+1<len(ch): e=min(e,tm[ch[j+1][0]][1])
        line(z+tm[q[0]][1],min(z+e,st[i+1]),p,pop+' '.join(ws[n] for n in q))
tag=lambda a,b,x,y,n,r,c:line(a,b,'TAG',f'{{\\an5\\pos({x},{y})\\fad(120,120)\\c{c}}}{n}{{\\c&HFFFFFF&\\fs44}}\\N{r}',2)
tag(st[0]+.1,st[1],760,1180,'RENATA','la esposa (yo)','&HFF9FD8&')
tag(st[1],st[2]+.1,270,1130,'DAMIÁN','mi esposo','&HFFC27A&'); tag(st[1],st[2]+.1,760,1230,'LUZ','la niñera','&H8C96FF&')
hora=lambda a,b,x:line(a,b,'HORA','{\\fad(150,200)}'+x,2)
hora(st[0],st[2],'3:00 A. M.'); hora(st[5]+.1,st[5]+2.6,'A LA MAÑANA SIGUIENTE'); hora(st[8],st[10],'EN EL HOTEL'); hora(st[12],st[13],'UN MES ANTES')
sty=lambda n,c,sz,al,mv,bs=1,o=8:f'Style: {n},Inter Display Black,{sz},{c},{c},&H00101010,&H90000000,-1,0,0,0,100,100,0,0,{bs},{o},3,{al},80,80,{mv},1'
open('salida/sub2.ass','w').write('[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n'
+'\n'.join([sty(D,'&H00FFC27A',84,2,470),sty(R,'&H00FF9FD8',84,2,470),sty(L,'&H008C96FF',84,2,470),sty(N,'&H00FFFFFF',80,2,470),sty('TAG','&H00FFFFFF',68,5,0),sty('HORA','&H0000E1FF',58,8,210)])+'\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n'+'\n'.join(ev)+'\n')
run(['python3','musica.py','salida/musica2.wav',f'{TOT:.2f}']+[f'{x:.2f}' for x in(st[1],st[10],st[12],st[13])])
f='';lab=[];inp=['-i','salida/seg/todo.mp4','-i','salida/musica2.wav','-i','narracion_renata.flac']; n=3
for i,(s,a,b,d,au) in enumerate(T):
    if au:
        inp+=['-i',f'clips/{s}.mp4']; ms=int(st[i]*1000)
        f+=f'[{n}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume={gc[s]:.2f}dB,afade=t=in:d=0.02,afade=t=out:st={b-a-.08:.3f}:d=0.08,adelay={ms}|{ms},aresample=async=1:first_pts=0[c{i}];'; lab.append(f'[c{i}]'); n+=1
f+=f'[2:a]asplit={len(NA)}'+''.join(f'[q{j}]' for j in range(len(NA)))+';'
for j,(k,dl,a,b,_,_) in enumerate(NA):
    ms=int((st[k]+dl)*1000); f+=f'[q{j}]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume={gn:.2f}dB,afade=t=in:d=0.02,afade=t=out:st={b-a-.06:.3f}:d=0.06,adelay={ms}|{ms},aresample=async=1:first_pts=0[n{j}];'; lab.append(f'[n{j}]')
SIN='--sin-musica' in sp.sys.argv
if SIN:  # solo voces y sonido de los clips; reusa la imagen de la_ninera_v2.mp4
    f+=''.join(lab)+f'amix={len(lab)}:normalize=0,apad,atrim=0:{TOT},volume=1.5dB,alimiter=limit=0.84:level=false[ao]'
    inp[:2]=['-i','salida/la_ninera_v2.mp4']
    run(['ffmpeg','-v','error','-y']+inp+['-filter_complex',f,'-map','0:v','-map','[ao]','-t',f'{TOT:.3f}','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart','salida/la_ninera_v2_sin_musica.mp4'])
else:
    f+=''.join(lab)+f'amix={len(lab)}:normalize=0,apad,atrim=0:{TOT},asplit[x][k];[1:a]volume=-2dB[m];[m][k]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=450[md];[x][md]amix=2:normalize=0,volume=1.5dB,alimiter=limit=0.84:level=false,atrim=0:{TOT}[ao];[0:v]ass=salida/sub2.ass[vo]'
    run(['ffmpeg','-v','error','-y']+inp+['-filter_complex',f,'-map','[vo]','-map','[ao]','-t',f'{TOT:.3f}','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','salida/la_ninera_v2.mp4'])
print('dur',TOT,[round(x,2) for x in st])
