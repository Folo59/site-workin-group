#!/usr/bin/env python3
"""Miniatures verticales 1080×1920 des Reels, à partir des couvertures 4:5 (1080×1350).

La couverture 4:5 est posée au centre, sans recadrage ; les bandes du haut et du bas
reprennent la même image agrandie et floutée, avec un fondu de 60 px aux raccords.
Dans la grille du profil Instagram (recadrage central 3:4 = 1080×1440),
la couverture 4:5 reste donc visible en entier.

Usage :
  python3 tools/reels-montage/couverture_9x16.py            # toutes les couvertures manquantes
  python3 tools/reels-montage/couverture_9x16.py --force    # tout régénérer
  python3 tools/reels-montage/couverture_9x16.py m08-partir-au-canada-par-ou-commencer.jpg
Entrée : assets/social/reels/covers/<nom>.jpg
Sortie : assets/social/reels/covers-9x16/<nom>.jpg
"""
import sys
from pathlib import Path
from PIL import Image, ImageFilter, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "assets/social/reels/covers"
DST = ROOT / "assets/social/reels/covers-9x16"
W, H = 1080, 1920


def build(src: Path, dst: Path) -> None:
    cover = Image.open(src).convert("RGB")
    if cover.size != (1080, 1350):
        cover = cover.resize((1080, round(1080 * cover.height / cover.width)), Image.LANCZOS)
    # fond : la couverture agrandie pour remplir 1080×1920, puis floutée
    scale = max(W / cover.width, H / cover.height)
    bg = cover.resize((round(cover.width * scale), round(cover.height * scale)), Image.LANCZOS)
    left, top = (bg.width - W) // 2, (bg.height - H) // 2
    bg = bg.crop((left, top, left + W, top + H)).filter(ImageFilter.GaussianBlur(40))
    # fondu de 60 px aux bords haut et bas de la couverture pour éviter une coupure nette
    mask = Image.new("L", cover.size, 255)
    draw, F = ImageDraw.Draw(mask), 60
    for i in range(F):
        a = round(255 * (i + 1) / F)
        draw.line([(0, i), (cover.width, i)], fill=a)
        draw.line([(0, cover.height - 1 - i), (cover.width, cover.height - 1 - i)], fill=a)
    bg.paste(cover, (0, (H - cover.height) // 2), mask)
    dst.parent.mkdir(parents=True, exist_ok=True)
    bg.save(dst, "JPEG", quality=88, optimize=True, progressive=True)


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--force" in sys.argv
    files = [SRC / a for a in args] if args else sorted(SRC.glob("*.jpg"))
    done = 0
    for f in files:
        out = DST / f.name
        if out.exists() and not force:
            continue
        build(f, out)
        done += 1
    print(f"{done} miniature(s) 1080×1920 écrite(s) dans {DST.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
