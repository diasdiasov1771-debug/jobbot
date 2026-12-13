# Asilbek ovozi + ovoz effektlari -> video (3D kadrlar qayta chizilmaydi)
import json,subprocess,sys
V=sys.argv[1] if len(sys.argv)>1 else 'dantela_reels_v2_asilbek.mp4'
OUT=sys.argv[2] if len(sys.argv)>2 else 'dantela_reels_v3_sfx.mp4'
T=json.load(open('../voice/timing_asilbek.json'))
st=[0]+[l['start']-0.25 for l in T[1:]]
ev=[('tick',0.2,.55)]
for i in range(1,len(st)):ev.append(('whoosh',max(0,st[i]-0.3),.35))
ev+=[('scan',st[2]+.3,.5),('error',st[4]+2.2,.55),('zipper',st[5]+1.6,.7),('scale',st[6]+.6,.6),('breeze',st[7]+.3,.45),
     ('sparkle',st[8]+.4,.45),('van',st[9]+.2,.5),('chime',st[10]+.1,.6)]
for i in (5,6,7,9):ev.append(('pop',st[i]+.4,.35))
cmd=['ffmpeg','-y','-v','error','-i',V,'-i','../voice/toliq_Asilbek.mp3']
for n,_,_ in ev:cmd+=['-i',f'../sfx/{n}.mp3']
f=['[1:a]aresample=44100,apad=whole_dur=50.28,loudnorm=I=-16:TP=-2,aresample=44100[vo]']
for k,(n,t,v) in enumerate(ev):f.append(f'[{k+2}:a]aresample=44100,adelay={int(t*1000)}:all=1,volume={v}[e{k}]')
f.append('[vo]'+''.join(f'[e{k}]' for k in range(len(ev)))+f'amix=inputs={len(ev)+1}:normalize=0:duration=longest,atrim=0:50.28,loudnorm=I=-14:TP=-1.5,aresample=44100[a]')
cmd+=['-filter_complex',';'.join(f),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT]
subprocess.run(cmd,check=True);print(OUT,len(ev),'effects')
