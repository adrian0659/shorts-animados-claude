"""Une los 6 clips, subtitula, mezcla con musica y cierra con Continuara. Uso: python3 armar.py  -> salida/la_ninera_parte1.mp4"""
import json,subprocess as sp,re,os
os.makedirs('salida',exist_ok=True)
run=lambda a:sp.run(a,check=True,capture_output=True,text=True)
W=json.load(open('tiempos.json')); C=['01','02','03','04','05','06']; END=2.6
dur=[float(run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',f'clips/{c}.mp4']).stdout) for c in C]
off=[sum(dur[:i]) for i in range(6)]; T=sum(dur)+END
# (clip, personaje, texto, indice de la primera palabra transcrita)
D='D';R='R';Z='L';M='M'
G=[(1,D,'Apúrate, antes de que despierte mi esposa.',0),(1,R,'¿Con quién habla mi marido a las tres de la mañana?',7),
(2,D,'¡Mi amor! El bebé estaba llorando.',0),(2,R,'Qué raro. El bebé está con mi mamá.',6),
(3,D,'Ya tengo los boletos. Tú, yo y toda la lana de mi esposa.',0),(3,Z,'¿Y ella no sospecha?',13),(3,D,'Firmó sin leer.',17),
(4,D,'Firmó sin leer.',0),(4,R,'Ya cayó. Haz lo que acordamos.',3),
(5,D,'¿Pañales? ¿Dónde está mi dinero?',0),(5,R,'Donde siempre estuvo. A mi nombre.',5),
(6,Z,'Perdón, jefa. Se tardó en caer.',0),(6,M,'Luz, ¿la señora ya se lo creyó?',6),(6,R,'Te estás derritiendo, Luz.',14)]
col={D:'&H00FFC27A',R:'&H00FF9FD8',Z:'&H008C96FF',M:'&H00B4FFB4'}
ts=lambda t:f'{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}'
ev=[]
for c,p,txt,k in G:
    ws=txt.split(); tm=W[str(c)][k:k+len(ws)]; assert len(tm)==len(ws),(c,txt)
    ch=[];cur=[]
    for i,w in enumerate(ws):
        cur.append(i)
        if len(cur)==3 or re.search(r'[.!?]$',w): ch.append(cur);cur=[]
    if cur: ch.append(cur)
    if len(ch)>1 and len(ch[-1])==1 and not re.search(r'[.!?]$',ws[ch[-2][-1]]):
        u=ch.pop(); ch[-1]+=u
    for j,q in enumerate(ch):
        a=tm[q[0]][1]; b=tm[q[-1]][2]+.25
        if a<.3 and c==4: a=.45
        if j+1<len(ch): b=min(b,tm[ch[j+1][0]][1])
        ev.append(f"Dialogue: 0,{ts(off[c-1]+a)},{ts(off[c-1]+b)},{p},,0,0,0,,{{\\fad(50,0)\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}}{' '.join(ws[i] for i in q)}")
st=lambda n,c,sz,al,mv:f'Style: {n},Inter Display Black,{sz},{c},{c},&H00101010,&H90000000,-1,0,0,0,100,100,0,0,1,8,3,{al},90,90,{mv},1'
ev.append(f"Dialogue: 1,{ts(T-END+.25)},{ts(T)},FIN,,0,0,0,,{{\\fad(350,0)}}CONTINUARÁ…")
open('salida/sub.ass','w').write('[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n'
 +'\n'.join([st(p,c,84,2,520) for p,c in col.items()]+[st('FIN','&H00FFFFFF',112,5,0)])+'\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n'+'\n'.join(ev)+'\n')
run(['python3','musica.py','salida/musica.wav',f'{T:.2f}']+[f'{x:.2f}' for x in(3.9,off[1]+9.7,off[3]+9.4,off[5]+7.3,T-END)])
gain=[]
for c in C:
    e=run(['ffmpeg','-hide_banner','-i',f'clips/{c}.mp4','-af','ebur128','-vn','-f','null','-']).stderr
    I=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1]); gain.append(-16-I); print(c,'LUFS',I)
f=''
for i in range(6):
    f+=f'[{i}:v]scale=1080:1920:flags=lanczos,fps=24,setsar=1,format=yuv420p[v{i}];[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={gain[i]:.2f}dB,apad,atrim=0:{dur[i]},afade=t=in:d=0.03,afade=t=out:st={dur[i]-.05}:d=0.05,asetpts=PTS-STARTPTS[a{i}];'
f+=''.join(f'[v{i}][a{i}]' for i in range(6))+'concat=n=6:v=1:a=1[v][a];'
F=T-END
f+=f"[v]tpad=stop_mode=clone:stop_duration={END},eq=brightness='if(gt(t,{F}),-0.45*min(1,(t-{F})/0.4),0)':eval=frame,ass=salida/sub.ass[vo];"
f+=f'[a]apad=pad_dur={END},asplit[x][k];[6:a]volume=-3dB[m];[m][k]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=450[md];[x][md]amix=2:normalize=0,alimiter=limit=0.84:level=false,atrim=0:{T}[ao]'
a=['ffmpeg','-v','error','-y']
for c in C:a+=['-i',f'clips/{c}.mp4']
r=sp.run(a+['-i','salida/musica.wav','-filter_complex',f,'-map','[vo]','-map','[ao]','-t',f'{T:.3f}','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','salida/la_ninera_parte1.mp4'],capture_output=True,text=True);print(r.stderr[-800:])
