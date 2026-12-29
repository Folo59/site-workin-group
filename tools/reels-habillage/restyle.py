import sys, subprocess, numpy as np, cv2, json, wave
src, dst = sys.argv[1], sys.argv[2]
import os; VTMP=dst+'.v.mp4'; TTMP=dst+'.t.wav'
W,H=1080,1920; S=0.875; OY=86
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate,nb_frames:format=duration','-of','json',src]))
num,den=map(int,probe['streams'][0]['r_frame_rate'].split('/')); fps=num/den; dur=float(probe['format']['duration'])
def grab(t):
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',src,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(H,W,3)
def is_notes(f): return f[60,540].min()>235
# final notes state
t=dur-0.3
while t>1 and not is_notes(grab(t)): t-=0.25
fin=grab(t-0.2)
g=fin.mean(2)
nonw=(g<232)
rows=np.where(nonw.any(1))[0]
bands=[];s=rows[0];p=rows[0]
for r in rows[1:]:
    if r-p>8: bands.append([s,p]); s=r
    p=r
bands.append([s,p])
def is_item(b):
    blk=nonw[b[0]:b[1]+1]
    return blk[:,95:150].any() and not blk[:,176:191].any() and blk[:,193:260].any()
kinds=['header','date']
mid=bands[2:-1]
seen=False
for b in mid:
    if is_item(b): kinds.append('item'); seen=True
    else: kinds.append('cont' if seen else 'title')
kinds.append('pill')
# segments
cuts=[0]+[ (bands[i][1]+bands[i+1][0])//2 for i in range(len(bands)-1)]+[H]
segs=[];k=0;off=0
for i,kd in enumerate(kinds):
    y0,y1=cuts[i],cuts[i+1]
    if kd=='header': o=-35
    elif kd=='date': o=-15
    elif kd=='title': o=0
    elif kd=='item':
        k+=1; o=29+23*(k-1)
    elif kd=='cont': o=29+23*(k-1)
    elif kd=='pill': o=(29+23*(k-1) if k else 0)+28
    segs.append((y0,y1,o))
items=[bands[2+i] for i,kd in enumerate(kinds[2:-1]) if kd=='item']
print('kinds',kinds,'items',len(items),'fps',fps,file=sys.stderr)
tam=cv2.imread('/home/claude/site-workin-group/tools/reels-habillage/tampon.png',cv2.IMREAD_UNCHANGED); tam=cv2.cvtColor(tam,cv2.COLOR_BGRA2RGBA)
TX,TY=290,288  # position finale (coin haut gauche) dans le cadre de sortie
hdr_shift = segs[0][2]
def paste_rgba(dst,img,x,y):
    h,w=img.shape[:2]; x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    sub=img[y0-y:y1-y,x0-x:x1-x].astype(np.float32); a=sub[...,3:4]/255
    dst[y0:y1,x0:x1]=(dst[y0:y1,x0:x1]*(1-a)+sub[...,:3]*a).astype(np.uint8)
def tampon_frame(t):
    if t<0.15: return None
    p=min(1,(t-0.15)/0.4); e=1-(1-p)**3
    sc=2.6-(1.6*e); ang=-7*(1-e)
    h,w=tam.shape[:2]; cx,cy=TX+w/2,TY+h/2
    M=cv2.getRotationMatrix2D((w/2,h/2),ang,sc); M[0,2]+=cx-w/2; M[1,2]+=cy-h/2
    return cv2.warpAffine(tam,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
dec=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',f'{num}/{den}','-i','-','-an','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p',VTMP],stdin=subprocess.PIPE)
checked=[None]*len(items); n=0
while True:
    raw=dec.stdout.read(W*H*3)
    if len(raw)<W*H*3: break
    f=np.frombuffer(raw,np.uint8).reshape(H,W,3); t=n/fps
    if is_notes(f):
        out=np.full((H,W,3),255,np.uint8)
        for (y0,y1,o) in segs:
            strip=f[y0:y1]
            nh=max(1,round((y1-y0)*S)); st=cv2.resize(strip,(round(W*S),nh),interpolation=cv2.INTER_AREA)
            ny=round(y0*S)+OY+o; x=round((W-W*S)/2)
            a0,a1=max(ny,0),min(ny+nh,H)
            if a1>a0:
                region=st[a0-ny:a1-ny]
                # ne pas écraser un contenu non blanc par du blanc (chevauchement de marges)
                dstr=out[a0:a1,x:x+st.shape[1]]
                mask=region.min(2,keepdims=True)<250
                out[a0:a1,x:x+st.shape[1]]=np.where(mask,region,dstr)
        tf=tampon_frame(t)
        if tf is not None: paste_rgba(out,tf,0,0)
        for i,b in enumerate(items):
            if checked[i] is None:
                box=f[b[0]:b[0]+60,95:155].astype(int)
                yel=((box[...,0]>200)&(box[...,1]>140)&(box[...,1]<200)&(box[...,2]<80)).sum()
                if yel>150: checked[i]=t
    else:
        out=f
    enc.stdin.write(out.tobytes()); n+=1
enc.stdin.close(); enc.wait(); dec.wait()
# son de coche
sr=48000; L=int((dur+0.5)*sr); tr=np.zeros(L,np.float32)
tt=np.arange(int(0.12*sr))/sr
tick=(np.sin(2*np.pi*(1800-6000*tt)*tt)*np.exp(-tt*45)*0.55+np.sin(2*np.pi*3200*tt)*np.exp(-tt*120)*0.25).astype(np.float32)
for c in checked:
    if c is not None:
        i=int(c*sr); tr[i:i+len(tick)]+=tick[:max(0,L-i)]
with wave.open(TTMP,'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(tr,-1,1)*32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg','-v','error','-y','-i',VTMP,'-i',src,'-i',TTMP,'-filter_complex','[1:a][2:a]amix=inputs=2:normalize=0:duration=first[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart',dst],check=True)
print('checks',[round(c,2) if c else None for c in checked],file=sys.stderr)
