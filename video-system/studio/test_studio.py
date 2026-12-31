"""La commande unique, essayée comme un autre programme l'appellerait : python3 video-system/studio/test_studio.py [--complet]
Sans option : les gestes rapides et les refus, une minute. --complet : en plus, un vrai film de deux scènes, de la photo au fichier fini (deux minutes et demie)."""
import json, os, re, subprocess, sys, tempfile, time
from pathlib import Path
import numpy as np
from PIL import Image

ICI = Path(__file__).resolve().parent; VS = ICI.parent; T = Path(tempfile.mkdtemp(prefix="essai-studio-")); fautes = []
ENV = {**os.environ, "STUDIO_TRAVAUX": str(T / "travaux")}


def studio(*mots, code=0, js=True):
    """Lance la commande depuis un autre dossier. Vérifie son code de retour ; rend sa réponse."""
    r = subprocess.run([sys.executable, str(ICI / "studio.py"), *map(str, mots), *(["--json"] if js else [])], capture_output=True, text=True, cwd=T, env=ENV)
    if r.returncode != code: fautes.append(f"studio {' '.join(map(str, mots))[:70]} : code {r.returncode} au lieu de {code}\n{r.stdout[-300:]}{r.stderr[-300:]}")
    return json.loads(r.stdout) if js else r.stdout


def vrai(nom, ok):
    print("ok  " if ok else "NON ", nom, flush=True)
    if not ok: fautes.append(nom)


# ---- ce que la commande dit d'elle-même
etat = studio("etat"); vrai("état : neuf outils, chacun avec sa licence et son installation", len(etat) == 9 and all("(" in o["outil"] or "notre" in o["outil"] for o in etat.values()) and all(o["installer"] for o in etat.values()))
s = studio("services"); vrai("les sept services qu'il a nommés, quatre colonnes remplies", len(s) == 7 and all(len(v) == 4 and all(v.values()) for v in s.values()))
connues = set(re.findall(r"^    (\w+) ", studio("--help", js=False), re.M))
citees = {c.split()[0] for c in re.findall(r"`([a-z]+(?: [^`]*)?)`", " ".join(v["Chez nous"] for v in s.values()))}
vrai("toute commande citée dans SERVICES.md existe", citees <= connues and {"film", "plan", "voix"} <= citees)
vrai("catalogues", len(studio("catalogue", "mouvements")) == 11 and "voxcpm-femme" in studio("catalogue", "voix") and "@borne" in studio("catalogue", "elements"))

sys.path.insert(0, str(ICI)); import image
image.D = T / "faux-moteur"; [(q.parent.mkdir(parents=True, exist_ok=True), q.touch()) for q in (image.D / "sdcpp/build/bin/sd-cli", *(image.D / "modeles" / f for f in image.MODELES.values()))]
(image.D / "processeur.txt").write_text(image.processeur()); bon = image.manque(); (image.D / "processeur.txt").write_text("avx amx_tile")
vrai("moteur d'images : compilé pour un autre processeur, il est dit absent", bon == [] and "autre processeur" in image.manque()[0])

# ---- la consigne
c = studio("consigne", "@geometre measures @borne. The man looks at @borne", "--pour", "muse", "--mouvement", "orbite")
vrai("consigne : fiche de l'élément, nommé une seule fois, un seul plan, images jointes qui existent", "truncated pyramid" in c["consigne"] and c["consigne"].count("one tiny raw concrete") == 1 and "single continuous" in c["consigne"]
     and "@Image1" in c["consigne"] and len(c["images"]) == 2 and all((VS / i).exists() for i in c["images"]) and set(c["complete"]) == {"decor", "camera", "lumiere"})
vrai("consigne : ce que l'on refuse est signalé", studio("consigne", "A man without a hat")["remarques"] and not studio("consigne", "@geometre walks on @terre")["remarques"])
vrai("consigne : élément inconnu refusé", "Élément inconnu" in studio("consigne", "@maison", code=1)["erreur"])

# ---- les travaux : numéro, fiche, reprise, refus
g = np.random.default_rng(1); a, b = (Image.fromarray((np.ones((160, 90, 3)) * v + g.normal(0, 4, (160, 90, 3))).clip(0, 255).astype(np.uint8)) for v in (90, 170)); a.save(T / "a.png"); b.save(T / "b.png")
r = studio("retouche", "a.png", "b.png", "--zone", 0.5, 0, 1, 0.5, "--bord", 8, "--sans-accorder"); x = np.asarray(Image.open(r["sortie"]), float)
vrai("retouche : la zone vient du second, le reste ne bouge pas", r["id"] == "0001" and abs(x[20:60, 60:80].mean() - 170) < 3 and abs(x[100:, :40].mean() - 90) < 2)
r2 = studio("refaire", 1, "accorder=true", "-o", "r2.jpg"); x = np.asarray(Image.open(T / "r2.jpg"), float)
vrai("refaire : repart de la fiche, change un réglage, garde sa filiation", r2["parent"] == "0001" and r2["demande"]["accorder"] is True and abs(x[20:60, 60:80].mean() - 90) < 4)
vrai("un numéro remplace un fichier", studio("retouche", "0001", 2, "--zone", 0, 0, 1, 1)["etat"] == "fini")
vrai("refus : réglage inconnu, fichier absent, travail inconnu, dossier absent", all("erreur" in studio(*m, code=1) for m in (("refaire", 1, "couleur=3"), ("plan", "rien.jpg", "orbite"), ("attendre", 99), ("retouche", "a.png", "b.png", "--zone", 0, 0, 1, 1, "-o", "nulle/part.jpg"))))
Image.new("RGB", (50, 50)).save(T / "c.png"); e = studio("retouche", "a.png", "c.png", "--zone", 0, 0, 1, 1, code=1); vrai("un échec se dit, avec sa raison et sa fiche", e["etat"] == "echec" and "même taille" in e["erreur"])
f = studio("retouche", "a.png", "b.png", "--zone", 0, 0, 1, 1, "--fond"); vrai("--fond rend la main, attendre relève le résultat", f["etat"] == "en attente" and studio("attendre", f["id"], "--limite", 30)["etat"] == "fini")
(T / "dort.json").write_text(json.dumps({"scenes": [{"image": str(VS / "projets/026-ce-mur-n-est-pas-la-limite/medias/borne.jpg"), "mouvement": "orbite", "duree": 9}]})); f = studio("film", "dort.json", "--fond"); time.sleep(3); g_ = studio("arreter", f["id"]); time.sleep(1)
vrai("arreter : le travail et ses outils s'arrêtent", g_["etat"] == "arrêté" and all(x.startswith("Z") for x in subprocess.run(["ps", "-o", "stat=", "-g", str(f["pid"])], capture_output=True, text=True).stdout.split()) and "rien à arrêter" in studio("arreter", f["id"], code=1)["erreur"])
mort = json.loads((T / "travaux/0001.json").read_text()) | {"id": "0090", "etat": "en cours", "pid": 999999}; (T / "travaux/0090.json").write_text(json.dumps(mort)); vrai("un travail mort ne reste pas « en cours »", "arrêté en route" in studio("attendre", 90, code=1)["erreur"])

# ---- la netteté, sur une vraie photo réduite puis agrandie : plus près du vrai que l'agrandissement simple, mêmes couleurs
v = Image.open(VS / "projets/004-leve-bornes-courbes-niveau/medias/photo-borne.jpg").convert("RGB").crop((430, 1400, 830, 1720)); p = v.resize((200, 160), Image.LANCZOS); p.save(T / "p.png")
r = studio("nettete", "p.png", "--taille", 400, 320); n, l, v = (np.asarray(i, float) for i in (Image.open(r["sortie"]), p.resize(v.size, Image.LANCZOS), v)); db = lambda i: 10 * np.log10(255 ** 2 / np.mean((i - v) ** 2))
vrai(f"netteté : {db(n):.1f} dB contre {db(l):.1f} en agrandissement simple, couleur à {np.abs(n.mean((0, 1)) - v.mean((0, 1))).max():.2f} près", db(n) > db(l) and np.abs(n.mean((0, 1)) - v.mean((0, 1))).max() < 1)
vrai("netteté : une image assez grande n'est pas touchée", "telle quelle" in studio("nettete", "p.png", "--taille", 100, 80)["detail"]["avertissements"][0])

# ---- les bruitages
r = studio("bruit", "wind in trees", "--duree", 4); vrai("bruit : durée tenue, en boucle", r["detail"]["secondes"] == 4 and Path(r["sortie"]).stat().st_size > 50000)
vrai("bruit : un mot pas compris est signalé", any("pas compris" in t for t in studio("bruit", "shovel digging into dirt")["detail"]["avertissements"]))

# ---- l'image qui prend vie : le calcul se fait chez Hugging Face ; ici, ce qui se passe quand le plan revient
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=54x96:d=0.25:r=24", "-pix_fmt", "yuv420p", str(T / "brut.mp4")], check=True)
f = json.loads((T / "travaux/0001.json").read_text()) | {"id": "0091", "commande": "animer", "etat": "attend le connecteur", "sortie": str(T / "anime.mp4"), "demande": {"image": "x", "scene": "y", "vitesse": 1.0}}
(T / "travaux/0091.json").write_text(json.dumps(f)); r = studio("recevoir", 91, "brut.mp4"); m = studio("controle", 91, code=1)["mesures"]
vrai("recevoir : le plan revenu passe à 1080 × 1920, 30 images par seconde, même durée", r["etat"] == "fini" and m["taille"] == "1080x1920" and m["images_par_seconde"] == 30 and abs(m["duree"] - 0.25) < 0.05)
vrai("recevoir : seulement un plan attendu", "n'attend rien" in studio("recevoir", 1, "brut.mp4", code=1)["erreur"])

# ---- le film : toutes les fautes d'un coup ; puis, avec --complet, un vrai
(T / "faux.json").write_text(json.dumps({"scenes": [{"image": "a.png", "mouvement": "looping", "dit": "Oui."}, {"video": "x.mp4", "duree": 2}, {"image": "a.png"}]}))
e = studio("film", "faux.json", code=1)["erreur"]; vrai("film : trois fautes dites ensemble, avant tout calcul", all(f"scène {n}" in e for n in (1, 2, 3)))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=black:s=540x960:d=1:r=30", "-f", "lavfi", "-i", "color=red:s=540x960:d=2:r=30", "-filter_complex", "concat=n=2", str(T / "m.mp4")], check=True)
e = studio("controle", "m.mp4", code=1)["alertes"]; vrai("contrôle : taille, noir, image figée et silence trouvés", all(any(m in t for t in e) for m in ("540x960", "noire", "figée", "aucun son")))
if "--complet" in sys.argv:
    d = VS / "projets"; t = time.time()
    (T / "film.json").write_text(json.dumps({"musique": True, "scenes": [
        {"image": str(d / "026-ce-mur-n-est-pas-la-limite/medias/borne.jpg"), "mouvement": "orbite", "duree": 1.5, "bruit": "wind in trees", "texte": "Essai", "raccord": "coupe"},
        {"image": str(d / "030-titre-foncier-voie-directe/medias/terre.jpg"), "mouvement": "montee", "duree": 1.5}]}))
    r = studio("film", "film.json", "-o", "film.mp4"); m = r["detail"]["controle"]; print(f"     {r['sortie']}, {time.time() - t:.0f} s, {m}")
    vrai("film : deux scènes, une coupe au bon endroit, son au bon niveau, aucune alerte", not r["detail"]["avertissements"] and len(m["coupes"]) == 1 and abs(m["coupes"][0] - r["detail"]["scenes"][1]) < 0.1 and abs(m["duree"] - r["detail"]["duree"]) < 0.1)

print(f"\n{'tout est bon' if not fautes else str(len(fautes)) + ' faute(s) :'}"); print("\n".join(fautes)); sys.exit(bool(fautes))
