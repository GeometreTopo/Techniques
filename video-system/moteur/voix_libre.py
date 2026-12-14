#!/usr/bin/env python3
"""Voix off gratuite et locale avec Chatterbox (Resemble AI, licence MIT), en secours d'ElevenLabs.

À lancer avec le Python de l'environnement dédié (bash installer-voix-libre.sh) :
    .venv-voix/bin/python moteur/voix_libre.py projets/<p> [--scenes 1,2] [--vers audio-libre] [--reference voix.wav|integree]

Chaque phrase est générée puis réécoutée par une transcription locale (faster-whisper) et contrôlée :
  - le surplus que le modèle ajoute parfois après la phrase (mots inventés, répétition) est coupé au premier silence ;
  - une phrase incomplète ou suivie d'un surplus est refaite avec une autre graine (gratuit : seulement du temps de calcul),
    jusqu'à --essais fois ; la prise gardée est celle qui contient le plus de mots attendus.

Produit dans projets/<p>/<vers>/ :
    voix-complete.wav        les phrases des scènes, séparées par un silence
    voix-complete.mots.json  l'horodatage mot à mot, au format lu par « voix.py aligner »
    scenes/sceneNN.wav, .json  chaque phrase retenue, à part
Refaire une phrase : --scenes 4 --graine 11 (par exemple) dans le même dossier. Seules ces phrases sont générées ;
les autres sont reprises de scenes/ (si leur texte n'a pas changé) et la voix complète est réassemblée.
Ensuite, avec le Python habituel, la découpe en scènes et le calage des sous-titres :
    python3 moteur/voix.py aligner projets/<p> <vers>/voix-complete.wav <vers>/voix-complete.mots.json
Cette dernière commande remplace audio/sceneNN.mp3 : seulement si le propriétaire a choisi cette voix.

Voix : par défaut, la voix féminine française de marque/marque.json (« voix_libre » : référence, expressivité, graine).
--reference integree : la voix intégrée au modèle (accent étranger). --reference fichier : un enregistrement propre de 10 à
30 s, uniquement d'une personne qui a donné son accord : jamais « Rose » ni une voix d'un service tiers.
Chaque fichier produit porte le filigrane inaudible « Perth » de Resemble AI.
"""
import sys, os, re, json, time, argparse, difflib, warnings

os.environ.setdefault("TQDM_DISABLE", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
warnings.filterwarnings("ignore")
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from voix import charger, texte_parle, _norm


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


def _son(n):
    """Forme sonore approchée d'un mot normalisé, pour ne pas compter comme faute une orthographe que l'oreille ne
    distingue pas : « sécurisée » = « sécurisé », « terriens » = « terrien », « morsellement » = « morcellement »."""
    s = re.sub(r"c(?=[eiy])", "s", n)
    s = re.sub(r"(.)\1+", r"\1", s)
    return re.sub(r"(?:es|s|x|e)$", "", s) if len(s) > 3 else s


def controler(attendu, mots):
    """(part des mots attendus retrouvés dans l'ordre, indice du dernier mot reconnu qui appartient à la phrase).
    Après le dernier mot retrouvé, un mot reconnu proche du mot attendu suivant (« sécurité » pour « sécurisé »)
    appartient encore à la phrase : la transcription l'a mal écrit, ce n'est pas un surplus à couper."""
    a = [_son(n) for n in (_norm(m) for m in attendu.split()) if n]
    r = [_son(_norm(m["text"])) for m in mots]
    blocs = [b for b in difflib.SequenceMatcher(None, a, r, autojunk=False).get_matching_blocks() if b.size]
    if not blocs: return 0.0, None
    fin = max(blocs, key=lambda b: b.b + b.size)
    ia, ir = fin.a + fin.size, fin.b + fin.size
    while ia < len(a) and ir < len(r) and difflib.SequenceMatcher(None, a[ia], r[ir]).ratio() >= 0.6:
        ia += 1; ir += 1
    return sum(b.size for b in blocs) / max(1, len(a)), ir - 1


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


def main():
    ap = argparse.ArgumentParser(description="Voix off locale (Chatterbox) pour un projet Géomètre Topo")
    ap.add_argument("projet")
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
    a = ap.parse_args()

    import numpy as np, torch, torchaudio as ta
    torch.set_num_threads(a.fils)
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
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
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    if a.reference: m.prepare_conditionals(a.reference, exaggeration=a.exageration)
    w = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=a.fils)
    print(f"Modèles chargés en {time.time() - t0:.0f} s. Voix : {os.path.normpath(a.reference) if a.reference else 'intégrée'}"
          f", expressivité {a.exageration}, cfg {a.cfg}, graine {a.graine}", flush=True)

    blanc = np.zeros(int(a.silence * m.sr), dtype=np.float32)
    import soundfile as sf
    dossier = os.path.join(sortie, "scenes"); os.makedirs(dossier, exist_ok=True)
    retenues = {}                                  # scène -> (prise coupée, mots relatifs, part des mots, mots attendus)
    for num, texte in textes:
        dit, meilleure = preparer(texte), None
        for essai in range(a.essais):
            t1 = time.time()
            torch.manual_seed(a.graine + essai)
            x = m.generate(dit, language_id="fr", exaggeration=a.exageration, cfg_weight=a.cfg)
            x = x.squeeze(0).cpu().numpy().astype(np.float32)
            mots = ecouter(w, x, m.sr)
            score, der = controler(dit, mots)
            propre = der is not None and der == len(mots) - 1
            print(f"  scène {num}, prise {essai + 1} : {len(x) / m.sr:.1f} s, {score:.0%} des mots"
                  f"{'' if propre else ', surplus après la phrase'} ({time.time() - t1:.0f} s)", flush=True)
            if score < 1 or not propre: print("    entendu : " + " ".join(g["text"] for g in mots), flush=True)
            cle = (score, propre)                 # d'abord les mots (un surplus se coupe, un mot manquant non)
            if meilleure is None or cle > meilleure[0]: meilleure = (cle, x, mots, score, der)
            if score >= a.seuil and propre: break
        _, x, mots, score, der = meilleure
        if der is None: sys.exit(f"Scène {num} : aucun mot reconnu, voix inutilisable.")
        if score < a.seuil: print(f"  ! scène {num} : seulement {score:.0%} des mots, à réécouter")
        avant = len(x)
        x = couper(x, m.sr, mots[der]["end"], mots[der + 1]["start"] if der + 1 < len(mots) else None)
        if avant - len(x) > 0.2 * m.sr: print(f"    {(avant - len(x)) / m.sr:.1f} s coupées après la phrase")
        n_att = len([n for n in (_norm(v) for v in dit.split()) if n])
        fin = len(x) / m.sr
        rel = [{"text": g["text"], "start": round(min(g["start"], fin), 3), "end": round(min(g["end"], fin), 3)}
               for g in mots[:der + 1]]
        sf.write(os.path.join(dossier, f"scene{num:02d}.wav"), x, m.sr, subtype="PCM_16")
        json.dump({"texte": dit, "score": score, "attendus": n_att, "words": rel},
                  open(os.path.join(dossier, f"scene{num:02d}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        retenues[num] = (x, rel, score, n_att)

    # Assemblage dans l'ordre du storyboard : les phrases générées ici et, avec --scenes, les autres phrases déjà
    # retenues dans scenes/ (seulement si leur texte n'a pas changé depuis).
    morceaux, tous, t_cur, attendus, retrouves = [], [], 0.0, 0, 0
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
        attendus += n_att; retrouves += round(score * n_att)
        if morceaux: morceaux.append(blanc); t_cur += len(blanc) / m.sr
        tous += [{"text": g["text"], "start": round(t_cur + g["start"], 3), "end": round(t_cur + g["end"], 3)} for g in rel]
        morceaux.append(x); t_cur += len(x) / m.sr

    tout = np.concatenate(morceaux)
    wav_out = os.path.join(sortie, "voix-complete.wav")
    ta.save(wav_out, torch.from_numpy(tout).unsqueeze(0), m.sr)
    mots_out = os.path.join(sortie, "voix-complete.mots.json")
    json.dump({"words": tous}, open(mots_out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"-> {wav_out} ({len(tout) / m.sr:.1f} s), {retrouves}/{attendus} mots retrouvés, en {time.time() - t0:.0f} s")
    print(f"Ensuite (remplace audio/sceneNN.mp3) : python3 moteur/voix.py aligner {a.projet} {wav_out} {mots_out}")


if __name__ == "__main__":
    main()
