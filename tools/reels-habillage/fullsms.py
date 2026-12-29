import subprocess, numpy as np, cv2, wave
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920
SRC='/home/claude/site-workin-group/assets/social/reels/15-08-florian-pas-un-piege-sms.mp4'
FI='/usr/share/fonts/opentype/inter/Inter-Regular.otf'; FIB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'; FIS='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
EM='/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
f56=ImageFont.truetype(FI,60); f56b=ImageFont.truetype(FIB,60); f30=ImageFont.truetype(FI,30); f30s=ImageFont.truetype(FIS,30)
GREY=(233,233,235); BLUE=(10,132,255)
base=Image.open('/tmp/sms.png').convert('RGB')
HEADER=base.crop((0,0,W,472)); INPUT=base.crop((0,1380,W,1510))
efont=ImageFont.truetype(EM,109)
def emoji(ch,size=62):
    im=Image.new('RGBA',(140,140),(0,0,0,0)); ImageDraw.Draw(im).text((0,0),ch,font=efont,embedded_color=True)
    im=im.crop(im.getbbox()); return im.resize((size,int(im.height*size/im.width)),Image.LANCZOS)
def layout(text,maxw=790):
    # text tokens: words, '**' toggles bold, emoji tokens start with ':'
    d=ImageDraw.Draw(base); words=[]; bold=False
    for i,seg in enumerate(text.split('**')):
        b=(i%2==1)
        for t in seg.split(' '):
            if t=='' : continue
            if words and seg.startswith(t) and not seg.startswith(' ') and i>0 and not words[-1][2] is None:
                words[-1]=(words[-1][0]+t,words[-1][1],None) if False else words[-1]
            words.append((t,b,seg.startswith(t) and i>0))
    # recoller la ponctuation collée à un segment gras (ex. "Group**,")
    merged=[]
    for t,b,glued in words:
        if glued and merged and not t[0].isalnum() and len(t)<=2: merged[-1][0].append((t,b))
        else: merged.append([[(t,b)]])
    lines=[[]]; w=0; sp=d.textlength(' ',font=f56)
    for grp in merged:
        parts=grp[0]
        if parts[0][0].startswith(':'): tw=66; item=('e',parts[0][0][1:])
        else:
            tw=sum(d.textlength(p,font=f56b if bb else f56) for p,bb in parts); item=('t',parts)
        if w and w+sp+tw>maxw: lines.append([]); w=0
        lines[-1].append((item,tw)); w+=(sp if w else 0)+tw
    widths=[sum(tw for _,tw in l)+d.textlength(' ',font=f56)*(len(l)-1) for l in lines]
    return lines,max(widths)
def bubble(side,text,voice=None,phase=0):
    if voice:
        bw,bh=620,130
    else:
        lines,tw=layout(text); bw=int(tw)+84; bh=len(lines)*76+44
    im=Image.new('RGBA',(bw+20,bh),(0,0,0,0)); d=ImageDraw.Draw(im)
    col=BLUE if side=='r' else GREY; tc=(255,255,255) if side=='r' else (0,0,0)
    x0=0 if side=='r' else 20
    d.rounded_rectangle((x0,0,x0+bw,bh),radius=46,fill=col)
    if side=='r': d.polygon([(bw-30,bh-40),(bw+18,bh),(bw-50,bh-8)],fill=col)
    else: d.polygon([(50,bh-40),(2,bh),(70,bh-8)],fill=col)
    if voice:
        cx=x0+70; cy=bh//2
        d.ellipse((cx-34,cy-34,cx+34,cy+34),fill=(255,255,255)); d.polygon([(cx-10,cy-16),(cx-10,cy+16),(cx+16,cy)],fill=BLUE) if phase==0 else (d.rectangle((cx-12,cy-14,cx-4,cy+14),fill=BLUE),d.rectangle((cx+4,cy-14,cx+12,cy+14),fill=BLUE))
        rng=np.random.default_rng(3); hs=rng.uniform(12,60,26)
        for i,hh in enumerate(hs):
            x=cx+60+i*14; a=hh*(0.6+0.4*np.sin(phase*9+i)) if phase else hh
            done = (i/26)<voice[0]
            d.rounded_rectangle((x,cy-a/2,x+7,cy+a/2),radius=3,fill=(255,255,255) if done else (150,195,255))
        d.text((x0+bw-110,cy-18),voice[1],font=f30,fill=(255,255,255))
        return im
    y=20
    for l in lines:
        x=x0+42
        for item,tw in l:
            if item[0]=='e':
                e=emoji(item[1]); im.alpha_composite(e,(int(x),y+4))
            else:
                xx=x
                for p,bb in item[1]:
                    ff=f56b if bb else f56; d.text((xx,y),p,font=ff,fill=tc); xx+=d.textlength(p,font=ff)
            x+=tw+d.textlength(' ',font=f56)
        y+=76
    return im
MSGS=[
 (0,'l','Florian, tu veux partir bosser au Québec ?! :😮',None),
 (0,'l','Passer par une agence, c\'est pas un piège ? :🤔',None),
 (0,'r','Le Canada, ça me tente trop :🇨🇦',None),
 (0,'r','Et chez **Workin Group**, ils te vendent pas le Canada à tout prix. Écoute :👇',None),
 (6.2,'r','« On essaie vraiment de vous aider, de vous apporter des outils. »','Claire, de chez Workin Group'),
 (9.0,'r','« Oui, on est une agence de recrutement, c\'est notre business… »',None),
 (11.8,'r','« …mais on n\'est **pas là pour vous piéger.** »',None),
 (14.4,'r','« Si le Canada ne vous intéresse pas, c\'est très bien. D\'autres ont ce projet-là. »',None),
 (17.9,'l','Ok, je regarde leurs offres :👀',None),
]
TYPING=(17.0,17.9)
VOICE_END=22.2
def frame(t):
    img=Image.new('RGB',(W,H),(255,255,255))
    vis=[m for m in MSGS if m[0]<=t]
    ims=[]
    for (t0,side,text,label) in vis:
        if text=='VOICE':
            prog=min(1,max(0,(t-5.6)/(VOICE_END-5.6))); playing = t<VOICE_END
            secs=int(16*prog); b=bubble(side,'',voice=(prog,f'0:{16-secs:02d}'),phase=(t if playing else 0))
        else: b=bubble(side,text)
        # pop-in
        age=t-t0; sc=1 if (t0==0 or age>0.18) else 0.6+0.4*(age/0.18)
        ims.append((side,b,label,sc))
    if TYPING[0]<=t<TYPING[1]:
        ti=Image.new('RGBA',(190,110),(0,0,0,0)); dd=ImageDraw.Draw(ti); dd.rounded_rectangle((20,0,190,100),radius=50,fill=GREY)
        for k in range(3):
            on=int((t*3) %3)==k; dd.ellipse((58+k*40-12,38,58+k*40+12,62),fill=(120,120,126) if on else (170,170,176))
        ims.append(('l',ti,None,1))
    # empiler depuis le bas
    bottom=1260; y=bottom; places=[]
    for side,b,label,sc in reversed(ims):
        h=b.height; y-=h; places.append((side,b,y,sc)); 
        if label: y-=44; places.append(('label',label,y,1))
        y-=18
    for side,b,yy,sc in places:
        if side=='label':
            ImageDraw.Draw(img).text((W-100,yy+4),b,font=f30s,fill=(140,140,146),anchor='ra'); continue
        if sc!=1: b=b.resize((max(1,int(b.width*sc)),max(1,int(b.height*sc))))
        x=W-80-b.width if side=='r' else 100
        img.paste(b,(x,int(yy+(1-sc)*b.height)),b)
    if vis[-1][1]=='r': ImageDraw.Draw(img).text((W-172,1282),'Distribué',font=f30,fill=(140,140,146))
    img.paste(INPUT,(0,1380)); img.paste(HEADER,(0,0))
    return np.array(img)
if __name__=='__main__':
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',SRC]))
    T0=5.6; T1=20.3; SH=22.6-T1
    def orig(t):
        raw=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',SRC,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
        return raw
    dec=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-f','rawvideo','-pix_fmt','rgb24','-r','30','-'],stdout=subprocess.PIPE)
    frames_src=[]
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-an','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','/tmp/_sv.mp4'],stdin=subprocess.PIPE)
    n=0; total=int((T1+(d-22.6))*30)
    # lire toutes les images sources (court)
    src=[]
    while True:
        raw=dec.stdout.read(W*H*3)
        if len(raw)<W*H*3: break
        src.append(raw)
    for n in range(total):
        t=n/30
        if t<T0: out=src[n]
        elif t<T1: out=frame(t).tobytes()
        else: out=src[min(len(src)-1,int(round((t+SH)*30)))]
        enc.stdin.write(out)
    enc.stdin.close(); enc.wait()
    import wave as wv
    sr=48000
    subprocess.run(['ffmpeg','-v','error','-y','-i',SRC,'-ac','2','-ar',str(sr),'-f','f32le','/tmp/_o.raw'],check=True)
    o=np.fromfile('/tmp/_o.raw',np.float32).reshape(-1,2)
    L=int(total/30*sr)+sr; tr=np.zeros((L,2),np.float32)
    tr[:int(T0*sr)]=o[:int(T0*sr)]
    tail=o[int(22.6*sr):]; tr[int(T1*sr):int(T1*sr)+len(tail)]=tail[:L-int(T1*sr)]
    sent=o[int(2.85*sr):int(3.2*sr)]; recv=o[int(0.65*sr):int(1.1*sr)]
    for m in MSGS:
        if m[0]>0:
            snd=recv if m[1]=='l' else sent; i=int(m[0]*sr); tr[i:i+len(snd)]+=snd
    tr=np.clip(tr,-1,1)
    with wv.open('/tmp/_aud.wav','wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((tr*32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/_sv.mp4','-i','/tmp/_aud.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-shortest','/tmp/fullsms_base.mp4'],check=True)
    print('ok',total/30)
