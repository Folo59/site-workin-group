import subprocess, numpy as np
_cache={}
def rms(src):
    if src not in _cache:
        a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-vn','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True,check=True).stdout,np.int16).astype(np.float32)
        n=len(a)//160; _cache[src]=np.sqrt((a[:n*160].reshape(n,160)**2).mean(1))
    return _cache[src]
def fix_clip(src, c, W=None):
    """fin : premier silence (≥ 60 ms) après le dernier mot, sinon creux d'énergie le plus proche ;
    début : dernier silence avant le premier mot, sinon creux."""
    r=rms(src); ws=c['words']; s0, e0 = ws[0][1], ws[-1][2]
    sp=r[int(s0*100):int(e0*100)+1]; thr=max(np.percentile(sp,50)*0.15, 60)
    i0=int(e0*100)
    e=None
    for i in range(i0-5, i0+120):
        if (r[i:i+6]<thr).all(): e=i/100+0.06; break
    if e is None:
        w=r[i0-5:i0+40]; e=(i0-5+int(np.argmin(w)))/100
    j0=int(s0*100); s=None
    for i in range(j0+3, j0-60, -1):
        if (r[i-6:i]<thr).all(): s=i/100-0.04; break
    if s is None:
        w=r[j0-30:j0+4]; s=(j0-30+int(np.argmin(w)))/100
    c['s']=round(min(s,s0-0.05),2); c['e']=round(max(e,e0),2)
    return c
