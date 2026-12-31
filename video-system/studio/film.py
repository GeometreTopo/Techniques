"""Une liste de scènes devient un film fini, 1080 × 1920 : notre Scenebuilder (Google Flow). Se lance par « studio.py film scenes.json -o film.mp4 ».
{"voix": "voxcpm-femme", "musique": true, "scenes": [
  {"image": "photo.jpg", "mouvement": "orbite", "centre": [0.5, 0.6], "dit": "Une phrase, un *mot clé*.", "bruit": "wind in trees", "texte": "Titre"},
  {"video": "rush.mp4", "depart": 1.5, "duree": 3, "raccord": "fondu"}]}

Une scène : une « image » (avec un « mouvement » du catalogue, « force », « centre » ; sans mouvement, un zoom très lent) ou une « video » ; ce que la voix « dit » ou une « duree » en secondes ;
au choix « bruit » (en anglais, ou un fichier son) et son « gain » (0,5), « texte » (titre, ou {"haut", "bas", "petit", "y"}), « raccord » vers la suivante
(coupe, fondu, pousse, volet, flash). Chemins relatifs au fichier des scènes ; un numéro de travail (« 0003 ») désigne le résultat de ce travail.
La voix donne la durée, le mouvement s'y ajuste, le moteur habituel (moteur/rendu.py) pose les mots et assemble. Rien n'est remplacé en silence.
Corriger une scène ne refait que cette scène : les phrases déjà dites et les plans déjà calculés se resservent (dossier « reserve »)."""
import hashlib, json, os, shutil, subprocess, sys
from pathlib import Path

ICI = Path(__file__).resolve().parent; VS = ICI.parent
MOUVEMENTS = json.loads((ICI / "mouvements.json").read_text())
CLES = {"image", "video", "mouvement", "force", "centre", "depart", "dit", "duree", "bruit", "gain", "texte", "raccord"}
RACCORDS = ("coupe", "fondu", "pousse", "volet", "flash")
PY = str(VS / ".venv-voix/bin/python")


def lancer(commande, **k):
    """Lance un outil ; son journal suit en direct sur la sortie d'erreur, et son échec arrête tout avec ses derniers mots."""
    p = subprocess.Popen([str(c) for c in commande], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", **k); lignes = []
    for l in p.stdout: lignes.append(l); print(l, file=sys.stderr, end="", flush=True)
    dit = "".join(lignes)
    if p.wait(): raise SystemExit(f"{Path(str(commande[1] if len(commande) > 1 else commande[0])).name} a échoué : " + " ".join(dit.split()[-60:]))
    return dit


def verifier(film, trouver):
    """Toutes les erreurs d'un coup, avant tout calcul. Rend les scènes, chemins trouvés."""
    sc, e = [], []
    if not film.get("scenes"): raise SystemExit("Aucune scène.")
    for n, s in enumerate(film["scenes"], 1):
        s = dict(s); dit = lambda m: e.append(f"scène {n} : {m}")
        if set(s) - CLES: dit(f"mot inconnu : {', '.join(sorted(set(s) - CLES))}")
        if ("image" in s) == ("video" in s): dit("une image ou une video, l'une des deux")
        for c in ("image", "video"):
            if c in s:
                try: s[c] = str(trouver(s[c]))
                except SystemExit as x: dit(x)
        if "mouvement" in s and (s["mouvement"] not in MOUVEMENTS or "video" in s): dit(f"mouvement : sur une image, parmi {', '.join(MOUVEMENTS)}")
        if not s.get("dit") and not s.get("duree"): dit("il faut « dit » ou « duree »")
        if s.get("raccord", "coupe") not in RACCORDS: dit(f"raccord : {', '.join(RACCORDS)}")
        sc.append(s)
    if e: raise SystemExit("\n".join(e))
    return sc


cle = lambda *x: hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20]
empreinte = lambda f: hashlib.sha256(Path(f).read_bytes()).hexdigest()


def voix(projet, modele, phrases, reserve):
    """La voix de chaque scène et l'instant de chaque mot : audio/sceneNN.mp3 et .json. Une phrase déjà dite par cette voix se ressert ; les nouvelles
    sont dites ensemble, réécoutées par Whisper et refaites s'il manque un mot (moteur/voix_libre.py)."""
    fiche = json.loads((VS / "marque/voix-libre/catalogue.json").read_text())["modeles"].get(modele) or {}
    if not fiche.get("reference"): raise SystemExit(f"Voix inconnue ou sans référence : {modele} (studio.py catalogue voix)")
    r = lambda t: reserve / ("voix-" + cle(t, modele, *(fiche.get(k) for k in ("reference", "moteur", "cfg", "graine", "exageration"))))
    neuves = [t for t in dict.fromkeys(phrases.values()) if not r(t).with_suffix(".json").exists()]
    if neuves:
        d = projet / "voix"; d.mkdir(exist_ok=True); v = d / "audio-libre"
        (d / "storyboard.json").write_text(json.dumps({"marque": str(VS / "marque/marque.json"), "scenes": [{"sous_titre": t} for t in neuves]}, ensure_ascii=False))
        lancer([PY, VS / "moteur/voix_libre.py", d, "--modele", modele])
        lancer([sys.executable, VS / "moteur/voix.py", "aligner", d, v / "voix-complete.wav", v / "voix-complete.mots.json"])
        for i, t in enumerate(neuves, 1):                  # le son d'abord, sa fiche ensuite : une réserve interrompue ne ment pas
            for x in (".mp3", ".json"): shutil.copyfile(d / f"audio/scene{i:02d}{x}", r(t).with_suffix(x))
    for n, t in phrases.items():
        for x in (".mp3", ".json"): shutil.copyfile(r(t).with_suffix(x), projet / f"audio/scene{n:02d}{x}")


def bouger(s, duree, sortie, reserve):
    """Le mouvement d'une scène, à la durée de sa phrase ; déjà calculé à l'identique, il se ressert."""
    r = reserve / ("plan-" + cle(empreinte(s["image"]), MOUVEMENTS[s["mouvement"]], f"{duree:.2f}", s.get("force", 1), s.get("centre")) + ".mp4")
    if not r.exists():
        t = r.with_name("_" + r.name); lancer([sys.executable, ICI / "plan.py", s["image"], s["mouvement"], "--duree", f"{duree:.2f}", "--force", s.get("force", 1), "--centre", *s.get("centre", (0.5, 0.5)), "-o", t]); t.replace(r)
    shutil.copyfile(r, sortie)


def bruiter(mots, sortie, duree=None, boucle=None, graine=None):
    """Un bruitage par une phrase (Earshot). Rend ce qu'il a compris, et ce qu'il n'a pas compris."""
    c = [shutil.which("earshot") or str(Path.home() / ".local/bin/earshot"), "make", mots, "-o", sortie, "--json"]
    if duree: c += ["--dur", duree]
    if boucle is False: c += ["--no-loop"]
    if graine is not None: c += ["--seed", graine]
    r = subprocess.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode or not Path(sortie).exists(): raise SystemExit("earshot : " + (r.stderr or r.stdout)[-400:])
    return json.loads(r.stdout[r.stdout.index("{"):])


def mixer(projet, v, scenes, musique):
    """Voix, bruits et musique, posés aux instants du film : audio/mixage.mp3, à -16 LUFS et -1,5 dB."""
    e, f, pistes = [], [], []
    def piste(fichier, filtre, nom): e.extend(["-i", str(fichier)]); f.append(f"[{len(e) // 2 - 1}:a]aresample=48000,aformat=channel_layouts=stereo,{filtre}[{nom}]")
    for i, (s, d) in enumerate(zip(v.scenes, scenes)):
        ms = lambda t: f"adelay={int(t * 1000)}:all=1"
        if s["_audio"]: piste(s["_audio"], ms(s["_debut"] + s["_voix"]), f"v{i}"); pistes.append(f"v{i}")
        if d.get("bruit"):
            b = Path(d["bruit"]); fin = s["_duree"]
            if not b.is_absolute(): b = projet / f"audio/bruit{i + 1:02d}.wav"; r = bruiter(d["bruit"], b); print(f"scène {i + 1} : bruit {r.get('id') or r.get('sound')}", file=sys.stderr)
            piste(b, f"atrim=0:{fin:.3f},afade=t=out:st={max(0, fin - 0.4):.3f}:d=0.4,volume={d.get('gain', 0.5)},{ms(s['_debut'])}", f"b{i}"); pistes.append(f"b{i}")
    if musique:
        import rendu
        m = projet / "audio/_musique.wav"
        if musique is True: rendu.synth_musique(str(m), v.total, tempo=96)
        else: m = Path(musique)
        voix_ = [p for p in pistes if p[0] == "v"]; base = f"atrim=0:{v.total:.3f},volume=0.16,afade=t=out:st={max(0, v.total - 1.5):.3f}:d=1.5"
        piste(m, base, "m0")
        if voix_:                              # la musique s'efface sous la voix
            f.append("".join(f"[{p}]" for p in voix_) + f"amix=inputs={len(voix_)}:normalize=0:dropout_transition=0,asplit=2[vx][vc]"); f.append("[m0][vc]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=400[m1]")
            pistes = [p for p in pistes if p[0] != "v"] + ["vx", "m1"]
        else: pistes.append("m0")
    if not pistes: e = ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]; f = [f"[0:a]atrim=0:{v.total:.3f}[s]"]
    else: f.append("".join(f"[{p}]" for p in pistes) + f"amix=inputs={len(pistes)}:normalize=0:dropout_transition=0,apad,atrim=0:{v.total:.3f},loudnorm=I=-16:TP=-2:LRA=11,aresample=48000[s]")
    lancer(["ffmpeg", "-y", "-v", "error", *e, "-filter_complex", ";".join(f), "-map", "[s]", "-c:a", "libmp3lame", "-q:a", "2", projet / "audio/mixage.mp3"])


def monter(film, projet, sortie, trouver=Path):
    """Du fichier de scènes à la vidéo. Rend les instants de chaque scène."""
    scenes = verifier(film, trouver); projet = Path(projet); reserve = projet.parent / "reserve"
    for d in (projet / "medias", projet / "audio", reserve): d.mkdir(parents=True, exist_ok=True)
    sb = {"titre": film.get("titre", "Studio"), "marque": str(VS / "marque/marque.json"), "style": "Filmé", "sous_titres": "mots", "mots_y": 1190, "vignettage": 0.16,
          "degrades": 0.35, "avant": 0.15, "ecart": 0.1, "fin": 0.8, "bruitages": False, "miniature_integree": False, "mixage": "audio/mixage.mp3", "scenes": []}
    for n, s in enumerate(scenes, 1):
        src = s.get("image") or s["video"]; plan = {"debut": 0, "fondu": 0, "centre": s.get("centre", [0.5, 0.5]), "zoom": [1, 1.06] if "image" in s and "mouvement" not in s else [1, 1]}
        plan |= {"fichier": f"medias/plan{n:02d}.mp4"} if "mouvement" in s else {"fichier": src, **({"depart": s["depart"]} if "depart" in s else {})}
        t = s.get("texte"); t = {"haut": t} if isinstance(t, str) else t
        sb["scenes"].append({"fond": "video", "sous_titre": s.get("dit", ""), "transition": s.get("raccord", "coupe"), "plans": [plan],
                             "elements": [{"type": "accroche", "y": 470, "debut": -1, **t}] if t else [], **({} if s.get("dit") else {"duree": s["duree"]})})
    ecrire = lambda: (projet / "storyboard.json").write_text(json.dumps(sb, ensure_ascii=False, indent=1)); ecrire()
    dites = {n: s["dit"].replace("*", "") for n, s in enumerate(scenes, 1) if s.get("dit")}
    if dites: voix(projet, film.get("voix", "voxcpm-femme"), dites, reserve)
    sys.path.insert(0, str(VS / "moteur")); import rendu
    v = rendu.Video(str(projet))
    for n, (s, q) in enumerate(zip(scenes, v.scenes), 1):           # le mouvement dure ce que dure la phrase
        if "mouvement" in s: bouger(s, q["_duree"], projet / f"medias/plan{n:02d}.mp4", reserve)
    mixer(projet, v, scenes, film.get("musique"))
    lancer([sys.executable, VS / "moteur/rendu.py", projet, "--sortie", projet / "rendu"])
    shutil.copyfile(projet / "rendu/video.mp4", sortie)
    return {"duree": round(v.total, 2), "scenes": [round(s["_debut"], 2) for s in v.scenes], "projet": os.path.relpath(projet)}
