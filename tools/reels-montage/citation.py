#!/usr/bin/env python3
"""Reel « témoignage en citations » : la voix du témoin, sa phrase écrite entre guillemets,
sur un fond de paysages du Canada (vidéos enchaînées en fondu, voile marine), puis le carton final habituel.
python3 citation.py spec.json sortie/
spec = {
 "id", "who", "whosub", "q", "sig",            # couverture + signature des citations
 "src": "audio source",
 "fonds": ["clip.mp4@début", "photo.jpg", ...],
 "cards": [ {"text": "citation affichée", "clips": [[début, fin], ...]} ]   # temps dans la source
}
Produit sortie/<id>.mp4 et sortie/<id>.jpg (couverture 1080x1350)."""
import json, sys, os, subprocess, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from paysage import background  # fonds vidéo / photos en fondu + voile marine
import paysage
paysage.SHADE = '0x17133d@0.52'

FPS, COVER, OUTRO = 30, 1.6, 2.6
GAP, CARD_GAP, PAUSE, FADE = 0.25, 0.35, 0.6, 0.22
LOGO = os.path.join(HERE, '..', '..', 'assets', 'social', 'logo', 'workin-group-blanc.png')


def run(c):
    subprocess.run(c, check=True)


def frames(states, out):
    js = r"""
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const st=JSON.parse(fs.readFileSync(process.argv[2]));const b=await chromium.launch();
for(const s of st){const p=await b.newPage({viewport:{width:1080,height:s.h||1920}});
 await p.goto('file://'+process.argv[3]);await p.evaluate(()=>document.fonts.ready);
 await p.evaluate(d=>render(d),s);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(80);
 await p.screenshot({path:s.file,omitBackground:!s.opaque,type:s.file.endsWith('.jpg')?'jpeg':'png',quality:s.file.endsWith('.jpg')?92:undefined});await p.close();}
await b.close();})();"""
    jp = os.path.join(out, 'f.js'); open(jp, 'w').write(js)
    sp = os.path.join(out, 'st.json'); json.dump(states, open(sp, 'w'), ensure_ascii=False)
    run(['node', jp, sp, os.path.join(HERE, 'citation.html')])


def main(spec, outdir):
    sp = json.load(open(spec))
    os.makedirs(outdir, exist_ok=True)
    tmp = os.path.join(outdir, 'tmp_' + sp['id']); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    logo = 'file://' + os.path.abspath(LOGO)
    # chronologie
    t, parts, shows = COVER, [], []
    if 'clips' in sp:
        # forme longue : extraits suivis, chaque extrait découpé en plusieurs citations
        # clips = [{"s", "e", "cards": [[instant source où la citation apparaît, texte], ...]}]
        cards = []
        # coupe « nette » : extraits bout à bout, sans blanc ni fondu (le bruit de fond reste continu)
        nette = sp.get('coupe') == 'nette'
        for ci, c in enumerate(sp['clips']):
            if ci and not nette:
                t += CARD_GAP
            off = t - c['s']
            parts.append((c['s'], c['e'], t))
            for k, (at, txt) in enumerate(c['cards']):
                cards.append(dict(text=txt, t=t if k == 0 else at + off))
            t += c['e'] - c['s']
        sp['cards'] = cards
        shows = [(c['t'], None) for c in cards]
    else:
        for ci, c in enumerate(sp['cards']):
            if ci:
                t += CARD_GAP
            t0 = t
            for k, (s, e) in enumerate(c['clips']):
                if k:
                    t += GAP
                parts.append((s, e, t)); t += e - s
            shows.append((t0, t))
    end_speech = t + (0 if sp.get('coupe') == 'nette' else PAUSE)
    # bornes d'affichage : chaque carte reste jusqu'au début de la suivante
    disp = []
    for i, (a, b) in enumerate(shows):
        st = COVER if i == 0 else disp[-1][1]
        en = shows[i + 1][0] - 0.12 if i + 1 < len(shows) else end_speech
        disp.append((st, en))
    # images
    states = [dict(mode='cover', who=sp['who'], whosub=sp['whosub'], q=sp['q'], logo=logo, file=os.path.join(tmp, 'cover.png'))]
    for i, c in enumerate(sp['cards']):
        states.append(dict(mode='card', text=c['text'], sig=sp['sig'], logo=logo, file=os.path.join(tmp, f'c{i:02d}.png')))
    states.append(dict(mode='cover', h=1350, who=sp['who'], whosub=sp['whosub'], q=sp['q'], logo=logo, file=os.path.join(tmp, 'cover45.png')))
    frames(states, tmp)
    # carton final : gabarit habituel
    json.dump([dict(mode='outro', theme='temoignage', file='outro.png')], open(os.path.join(tmp, 'o.json'), 'w'))
    run(['node', os.path.join(HERE, 'frames.js'), os.path.join(tmp, 'o.json'), tmp])
    # vidéo principale : fond + calques
    ins, flt = background(sp['fonds'], end_speech)
    n = len(sp['fonds'])
    enc = ['-c:v', 'libx264', '-profile:v', 'high', '-crf', '21', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', str(FPS)]
    # 1) fond seul (une fois), 2) un fichier par citation (fond + calque en fondu), 3) concaténation sans réencodage
    bg_mp4 = os.path.join(tmp, 'bg.mp4')
    flt.append('[bg]format=yuv420p[vout]')
    run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(flt), '-map', '[vout]', '-t', f'{end_speech:.3f}',
         '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', str(FPS), bg_mp4 + '.tmp.mp4'])
    os.replace(bg_mp4 + '.tmp.mp4', bg_mp4)
    ovl = [('cover.png', 0, COVER)] + [(f'c{i:02d}.png', a, b) for i, (a, b) in enumerate(disp)]
    # bornes calées sur les images (évite les décalages au raccord)
    fr = lambda x: round(x * FPS) / FPS
    segs = []
    for k, (f, a, b) in enumerate(ovl):
        a, b = fr(a), fr(b)
        d = b - a
        fi = '' if k == 0 else f',fade=t=in:st=0:d={FADE}:alpha=1'
        fo = f',fade=t=out:st={d - FADE:.3f}:d={FADE}:alpha=1' if k < len(ovl) - 1 else ''
        seg = os.path.join(tmp, f'seg{k:03d}.mp4')
        run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.4f}', '-i', bg_mp4, '-loop', '1', '-framerate', str(FPS), '-i', os.path.join(tmp, f),
             '-filter_complex', f'[1:v]format=rgba{fi}{fo}[o];[0:v][o]overlay=0:0:shortest=1,format=yuv420p[v]', '-map', '[v]',
             '-t', f'{d:.4f}', *enc, seg + '.tmp.mp4'])
        os.replace(seg + '.tmp.mp4', seg)
        segs.append(seg)
    out_mp4 = os.path.join(tmp, 'outro.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(tmp, 'outro.png'), '-vf',
         f'format=yuv420p,loop=-1:1,trim=duration={OUTRO}', *enc, out_mp4])
    open(os.path.join(tmp, 'l.txt'), 'w').write(''.join(f"file '{s}'\n" for s in segs) + f"file '{out_mp4}'\n")
    vid = os.path.join(tmp, 'v.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(tmp, 'l.txt'), '-c', 'copy', vid])
    # son : voix + jingles
    total = end_speech + OUTRO
    f, seq = [], []
    if sp.get('coupe') == 'nette':
        # blanc de couverture puis extraits collés (micro-fondu de 5 ms contre les clics, inaudible)
        f.append(f"anullsrc=r=48000:cl=mono,atrim=0:{COVER}[c0]"); seq.append('[c0]')
        for i, (s, e, at) in enumerate(parts):
            f.append(f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=mono,"
                     f"afade=t=in:d=0.005,afade=t=out:st={e - s - 0.005:.3f}:d=0.005[a{i}]")
            seq.append(f'[a{i}]')
        f.append(''.join(seq) + f"concat=n={len(seq)}:v=0:a=1,apad=whole_dur={total:.3f},"
                 f"highpass=f=80,loudnorm=I=-15:TP=-1.5:LRA=11[v]")
    else:
        for i, (s, e, at) in enumerate(parts):
            f.append(f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={max(e - s - 0.06, 0)}:d=0.06,"
                     f"adelay={int(at * 1000)}:all=1[a{i}]")
            seq.append(f'[a{i}]')
        f.append(''.join(seq) + f"amix=inputs={len(seq)}:normalize=0:duration=longest,apad=whole_dur={total:.3f},"
                 f"highpass=f=80,aformat=sample_rates=48000:channel_layouts=mono,loudnorm=I=-15:TP=-1.5:LRA=11[v]")
    # en deux temps (voix seule, puis musique) : en un seul graphe, loudnorm + amix effaçaient la fin de la voix
    voix = os.path.join(tmp, 'voix.wav')
    run(['ffmpeg', '-v', 'error', '-y', '-i', sp['src'], '-filter_complex', ';'.join(f), '-map', '[v]', '-ar', '48000', '-ac', '1',
         '-t', f'{total:.3f}', voix])
    wav = os.path.join(tmp, 'a.wav')
    run(['ffmpeg', '-v', 'error', '-y', '-i', voix, '-i', os.path.join(HERE, 'jingle_intro.wav'), '-i', os.path.join(HERE, 'jingle_outro.wav'),
         '-filter_complex', f"[1:a]volume=0.9[j1];[2:a]volume=0.9,adelay={int(end_speech * 1000)}:all=1[j2];"
                            f"[0:a][j1][j2]amix=inputs=3:duration=first:normalize=0[m]",
         '-map', '[m]', '-ar', '48000', '-t', f'{total:.3f}', wav])
    mp4 = os.path.join(outdir, sp['id'] + '.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-i', vid, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k',
         '-t', f'{total:.3f}', '-movflags', '+faststart', mp4 + '.tmp.mp4'])
    os.replace(mp4 + '.tmp.mp4', mp4)
    # couverture 4:5 : premier fond + calque
    f0 = sp['fonds'][0]; p, _, st = f0.partition('@')
    bgj = os.path.join(tmp, 'cbg.png')
    pre = ['-ss', st or '0', '-i', p] if not p.lower().endswith(('.jpg', '.png')) else ['-i', p]
    run(['ffmpeg', '-v', 'error', '-y', *pre, '-frames:v', '1', '-vf',
         f"scale=1080:1350:force_original_aspect_ratio=increase,crop=1080:1350,setsar=1,drawbox=x=0:y=0:w=iw:h=ih:color={paysage.SHADE}:t=fill", bgj])
    run(['ffmpeg', '-v', 'error', '-y', '-i', bgj, '-i', os.path.join(tmp, 'cover45.png'), '-filter_complex', '[0][1]overlay=0:0',
         '-q:v', '2', os.path.join(outdir, sp['id'] + '.jpg')])
    print(mp4, f'{total:.1f}s', len(sp['cards']), 'citations')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
