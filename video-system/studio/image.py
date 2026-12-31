"""Une consigne donne une image, chez nous, sans quota (étape 13 b) : Ming-Image 0.2, licence MIT.
bash studio/installer-image.sh                                       # une fois par session, environ 20 min
python3 studio/image.py consigne.txt -o image.jpg [--graine 7] [--largeur 576 --hauteur 1024] [--etapes 11]

La consigne s'écrit en anglais, complète : style, sujet, action, objets avec leurs mesures, décor, lumière, « without lettering ».
Une phrase courte donne une image fausse (essais/13a-consigne.jpg). Compter 22 à 27 min en 576 × 1024 ; ne rien lancer de lourd en même temps.
Image générée : jamais une vraie personne, étiquette « contenu IA » à la publication."""
import argparse, os, subprocess, sys, tempfile, time
from pathlib import Path
from PIL import Image

D = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "geometre-topo/images-ia-2"
MODELES = {"dit_path": "Ming-Image-0.2-Design-Q6_K.gguf", "text_path": "Ming-Image-0.2-Design-TE-Q3_K_M.gguf",
           "tokenizer_path": "tokenizer.json", "vae_path": "ming_image_vae_bf16.safetensors"}


def processeur():
    """Ce que sait faire ce processeur. Le moteur est compilé pour lui seul ; une session longue change parfois de machine, et il s'arrête alors net (« invalid opcode »)."""
    f = next((l for l in Path("/proc/cpuinfo").read_text().splitlines() if l.startswith("flags")), "").split()
    return " ".join(sorted(x for x in f if x.startswith(("avx", "amx", "fma", "f16c", "bmi", "sse4"))))


def manque():
    """Ce qui empêche de dessiner ici : moteur ou modèles absents, ou moteur compilé pour un autre processeur."""
    m = [str(p) for p in (D / "sdcpp/build/bin/sd-cli", *(D / "modeles" / f for f in MODELES.values())) if not p.exists()]
    n = D / "processeur.txt"
    return m or ([] if n.exists() and n.read_text().strip() == processeur() else ["le moteur a été compilé pour un autre processeur"])


def dessiner(consigne, sortie, graine=7, largeur=576, hauteur=1024, etapes=11):
    if largeur % 16 or hauteur % 16:
        raise SystemExit("Largeur et hauteur : des multiples de 16.")
    moteur = D / "sdcpp/build/bin/sd-cli"
    if manque(): raise SystemExit(f"Il manque : {', '.join(manque())}. Lancer : bash video-system/studio/installer-image.sh")
    with tempfile.TemporaryDirectory() as t:
        brut = Path(t) / "brut.png"
        v = {k: D / "modeles" / f for k, f in MODELES.items()}
        v |= dict(output_path=brut, prompt=" ".join(consigne.split()), seed=graine, width=largeur, height=hauteur, steps=etapes)
        c = [moteur, "-M", "dgl", "--mmap", "-t", str(os.cpu_count()), "--script", Path(__file__).with_name("image.dgl")]
        for k, x in v.items():
            c += ["--dgl-arg", f"{k}={x}"]
        r = subprocess.run(c, capture_output=True, text=True, errors="replace")
        if r.returncode or not brut.exists():
            raison = {-4: "instruction inconnue de ce processeur", -9: "mémoire pleine"}.get(r.returncode, f"code {r.returncode}")
            raise SystemExit(f"Le moteur a échoué ({raison}) :\n" + r.stderr[-900:])
        im = Image.open(brut).convert("RGBA")
    if Path(sortie).suffix.lower() != ".png":                 # le PNG garde le fond transparent
        fond = Image.new("RGBA", im.size, "white"); fond.alpha_composite(im); im = fond.convert("RGB")
    im.save(sortie, **({} if Path(sortie).suffix.lower() == ".png" else {"quality": 93}))
    return im


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("consigne", help="fichier texte, ou la consigne elle-même")
    p.add_argument("-o", "--sortie", required=True); p.add_argument("--graine", type=int, default=7)
    p.add_argument("--largeur", type=int, default=576); p.add_argument("--hauteur", type=int, default=1024); p.add_argument("--etapes", type=int, default=11)
    a = p.parse_args(); t = time.time()
    texte = Path(a.consigne).read_text() if len(a.consigne) < 200 and Path(a.consigne).is_file() else a.consigne
    im = dessiner(texte, a.sortie, a.graine, a.largeur, a.hauteur, a.etapes)
    print(f"{a.sortie} : {im.width} × {im.height}, {time.time() - t:.0f} s")


if __name__ == "__main__":
    main()
