import subprocess, numpy as np, sys, json, os
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920; BG=(39,34,89); PINK=(230,50,108); PINK2=(254,86,140); SUB=(224,221,242)
FB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'; FR='/usr/share/fonts/truetype/google-fonts/Poppins-Regular.ttf'
VARIANTS=[
 (['Vous aussi,','partez travailler','au [Québec]'],'Contrat signé avant le départ, permis géré, installation accompagnée.','Offres d’emploi · lien en bio'),
 (['Et si le','prochain, c’était','[vous] ?'],'Des employeurs québécois recrutent des Français dans votre métier.','Voir les offres · lien en bio'),
 (['Le Québec recrute.','Pourquoi pas','[vous] ?'],'De la candidature à l’installation, Workin vous accompagne.','Offres d’emploi · lien en bio'),
 (['Prêt à faire','vos [valises] ?'],'Offre d’emploi, permis de travail, arrivée : on avance avec vous.','Postuler · lien en bio'),
 (['Votre prochain','job est peut-être','au [Québec]'],'Contrat signé avant le départ, permis géré, installation accompagnée.','Toutes les offres · lien en bio'),
 (['Et vous,','vous partez','[quand] ?'],'Des postes ouverts en santé, industrie et restauration.','Voir les offres · lien en bio'),
 (['Votre projet','[Québec]','commence ici'],'Un accompagnement de la candidature jusqu’à l’installation.','Offres d’emploi · lien en bio'),
 (['Envie de vivre','ça vous aussi ?','[Parlons-en]'],'Des employeurs québécois recrutent des Français dans votre métier.','Postuler · lien en bio'),
]
def wrap(d,text,font,maxw):
    words=text.split(); lines=[]; cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if d.textlength(t,font=font)<=maxw: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur); return lines
def card(v):
    title,sub,btn=v
    img=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(img)
    fp=ImageFont.truetype(FB,24); sz=104
    while True:
        ft=ImageFont.truetype(FB,sz)
        if max(d.textlength(l.replace('[','').replace(']',''),font=ft) for l in title)<=900 or sz<70: break
        sz-=4
    LP=int(sz*1.08); fs=ImageFont.truetype(FR,38); fbt=ImageFont.truetype(FB,36)
    # mise en page centrée verticalement autour du même bloc que l'original
    nt=len(title); th=nt*LP; subl=wrap(d,sub,fs,900)
    total=63+47+th+60+len(subl)*52+70+105
    y=int(960-total/2)
    # pastille
    label='WORKIN GROUP'; sp=5
    lw=sum(d.textlength(c,font=fp) for c in label)+sp*(len(label)-1)
    d.rounded_rectangle((80,y,80+lw+60,y+63),radius=32,fill=PINK); x=110
    for c in label: d.text((x,y+15),c,font=fp,fill=(255,255,255)); x+=d.textlength(c,font=fp)+sp
    y+=63+47
    for ln in title:
        x=80
        for part in ln.replace('[','|[').replace(']',']|').split('|'):
            if not part: continue
            col=PINK2 if part.startswith('[') else (255,255,255); t=part.strip('[]')
            d.text((x,y-int(sz*0.25)),t,font=ft,fill=col); x+=d.textlength(t,font=ft)
        y+=LP
    y+=60
    for ln in subl: d.text((80,y),ln,font=fs,fill=SUB); y+=52
    y+=70-52+52
    bw=d.textlength(btn,font=fbt)+106
    d.rounded_rectangle((80,y,80+bw,y+105),radius=52,fill=PINK); d.text((80+53,y+28),btn,font=fbt,fill=(255,255,255))
    return img
def grab(src,t):
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',src,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(H,W,3).astype(int)
def outro_start(src):
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]))
    ref=grab(src,d-0.1); t=d-0.1
    while t>0.5 and np.abs(grab(src,t-0.1)-ref).mean()<1: t-=0.1
    return t,d
def apply(src,dst,vi):
    t,d=outro_start(src)
    card(VARIANTS[vi%len(VARIANTS)]).save('/tmp/_card.png')
    st=max(0,t-0.3)
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-loop','1','-t',str(d+1),'-i','/tmp/_card.png','-filter_complex',
        f"[1:v]format=rgba,fade=in:st={st:.2f}:d=0.3:alpha=1[c];[0:v][c]overlay=0:0:shortest=1[v]",'-map','[v]','-map','0:a','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',dst],check=True)
    return t
if __name__=='__main__':
    if sys.argv[1]=='preview':
        for i,v in enumerate(VARIANTS): card(v).resize((270,480)).save(f'/tmp/card{i}.png')
    else:
        print(apply(sys.argv[1],sys.argv[2],int(sys.argv[3])))
