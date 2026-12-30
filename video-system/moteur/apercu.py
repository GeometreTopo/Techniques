#!/usr/bin/env python3
"""Aperçu rapide sans encoder la vidéo : quelques images fixes, assemblées en planche.

    python3 moteur/apercu.py projets/<p>                     # une image par scène (fin de la phrase)
    python3 moteur/apercu.py projets/<p> --scenes 1,5,12     # seulement ces scènes
    python3 moteur/apercu.py projets/<p> --temps 0.5,3.2     # instants absolus (s)
    python3 moteur/apercu.py projets/<p> --scene 3 --pas 0.5 # une scène, une image toutes les 0,5 s
    python3 moteur/apercu.py projets/<p> --mot borne         # l'image de chaque instant où la voix dit borne, borner, bornage : une borne doit s'y voir

Sortie : sortie/<p>-apercu/planche.jpg (et les images une à une).
"""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
import rendu

ap = argparse.ArgumentParser()
ap.add_argument("projet"); ap.add_argument("--scenes"); ap.add_argument("--temps"); ap.add_argument("--scene", type=int)
ap.add_argument("--pas", type=float, default=0.5); ap.add_argument("--largeur", type=int, default=270)
ap.add_argument("--couverture", action="store_true"); ap.add_argument("--mot")
a = ap.parse_args()

v = rendu.Video(a.projet, brouillon=True)
nom = os.path.basename(os.path.abspath(a.projet).rstrip("/"))
sortie = os.path.join(rendu.RACINE, "sortie", nom + "-apercu"); os.makedirs(sortie, exist_ok=True)

instants = []          # (idx, t, étiquette)
if a.temps:
    for T in (float(x) for x in a.temps.split(",")):
        idx = max(i for i, sc in enumerate(v.scenes) if sc["_debut"] <= T + 1e-9); instants.append((idx, T - v.scenes[idx]["_debut"], f"{T:.1f} s"))
elif a.mot:
    dit = lambda m: rendu.normalise(m).split("'")[-1].startswith(rendu.normalise(a.mot))
    instants = [(i, (d + f) / 2, f"{sc['_debut'] + d:.1f} s {m}") for i, sc in enumerate(v.scenes) for m, d, f in sc["_mots"] if dit(m)]
    if not instants: sys.exit(f"« {a.mot} » : jamais dit dans ce film")
elif a.scene:
    sc = v.scenes[a.scene - 1]; t = 0.0
    while t < sc["_duree"]: instants.append((a.scene - 1, t, f"sc {a.scene} +{t:.1f}")); t += a.pas
else:
    choix = [int(x) - 1 for x in a.scenes.split(",")] if a.scenes else range(len(v.scenes))
    for i in choix:
        sc = v.scenes[i]
        t = min(sc["_duree"] - 0.5, (sc["_mots"][-1][2] if sc["_mots"] else sc["_duree"] * 0.6) + 0.2)
        instants.append((i, t, f"scène {i + 1}"))

images = []
for k, (idx, t, et) in enumerate(instants):
    arr = v.image_scene(idx, t)
    im = Image.fromarray(arr, "RGBA").convert("RGB"); im.save(os.path.join(sortie, f"img{k + 1:02d}.jpg"), quality=90)
    images.append((im, et))
if a.couverture and v.sb.get("couverture"):
    im = Image.fromarray(v.image_couverture(), "RGBA").convert("RGB"); images.append((im, "couverture"))

w = a.largeur; h = int(w * 16 / 9); col = min(8, len(images)); lig = (len(images) + col - 1) // col
pl = Image.new("RGB", (col * (w + 6) + 6, lig * (h + 26) + 6), (20, 20, 20)); d = ImageDraw.Draw(pl)
try: fnt = ImageFont.truetype(os.path.join(rendu.RACINE, "polices", "Inter-Bold.otf"), 15)
except Exception: fnt = None
for i, (im, et) in enumerate(images):
    x, y = 6 + (i % col) * (w + 6), 6 + (i // col) * (h + 26)
    pl.paste(im.resize((w, h)), (x, y)); d.text((x + 4, y + h + 4), et, fill=(240, 200, 40), font=fnt)
pl.save(os.path.join(sortie, "planche.jpg"), quality=88)
print(os.path.join(sortie, "planche.jpg"))
