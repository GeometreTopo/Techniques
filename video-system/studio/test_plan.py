"""Relance l'étape 3 : l'avancée, sur une scène fabriquée dont on connaît la réponse, puis sur une photo de terrain.
python3 video-system/studio/test_plan.py"""
import subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from plan import H, L, images

ok = True
def dire(bon, texte):
    global ok
    ok &= bool(bon); print("ok " if bon else "NON", texte)

# Un poteau rouge, près, devant un sol gris tacheté, loin.
g = np.random.default_rng(1)
sol = np.asarray(Image.fromarray(g.integers(0, 256, (H, L), np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32)
sol = np.clip((sol - sol.mean()) * 5 + 128, 0, 255)
photo = np.repeat(sol[..., None], 3, 2).astype(np.uint8)
prof = np.full((H, L), 0.1, np.float32)
photo[600:1500, 750:830] = (220, 20, 20); prof[600:1500, 750:830] = 0.9
debut, fin = images(Image.fromarray(photo), prof, force=0.2, seulement=[0, 89])
rouge = lambda im: (im[..., 0].astype(int) - im[..., 1]) > 100
larg = lambda im: rouge(im)[1000].sum()
dire(np.abs(debut.astype(int) - photo).mean() < 4, "la première image est la photo")
attendu = 80 / (1 - 0.2 * (0.3 + 0.7 * 0.9))
dire(abs(larg(fin) - attendu) < 6, f"le poteau grandit comme prévu : {larg(fin)} px pour {attendu:.0f}")
dire(rouge(fin).sum(0).astype(bool).sum() < attendu + 8, "aucun reste de poteau dans le fond")
x = np.flatnonzero(rouge(fin)[1000])[0]
decouvert, temoin = fin[800:1300, x - 45:x - 6, 1].astype(float), fin[800:1300, x - 300:x - 200, 1].astype(float)
traine = lambda a: np.abs(np.diff(a, axis=1)).mean()
r = traine(decouvert) / traine(temoin)
dire(0.7 < r < 1.4, f"le fond découvert a le grain du fond, sans traînée ni trou : rapport {r:.2f}")

# La commande complète, sur une vraie photo.
P = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as t:
    subprocess.run([sys.executable, P / "plan.py", next(P.parent.glob("projets/026-*/medias/borne.jpg")), "avancee", "--duree", "1", "-o", f"{t}/p.mp4"], check=True, stdout=subprocess.DEVNULL)
    v = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=width,height,r_frame_rate,nb_read_frames", "-of", "csv=p=0", f"{t}/p.mp4"], capture_output=True, text=True).stdout.strip()
dire(v == "1080,1920,30/1,30", f"vidéo : {v}")
sys.exit(not ok)
