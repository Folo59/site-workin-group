# Découpe des carrousels 4:5 (1080x1350) à partir des Reels montés : chaque diapo = un ou plusieurs passages d'un Reel (temps dans le Reel),
# recadrés (y=39, la zone utile des Reels va de 288 à 1140 px), bornes recalées sur le silence. Couverture et carton final : frames.js (mode cover / outro, h=1350).
# Lancer depuis un dossier contenant src/<reel>.mp4 (versions sans fond vidéo) et ../adj.py (= bornes.py).
import subprocess, json, sys, os, numpy as np
sys.path.insert(0,'..'); from adj import rms
SRC='src/'
CAR={
 'opticiennes':[ [('01-03-lolita-best-of',1.9,22.9)],
                 [('03-05-justine-employeur',1.6,12.3),('03-05-justine-employeur',24.4,36.3)],
                 [('04-11-justine-equivalence-opticien',10.3,35.9)],
                 [('01-03-lolita-best-of',31.8,54.6)],
                 [('02-02-justine-accompagnement-workin',43.9,51.6)] ],
 'mecaniciens':[ [('12-12-romain-accueil-employeur',1.6,31.4)],
                 [('12-06-mecanicien-premieres-semaines',1.2,26.3)],
                 [('12-06-mecanicien-premieres-semaines',27.0,53.6)],
                 [('12-13-romain-vie-au-saguenay',1.6,29.8)] ],
 'cuisine':[ [('03-01-leua-pourquoi-partir',1.2,13.4)],
             [('04-01-leua-trois-mois-avant-le-depart',1.2,27.0)],
             [('02-01-leua-workin-ma-aidee',1.2,26.9)],
             [('03-02-leua-installation-sur-place',1.1,25.8)],
             [('03-03-leua-a-ceux-qui-hesitent',13.7,43.9)] ],
}
def refine(src,a,b):
    r=rms(src); sp=r[int(a*100):int(b*100)]; thr=max(np.percentile(sp,50)*0.15,60)
    s=a
    for i in range(int(a*100)+3, int(a*100)-50, -1):
        if (r[i-6:i]<thr).all(): s=i/100-0.04; break
    e=b
    for i in range(int(b*100)-5, int(b*100)+60):
        if (r[i:i+6]<thr).all(): e=i/100+0.08; break
    return max(s,1.62), e
os.makedirs('out',exist_ok=True)
for name,slides in CAR.items():
    for k,parts in enumerate(slides,1):
        ins=[];flt=[]
        for j,(f,a,b) in enumerate(parts):
            s,e=refine(SRC+f+'.mp4',a,b)
            ins+=['-ss',f'{s:.3f}','-t',f'{e-s:.3f}','-i',SRC+f+'.mp4']
            flt.append(f"[{j}:v]fps=30,crop=1080:1350:0:39,setsar=1,format=yuv420p[v{j}];[{j}:a]aformat=sample_rates=48000:channel_layouts=mono,afade=t=in:d=0.05,areverse,afade=t=in:d=0.08,areverse[a{j}]")
            print(name,k,f,round(s,2),round(e,2))
        n=len(parts)
        flt.append(''.join(f'[v{j}][a{j}]' for j in range(n))+f'concat=n={n}:v=1:a=1[v][a];[v]tpad=stop_mode=clone:stop_duration=0.4[vo];[a]apad=pad_dur=0.4[ao]')
        out=f'out/{name}-{k:02d}.mp4'
        subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(flt),'-map','[vo]','-map','[ao]','-c:v','libx264','-profile:v','high','-crf','21','-preset','medium','-c:a','aac','-b:a','128k','-ar','48000','-movflags','+faststart',out],check=True)
