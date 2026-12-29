import subprocess, numpy as np, cv2, json, wave, sys, os
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1080,1920,30
NAVY=(41,36,92); PINK=(234,52,111); WHITE=(255,255,255)
FB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
R='/home/claude/site-workin-group/assets/social/reels/'
def run(a): subprocess.run(a,check=True)
def cut(src,segs,out):
    parts=[]
    for i,(a,b) in enumerate(segs):
        p=f'/tmp/_seg{i}.mp4'
        run(['ffmpeg','-v','error','-y','-ss',str(a),'-to',str(b),'-i',src,'-c:v','libx264','-preset','veryfast','-crf','16','-r','30','-c:a','pcm_s16le','-ar','48000','-ac','2',p.replace('.mp4','.mkv')]); parts.append(p.replace('.mp4','.mkv'))
    with open('/tmp/_list.txt','w') as f:
        for p in parts: f.write(f"file '{p}'\n")
    run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','/tmp/_list.txt','-c','copy',out])
def text_layer(lines, size=96, color_words=(), y_center=0.5, box=False, maxw=920):
    """lines: list of strings; words in color_words drawn pink. returns RGBA np array"""
    font=ImageFont.truetype(FB,size)
    img=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    lh=int(size*(1.42 if box else 1.15)); total=lh*len(lines); y=int(H*y_center-total/2)
    cw={c.strip('«»,.?!:') for c in color_words}
    asc,desc=font.getmetrics()
    rows=[]
    for ln in lines:
        words=ln.split(' ')
        widths=[d.textlength(w+' ',font=font) for w in words]; tw=sum(widths)-d.textlength(' ',font=font)
        rows.append((words,widths,tw,(W-tw)/2,y)); y+=lh
    if box:
        for words,widths,tw,x,yy in rows:
            d.rounded_rectangle((x-30,yy-14,x+tw+30,yy+asc+desc+10),radius=24,fill=(255,255,255,255))
    for words,widths,tw,x,yy in rows:
        for w,wd in zip(words,widths):
            col=PINK if w.strip('«»,.?!:') in cw else ((20,20,40) if box else WHITE)
            if not box: d.text((x,yy+6),w,font=font,fill=(0,0,0,110))
            d.text((x,yy),w,font=font,fill=col)
            x+=wd
    return np.array(img)
def alpha_paste(frame,layer,scale=1.0,opacity=1.0):
    L=layer
    if scale!=1.0:
        M=cv2.getRotationMatrix2D((W/2,H/2),0,scale); L=cv2.warpAffine(layer,M,(W,H),flags=cv2.INTER_LINEAR,borderValue=(0,0,0,0))
    a=L[...,3:4].astype(np.float32)/255*opacity
    return (frame*(1-a)+L[...,:3]*a).astype(np.uint8)
def whoosh(sr=48000):
    t=np.arange(int(0.7*sr))/sr
    n=np.random.default_rng(1).standard_normal(len(t))
    # band-pass-ish sweep via cumulative filter
    env=np.sin(np.pi*np.clip(t/0.45,0,1)*(t<0.45))**2
    y=np.convolve(n,np.ones(30)/30,'same')*env*0.9
    boom=np.sin(2*np.pi*(70-40*t)*t)*np.exp(-t*9)*0.8
    ti=np.arange(int(0.25*sr))/sr; hit=np.zeros_like(t); hit[int(0.3*sr):int(0.3*sr)+len(ti)]=(np.sin(2*np.pi*140*ti)*np.exp(-ti*25)*0.7)
    return (y+np.roll(boom,int(0.3*sr))*(t>=0.3)+hit).astype(np.float32)
def render(src_concat, out, overlays, sfx_times=(0.0,)):
    """overlays: list of dict(start,end,layer,dim,punch)"""
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','json',src_concat]))
    dur=float(meta['format']['duration'])
    dec=subprocess.Popen(['ffmpeg','-v','error','-i',src_concat,'-f','rawvideo','-pix_fmt','rgb24','-r','30','-'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-an','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','/tmp/_hv.mp4'],stdin=subprocess.PIPE)
    n=0
    while True:
        raw=dec.stdout.read(W*H*3)
        if len(raw)<W*H*3: break
        f=np.frombuffer(raw,np.uint8).reshape(H,W,3).copy(); t=n/FPS
        for o in overlays:
            if o['start']<=t<o['end']:
                lt=t-o['start']
                if o.get('dim'):
                    k=o['dim']; f=cv2.GaussianBlur(f,(0,0),18) if o.get('blur') else f
                    f=(f*(1-k)+np.array(NAVY)*k).astype(np.uint8)
                sc=1.0
                if o.get('punch'): p=min(1,lt/0.18); sc=1.35-0.35*(1-(1-p)**3)
                op=min(1,lt/0.08)
                if o['end']-t<0.12 and o.get('fadeout',True): op*= (o['end']-t)/0.12
                if o.get('zoom'):  # léger zoom continu de la vidéo
                    z=1+0.04*lt; M=cv2.getRotationMatrix2D((W/2,H/2),0,z); f=cv2.warpAffine(f,M,(W,H))
                f=alpha_paste(f,o['layer'],sc,op)
        enc.stdin.write(f.tobytes()); n+=1
    enc.stdin.close(); enc.wait(); dec.wait()
    sr=48000; tr=np.zeros(int((dur+1)*sr),np.float32); w=whoosh()
    for st in sfx_times:
        i=int(st*sr); tr[i:i+len(w)]+=w[:len(tr)-i]*0.5
    with wave.open('/tmp/_sfx.wav','wb') as wv:
        wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(sr); wv.writeframes((np.clip(tr,-1,1)*32767).astype(np.int16).tobytes())
    run(['ffmpeg','-v','error','-y','-i','/tmp/_hv.mp4','-i',src_concat,'-i','/tmp/_sfx.wav','-filter_complex','[1:a][2:a]amix=inputs=2:normalize=0:duration=first[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',out])
