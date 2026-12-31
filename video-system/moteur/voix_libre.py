#!/usr/bin/env python3
"""Voix off gratuite et locale avec Chatterbox (Resemble AI, licence MIT), en secours d'ElevenLabs.

À lancer avec le Python de l'environnement dédié (bash installer-voix-libre.sh) :
    .venv-voix/bin/python moteur/voix_libre.py projets/<p> [--scenes 1,2] [--vers audio-libre] [--modele NOM | --reference voix.wav|integree]
    .venv-voix/bin/python moteur/voix_libre.py --catalogue            # modèles de voix disponibles
    .venv-voix/bin/python moteur/voix_libre.py --extrait [--modele NOM] # extraits d'écoute des modèles

Chaque phrase est générée puis réécoutée par une transcription locale (faster-whisper) et contrôlée :
  - le surplus que le modèle ajoute parfois après la phrase (mots inventés, répétition) est coupé au premier silence ;
  - une phrase incomplète ou suivie d'un surplus est refaite avec une autre graine (gratuit : seulement du temps de calcul),
    jusqu'à --essais fois ; la prise gardée est celle qui contient le plus de mots attendus.

Produit dans projets/<p>/<vers>/ :
    voix-complete.wav        les phrases des scènes, séparées par un silence
    voix-complete.mots.json  l'horodatage mot à mot, au format lu par « voix.py aligner » (voix assemblée réécoutée
                             par Whisper large-v3 : --ecoute-finale small|aucune pour aller plus vite)
    scenes/sceneNN.wav, .json  chaque phrase retenue, à part
Refaire une phrase : --scenes 4 --graine 11 (par exemple) dans le même dossier. Seules ces phrases sont générées ;
les autres sont reprises de scenes/ (si leur texte n'a pas changé) et la voix complète est réassemblée.
Ensuite, avec le Python habituel, la découpe en scènes et le calage des sous-titres :
    python3 moteur/voix.py aligner projets/<p> <vers>/voix-complete.wav <vers>/voix-complete.mots.json
Cette dernière commande remplace audio/sceneNN.mp3 : seulement si le propriétaire a choisi cette voix.

Voix : par défaut, la voix féminine française de marque/marque.json (« voix_libre » : référence, expressivité, graine).
--modele NOM : un modèle du catalogue marque/voix-libre/catalogue.json (référence et réglages déjà essayés) ;
--catalogue les liste ; --extrait [--modele NOM] génère l'extrait d'écoute de chaque modèle (marque/voix-libre/extraits/).
--reference integree : la voix intégrée au modèle (accent étranger). --reference fichier : un enregistrement propre de 10 à
30 s, uniquement d'une personne qui a donné son accord : jamais « Rose » ni une voix d'un service tiers.
Chaque fichier produit par Chatterbox porte le filigrane inaudible « Perth » de Resemble AI.

Moteurs : un modèle du catalogue peut demander un moteur de VoiceStudio (« moteur » : « voxcpm » ou « qwen », licence
Apache 2.0) au lieu de Chatterbox ; --moteur le force. Le moteur tourne dans son environnement (.venv-studio, bash
installer-voix-studio.sh) par moteur/voix_studio.py --serveur, et chaque prise suit le même contrôle que Chatterbox.
Méthode de travail : docs/VOIX-LIBRE.md, « Chatterbox et VoiceStudio ».
"""
import sys, os, re, json, time, argparse, difflib, warnings

os.environ.setdefault("TQDM_DISABLE", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
warnings.filterwarnings("ignore")
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from voix import charger, texte_parle, _norm, _son
CATALOGUE = os.path.normpath(os.path.join(ICI, "..", "marque", "voix-libre", "catalogue.json"))


def catalogue():
    return json.load(open(CATALOGUE, encoding="utf-8"))


def lister():
    c = catalogue()
    print(f"Modèles de voix ({os.path.relpath(CATALOGUE)}) ; ✓ : validée par le propriétaire")
    for nom, v in c["modeles"].items():
        mot = v.get("moteur", "chatterbox")
        regl = (f"{mot}, expressivité {v.get('exageration')}, cfg {v.get('cfg')}, graine {v.get('graine')}" if mot == "chatterbox"
                else f"{mot}{', cfg ' + str(v['cfg']) if v.get('cfg') is not None else ''}, graine {v.get('graine')}") \
            if v.get("reference") else "à enregistrer"
        print(f"  {'✓' if v.get('valide') else ' '} {nom:18s} {v['voix']} ({regl}) ; vidéos : {', '.join(v.get('videos', [])) or 'aucune'}")
    print("Voix ElevenLabs utilisées (personnes réelles prêtées à ElevenLabs : jamais copiées) :")
    for v in c.get("elevenlabs", []):
        print(f"  {v['nom']} ({v['voice_id']}) ; vidéos : {', '.join(v.get('videos', [])) or 'aucune'} ; offre : {v.get('offre', '?')}")
    print(f"Voix Fish Audio (connecteur, modèle {c.get('fish_modele')}) ; offre {c.get('fish_offre')} :")
    for v in c.get("fish", []):
        print(f"  {v['nom']} ({v['langue']}, {v['voice_id']}) {v['voix']} ; vidéos : {', '.join(v['videos']) or 'aucune'}")


def modele(nom):
    """Réglages d'un modèle du catalogue, avec le chemin complet de sa référence. Refus d'un modèle sans référence."""
    v = catalogue()["modeles"].get(nom)
    if v is None: sys.exit(f"Modèle de voix inconnu : {nom} (liste : --catalogue)")
    if not v.get("reference"): sys.exit(f"Le modèle « {nom} » n'a pas encore de voix de référence : {v.get('accord', '')}")
    ref = os.path.join(os.path.dirname(CATALOGUE), v["reference"])
    if not os.path.exists(ref): sys.exit(f"Voix de référence introuvable : {ref}")
    return {**v, "reference": ref}


STUDIO = {"voxcpm": "voxcpm-clone", "qwen": "qwen-clone"}


class MoteurStudio:
    """Moteur de VoiceStudio (VoxCPM2 ou Qwen3-TTS) présenté à dire() comme Chatterbox : generate() envoie la phrase et la
    graine du tirage en cours (torch.manual_seed) au serveur moteur/voix_studio.py, qui tourne dans .venv-studio, puis
    relit la prise. La référence et son texte sont donnés au lancement ; prepare_conditionals() n'a donc rien à faire."""

    def __init__(self, moteur, reference, texte_reference, fils):
        import subprocess, tempfile
        py = os.path.normpath(os.path.join(ICI, "..", ".venv-studio", "bin", "python"))
        if not os.path.exists(py): sys.exit("Moteurs VoiceStudio absents : bash installer-voix-studio.sh")
        if not reference: sys.exit(f"Le moteur {moteur} copie une voix de référence : indiquer --modele ou --reference")
        cmd = [py, os.path.join(ICI, "voix_studio.py"), "--serveur", "--moteur", STUDIO[moteur],
               "--reference", reference, "--fils", str(fils)]
        if texte_reference: cmd += ["--texte-reference", texte_reference]
        self.nom, self.n = moteur, 0
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8", bufsize=1)
        self.dossier = tempfile.mkdtemp(prefix="voix-studio-")
        self.sr = self._lire()["sr"]

    def _lire(self):
        ligne = self.p.stdout.readline()
        if not ligne: sys.exit(f"VoiceStudio ({self.nom}) s'est arrêté : voir les messages ci-dessus")
        r = json.loads(ligne)
        if "erreur" in r: sys.exit(f"VoiceStudio ({self.nom}) : {r['erreur']}")
        return r

    def prepare_conditionals(self, *_args, **_kw):
        pass

    def generate(self, texte, language_id="fr", exaggeration=None, cfg_weight=None):
        import torch, soundfile as sf
        self.n += 1
        f = os.path.join(self.dossier, f"prise{self.n:03d}.wav")
        q = {"texte": texte, "graine": torch.initial_seed(), "sortie": f, "cfg": cfg_weight}
        self.p.stdin.write(json.dumps(q, ensure_ascii=False) + "\n"); self.p.stdin.flush()
        self._lire()
        x, sr = sf.read(f, dtype="float32"); os.remove(f)
        if x.ndim > 1: x = x.mean(axis=1)
        return torch.from_numpy(nettoyer(x, sr)).unsqueeze(0)

    def fermer(self):
        if self.p.poll() is None: self.p.stdin.close(); self.p.wait(timeout=60)
        try: os.rmdir(self.dossier)                  # dossier des prises, vide à ce stade
        except OSError: pass


def nettoyer(x, sr):
    """Les moteurs de VoiceStudio laissent un ronflement sous 80 Hz (-46 dB, voix E) et jusqu'à 0,5 s de vide avant la phrase,
    que la transcription compte dans le premier mot : on retire les deux."""
    import numpy as np
    from scipy.signal import butter, sosfiltfilt
    x = sosfiltfilt(butter(4, 85, "highpass", fs=sr, output="sos"), x).astype(np.float32)
    pas = int(0.01 * sr)
    e = np.sqrt(np.mean(x[:len(x) // pas * pas].reshape(-1, pas) ** 2, axis=1))
    return x[max(0, int(np.argmax(e > 0.05 * np.percentile(e, 95))) - 4) * pas:]


def ouvrir(moteur, reference, texte_reference, a):
    """Le moteur qui dira les phrases : Chatterbox (par défaut) ou un moteur de VoiceStudio."""
    if moteur in STUDIO: return MoteurStudio(moteur, reference, texte_reference, a.fils)
    if moteur != "chatterbox": sys.exit(f"Moteur inconnu : {moteur} (chatterbox, {', '.join(STUDIO)})")
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    if reference: m.prepare_conditionals(reference, exaggeration=a.exageration)
    return m


def preparer(texte):
    """Texte affiché -> texte dit : sans balises [..], sans astérisques ni guillemets « », et sans l'espace
    que la typographie française met avant ? ! : ; (le modèle, entraîné sans, divague après « construction ? »)."""
    t = re.sub(r"\[[^\]]*\]", " ", texte)
    t = t.replace(" ", " ").replace(" ", " ").replace("*", "").replace("«", "").replace("»", "")
    t = re.sub(r"\s+([?!:;.,])", r"\1", t)
    return " ".join(t.split())


def ecouter(w, x, sr):
    """Transcription horodatée d'une prise, sans amorce (pour ne pas souffler les mots attendus).
    Les morceaux que Whisper détache (« C » + « 'est ») sont recollés au mot précédent ; la ponctuation seule est ignorée."""
    import librosa
    y = librosa.resample(x, orig_sr=sr, target_sr=16000)
    segs, _ = w.transcribe(y, language="fr", word_timestamps=True, condition_on_previous_text=False)
    mots = []
    for s in segs:
        for m in s.words or []:
            t = m.word.strip()
            if not re.search(r"\w", t): continue
            if mots and (t[0] in "'’-" or mots[-1]["text"][-1] in "'’"):
                mots[-1] = {"text": mots[-1]["text"] + t, "start": mots[-1]["start"], "end": float(m.end)}
            else:
                mots.append({"text": t, "start": float(m.start), "end": float(m.end)})
    return mots


UNITES = "zero un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize dix-sept dix-huit dix-neuf".split()
DIZAINES = {2: "vingt", 3: "trente", 4: "quarante", 5: "cinquante", 6: "soixante", 8: "quatre-vingt"}


def en_lettres(n):
    """1974 -> « mille neuf cent soixante-quatorze » (jusqu'à 999 999) : la voix dit les nombres en lettres, la réécoute les écrit en chiffres."""
    if n < 20: return UNITES[n]
    if n < 100:
        d, u = divmod(n, 10)
        if d in (7, 9): d, u = d - 1, u + 10
        return DIZAINES[d] + (f"{' et ' if u in (1, 11) and d != 8 else '-'}{UNITES[u]}" if u else "")
    base, nom = (100, "cent") if n < 1000 else (1000, "mille"); k, r = divmod(n, base)
    return (en_lettres(k) + " " if k > 1 else "") + nom + (" " + en_lettres(r) if r else "")


def morceaux(mot):
    """Un mot en morceaux comparables à l'oreille : « procès-verbal » = « procès verbal », « 48 » = « quarante-huit », « E4 » = « e quatre »."""
    r = []
    for n in (_norm(p) for p in re.split(r"-|(?<=[^\W\d])(?=\d)|(?<=\d)(?=[^\W\d])", mot)): r += re.split(r"[ -]", en_lettres(int(n))) if n.isdigit() and len(n) < 7 else [n] if n else []
    return [_son(n) for n in r]


def controler(attendu, mots):
    """(part des mots attendus retrouvés dans l'ordre, indice du dernier mot reconnu qui appartient à la phrase).
    Après le dernier mot retrouvé, un mot reconnu proche du mot attendu suivant (« sécurité » pour « sécurisé »)
    appartient encore à la phrase : la transcription l'a mal écrit, ce n'est pas un surplus à couper."""
    a = [n for m in attendu.split() for n in morceaux(m)]
    r, rang = [], []
    for i, m in enumerate(mots):
        for n in morceaux(m["text"]): r.append(n); rang.append(i)
    blocs = [b for b in difflib.SequenceMatcher(None, a, r, autojunk=False).get_matching_blocks() if b.size]
    if not blocs: return 0.0, None
    fin = max(blocs, key=lambda b: b.b + b.size)
    ia, ir = fin.a + fin.size, fin.b + fin.size
    while ia < len(a) and ir < len(r) and difflib.SequenceMatcher(None, a[ia], r[ir]).ratio() >= 0.6:
        ia += 1; ir += 1
    return sum(b.size for b in blocs) / max(1, len(a)), rang[ir - 1]


def couper(x, sr, t_fin, t_parasite):
    """Fin de la phrase : premier silence franc (100 ms sous -42 dB) après le dernier mot attendu ; s'il y a un mot
    parasite collé sans silence, le point le plus calme avant lui. Fondu de sortie de 40 ms. Renvoie la prise coupée."""
    import numpy as np
    pas, fen = int(0.01 * sr), int(0.02 * sr)
    db = lambda i: 20 * np.log10(np.sqrt(np.mean(x[i:i + fen] ** 2)) + 1e-9)
    i0 = max(0, int((t_fin - 0.04) * sr))
    i1 = len(x) if t_parasite is None else min(len(x), int((t_parasite + 0.08) * sr))
    trames = list(range(i0, max(i0, i1 - fen), pas))
    calmes, coupe = 0, None
    for i in trames:
        calmes = calmes + 1 if db(i) < -42 else 0
        if calmes >= 10: coupe = i - 3 * pas; break          # 60 ms après le début du silence (fondu dans le silence)
    if coupe is None and trames:
        if t_parasite is None and len(x) / sr - t_fin < 0.8: return x     # rien de notable après la phrase
        lim = i1 if t_parasite is not None else min(len(x), int((t_fin + 0.6) * sr))
        coupe = min([i for i in trames if i < lim - fen] or trames, key=db) + fen // 2
    if coupe is None or coupe >= len(x): return x
    y = x[:coupe].copy(); n = min(len(y), int(0.04 * sr))
    y[len(y) - n:] *= np.linspace(1, 0, n, dtype=np.float32)
    return y


def dire(m, w, dit, a, etiquette):
    """Une phrase : jusqu'à a.essais prises (graines a.graine, a.graine + 1…), chacune réécoutée ; la meilleure est coupée
    après son dernier mot. Renvoie (prise, mots relatifs, part des mots retrouvés, mots attendus), ou None si rien n'est reconnu."""
    import numpy as np, torch
    meilleure = None
    for essai in range(a.essais):
        t1 = time.time()
        torch.manual_seed(a.graine + essai)
        x = m.generate(dit, language_id="fr", exaggeration=a.exageration, cfg_weight=a.cfg)
        x = x.squeeze(0).cpu().numpy().astype(np.float32)
        mots = ecouter(w, x, m.sr)
        score, der = controler(dit, mots)
        propre = der is not None and der == len(mots) - 1
        print(f"  {etiquette}, prise {essai + 1} : {len(x) / m.sr:.1f} s, {score:.0%} des mots"
              f"{'' if propre else ', surplus après la phrase'} ({time.time() - t1:.0f} s)", flush=True)
        if score < 1 or not propre: print("    entendu : " + " ".join(g["text"] for g in mots), flush=True)
        cle = (score, propre)                 # d'abord les mots (un surplus se coupe, un mot manquant non)
        if meilleure is None or cle > meilleure[0]: meilleure = (cle, x, mots, score, der)
        if score >= a.seuil and propre: break
    _, x, mots, score, der = meilleure
    if der is None: return None
    if score < a.seuil: print(f"  ! {etiquette} : seulement {score:.0%} des mots, à réécouter")
    avant = len(x)
    x = couper(x, m.sr, mots[der]["end"], mots[der + 1]["start"] if der + 1 < len(mots) else None)
    if avant - len(x) > 0.2 * m.sr: print(f"    {(avant - len(x)) / m.sr:.1f} s coupées après la phrase")
    n_att = len([n for n in (_norm(v) for v in dit.split()) if n])
    fin = len(x) / m.sr
    rel = [{"text": g["text"], "start": round(min(g["start"], fin), 3), "end": round(min(g["end"], fin), 3)}
           for g in mots[:der + 1]]
    return x, rel, score, n_att


def extraits(a):
    """Extrait d'écoute de chaque modèle du catalogue (ou du seul --modele) : marque/voix-libre/extraits/<modele>.mp3.
    Chaque modèle est dit par son moteur (Chatterbox, ou VoxCPM2 et Qwen3-TTS de VoiceStudio)."""
    import subprocess, tempfile, numpy as np, torch, soundfile as sf
    torch.set_num_threads(a.fils)
    from faster_whisper import WhisperModel
    c = catalogue()
    base = os.path.dirname(CATALOGUE)                # une voix privée (prive/) n'est pas dans tous les conteneurs : on la passe
    noms = [a.modele] if a.modele else [n for n, v in c["modeles"].items()
                                        if v.get("reference") and os.path.exists(os.path.join(base, v["reference"]))]
    w = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=a.fils)
    dit = preparer(c["extrait"])
    cb = None                                        # Chatterbox, chargé une seule fois s'il sert
    for nom in noms:
        v = modele(nom)
        mot = a.moteur or v.get("moteur", "chatterbox")
        for cle, defaut in (("exageration", 0.5), ("cfg", 0.5 if mot == "chatterbox" else 2.0), ("graine", 1)):
            setattr(a, cle, getattr(a, "_" + cle) if getattr(a, "_" + cle) is not None else v.get(cle, defaut))
        if mot == "chatterbox":
            if cb is None: cb = ouvrir("chatterbox", None, None, a)
            m = cb; m.prepare_conditionals(v["reference"], exaggeration=a.exageration)
        else:
            m = ouvrir(mot, v["reference"], v.get("texte_reference"), a)
        r = dire(m, w, dit, a, nom)
        if mot != "chatterbox": m.fermer()
        if r is None: print(f"  ! {nom} : aucun mot reconnu, extrait non écrit"); continue
        x, _, score, _ = r
        with tempfile.NamedTemporaryFile(suffix=".wav") as t:
            sf.write(t.name, x, m.sr, subtype="PCM_16")
            sortie = os.path.join(base, v.get("extrait") or f"extraits/{nom}.mp3")
            os.makedirs(os.path.dirname(sortie), exist_ok=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", t.name, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                            "-ar", "44100", "-ac", "1", "-codec:a", "libmp3lame", "-q:a", "4", sortie], check=True)
        print(f"-> {os.path.relpath(sortie)} ({len(x) / m.sr:.1f} s, {score:.0%} des mots ; {mot}, "
              f"{'expressivité ' + str(a.exageration) + ', ' if mot == 'chatterbox' else ''}cfg {a.cfg}, graine {a.graine})",
              flush=True)


def main():
    ap = argparse.ArgumentParser(description="Voix off locale (Chatterbox) pour un projet Géomètre Topo")
    ap.add_argument("projet", nargs="?")
    ap.add_argument("--modele", help="modèle du catalogue marque/voix-libre/catalogue.json (référence et réglages)")
    ap.add_argument("--autre-voix", action="store_true", help="employer une voix que le propriétaire n'a pas validée : seulement s'il la demande")
    ap.add_argument("--catalogue", action="store_true", help="lister les modèles de voix et les voix déjà utilisées")
    ap.add_argument("--extrait", action="store_true", help="générer l'extrait d'écoute des modèles (ou du seul --modele)")
    ap.add_argument("--moteur", help="chatterbox, voxcpm ou qwen (défaut : celui du modèle, sinon chatterbox)")
    ap.add_argument("--texte-reference", help="moteurs voxcpm et qwen : texte dit dans la référence (défaut : celui du modèle)")
    ap.add_argument("--reference", help="« integree », ou un enregistrement de 10 à 30 s d'une voix autorisée "
                                        "(défaut : la référence de marque.json)")
    ap.add_argument("--scenes", help="numéros de scènes, par exemple 1,2 (défaut : toutes)")
    ap.add_argument("--vers", default="audio-libre", help="dossier de sortie, relatif au projet (défaut : audio-libre)")
    ap.add_argument("--silence", type=float, default=0.6, help="silence entre deux scènes (s)")
    ap.add_argument("--exageration", type=float, help="expressivité, 0.25 à 1 (défaut : marque.json, sinon 0.5)")
    ap.add_argument("--cfg", type=float, help="fidélité au rythme de la référence, 0 à 1 (défaut : marque.json, sinon 0.5)")
    ap.add_argument("--essais", type=int, default=3, help="prises au plus par phrase (défaut 3)")
    ap.add_argument("--seuil", type=float, default=0.9, help="part des mots à retrouver pour accepter une prise")
    ap.add_argument("--graine", type=int, help="graine du tirage, même graine, même voix (défaut : marque.json, sinon 1)")
    ap.add_argument("--fils", type=int, default=max(1, (os.cpu_count() or 2) - 1), help="cœurs utilisés")
    ap.add_argument("--ecoute-finale", default="large-v3",
                    help="Whisper qui réécoute la voix assemblée et donne voix-complete.mots.json (défaut large-v3, "
                         "plus juste que « small » sur « lotissement » et « Géomètre » ; « aucune » : mots des prises)")
    a = ap.parse_args()
    for cle in ("exageration", "cfg", "graine"): setattr(a, "_" + cle, getattr(a, cle))   # réglages donnés à la main
    if a.catalogue: lister(); return
    if a.extrait: extraits(a); return
    if not a.projet: ap.error("indiquer le projet (ou --catalogue, --extrait)")
    v = modele(a.modele) if a.modele else {}
    if not v.get("valide") and not a.autre_voix:
        sys.exit("Voix non validée par le propriétaire (31 décembre 2026). Les siennes : --modele " + ", ".join(n for n, m in catalogue()["modeles"].items() if m.get("valide")) + ". Une autre s'il la demande : --autre-voix")
    if a.modele:
        if a.reference is None: a.reference = v["reference"]
        for cle in ("exageration", "cfg", "graine"):
            if getattr(a, cle) is None and v.get(cle) is not None: setattr(a, cle, v[cle])
    moteur = a.moteur or v.get("moteur", "chatterbox")
    if a.texte_reference is None and a.reference == v.get("reference"): a.texte_reference = v.get("texte_reference")
    if moteur != "chatterbox" and a.cfg is None: a.cfg = 2.0     # cfg de VoxCPM2 (1,5 à 3), sans rapport avec Chatterbox

    import numpy as np, torch, torchaudio as ta
    torch.set_num_threads(a.fils)
    from faster_whisper import WhisperModel

    sb, mq = charger(a.projet)
    vl = mq.get("voix_libre", {})
    for cle, defaut in (("exageration", 0.5), ("cfg", 0.5), ("graine", 1)):
        if getattr(a, cle) is None: setattr(a, cle, vl.get(cle, defaut))
    if a.reference is None and vl.get("reference"):
        a.reference = os.path.join(os.path.dirname(os.path.join(a.projet, sb.get("marque", "../../marque/marque.json"))),
                                   vl["reference"])
    if a.reference == "integree": a.reference = None
    if a.reference and not os.path.exists(a.reference): sys.exit(f"Voix de référence introuvable : {a.reference}")
    choix = {int(n) for n in a.scenes.split(",")} if a.scenes else None
    textes = [(i + 1, texte_parle(sc)) for i, sc in enumerate(sb["scenes"])
              if texte_parle(sc) and (choix is None or i + 1 in choix)]
    if not textes: sys.exit("Aucune phrase à dire.")
    sortie = a.vers if os.path.isabs(a.vers) else os.path.join(a.projet, a.vers)
    os.makedirs(sortie, exist_ok=True)

    t0 = time.time()
    m = ouvrir(moteur, a.reference, a.texte_reference, a)
    w = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=a.fils)
    print(f"Modèles chargés en {time.time() - t0:.0f} s. Moteur : {moteur}. Voix : "
          f"{os.path.normpath(a.reference) if a.reference else 'intégrée'}"
          f"{', expressivité ' + str(a.exageration) if moteur == 'chatterbox' else ''}, cfg {a.cfg}, graine {a.graine}",
          flush=True)

    blanc = np.zeros(int(a.silence * m.sr), dtype=np.float32)
    import soundfile as sf
    dossier = os.path.join(sortie, "scenes"); os.makedirs(dossier, exist_ok=True)
    retenues = {}                                  # scène -> (prise coupée, mots relatifs, part des mots, mots attendus)
    for num, texte in textes:
        dit = preparer(texte)
        r = dire(m, w, dit, a, f"scène {num}")
        if r is None: sys.exit(f"Scène {num} : aucun mot reconnu, voix inutilisable.")
        x, rel, score, n_att = r
        sf.write(os.path.join(dossier, f"scene{num:02d}.wav"), x, m.sr, subtype="PCM_16")
        json.dump({"texte": dit, "score": score, "attendus": n_att, "words": rel},
                  open(os.path.join(dossier, f"scene{num:02d}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        retenues[num] = (x, rel, score, n_att)

    # Assemblage dans l'ordre du storyboard : les phrases générées ici et, avec --scenes, les autres phrases déjà
    # retenues dans scenes/ (seulement si leur texte n'a pas changé depuis).
    morceaux, tous, t_cur, attendus, retrouves, dits = [], [], 0.0, 0, 0, []
    for i, sc in enumerate(sb["scenes"]):
        num, texte = i + 1, texte_parle(sc)
        if not texte: continue
        if num not in retenues:
            pj = os.path.join(dossier, f"scene{num:02d}.json"); pw = pj[:-5] + ".wav"
            if not (os.path.exists(pj) and os.path.exists(pw)): continue
            d = json.load(open(pj, encoding="utf-8"))
            if d.get("texte") != preparer(texte):
                print(f"  ! scène {num} : texte changé depuis sa prise, non reprise (à refaire : --scenes {num})"); continue
            y, sr = sf.read(pw, dtype="float32")
            if sr != m.sr: sys.exit(f"{pw} : {sr} Hz au lieu de {m.sr}")
            retenues[num] = (y, d["words"], d["score"], d["attendus"])
            print(f"  scène {num} : reprise de {os.path.relpath(pw, sortie)}")
        x, rel, score, n_att = retenues[num]
        attendus += n_att; retrouves += round(score * n_att); dits.append(preparer(texte))
        if morceaux: morceaux.append(blanc); t_cur += len(blanc) / m.sr
        tous += [{"text": g["text"], "start": round(t_cur + g["start"], 3), "end": round(t_cur + g["end"], 3)} for g in rel]
        morceaux.append(x); t_cur += len(x) / m.sr

    tout = np.concatenate(morceaux)
    wav_out = os.path.join(sortie, "voix-complete.wav")
    ta.save(wav_out, torch.from_numpy(tout).unsqueeze(0), m.sr)
    if moteur != "chatterbox": m.fermer()                # libère la mémoire avant la réécoute finale
    if a.ecoute_finale and a.ecoute_finale != "aucune":
        # La voix assemblée est réécoutée d'un bloc par un Whisper plus juste : ses mots servent à l'alignement.
        if a.ecoute_finale != "small":
            del w
            w = WhisperModel(a.ecoute_finale, device="cpu", compute_type="int8", cpu_threads=a.fils)
        tous = [{"text": g["text"], "start": round(g["start"], 3), "end": round(g["end"], 3)}
                for g in ecouter(w, tout, m.sr)]
        part, _ = controler(" ".join(dits), tous)
        retrouves = round(part * attendus)
        print(f"  réécoute finale ({a.ecoute_finale}) : {retrouves}/{attendus} mots ; entendu : "
              f"{' '.join(g['text'] for g in tous)}", flush=True)
    mots_out = os.path.join(sortie, "voix-complete.mots.json")
    json.dump({"words": tous}, open(mots_out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"-> {wav_out} ({len(tout) / m.sr:.1f} s), {retrouves}/{attendus} mots retrouvés, en {time.time() - t0:.0f} s")
    print(f"Ensuite (remplace audio/sceneNN.mp3) : python3 moteur/voix.py aligner {a.projet} {wav_out} {mots_out}")


if __name__ == "__main__":
    main()
