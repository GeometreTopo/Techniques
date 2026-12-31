"""Relance les étapes 3 et 4 : onze mouvements, sur une scène fabriquée dont on connaît la réponse, puis la commande sur une photo de terrain.
python3 video-system/studio/test_plan.py"""
import subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from plan import H, L, MOUVEMENTS, images

ok = True
def dire(bon, texte):
    global ok
    ok &= bool(bon); print("ok " if bon else "NON", texte)

# Un poteau rouge, près ; un sol gris tacheté, loin, avec deux repères bleus ; un cadre magenta au bord : s'il s'étale, on lit hors de la photo.
g = np.random.default_rng(1)
sol = np.asarray(Image.fromarray(g.integers(0, 256, (H, L), np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32)
photo = np.repeat(np.clip((sol - sol.mean()) * 5 + 128, 0, 255)[..., None], 3, 2).astype(np.uint8)
prof = np.full((H, L), 0.1, np.float32)
for y in (760, 1240): photo[y - 14:y + 14, 286:314] = (20, 20, 230)
photo[600:1400, 600:680] = (220, 20, 20); prof[600:1400, 600:680] = 0.9
photo[:2] = photo[-2:] = (255, 0, 255); photo[:, :2] = photo[:, -2:] = (255, 0, 255)
CENTRE = (640 / L, 1000 / H)

def mesures(im):
    a = im.astype(int); rouge = (a[..., 0] - a[..., 1] > 100) & (a[..., 2] < 120); bleu = (a[..., 2] - a[..., 0] > 110) & (a[..., 1] < 120)
    ry, rx = np.nonzero(rouge); by, bx = np.nonzero(bleu); haut = by < np.median(by) if len(by) else by > 0
    ligne = rouge[int(np.median(ry))]
    return dict(x=rx.mean(), y=ry.mean(), larg=ligne.sum(), fx=bx.mean() if len(bx) else np.nan, fy=by.mean() if len(by) else np.nan,
                ecart=by[~haut].mean() - by[haut].mean() if len(by) else np.nan, bord=((a[..., 0] > 200) & (a[..., 2] > 200) & (a[..., 1] < 90)).mean())

R, I = {}, {}
for n in MOUVEMENTS:
    I[n] = list(images(Image.fromarray(photo), prof, n, centre=CENTRE, seulement=[0, 42, 89])); R[n] = [mesures(i) for i in I[n]]
va = lambda n, k: R[n][2][k] - R[n][0][k]
dire(max(m["bord"] for v in R.values() for m in v) < 0.006, "aucun mouvement ne lit hors de la photo")
dire(np.abs(I["avancee"][0].astype(int) - photo).mean() < 4 and np.abs(I["recul"][2].astype(int) - photo).mean() < 4, "l'avancée part de la photo, le recul y arrive")
dire(R["avancee"][2]["larg"] / 80 > 1.12, f"avancée : le poteau grandit de {R['avancee'][2]['larg'] / 80 - 1:.0%}")
for n, k, f, s in (("gauche", "x", "fx", 1), ("droite", "x", "fx", -1), ("montee", "y", "fy", 1), ("descente", "y", "fy", -1)):
    dire(s * va(n, k) > 1.8 * s * va(n, f) > 0, f"{n} : le poteau bouge de {va(n, k):+.0f} px, le fond de {va(n, f):+.0f}")
dire(abs(va("orbite", "x")) < 14 and abs(va("orbite", "fx")) > 30, f"orbite : le sujet reste ({va('orbite', 'x'):+.0f} px), le fond tourne ({va('orbite', 'fx'):+.0f})")
p = [m["larg"] for m in R["plongee"]]
dire(p[2] / p[0] > 1.4 and (p[1] - p[0]) > 0.85 * (p[2] - p[0]), f"plongée : × {p[2] / p[0]:.2f}, presque tout avant la moitié du plan")
v = R["vertige"]; dire(abs(v[2]["larg"] / v[0]["larg"] - 1) < 0.03 and v[2]["ecart"] / v[0]["ecart"] > 1.06, f"vertige : sujet × {v[2]['larg'] / v[0]['larg']:.2f}, fond × {v[2]['ecart'] / v[0]['ecart']:.2f}")
t = [abs(R["main"][j]["x"] - R["main"][i]["x"]) for i, j in ((0, 1), (1, 2))]; dire(0.5 < max(t) < 30, f"main tenue : {max(t):.0f} px au plus")
m = [abs(q["x"] - L / 2) for q in R["regard"]]; dire(m[0] > 100 and m[2] < 60, f"regard : le sujet passe de {m[0]:.0f} à {m[2]:.0f} px du milieu")
a = I["gauche"][2]; x = np.flatnonzero((a[1000, :, 0].astype(int) - a[1000, :, 1]) > 100)[0]
traine = lambda z: np.abs(np.diff(z.astype(float), axis=1)).mean(); r = traine(a[800:1200, x - 50:x - 6, 1]) / traine(a[800:1200, x - 240:x - 140, 1])
dire(0.6 < r < 1.4, f"le fond découvert a le grain du fond : rapport {r:.2f}")

P = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
    subprocess.run([sys.executable, P / "plan.py", next(P.parent.glob("projets/026-*/medias/borne.jpg")), "orbite", "--duree", "0.5", "-o", f"{d}/p.mp4"], check=True, stdout=subprocess.DEVNULL)
    v = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=width,height,r_frame_rate,nb_read_frames", "-of", "csv=p=0", f"{d}/p.mp4"], capture_output=True, text=True).stdout.strip()
dire(v == "1080,1920,30/1,15", f"vidéo : {v}")
sys.exit(not ok)
