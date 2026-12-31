#!/usr/bin/env python3
"""Le studio en une seule commande : les gestes de Higgsfield, Flow, Nano Banana, Veo, Muse, Astra et ElevenLabs, avec nos outils, sur notre machine.
python3 video-system/studio/studio.py etat                                   ce qui est prêt, ce qu'il faut installer, le temps que cela prend
python3 video-system/studio/studio.py plan photo.jpg orbite --duree 4         chaque création reçoit un numéro : 0001, 0002…
python3 video-system/studio/studio.py refaire 0001 force=0.6 mouvement=recul  repartir d'un résultat ; « 0001 » remplace un fichier partout
Détail d'une commande : studio.py plan --help. Comment travaillent les services imités : studio.py services (SERVICES.md).

Méthode CLI-Anything (HKUDS, Apache 2.0) : une commande par geste, --json partout, un catalogue que l'on peut lire, l'outil réel ou une erreur
claire, jamais un remplaçant silencieux. Sorties et fiches : video-system/sortie/studio/ (hors dépôt), ou le dossier de la variable STUDIO_TRAVAUX."""
import argparse, fcntl, importlib.util, json, os, re, shutil, signal, statistics, subprocess, sys, tempfile, time, traceback
from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path

ICI = Path(__file__).resolve().parent; VS = ICI.parent
sys.path.insert(0, str(ICI))
TRAVAUX = Path(os.environ.get("STUDIO_TRAVAUX", VS / "sortie/studio")).resolve()
import consigne, film as montage
from film import PY, lancer

lire_json = lambda p: json.loads(Path(p).read_text())
CATALOGUE_VOIX = VS / "marque/voix-libre/catalogue.json"
module = lambda *noms: [f"module {n}" for n in noms if not importlib.util.find_spec(n)]
fichiers = lambda *l: [str(p) for p in l if not Path(p).exists()]


# ------------------------------------------------------------------ les gestes : chacun reçoit sa demande et le chemin du résultat, et rend ses détails
def faire_image(d, sortie):
    import image
    d["consigne"] = d["consigne"].strip(); im = image.dessiner(d["consigne"], sortie, d["graine"], d["largeur"], d["hauteur"], d["etapes"])
    return {"taille": im.size}


def faire_retouche(d, sortie):
    """Une zone reprise d'un autre essai, sans couture : le détail vient du second, la lumière du premier."""
    import numpy as np
    from PIL import Image, ImageFilter
    a, b = (Image.open(d[k]).convert("RGB") for k in ("image", "autre"))
    if a.size != b.size: raise SystemExit(f"Deux images de même taille, s'il vous plaît : {a.size} et {b.size}")
    x0, y0, x1, y1 = (round(v * t) for v, t in zip(d["zone"], (*a.size, *a.size)))
    if not (0 <= x0 < x1 <= a.width and 0 <= y0 < y1 <= a.height): raise SystemExit("--zone : gauche haut droite bas, de 0 à 1")
    m = Image.new("L", a.size); m.paste(255, (x0, y0, x1, y1)); m = np.asarray(m.filter(ImageFilter.GaussianBlur(d["bord"] / 2)), np.float32)[..., None] / 255
    A, B = (np.asarray(i, np.float32) for i in (a, b)); tour = (m[..., 0] > 0.02) & (m[..., 0] < 0.5)
    if d["accorder"] and tour.any(): B = B + (A[tour].mean(0) - B[tour].mean(0))
    Image.fromarray((A * (1 - m) + B * m).clip(0, 255).round().astype(np.uint8)).save(sortie, quality=95)
    return {"part_changee": round(float((m > 0.02).mean()), 3)}


def faire_nettete(d, sortie):
    from PIL import Image
    from nettete import agrandir
    im = Image.open(d["image"]); r = agrandir(im, tuple(d["taille"]), d["creation"]); r.save(sortie, quality=95)
    notes = ["déjà assez grande : rendue telle quelle"] if r.size == im.size else []
    if d["creation"]: notes.append("matière inventée : image générée seulement, jamais une photo de terrain, une borne ou un plan")
    return {"de": im.size, "taille": r.size, "avertissements": notes}


def faire_plan(d, sortie):
    lancer([sys.executable, ICI / "plan.py", d["image"], d["mouvement"], "--duree", d["duree"], "--force", d["force"], "--centre", *d["centre"], "-o", sortie])
    return {"avertissements": ["sur une image du propriétaire : à lui montrer avant tout emploi (30 décembre 2026)"]}


COSMOS = "hugging-apps/cosmos3-super-image2video-4step"; SERVEUR = "https://" + COSMOS.replace("/", "-") + ".hf.space"


def appel_animer(d):
    """Dépose l'image chez Cosmos 3 et rend l'appel que Claude fait par le connecteur : lui seul a droit au quota gratuit du compte."""
    with tempfile.TemporaryDirectory() as t:
        from PIL import Image
        im = Image.open(d["image"]).convert("RGB"); im.thumbnail((1080, 1920)); im.save(f"{t}/depart.jpg", quality=96)      # sans métadonnées ni position GPS
        r = subprocess.run(["curl", "-sS", "-m", "90", "-F", f"files=@{t}/depart.jpg", f"{SERVEUR}/gradio_api/upload"], capture_output=True, text=True)
    try: chemin = json.loads(r.stdout)[0]
    except (ValueError, LookupError): raise SystemExit(f"Cosmos 3 n'a pas pris l'image : {(r.stdout or r.stderr)[:200]}")
    texte = f"One single continuous vertical shot, natural documentary style. {d['scene'].strip().rstrip('.')}. The camera: {consigne.MOUVEMENTS[d['mouvement']]['en']}."
    return {"outil": "mcp__Huggingface_MCP__dynamic_space", "operation": "invoke", "space_name": COSMOS, "tool_name": "cosmos3_super_image2video_4step_generate", "parameters": {
        "input_image": f"{SERVEUR}/gradio_api/file={chemin}", "prompt": texte, "resolution": "480×832  (9:16)", "num_frames": min(189, max(25, round(d["duree"] * 24 / 4) * 4 + 1)), "randomize_seed": False, "seed": d["graine"]}}


def faire_animer(d, sortie):
    """Le plan reçu (480 × 832, 24 i/s) devient 1080 × 1920 à 30 i/s : agrandi image par image, puis lissé par moteur/cinema.py."""
    from nettete import agrandir_video
    net = Path(sortie).with_suffix(".net.mp4"); n = agrandir_video(d["brut"], net, creation=1.0)
    lancer([sys.executable, VS / "moteur/cinema.py", net, sortie, "--vitesse", d["vitesse"], "--cadence", 24]); net.unlink()
    return {"images": n, "avertissements": ["plan généré : jamais présenté comme un vrai chantier ; modèle à faire accepter par le propriétaire avant tout film (30 décembre 2026)"]}


def faire_voix(d, sortie):
    v = lire_json(CATALOGUE_VOIX)["modeles"].get(d["voix"]); lignes = [l.strip() for l in d["texte"].splitlines() if l.strip()]
    if not v or not v.get("reference"): raise SystemExit(f"Voix inconnue ou sans référence : {d['voix']} (studio.py catalogue voix)")
    with tempfile.TemporaryDirectory(prefix="voix-") as t:
        (Path(t) / "storyboard.json").write_text(json.dumps({"marque": str(VS / "marque/marque.json"), "scenes": [{"sous_titre": l} for l in lignes]}))
        dit = lancer([PY, VS / "moteur/voix_libre.py", t, "--modele", d["voix"]])
        lancer(["ffmpeg", "-y", "-v", "error", "-i", f"{t}/audio-libre/voix-complete.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", sortie])
        mots = lire_json(f"{t}/audio-libre/voix-complete.mots.json")["words"]
    Path(sortie).with_suffix(".mots.json").write_text(json.dumps({"words": mots}, ensure_ascii=False, indent=1))
    n, tot = map(int, re.findall(r"(\d+)/(\d+) mots retrouvés", dit)[-1])
    notes = [f"{tot - n} mot(s) à réécouter"] if n < tot else []
    if "roche" not in v.get("accord", "") and re.search(r"personne réelle|propre voix", v.get("accord", ""), re.I): notes.append("voix d'une personne réelle : seulement si le propriétaire l'a demandée")
    return {"mots_justes": f"{n}/{tot}", "mots": str(Path(sortie).with_suffix(".mots.json")), "avertissements": notes}


def faire_bruit(d, sortie):
    r = montage.bruiter(d["mots"], sortie, d["duree"], d["boucle"], d["graine"])
    notes = [f"pas compris : {', '.join(r['unknown'])}"] if r.get("unknown") else []
    if "guess" in r["summary"]: notes.append(f"ce son n'existe pas chez Earshot, voici le plus proche ; autres : {', '.join(r.get('also', []))}")
    return {"son": r["sound"], "secondes": r["takes"][0]["dur_s"], "boucle": bool(r["takes"][0].get("loop")), "avertissements": notes}


def faire_film(d, sortie):
    base = Path(d["base"]); trouver = lambda x: source(x, base)
    f = json.loads(json.dumps(d["film"]))
    for s in f.get("scenes", []):
        if re.fullmatch(r"\d{1,4}|.*\.(wav|mp3|flac|ogg|m4a)", str(s.get("bruit", ""))): s["bruit"] = str(trouver(s["bruit"]))
    if isinstance(f.get("musique"), str): f["musique"] = str(trouver(f["musique"]))
    r = montage.monter(f, TRAVAUX / f"{d['id']}-scenes", sortie, trouver); c = mesurer(sortie)
    return {**r, "controle": c["mesures"], "avertissements": c["alertes"]}


def mesurer(video):
    """Ce qui se mesure sur un film fini. La durée regardée, elle, se lit chez Meta (moteur/statistiques.py) : on ne la prédit pas."""
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)], capture_output=True, text=True, check=True).stdout)
    v = next(s for s in p["streams"] if s["codec_type"] == "video"); son = any(s["codec_type"] == "audio" for s in p["streams"]); dur = float(p["format"]["duration"])
    j = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vf", "blackdetect=d=0.1:pix_th=0.06,freezedetect=n=-58dB:d=1.5,scdet=t=12", *(["-af", "ebur128=peak=true"] if son else []),
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    n, d = map(int, v["avg_frame_rate"].split("/")); dernier = lambda m: float(re.findall(m, j)[-1]) if re.findall(m, j) else None
    m = {"taille": f"{v['width']}x{v['height']}", "images_par_seconde": round(n / d, 2), "duree": round(dur, 2), "coupes": [round(float(x), 2) for x in re.findall(r"lavfi\.scd\.time: ([\d.]+)", j)],
         "noir": [round(float(x), 2) for x in re.findall(r"black_start:([\d.]+)", j)], "fige": [round(float(x), 2) for x in re.findall(r"freeze_start: ([\d.]+)", j)],
         "lufs": dernier(r"I:\s+(-?[\d.]+) LUFS") if son else None, "crete_db": dernier(r"Peak:\s+(-?[\d.]+) dBFS") if son else None}
    a = [t for ok, t in ((m["taille"] == "1080x1920", f"taille {m['taille']} au lieu de 1080x1920"), (son, "aucun son"), (not m["noir"], f"image noire à {m['noir']} s"),
                         (not m["fige"], f"image figée à {m['fige']} s"), (m["lufs"] is None or -17.5 <= m["lufs"] <= -14.5, f"niveau {m['lufs']} LUFS au lieu de -16"),
                         (m["crete_db"] is None or m["crete_db"] <= -0.9, f"crête {m['crete_db']} dB, trop près de 0")) if not ok]
    return {"mesures": m, "alertes": a}


def manque_image():
    import image
    return fichiers(image.D / "sdcpp/build/bin/sd-cli", *(image.D / "modeles" / f for f in image.MODELES.values()))


# commande : (geste, extension, ce qu'elle imite, notre outil et sa licence, ce qui manque ici, installation, secondes habituelles, un seul à la fois ?)
OUTILS = {
    "image": (faire_image, "jpg", "Nano Banana, Muse Image", "Ming-Image 0.2 (MIT), stable-diffusion.cpp (MIT)", manque_image, "bash studio/installer-image.sh", 1560, True),
    "retouche": (faire_retouche, "jpg", "la retouche par masque de Nano Banana", "notre code", lambda: module("numpy", "PIL"), "bash studio/installer.sh", 2, False),
    "nettete": (faire_nettete, "jpg", "Topaz Astra 2", "RealPLKSR (MIT), Real-ESRGAN (BSD-3)", lambda: module("onnxruntime"), "bash studio/installer.sh", 70, False),
    "plan": (faire_plan, "mp4", "Higgsfield, les caméras de Veo", "Depth Anything V2 Small (Apache 2.0), notre caméra", lambda: module("onnxruntime", "moderngl"), "bash studio/installer.sh", 60, False),
    "animer": (faire_animer, "mp4", "Veo, Omni Flash, Muse Video", "NVIDIA Cosmos 3 Super (OpenMDW 1.1), serveur gratuit de Hugging Face, 2 plans par jour", lambda: module("onnxruntime", "cv2", "skia"), "bash installer.sh && bash studio/installer.sh", 600, False),
    "voix": (faire_voix, "mp3", "ElevenLabs, la voix", "VoxCPM2 et Qwen3-TTS (Apache 2.0), Chatterbox et Whisper (MIT)", lambda: fichiers(PY, VS / ".venv-studio/bin/python"),
             "bash installer-voix-libre.sh && bash installer-voix-studio.sh", 300, True),
    "bruit": (faire_bruit, "wav", "ElevenLabs, les bruitages", "Earshot (MIT)", lambda: [] if shutil.which("earshot") or (Path.home() / ".local/bin/earshot").exists() else ["earshot"], "bash installer-plugins.sh", 8, False),
    "film": (faire_film, "mp4", "le Scenebuilder de Flow", "notre moteur de rendu", lambda: module("skia", "moderngl"), "bash installer.sh", 900, True)}


# ------------------------------------------------------------------ les travaux : un numéro, une fiche, un résultat que l'on peut reprendre
def ecrire(f):
    t = TRAVAUX / f"{f['id']}.{os.getpid()}.tmp"; t.write_text(json.dumps(f, ensure_ascii=False, indent=1)); t.replace(TRAVAUX / f"{f['id']}.json"); return f


def lire(num):
    p = TRAVAUX / f"{int(num):04d}.json" if str(num).isdigit() else None
    if not p or not p.exists(): raise SystemExit(f"Travail inconnu : {num} (studio.py travaux)")
    f = lire_json(p)
    if f["etat"] in ("en cours", "en attente") and f.get("pid") and not Path(f"/proc/{f['pid']}").exists():
        f = ecrire({**f, "etat": "echec", "erreur": "arrêté en route (mémoire pleine ou machine éteinte) : voir " + str(TRAVAUX / f"{f['id']}.log")})
    return f


def source(x, base=None):
    """Un fichier, ou le numéro d'un travail fini : « repartir d'un résultat », comme leur historique."""
    if re.fullmatch(r"\d{1,4}", str(x)):
        f = lire(x)
        if f["etat"] != "fini": raise SystemExit(f"Travail {f['id']} : {f['etat']}, pas encore de résultat")
        return Path(f["sortie"])
    p = (Path(base or ".") / x).resolve()
    if not p.is_file(): raise SystemExit(f"Fichier introuvable : {x}")
    return p


def nouveau(commande, demande, sortie=None, parent=None):
    TRAVAUX.mkdir(parents=True, exist_ok=True); n = max([int(p.stem) for p in TRAVAUX.glob("[0-9]" * 4 + ".json")], default=0) + 1
    while True:                                # le fichier se crée ou échoue : deux demandes au même instant n'ont jamais le même numéro
        try: (TRAVAUX / f"{n:04d}.json").open("x").close(); break
        except FileExistsError: n += 1
    s = Path(sortie).resolve() if sortie else TRAVAUX / f"{n:04d}-{commande}.{OUTILS[commande][1]}"
    if not s.parent.is_dir(): (TRAVAUX / f"{n:04d}.json").unlink(); raise SystemExit(f"Dossier introuvable : {s.parent}")
    return ecrire({"id": f"{n:04d}", "commande": commande, "etat": "en attente", "demande": demande, "sortie": str(s), "parent": parent, "outil": OUTILS[commande][3], "date": datetime.now(timezone.utc).isoformat(timespec="seconds")})


def executer(f):
    geste, *_, un_seul = OUTILS[f["commande"]]; f = ecrire({**{k: v for k, v in f.items() if k != "suite"}, "pid": os.getpid()})
    with open(TRAVAUX / "lourd.verrou", "w") as v:
        if un_seul: fcntl.flock(v, fcntl.LOCK_EX)           # les gros modèles ne tiennent pas à deux en mémoire : ils passent l'un après l'autre
        t = time.time(); f = ecrire({**f, "etat": "en cours"})
        try:
            with redirect_stdout(sys.stderr): detail = geste({**f["demande"], "id": f["id"]}, f["sortie"])
            if not Path(f["sortie"]).exists() or not Path(f["sortie"]).stat().st_size: raise SystemExit("aucun résultat écrit")
            f |= {"etat": "fini", "detail": detail}
        except KeyboardInterrupt: ecrire({**f, "etat": "echec", "erreur": "interrompu"}); raise
        except (Exception, SystemExit) as e:
            if not isinstance(e, SystemExit): traceback.print_exc()
            f |= {"etat": "echec", "erreur": str(e) if isinstance(e, SystemExit) else f"{type(e).__name__} : {e}"}
    return ecrire({**f, "secondes": round(time.time() - t, 1)})


def duree_habituelle(commande):
    s = [f["secondes"] for f in (lire_json(p) for p in TRAVAUX.glob("[0-9]" * 4 + ".json") if p.stat().st_size) if f["commande"] == commande and f["etat"] == "fini"] if TRAVAUX.is_dir() else []
    return max(1, round(statistics.median(s))) if s else OUTILS[commande][6]


def demander(commande, demande, a, parent=None):
    manque = OUTILS[commande][4]()
    if manque: raise SystemExit(f"« {commande} » n'est pas prêt ici, il manque : {', '.join(manque)}\nDepuis video-system/ : {OUTILS[commande][5]}")
    f = nouveau(commande, demande, a.sortie, parent)
    if commande == "animer":                   # le calcul se fait ailleurs : l'appel d'abord, le résultat ensuite
        demande.pop("brut", None)
        try: f = ecrire({**f, "etat": "attend le connecteur", "appel": appel_animer(demande), "suite": f"faire l'appel, puis studio.py recevoir {f['id']} ADRESSE"})
        except SystemExit as e: f = ecrire({**f, "etat": "echec", "erreur": str(e)})
        if not a.json and "appel" in f: print(json.dumps(f["appel"], ensure_ascii=False, indent=1))
        return montrer(f, a.json)
    return poursuivre(f, a)


def poursuivre(f, a):
    temps = duree_habituelle(f["commande"])
    if a.fond:
        with open(TRAVAUX / f"{f['id']}.log", "w") as j:
            p = subprocess.Popen([sys.executable, __file__, "_executer", f["id"]], stdin=subprocess.DEVNULL, stdout=j, stderr=j, start_new_session=True)
        return montrer({**f, "pid": p.pid, "suite": f"studio.py attendre {f['id']}", "temps_habituel": temps}, a.json)
    print(f"{f['id']} {f['commande']} : environ {temps} s" + (" (--fond pour ne pas attendre)" if temps > 240 else ""), file=sys.stderr, flush=True)
    return montrer(executer(f), a.json)


def montrer(f, en_json):
    if en_json: print(json.dumps(f, ensure_ascii=False, indent=1))
    else:
        court = lambda p: os.path.relpath(p) if not os.path.relpath(p).startswith("../../..") else p
        print(f"{f['id']} {f['commande']} : {f['etat']}" + (f" en {f['secondes']} s" if "secondes" in f else "") + (f" -> {court(f['sortie'])}" if f["etat"] == "fini" else f"\n  {f['erreur']}" if "erreur" in f else f" ; {f['suite']}" if "suite" in f else ""))
        for t in (f.get("detail") or {}).get("avertissements", []): print("  à savoir :", t)
    return 1 if f["etat"] == "echec" else 0


# ------------------------------------------------------------------ les commandes
def catalogue(quoi, cherche=""):
    if quoi == "mouvements": r = {k: v["dit"] for k, v in consigne.MOUVEMENTS.items()}
    elif quoi == "elements": r = {"@" + k: v["est"] for k, v in consigne.ELEMENTS.items()}
    elif quoi == "voix": r = {k: v["voix"] for k, v in lire_json(CATALOGUE_VOIX)["modeles"].items() if v.get("reference")}
    else:
        o = subprocess.run([shutil.which("earshot") or str(Path.home() / ".local/bin/earshot"), "sounds", "--json", *(["--search", cherche] if cherche else [])], capture_output=True, text=True, check=True).stdout
        o = json.loads(o[o.index("{"):] if "{" in o else o); return {s["id"]: s["says"][0] for s in o["sounds"]}
    return {k: v for k, v in r.items() if cherche.lower() in (k + v).lower()}


def services():
    """Le tableau de SERVICES.md, ligne par ligne."""
    l = [[c.strip() for c in x.strip().strip("|").split("|")] for x in (ICI / "SERVICES.md").read_text().split("## Le tableau")[1].split("\n## ")[0].splitlines() if x.startswith("|")]
    return {r[0].strip("* "): dict(zip(l[0][1:], r[1:])) for r in l[2:]}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); S = p.add_subparsers(dest="commande", required=True, metavar="commande")
    J = argparse.ArgumentParser(add_help=False); J.add_argument("--json", action="store_true", help="réponse lisible par un programme")
    C = argparse.ArgumentParser(add_help=False, parents=[J]); C.add_argument("-o", "--sortie", help="fichier du résultat (défaut : sortie/studio/NUMÉRO)"); C.add_argument("--fond", action="store_true", help="rendre la main tout de suite ; puis « attendre »")
    s = lambda nom, aide, par=J: S.add_parser(nom, help=aide, parents=[par])
    s("etat", "ce qui est prêt, avec quelle licence, en combien de temps"); s("services", "les services imités : comment ils travaillent, quel accès nous avons")
    x = s("catalogue", "mouvements, voix, elements, bruits"); x.add_argument("quoi", choices=["mouvements", "voix", "elements", "bruits"]); x.add_argument("cherche", nargs="?", default="")
    x = s("consigne", "une phrase devient une consigne complète (en anglais, « @borne » appelle notre borne)"); x.add_argument("scene"); x.add_argument("-o", "--sortie")
    for k in consigne.DEFAUTS: x.add_argument("--" + k)
    x.add_argument("--mouvement", choices=consigne.MOUVEMENTS); x.add_argument("--duree", type=int, default=6); x.add_argument("--pour", default="nous", choices=["nous", *consigne.A_LA_MAIN])
    x = s("image", "une consigne donne une image", C); x.add_argument("consigne", help="fichier texte, ou la consigne"); x.add_argument("--graine", type=int, default=7)
    for k, v in (("largeur", 576), ("hauteur", 1024), ("etapes", 11)): x.add_argument("--" + k, type=int, default=v)
    x = s("retouche", "une zone reprise d'un autre essai", C); x.add_argument("image"); x.add_argument("autre"); x.add_argument("--zone", type=float, nargs=4, required=True, metavar=("GAUCHE", "HAUT", "DROITE", "BAS"), help="de 0 à 1")
    x.add_argument("--bord", type=int, default=24, help="fondu, en pixels"); x.add_argument("--sans-accorder", dest="accorder", action="store_false", help="garder la lumière du second essai")
    x = s("nettete", "une petite image devient nette, sans être repeinte", C); x.add_argument("image"); x.add_argument("--creation", type=float, default=0.0, help="0 fidèle, 1 matière ajoutée (images générées seulement)"); x.add_argument("--taille", type=int, nargs=2, default=[1080, 1920])
    x = s("plan", "une image et un mot donnent un plan de cinéma", C); x.add_argument("image"); x.add_argument("mouvement", choices=consigne.MOUVEMENTS); x.add_argument("--duree", type=float, default=3.0); x.add_argument("--force", type=float, default=1.0); x.add_argument("--centre", type=float, nargs=2, default=[0.5, 0.5])
    x = s("animer", "l'image prend vie : vent, étoffes, gestes (Cosmos 3) ; rend l'appel que Claude fait, puis « recevoir »", C); x.add_argument("image"); x.add_argument("scene", help="en anglais : ce qui bouge, et ce qui reste en place")
    x.add_argument("--mouvement", choices=consigne.MOUVEMENTS, default="avancee"); x.add_argument("--duree", type=float, default=3.9); x.add_argument("--graine", type=int, default=7); x.add_argument("--vitesse", type=float, default=0.85, help="1 : normale")
    x = s("recevoir", "le plan revenu du connecteur : agrandi, lissé, rangé dans son travail"); x.add_argument("numero"); x.add_argument("brut", help="adresse rendue par le connecteur, ou fichier"); x.add_argument("--fond", action="store_true"); x.set_defaults(sortie=None)
    x = s("voix", "un texte et un nom de voix donnent une voix off", C); x.add_argument("texte", help="fichier, ou le texte ; une phrase par ligne"); x.add_argument("--voix", default="voxcpm-femme")
    x = s("bruit", "quelques mots en anglais donnent un bruitage", C); x.add_argument("mots"); x.add_argument("--duree", type=float); x.add_argument("--sans-boucle", dest="boucle", action="store_false"); x.add_argument("--graine", type=int)
    x = s("film", "un fichier de scènes donne un film fini (format : studio/film.py)", C); x.add_argument("scenes")
    x = s("juge", "un regard indépendant : note sur 20, fautes, correction ; duel avec --contre ; constance d'un plan .mp4"); x.add_argument("image"); x.add_argument("--consigne", help="ce que l'image devait montrer : fichier, texte ou numéro du travail"); x.add_argument("--contre")
    x = s("controle", "les mesures d'un film fini"); x.add_argument("video")
    x = s("travaux", "les derniers travaux"); x.add_argument("--nombre", type=int, default=12)
    x = s("attendre", "attend la fin d'un travail lancé avec --fond"); x.add_argument("numero"); x.add_argument("--limite", type=float, default=540, help="secondes ; dépassé : code 3")
    x = s("arreter", "arrête un travail lancé avec --fond"); x.add_argument("numero")
    x = s("refaire", "le même travail avec d'autres réglages : refaire 0003 force=0.6 graine=8", C); x.add_argument("numero"); x.add_argument("reglages", nargs="*", metavar="clé=valeur")
    x = s("_executer", argparse.SUPPRESS); x.add_argument("numero")
    a = p.parse_args(); d = {k: v for k, v in vars(a).items() if k not in ("commande", "json", "sortie", "fond")}
    texte = lambda t: Path(t).read_text() if len(t) < 250 and Path(t).is_file() else t
    dire = lambda r, lignes: print(json.dumps(r, ensure_ascii=False, indent=1)) if a.json else print("\n".join(lignes))
    try:
        if a.commande == "etat":
            r = {k: {"imite": o[2], "outil": o[3], "pret": not o[4](), "manque": o[4](), "installer": o[5], "secondes": duree_habituelle(k)} for k, o in OUTILS.items()}
            m = [] if (c := subprocess.run(["curl", "-s", "-m", "8", "-o", os.devnull, "-w", "%{http_code}", "-H", "Authorization: Bearer proxy", "https://generativelanguage.googleapis.com/v1beta/openai/models"], capture_output=True, text=True).stdout) == "200" else [f"la clé Google (réponse {c})"]
            r["juge"] = {"imite": "la relecture de Nano Banana et de Muse", "outil": "Gemini 3.5 Flash-Lite (offre gratuite de Google)", "pret": not m, "manque": m, "installer": "voir docs/VOIX.md, « Google AI Studio »", "secondes": 7}
            dire(r, [f"{'prêt   ' if v['pret'] else 'absent '} {k:9s} {v['secondes']:>5d} s  {v['imite']} : {v['outil']}" + ("" if v["pret"] else f"\n{'':19s}il manque {', '.join(v['manque'])} ; depuis video-system/ : {v['installer']}") for k, v in r.items()])
        elif a.commande == "services": r = services(); dire(r, [f"{k}\n" + "\n".join(f"   {c} : {t}" for c, t in v.items()) for k, v in r.items()])
        elif a.commande == "catalogue": r = catalogue(a.quoi, a.cherche); dire(r, [f"{k:26s} {v}" for k, v in r.items()] or ["rien de ce nom"])
        elif a.commande == "consigne":
            r = consigne.ecrire(a.scene, a.decor, a.camera, a.lumiere, a.mouvement, a.duree, a.pour)
            if a.sortie: Path(a.sortie).write_text(r["consigne"] + "\n")
            dire(r, [r["consigne"], ""] + ["complété d'office : " + ", ".join(r["complete"])] * bool(r["complete"]) + ["à revoir : " + t for t in r["remarques"]] + (["à la main : " + r["a_la_main"], "images à joindre, dans l'ordre : " + (", ".join(r["images"]) or "aucune")] if r["a_la_main"] else []))
        elif a.commande == "juge":
            import juge
            im = source(a.image); c = a.consigne or (a.image if a.image.isdigit() else None)
            if c and c.isdigit(): c = lire(c)["demande"].get("consigne")
            if im.suffix == ".mp4": r = juge.suivre(im)
            elif not c: raise SystemExit("--consigne : ce que l'image devait montrer (fichier, texte ou numéro du travail)")
            else: r = juge.duel(im, source(a.contre), texte(c)) if a.contre else juge.juger(im, texte(c))
            dire(r, [f"{k} : {'; '.join(map(str, v)) if isinstance(v, list) else v}" for k, v in r.items()])
        elif a.commande == "controle":
            r = mesurer(source(a.video)); dire(r, [f"{k} : {v}" for k, v in r["mesures"].items()] + ["à revoir : " + t for t in r["alertes"]] or []); return 1 if r["alertes"] else 0
        elif a.commande == "travaux":
            l = [lire(p.stem) for p in sorted(TRAVAUX.glob("[0-9]" * 4 + ".json"))[-a.nombre:]] if TRAVAUX.is_dir() else []
            dire(l, [f"{f['id']} {f['commande']:9s} {f['etat']:10s} {f.get('secondes', ''):>7} {'<- ' + f['parent'] + ' ' if f['parent'] else ''}{Path(f['sortie']).name}" for f in l] or ["aucun travail"])
        elif a.commande == "attendre":
            fin = time.time() + a.limite
            while (f := lire(a.numero))["etat"] in ("en cours", "en attente") and time.time() < fin: time.sleep(1)
            return montrer(f, a.json) or (3 if f["etat"] in ("en cours", "en attente") else 0)
        elif a.commande == "arreter":
            f = lire(a.numero)
            if f["etat"] not in ("en cours", "en attente") or not f.get("pid"): raise SystemExit(f"Travail {f['id']} : {f['etat']}, rien à arrêter")
            if os.getpgid(f["pid"]) != f["pid"]: raise SystemExit(f"Travail {f['id']} : lancé sans --fond, l'arrêter là où il tourne")
            os.killpg(f["pid"], signal.SIGTERM); montrer(ecrire({**f, "etat": "arrêté"}), a.json)
        elif a.commande == "_executer": return 1 if executer(lire(a.numero))["etat"] == "echec" else 0
        elif a.commande == "recevoir":
            f = lire(a.numero)
            if f["commande"] != "animer": raise SystemExit(f"Le travail {f['id']} n'attend rien")
            brut = TRAVAUX / f"{f['id']}-brut.mp4"
            if a.brut.startswith(f"https://{COSMOS.replace('/', '-')}"): subprocess.run(["curl", "-fsSL", "-m", "120", "-o", str(brut), a.brut], check=True)
            else: shutil.copyfile(source(a.brut), brut)
            return poursuivre(ecrire({**f, "etat": "en attente", "demande": {**f["demande"], "brut": str(brut)}}), a)
        elif a.commande == "refaire":
            f = lire(a.numero); d = f["demande"]
            for r in a.reglages:
                k, _, v = r.partition("=")
                if k not in d: raise SystemExit(f"Réglage inconnu : {k} (pour « {f['commande']} » : {', '.join(d)})")
                try: d[k] = json.loads(v)
                except ValueError: d[k] = v
            return demander(f["commande"], d, a, f["id"])
        else:
            for k in ("image", "autre"):
                if k in d: d[k] = str(source(d[k]))
            if a.commande == "image": d["consigne"] = texte(a.consigne)
            if a.commande == "voix": d["texte"] = texte(a.texte)
            if a.commande == "film":
                q = source(d.pop("scenes")); d = {"film": lire_json(q), "base": str(q.parent)}
                montage.verifier(d["film"], lambda x: source(x, q.parent))        # une faute se dit tout de suite, pas après la voix
            return demander(a.commande, d, a)
    except (SystemExit, OSError, ValueError, subprocess.CalledProcessError) as e:
        if isinstance(e, SystemExit) and isinstance(e.code, int): raise
        print(json.dumps({"etat": "echec", "erreur": str(e)}, ensure_ascii=False) if a.json else f"{e}", file=sys.stdout if a.json else sys.stderr); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
