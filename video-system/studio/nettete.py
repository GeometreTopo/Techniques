"""Une petite image devient nette en 1080 × 1920, sans être repeinte : notre Astra 2 (Topaz Labs).
python3 studio/nettete.py image.png -o nette.jpg [--creation 0] [--taille 1080 1920]

--creation est leur réglage « creativity » : 0, fidèle (RealPLKSR, celui du logiciel photo darktable) ; 1, matière ajoutée (Real-ESRGAN).
Au-dessus de 0 : images générées seulement, jamais une photo de terrain, une borne ou un plan. Une minute par image de 576 × 1024.
À passer sur l'image AVANT le mouvement (plan.py) : la vidéo ne scintille pas, puisque c'est la même image d'un bout à l'autre.
Une vidéo générée (.mp4) se donne aussi, avec --creation 1 : cinq secondes par image."""
import argparse, hashlib, json, os, subprocess, time, urllib.request
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageOps

HF = "https://huggingface.co/{}/resolve/{}/{}"
MODELES = {  # nom : (adresse à version fixée, SHA-256, côté de tuile ; aucun : l'image entière)
    "fidele": (HF.format("darktable-org/upscale-realplksr-onnx", "0bb636eeeed5fffd256571c3cc440d9fdf62467e", "onnx/model_x4.onnx"), "8ce692652494e2e5c31e1f7c7ab61eb084e9a450cde727a374f5d6746cfe054b", 256),
    "matiere": (HF.format("Heliosoph/realesrgan-onnx", "488e5dda07333179f229a6205d92135eea4c25e9", "realesr-general-x4v3.onnx"), "09b757accd747d7e423c1d352b3e8f23e77cc5742d04bae958d4eb8082b76fa4", None)}
BORD = 24                                     # pixels de la petite image calculés deux fois, pour qu'aucune couture ne se voie


def poids(nom):
    url, somme, _ = MODELES[nom]
    p = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "studio/nettete" / f"{nom}.onnx"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True); t = p.with_suffix(f".{os.getpid()}")
        urllib.request.urlretrieve(url, t)
        if hashlib.sha256(t.read_bytes()).hexdigest() != somme:
            t.unlink(); raise SystemExit(f"Modèle « {nom} » : empreinte inattendue, fichier refusé.")
        t.replace(p)
    return str(p)


@lru_cache(None)
def session(nom):
    import onnxruntime as ort
    s = ort.InferenceSession(poids(nom), providers=["CPUExecutionProvider"])
    return lambda x: s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0].transpose(1, 2, 0)


def fois_quatre(im, nom):
    """L'image agrandie quatre fois, d'un coup ou tuile par tuile."""
    passer, cote = session(nom), MODELES[nom][2]
    x = np.asarray(im, np.float32) / 255; h, w = x.shape[:2]; b = BORD * 4
    if not cote: return passer(np.pad(x, ((BORD, BORD), (BORD, BORD), (0, 0)), mode="symmetric"))[b:-b, b:-b].clip(0, 1) * 255
    pas = cote - 2 * BORD; y = np.zeros((h * 4, w * 4, 3), np.float32)
    x = np.pad(x, ((BORD, BORD + pas), (BORD, BORD + pas), (0, 0)), mode="symmetric")
    for i in range(0, h, pas):
        for j in range(0, w, pas):
            c = y[i * 4:(i + pas) * 4, j * 4:(j + pas) * 4]
            c[:] = passer(x[i:i + cote, j:j + cote])[b:b + c.shape[0], b:b + c.shape[1]]
    return y.clip(0, 1) * 255


def agrandir(im, taille=(1080, 1920), creation=0.0):
    """L'image, mêmes proportions, assez grande pour couvrir « taille ». Déjà assez grande : rendue telle quelle."""
    im = im.convert("RGB"); k = max(taille[0] / im.width, taille[1] / im.height)
    if k <= 1: return im
    but = (round(im.width * k), round(im.height * k)); y = 0
    for nom, part in (("fidele", 1 - creation), ("matiere", creation)):
        if part > 0: y = y + part * fois_quatre(im, nom)
    y = np.asarray(Image.fromarray((y + 0.5).astype(np.uint8)).resize(but, Image.LANCZOS), np.float32)
    # les couleurs restent celles de l'image de départ : on ne garde des modèles que le détail
    doux = ImageFilter.GaussianBlur(6 * k)
    flou = lambda z: np.asarray(z.filter(doux), np.float32)
    y += flou(im.resize(but, Image.LANCZOS)) - flou(Image.fromarray(y.clip(0, 255).astype(np.uint8)))
    return Image.fromarray((y.clip(0, 255) + 0.5).clip(0, 255).astype(np.uint8))


def agrandir_video(source, sortie, taille=(1080, 1920), creation=1.0):
    """Un plan généré, image par image, même cadence, son gardé. Compter 5 s par image à --creation 1, dix fois plus en dessous."""
    v = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,avg_frame_rate", "-of", "json", str(source)], capture_output=True, text=True, check=True).stdout)["streams"][0]
    l, h = v["width"], v["height"]; lire = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(source), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); ecrire = None; n = 0
    while len(b := lire.stdout.read(l * h * 3)) == l * h * 3:
        im = ImageOps.fit(agrandir(Image.frombytes("RGB", (l, h), b), taille, creation), taille, Image.LANCZOS); n += 1
        ecrire = ecrire or subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "{}x{}".format(*taille), "-r", v["avg_frame_rate"], "-i", "-", "-i", str(source), "-map", "0:v", "-map", "1:a?",
                                             "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(sortie)], stdin=subprocess.PIPE)
        ecrire.stdin.write(im.tobytes())
    if not ecrire: raise SystemExit(f"Aucune image lue dans {source}")
    ecrire.stdin.close()
    if ecrire.wait(): raise SystemExit("L'encodage a échoué.")
    return n


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("image"); p.add_argument("-o", "--sortie", required=True)
    p.add_argument("--creation", type=float, default=0.0); p.add_argument("--taille", type=int, nargs=2, default=(1080, 1920))
    a = p.parse_args(); t = time.time()
    if not 0 <= a.creation <= 1: p.error("--creation : de 0 à 1")
    if Path(a.image).suffix.lower() in (".mp4", ".mov", ".webm"): return print(f"{a.sortie} : {agrandir_video(a.image, a.sortie, tuple(a.taille), a.creation)} images, {time.time() - t:.0f} s")
    im = agrandir(Image.open(a.image), a.taille, a.creation); im.save(a.sortie, quality=95)
    print(f"{a.sortie} : {im.width} × {im.height}, {time.time() - t:.0f} s")


if __name__ == "__main__":
    main()
