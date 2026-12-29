"""Relance l'étape 2 : cartes de profondeur en moins d'une minute, et justes là où l'œil sait la réponse.
python3 video-system/studio/test_relief.py"""
import sys, time
from pathlib import Path
from PIL import Image
from relief import relief

P = Path(__file__).resolve().parent.parent / "projets"
# photo, puis zones (x, y, demi-côté) relevées à l'œil : la première doit être plus près que la seconde
CAS = [
    ("026-ce-mur-n-est-pas-la-limite/medias/borne.jpg", (400, 850, 40), (150, 700, 40), "borne devant le sol"),
    ("026-ce-mur-n-est-pas-la-limite/medias/canne.jpg", (200, 1090, 30), (600, 900, 40), "canne devant le sol"),
    ("004-leve-bornes-courbes-niveau/medias/photo-canne.jpg", (505, 800, 8), (400, 900, 30), "canne devant le champ"),
    ("016-montrez-nous-vos-limites/medias/terre-fixe.jpg", (540, 1800, 60), (540, 700, 60), "terre proche devant terre lointaine"),
]
ok = True
for f, a, b, nom in CAS:
    im = Image.open(P / f)
    t = time.time(); d = relief(im); t = time.time() - t
    pres, loin = (float(d[y - r:y + r, x - r:x + r].mean()) for x, y, r in (a, b))
    bon = d.shape == im.size[::-1] and t < 60 and 0 <= d.min() and d.max() <= 1 and pres > loin + 0.1
    ok &= bon
    print(f"{'ok ' if bon else 'NON'} {nom} : {pres:.2f} contre {loin:.2f}, {im.width} × {im.height}, {t:.1f} s")
sys.exit(not ok)
