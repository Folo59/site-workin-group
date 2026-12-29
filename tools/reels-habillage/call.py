import subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920; S=2  # static layer drawn at 2x
SRC='/home/claude/site-workin-group/assets/social/reels/15-08-florian-pas-un-piege-sms.mp4'
IF='/usr/share/fonts/opentype/inter/'
def F(n,s): return ImageFont.truetype(IF+n,s)
FB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
fcap=ImageFont.truetype(FB,64)
PINK=(255,120,170)
T0,T1=5.6,22.6; CONNECT=6.0
SENT=[(6.0,9.2,'On essaie vraiment de vous aider, de vous apporter des outils.'),
      (9.2,13.0,'Oui, on est une agence de recrutement, c’est notre business…'),
      (13.0,15.6,'…mais on n’est pas là pour vous piéger.'),
      (15.7,22.3,'Si le Canada ne vous intéresse pas, c’est très bien. D’autres ont ce projet-là.')]
HL={'pas','là','pour','vous','piéger.'}
BX=[212,531,848]; BY=[1234,1569]; BR=105
AV=(175,394,79)
def static():
    w,h=W*S,H*S
    y=np.linspace(0,1,h)[:,None,None]
    g=(np.array([80,41,242])*(1-y)+np.array([70,28,246])*y)
    im=Image.fromarray(np.broadcast_to(g,(h,w,3)).astype(np.uint8)).convert('RGBA')
    ov=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(ov)
    wh=(255,255,255,255)
    # barre d'état
    d.text((112*S,86*S),'9:41',font=F('Inter-SemiBold.otf',50*S),fill=wh,anchor='lm')
    d.rounded_rectangle((304*S,37*S,730*S,134*S),radius=49*S,fill=(0,0,0,255))
    x0=770*S
    for i in range(4):
        hh=(14+i*9)*S; d.rounded_rectangle((x0+i*17*S,(101*S-hh),x0+i*17*S+11*S,101*S),radius=3*S,fill=wh if i<3 else (255,255,255,110))
    cx,cy=878*S,101*S
    for r in (38,25):
        d.arc((cx-r*S,cy-r*S,cx+r*S,cy+r*S),228,312,fill=wh,width=7*S)
    d.ellipse((cx-6*S,cy-14*S,cx+6*S,cy-2*S),fill=wh)
    d.rounded_rectangle((925*S,72*S,995*S,104*S),radius=10*S,outline=(255,255,255,150),width=3*S)
    d.rounded_rectangle((930*S,77*S,982*S,99*S),radius=6*S,fill=wh)
    d.rounded_rectangle((998*S,82*S,1003*S,94*S),radius=2*S,fill=(255,255,255,150))
    # avatar
    ax,ay,ar=[v*S for v in AV]
    d.ellipse((ax-ar,ay-ar,ax+ar,ay+ar),fill=(255,255,255,255))
    lg=Image.open('/home/claude/site-workin-group/assets/social/logo/workin-group-marine.png').convert('RGBA')
    lw=int(ar*1.45); lg=lg.resize((lw,int(lg.height*lw/lg.width)),Image.LANCZOS)
    ov.alpha_composite(lg,(ax-lw//2,ay-lg.height//2))
    d.text((286*S,434*S),'Claire',font=F('Inter-Bold.otf',88*S),fill=wh,anchor='lm')
    # boutons
    for j in range(6):
        bx,by=BX[j%3]*S,BY[j//3]*S; r=BR*S
        if j==4:
            d.ellipse((bx-r,by-r,bx+r,by+r),fill=(197,44,33,255),outline=(225,70,60,255),width=2*S)
        else:
            d.ellipse((bx-r,by-r,bx+r,by+r),fill=(255,255,255,36),outline=(255,255,255,60),width=2*S)
        icon(d,bx,by,j)
    labs=['Audio','FaceTime','Couper\nle micro','Plus','Raccrocher','Clavier']
    fl=F('Inter-Regular.otf',41*S)
    for j,l in enumerate(labs):
        d.multiline_text((BX[j%3]*S,(BY[j//3]+BR+22)*S),l,font=fl,fill=wh,anchor='ma',align='center',spacing=6*S)
    d.rounded_rectangle((340*S,1840*S,740*S,1852*S),radius=6*S,fill=wh)
    im.alpha_composite(ov)
    return im.convert('RGB').resize((W,H),Image.LANCZOS)
def icon(d,cx,cy,j):
    w=(255,255,255,255); s=S
    if j==0:  # haut-parleur
        d.rounded_rectangle((cx-40*s,cy-14*s,cx-22*s,cy+14*s),radius=3*s,fill=w)
        d.polygon([(cx-24*s,cy-14*s),(cx+2*s,cy-36*s),(cx+2*s,cy+36*s),(cx-24*s,cy+14*s)],fill=w)
        for r in (18,34): d.arc((cx-r*s+8*s,cy-r*s,cx+r*s+8*s,cy+r*s),-48,48,fill=w,width=6*s)
    elif j==1:  # FaceTime
        d.rounded_rectangle((cx-46*s,cy-28*s,cx+16*s,cy+28*s),radius=12*s,fill=w)
        d.polygon([(cx+22*s,cy-6*s),(cx+46*s,cy-24*s),(cx+46*s,cy+24*s),(cx+22*s,cy+6*s)],fill=w)
    elif j==2:  # micro barré
        d.rounded_rectangle((cx-14*s,cy-40*s,cx+14*s,cy+6*s),radius=14*s,fill=w)
        d.arc((cx-27*s,cy-22*s,cx+27*s,cy+22*s),15,165,fill=w,width=5*s)
        d.line((cx,cy+22*s,cx,cy+36*s),fill=w,width=5*s); d.line((cx-16*s,cy+36*s,cx+16*s,cy+36*s),fill=w,width=5*s)
        d.line((cx-32*s,cy-38*s,cx+32*s,cy+38*s),fill=(120,80,248,255),width=12*s)
        d.line((cx-32*s,cy-38*s,cx+32*s,cy+38*s),fill=w,width=5*s)
    elif j==3:  # plus
        for k in (-1,0,1): d.ellipse((cx+k*31*s-8*s,cy-8*s,cx+k*31*s+8*s,cy+8*s),fill=w)
    elif j==4:  # combiné
        r=46*s; y0=cy+30*s
        d.arc((cx-r,y0-r,cx+r,y0+r),205,335,fill=w,width=16*s)
        for a in (205,335):
            px=cx+r*math.cos(math.radians(a)); py=y0+r*math.sin(math.radians(a))
            d.rounded_rectangle((px-16*s,py-4*s,px+16*s,py+16*s),radius=8*s,fill=w)
    elif j==5:  # clavier
        for i in range(3):
            for k in range(3):
                x=cx+(k-1)*27*s; y=cy+(i-1)*27*s; d.ellipse((x-11*s,y-11*s,x+11*s,y+11*s),fill=w)
BASE=static()
ftim=F('Inter-SemiBold.otf',56)
def wrap(d,words,font,maxw):
    lines=[[]];w=0;sp=d.textlength(' ',font=font)
    for x in words:
        tw=d.textlength(x,font=font)
        if lines[-1] and w+sp+tw>maxw: lines.append([]); w=0
        lines[-1].append(x); w+=(sp if w else 0)+tw
    return lines
def frame(t):
    img=BASE.copy(); d=ImageDraw.Draw(img,'RGBA')
    if t<CONNECT: st='appel…'
    else: s=int(t-CONNECT); st=f'{s//60:02d}:{s%60:02d}'
    d.text((286,336),st,font=ftim,fill=(255,255,255,140),anchor='lm')
    cur=[s for s in SENT if s[0]<=t<s[1]+0.4]
    if cur:
        a,b,txt=cur[-1]; words=txt.split(' '); n=len(words)
        k=min(n,int((t-a)/max(0.1,(b-a-0.3))*n)+1)
        lines=wrap(d,words,fcap,900); y=860-len(lines)*42; i=0
        for ln in lines:
            tw=sum(d.textlength(x,font=fcap) for x in ln)+d.textlength(' ',font=fcap)*(len(ln)-1); x=(W-tw)/2
            for wd in ln:
                col=(PINK if (wd in HL and txt.startswith('…mais')) else (255,255,255)) if i<k else (255,255,255,80)
                d.text((x,y),wd,font=fcap,fill=col); x+=d.textlength(wd+' ',font=fcap); i+=1
            y+=84
    return np.array(img)
if __name__=='__main__':
    dec=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-f','rawvideo','-pix_fmt','rgb24','-r','30','-'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-an','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','/tmp/_cv.mp4'],stdin=subprocess.PIPE)
    n=0
    while True:
        raw=dec.stdout.read(W*H*3)
        if len(raw)<W*H*3: break
        t=n/30
        if T0<=t<T1:
            f=frame(t)
            if t<T0+0.25:
                p=(t-T0)/0.25; o=np.frombuffer(raw,np.uint8).reshape(H,W,3); off=int(H*(1-p)); f=np.vstack([o[:off],f[:H-off]]) if off>0 else f
            raw=f.tobytes()
        enc.stdin.write(raw); n+=1
    enc.stdin.close(); enc.wait()
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/_cv.mp4','-i',SRC,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','/tmp/call_base.mp4'],check=True); print('ok')
