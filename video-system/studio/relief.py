"""Le relief d'une image : une photo donne sa carte de profondeur (blanc = près, noir = loin).
python3 studio/relief.py photo.jpg -o relief.png [--apercu planche.jpg]

Depth Anything V2 Small (Apache 2.0, voir LICENCES.md), sur processeur, par onnxruntime. Profondeur relative, pas en mètres.
La carte est un PNG 16 bits à la taille de la photo. Pas de filtre guidé : essayé le 29 décembre 2026, il hérisse les contours."""
import argparse, hashlib, os, subprocess, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps

REVISION = "4472b7362082ad9968fee890ca0f1e5aca36b93d"
ADRESSE = f"https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/{REVISION}/onnx/model.onnx"
EMPREINTE = "afb6a5c28f3b6bf1618c6e43f02073ef9dfdc70e937502d51603e57b0a1df10c"
MODELE = Path(os.environ.get("STUDIO_MODELES", Path.home() / ".cache/studio")) / "depth-anything-v2-small.onnx"
_session = None


def modele():
    """Télécharge le modèle une fois (99 Mo), vérifie son empreinte, garde la session ouverte."""
    global _session
    if _session is None:
        import onnxruntime as ort
        if not MODELE.exists():
            MODELE.parent.mkdir(parents=True, exist_ok=True)
            tmp = MODELE.with_suffix(f".{os.getpid()}.tmp")
            subprocess.run(["curl", "-sSfL", "--retry", "3", "-o", tmp, ADRESSE], check=True)
            if hashlib.sha256(tmp.read_bytes()).hexdigest() != EMPREINTE:
                tmp.unlink()
                raise SystemExit("Modèle refusé : l'empreinte du fichier téléchargé n'est pas celle attendue.")
            tmp.rename(MODELE)
        _session = ort.InferenceSession(str(MODELE), providers=["CPUExecutionProvider"])
    return _session


def relief(image, cote=518):
    """image : PIL. Rend un tableau (hauteur, largeur) de 0 (loin) à 1 (près)."""
    im = ImageOps.exif_transpose(image).convert("RGB")
    k = cote / min(im.size)
    l, h = (max(14, round(v * k / 14) * 14) for v in im.size)
    x = np.asarray(im.resize((l, h), Image.BICUBIC), np.float32) / 255
    x = (x - np.float32([0.485, 0.456, 0.406])) / np.float32([0.229, 0.224, 0.225])
    s = modele()
    d = np.squeeze(s.run(None, {s.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0])
    d = (d - d.min()) / max(float(d.max() - d.min()), 1e-6)
    return np.clip(np.asarray(Image.fromarray(d.astype(np.float32)).resize(im.size, Image.BICUBIC)), 0, 1)


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("image"); p.add_argument("-o", "--sortie", required=True); p.add_argument("--apercu")
    a = p.parse_args()
    t = time.time()
    im = ImageOps.exif_transpose(Image.open(a.image)).convert("RGB")
    d = relief(im)
    Image.fromarray((d * 65535).astype(np.uint16)).save(a.sortie)
    if a.apercu:
        pl = Image.new("RGB", (im.width * 2, im.height))
        pl.paste(im, (0, 0)); pl.paste(Image.fromarray((d * 255).astype(np.uint8)), (im.width, 0))
        pl.save(a.apercu, quality=88)
    print(f"{a.sortie} : {im.width} × {im.height}, {time.time() - t:.1f} s")


if __name__ == "__main__":
    main()
