"""Relance l'outil de l'étape 13 b en tout petit (256 × 256, 4 étapes) : la chaîne marche-t-elle, et obéit-elle à la couleur demandée ?
python3 video-system/studio/test_image.py       (il faut avoir lancé installer-image.sh)"""
import sys, tempfile, time
from pathlib import Path
import numpy as np
from PIL import Image
from image import dessiner

with tempfile.TemporaryDirectory() as t:
    d = time.time(); f = Path(t) / "essai.jpg"
    dessiner("Photograph of one large ripe red tomato filling the frame, on a plain white background, soft light, without lettering.", f, largeur=256, hauteur=256, etapes=4)
    a = np.asarray(Image.open(f), np.float32)
c = a[96:160, 96:160].mean((0, 1)); bon = a.shape == (256, 256, 3) and c[0] > c[1] + 50 and c[0] > c[2] + 50
print(f"{'ok ' if bon else 'NON'} centre de l'image rouge : {c.round()}, {time.time() - d:.0f} s")
sys.exit(not bon)
