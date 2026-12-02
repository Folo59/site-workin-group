#!/usr/bin/env python3
"""Fond vidéo pour un Reel « témoignage » déjà monté (fond bleu marine uni, safezone appliquée).
Le bleu marine du fond devient transparent et laisse voir des plans libres de droits (Pexels, Mixkit…)
assombris d'un voile marine ; les textes (blanc, rose, mots à venir en blanc translucide), pastilles
et emojis restent intacts. Le carton final est conservé tel quel ; le fond se fond vers le marine juste avant.

Usage :
  python3 fond_temoignage.py entree.mp4 sortie.mp4 FIN_FOND clip.mp4@début:durée ...
    FIN_FOND : instant (s) où commence le carton final (à repérer à l'image).
    Les plans s'enchaînent en fondu de XF s ; la somme des durées doit couvrir FIN_FOND + XF × (n-1).
  python3 fond_temoignage.py couverture.jpg sortie.jpg image_ou_clip.mp4@t
"""
import sys, subprocess, json
import numpy as np

FPS = 30
XF = 0.8
SHADE = 0.60                     # opacité du voile marine sur les plans
NAVY = np.array([0x27, 0x22, 0x59], np.float32)
KEEP = [np.array(c, np.float32) for c in (
    (255, 255, 255), (0xff, 0x74, 0xa1), (0xe7, 0x33, 0x6d), (0xff, 0x57, 0x8e), (0xc4, 0xbd, 0xf0))]
TOL = 26.0


def duration(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


def composite(fg, bg, tol=TOL):
    """chaque pixel = mélange marine ↔ couleur de texte ; le marine est remplacé par le fond."""
    f = fg.astype(np.float32)
    best = np.full(f.shape[:2], 1e9, np.float32)
    alpha = np.ones(f.shape[:2], np.float32)
    col = f.copy()
    for c in KEEP:
        v = c - NAVY
        t = np.clip(((f - NAVY) @ v) / (v @ v), 0, 1)
        d = np.linalg.norm(f - (NAVY + t[..., None] * v), axis=2)
        m = (d < tol) & (d < best)
        best = np.where(m, d, best)
        alpha = np.where(m, t, alpha)
        col = np.where(m[..., None], c, col)
    a = alpha[..., None]
    return (col * a + bg.astype(np.float32) * (1 - a)).clip(0, 255).astype(np.uint8)


def parse(spec):
    path, _, rest = spec.partition('@')
    st, _, du = rest.partition(':')
    return path, float(st or 0), float(du or 0)


def background(clips, end):
    ins, flt, t = [], [], 0.0
    for i, c in enumerate(clips):
        path, st, du = parse(c)
        ins += ['-ss', f'{st:.3f}', '-t', f'{du + 0.2:.3f}', '-i', path]
        flt.append(f"[{i}:v]fps={FPS},crop='min(iw,ih*9/16)':'min(ih,iw*16/9)',scale=1080:1920,setsar=1,"
                   f"trim=duration={du:.3f},setpts=PTS-STARTPTS,format=yuv420p[p{i}]")
    last, acc = 'p0', parse(clips[0])[2]
    for i in range(1, len(clips)):
        flt.append(f"[{last}][p{i}]xfade=transition=fade:duration={XF}:offset={acc - XF:.3f}[x{i}]")
        acc += parse(clips[i])[2] - XF
        last = f'x{i}'
    if acc < end:
        sys.exit(f'plans trop courts : {acc:.2f} s < {end:.2f} s')
    flt.append(f"[{last}]trim=duration={end:.3f},setpts=PTS-STARTPTS[bg]")
    return ins, flt


def shade(bg, k):
    """voile marine ; k (0→1) renforce jusqu'au marine plein (fondu avant le carton final)."""
    s = SHADE + (1 - SHADE) * k
    return bg.astype(np.float32) * (1 - s) + NAVY * s


def main(src, dst, end, clips):
    d = duration(src)
    W, H = 1080, 1920
    ins, flt = background(clips, end)
    n = int(round(end * FPS))
    pb = subprocess.Popen(['ffmpeg', '-v', 'error', *ins, '-filter_complex', ';'.join(flt), '-map', '[bg]',
                           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    pf = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps={FPS}', '-t', f'{end:.4f}',
                           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    po = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-i', src,
                           '-filter_complex', f"[1:v]fps={FPS},trim=start={end:.4f},setpts=PTS-STARTPTS,format=yuv420p[e];"
                                              f"[0:v]format=yuv420p[s];[s][e]concat=n=2:v=1:a=0[v]",
                           '-map', '[v]', '-map', '1:a', '-c:v', 'libx264', '-profile:v', 'high', '-crf', '23',
                           '-maxrate', '2200k', '-bufsize', '4400k', '-preset', 'medium', '-c:a', 'copy',
                           '-movflags', '+faststart', '-t', f'{d:.3f}', dst], stdin=subprocess.PIPE)
    sz = W * H * 3
    last = None
    for i in range(n):
        fb = pf.stdout.read(sz)
        if len(fb) < sz:
            break
        bb = pb.stdout.read(sz)
        if len(bb) == sz:
            last = np.frombuffer(bb, np.uint8).reshape(H, W, 3)
        k = min(max((i / FPS - (end - 0.5)) / 0.5, 0), 1)
        fr = np.frombuffer(fb, np.uint8).reshape(H, W, 3)
        po.stdin.write(composite(fr, shade(last, k)).tobytes())
    po.stdin.close(); po.wait(); pf.kill(); pb.kill()
    print(json.dumps(dict(src=src, duree=round(d, 2), carton=end, fonds=clips)))


def cover(src, dst, image):
    W, H = 1080, 1350
    path, st, _ = parse(image)
    rd = lambda args: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', *args, '-frames:v', '1', '-f', 'rawvideo',
                                                    '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout,
                                    np.uint8).reshape(H, W, 3)
    bg = rd(['-ss', f'{st:.3f}', '-i', path, '-vf', f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"])
    fg = rd(['-i', src, '-vf', f'scale={W}:{H}'])
    out = composite(fg, shade(bg, 0), tol=32)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-i', '-',
                    '-q:v', '2', dst], input=out.tobytes(), check=True)


if __name__ == '__main__':
    if sys.argv[1].endswith('.jpg'):
        cover(sys.argv[1], sys.argv[2], sys.argv[3])
    else:
        main(sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4:])
