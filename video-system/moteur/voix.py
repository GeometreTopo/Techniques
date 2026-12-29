#!/usr/bin/env python3
"""Voix off Géomètre Topo.

  python3 moteur/voix.py script   projets/<p>             -> projets/<p>/script-voix.txt (à coller dans ElevenLabs)
  python3 moteur/voix.py generer  projets/<p>             -> audio/sceneNN.mp3 + sceneNN.json (horodatage mot à mot)
  python3 moteur/voix.py decouper projets/<p> voix.mp3    -> découpe une voix off unique en audio/sceneNN.mp3
  python3 moteur/voix.py aligner  projets/<p> voix.mp3 mots.json
        -> découpe une voix off unique grâce à sa transcription horodatée (ElevenLabs Scribe ou autre) :
           coupes exactes entre les phrases + audio/sceneNN.json pour des sous-titres calés mot à mot.

« generer » appelle ElevenLabs (voix « Rose » par défaut, voir marque/marque.json) avec la clé
ELEVENLABS_API_KEY. Une scène dont le MP3 existe déjà n'est JAMAIS régénérée (les crédits sont comptés).
"""
import sys, os, json, re, base64, ssl, subprocess, urllib.request, urllib.error

ICI = os.path.dirname(os.path.abspath(__file__))


def charger(projet):
    sb = json.load(open(os.path.join(projet, "storyboard.json"), encoding="utf-8"))
    mq = json.load(open(os.path.join(projet, sb.get("marque", "../../marque/marque.json")), encoding="utf-8"))
    return sb, mq


def texte_parle(sc):
    return sc.get("texte_voix") or sc.get("sous_titre", "").replace("*", "")


def script(projet):
    sb, _ = charger(projet)
    lignes = [f"Scène {i + 1} : {texte_parle(sc)}" for i, sc in enumerate(sb["scenes"]) if texte_parle(sc)]
    p = os.path.join(projet, "script-voix.txt")
    open(p, "w", encoding="utf-8").write("\n".join(lignes) + "\n")
    print("\n".join(lignes)); print(f"\n-> {p}")


def _ssl():
    ca = os.environ.get("SSL_CERT_FILE") or os.environ.get("REQUESTS_CA_BUNDLE")
    return ssl.create_default_context(cafile=ca) if ca else ssl.create_default_context()


def _appel(voix, texte, cle, modele):
    url = (f"https://api.elevenlabs.io/v1/text-to-speech/{voix['voice_id']}/with-timestamps"
           f"?output_format=mp3_44100_128")
    corps = {"text": texte, "model_id": modele, "language_code": "fr",
             "voice_settings": {k: voix[k] for k in ("stability", "similarity_boost", "style") if k in voix}}
    req = urllib.request.Request(url, data=json.dumps(corps).encode(), method="POST",
                                 headers={"xi-api-key": cle, "Content-Type": "application/json", "Accept": "application/json"})
    with urllib.request.urlopen(req, context=_ssl(), timeout=180) as r:
        return json.loads(r.read())


def mots_depuis_alignement(al):
    """Caractères horodatés -> liste de mots {mot, debut, fin}."""
    mots, cur, d, f = [], "", None, None
    for ch, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch.isspace():
            if cur: mots.append({"mot": cur, "debut": d, "fin": f}); cur = ""
            continue
        if not cur: d = a
        cur += ch; f = b
    if cur: mots.append({"mot": cur, "debut": d, "fin": f})
    return mots


def generer(projet):
    cle = os.environ.get("ELEVENLABS_API_KEY")
    if not cle: sys.exit("ELEVENLABS_API_KEY absente : fournir la clé, ou envoyer les MP3 (voir docs/VOIX.md).")
    sb, mq = charger(projet); voix = mq["voix"]; os.makedirs(os.path.join(projet, "audio"), exist_ok=True)
    for i, sc in enumerate(sb["scenes"]):
        txt = texte_parle(sc)
        if not txt: continue
        base = os.path.join(projet, "audio", f"scene{i + 1:02d}")
        if os.path.exists(base + ".mp3"):
            print(f"scène {i + 1} : MP3 déjà présent, pas de régénération"); continue
        rep = None
        for modele in (voix["model_id"], voix.get("model_secours")):
            if not modele: continue
            try:
                rep = _appel(voix, txt, cle, modele); break
            except urllib.error.HTTPError as e:
                msg = e.read().decode(errors="replace")[:300]
                print(f"scène {i + 1} : refus {e.code} avec le modèle {modele} : {msg}")
                if e.code not in (400, 404, 422): sys.exit(1)   # clé, quota : on s'arrête
        if rep is None: sys.exit("Aucun modèle accepté.")
        open(base + ".mp3", "wb").write(base64.b64decode(rep["audio_base64"]))
        al = rep.get("alignment") or rep.get("normalized_alignment")
        if al: json.dump({"mots": mots_depuis_alignement(al)}, open(base + ".json", "w", encoding="utf-8"),
                         ensure_ascii=False, indent=1)
        print(f"scène {i + 1} : OK ({len(txt)} caractères)")


def decouper(projet, fichier):
    """Découpe une voix off unique aux N-1 plus longues pauses (N = nombre de scènes parlées)."""
    sb, _ = charger(projet)
    n = sum(1 for sc in sb["scenes"] if texte_parle(sc))
    log = subprocess.run(["ffmpeg", "-i", fichier, "-af", "silencedetect=noise=-38dB:d=0.25", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    debuts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    fins = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    pauses = [(f - d, (d + f) / 2) for d, f in zip(debuts, fins) if d > 0.3]
    if len(pauses) < n - 1:
        sys.exit(f"Seulement {len(pauses)} pauses trouvées pour {n} scènes : marquez des pauses plus nettes entre les phrases.")
    coupes = sorted(m for _, m in sorted(pauses, reverse=True)[:n - 1])
    bornes = [0.0] + coupes + [None]
    os.makedirs(os.path.join(projet, "audio"), exist_ok=True); k = 0
    for i, sc in enumerate(sb["scenes"]):
        if not texte_parle(sc): continue
        a, b = bornes[k], bornes[k + 1]; k += 1
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", fichier, "-ss", f"{a:.3f}"] + (["-to", f"{b:.3f}"] if b else []) + \
              ["-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                      "silenceremove=start_periods=1:start_threshold=-45dB,areverse",
               "-c:a", "libmp3lame", "-q:a", "2", os.path.join(projet, "audio", f"scene{i + 1:02d}.mp3")]
        subprocess.check_call(cmd); print(f"scène {i + 1} : {a:.2f} -> {b if b else 'fin'}")
    print("Vérifiez que chaque morceau correspond bien à sa phrase (planche + écoute).")


# ------------------------------------------------------------------ alignement sur transcription
CHIFFRES = {"0": "zero", "1": "un", "2": "deux", "3": "trois", "4": "quatre", "5": "cinq", "6": "six",
            "7": "sept", "8": "huit", "9": "neuf", "10": "dix", "une": "un"}


def _norm(mot):
    import unicodedata
    m = unicodedata.normalize("NFD", mot.lower().replace("’", "'"))
    m = "".join(ch for ch in m if unicodedata.category(ch) != "Mn")
    m = re.sub(r"[^a-z0-9']", "", m).strip("'")
    return CHIFFRES.get(m, m)


def _son(n):
    """Forme sonore approchée d'un mot normalisé, pour ne pas compter comme faute une orthographe que l'oreille ne
    distingue pas : « sécurisée » = « sécurisé », « terriens » = « terrien », « morsellement » = « morcellement »,
    « lever » = « levé »."""
    s = re.sub(r"c(?=[eiy])", "s", n)
    s = re.sub(r"(.)\1+", r"\1", s)
    return re.sub(r"(?:er|ez|es|s|x|e)$", "", s) if len(s) > 3 else s


def _ressemble(a, b, seuil=0.6):
    """Deux mots normalisés qui se ressemblent assez (même son, ou orthographe voisine : « s'écuviser » ~ « sécurisé »)."""
    import difflib
    sa, sb_ = _son(a), _son(b)
    return sa == sb_ or difflib.SequenceMatcher(None, sa, sb_).ratio() >= seuil


def _mots_transcription(chemin):
    d = json.load(open(chemin, encoding="utf-8"))
    if isinstance(d, dict):
        d = d.get("words") or d.get("mots") or (d.get("transcripts") or [{}])[0].get("words", [])
    out = []
    for w in d:
        if w.get("type") in ("spacing", "audio_event"): continue
        txt = w.get("text") or w.get("word") or w.get("mot") or ""
        if re.fullmatch(r"\[.*\]", txt.strip()): continue        # balises de jeu ([pause]…) : pas des mots
        deb, fin = w.get("start", w.get("debut")), w.get("end", w.get("fin"))
        # un « mot » de transcription peut contenir plusieurs mots (ex. nombres) : on le garde tel quel
        if txt.strip() and deb is not None: out.append((txt.strip(), float(deb), float(fin if fin is not None else deb)))
    return out


def _silences(fichier, seuil="-40dB", duree_min=0.2):
    log = subprocess.run(["ffmpeg", "-i", fichier, "-af", f"silencedetect=noise={seuil}:d={duree_min}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    debuts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    fins = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    return list(zip(debuts, fins))


def _recaler(trans, silences):
    """La transcription compte la pause dans le mot qui la suit : il arriverait à l'écran jusqu'à 0,7 s avant la voix. Un mot dit
    après un silence commence à la fin de ce silence, et le mot d'avant finit où ce silence commence."""
    mots = [list(m) for m in trans]; milieux = [(d + f) / 2 for _, d, f in trans]
    for s0, s1 in silences:
        k = next((i for i, c in enumerate(milieux) if c > (s0 + s1) / 2), None)
        if k is None or s1 < mots[k][1] - 0.1: continue                          # silence d'avant un autre son (souffle, bruit)
        if k + 1 < len(mots): mots[k + 1][1] = max(mots[k + 1][1], round(s1 + 0.11, 3))   # le temps de dire « un », « le »
        mots[k][1:] = [s1, max(mots[k][2], s1 + 0.05)]
        if k: mots[k - 1][2] = max(s0, mots[k - 1][1] + 0.05)
    return [tuple(m) for m in mots]


def _silence_entre(sil, f, d, debut, fin):
    """Où couper entre une phrase (dite de « debut » à f) et la suivante (de d à « fin ») : le plus long silence situé entre les deux, sinon le plus proche ; pas une pause plus longue à l'intérieur
    de l'une d'elles (« … se voit. Un piège, non. »), ni celui qui précède une phrase courte (« Sous le matelas ? Dans la valise ? »)."""
    fen = [(s0, s1) for s0, s1 in sil if s1 > f - 1.0 and s0 < d + 0.5 and s0 > debut and s1 < fin]
    return max([v for v in fen if v[1] > f and v[0] < d] or fen, key=lambda x: x[1] - x[0], default=None)


def aligner(projet, fichier, mots_json, marge_av=0.06, marge_ap=0.10):
    """Découpe une voix off complète en scènes d'après sa transcription horodatée.
    Les coupes tombent au milieu du vrai silence (mesuré) entre deux phrases ; chaque scène reçoit
    audio/sceneNN.mp3 et audio/sceneNN.json (temps de chaque mot du sous-titre, relatifs au fichier).
    Un mot que la transcription a mal écrit (« s'écuviser » pour « sécurisé ») garde son temps s'il est à sa place et
    ressemble assez ; un mot entendu sans correspondance avant le silence qui sépare deux phrases reste dans la scène
    qui finit : la découpe ne doit jamais couper un mot dit."""
    import difflib
    fichier, mots_json = (f if os.path.exists(f) else os.path.join(projet, f) for f in (fichier, mots_json))   # relatif au projet
    sb, _ = charger(projet)
    trans = _recaler(_mots_transcription(mots_json), _silences(fichier, duree_min=0.11))
    tn = [_norm(t) for t, _, _ in trans]
    legendes = []                       # (scène, mot affiché) — même découpe que le moteur de rendu
    for i, sc in enumerate(sb["scenes"]):
        if not texte_parle(sc): continue
        for m in sc.get("sous_titre", "").split(): legendes.append((i, m.replace("*", "")))
    ln = [_norm(m) for _, m in legendes]
    idx_l = [k for k, n in enumerate(ln) if n]; idx_t = [k for k, n in enumerate(tn) if n]
    sm = difflib.SequenceMatcher(None, [ln[k] for k in idx_l], [tn[k] for k in idx_t], autojunk=False)
    temps, utilises = [None] * len(legendes), set()
    for a, b, n in sm.get_matching_blocks():
        for j in range(n):
            _, d, f = trans[idx_t[b + j]]; temps[idx_l[a + j]] = [d, f]; utilises.add(idx_t[b + j])
    proches = []                        # même place, orthographe voisine
    for tag, a1, a2, b1, b2 in sm.get_opcodes():
        if tag != "replace": continue
        jb = b1
        for ia in range(a1, a2):
            for jj in range(jb, min(b2, jb + 2)):
                if _ressemble(ln[idx_l[ia]], tn[idx_t[jj]]):
                    _, d, f = trans[idx_t[jj]]; temps[idx_l[ia]] = [d, f]; utilises.add(idx_t[jj])
                    proches.append(f"{legendes[idx_l[ia]][1]} ~ {trans[idx_t[jj]][0]}"); jb = jj + 1; break
    trouves = sum(1 for k in idx_l if temps[k])
    estimes = {k for k in range(len(legendes)) if not temps[k]}
    scenes = sorted(set(i for i, _ in legendes))
    par_scene = {i: [k for k, (s, _) in enumerate(legendes) if s == i] for i in scenes}
    # mots sans temps (signes « » ou mots non retrouvés) : bornés à leur propre scène
    for i in scenes:
        ks = par_scene[i]
        for k in ks:
            if temps[k]: continue
            av = next((temps[j][1] for j in reversed(ks[:ks.index(k)]) if temps[j]), None)
            ap = next((temps[j][0] for j in ks[ks.index(k) + 1:] if temps[j]), None)
            if av is None and ap is None: sys.exit(f"Scène {i + 1} : aucun mot retrouvé dans la transcription.")
            temps[k] = [av if av is not None else ap, ap if (ap is not None and av is not None) else (av if av is not None else ap)]
    duree = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                           "-of", "csv=p=0", fichier]).decode())
    sil = _silences(fichier)
    debut_parole = {i: min(temps[k][0] for k in par_scene[i]) for i in scenes}
    fin_parole = {i: max(temps[k][1] for k in par_scene[i]) for i in scenes}
    orphelins = [(d, f) for k, (_, d, f) in enumerate(trans) if k not in utilises and tn[k]]
    coupes = {}
    for n in range(len(scenes) - 1):
        i, j = scenes[n], scenes[n + 1]
        f, d = fin_parole[i], debut_parole[j]
        sel = _silence_entre(sil, f, d, debut_parole[i], fin_parole[j])
        if sel:
            s0, s1 = sel
            entre = [(t0, t1) for t0, t1 in orphelins if t0 >= f - 0.01 and t1 <= d + 0.01]
            f = max([f] + [t1 for t0, t1 in entre if t1 <= s0 + 0.05])           # mot entendu avant le silence
            d = min([d] + [t0 for t0, t1 in entre if t0 >= s1 - 0.05])           # mot entendu après le silence
            fin_parole[i] = s0; debut_parole[j] = max(min(d, s1), s1 - 0.02)      # la phrase finit où commence le silence : la
                                                                                  # transcription arrête souvent le dernier mot trop tôt
            coupes[n] = (s0 + s1) / 2
        else:
            coupes[n] = (f + d) / 2
    der = scenes[-1]                    # dernière scène : les mots entendus après son dernier mot retrouvé lui restent
    f = max([fin_parole[der]] + [t1 for t0, t1 in orphelins if t0 >= fin_parole[der] - 0.01])
    fin_parole[der] = next((s0 for s0, s1 in sil if s1 > f and s0 > debut_parole[der]), duree)          # jusqu'au silence final
    os.makedirs(os.path.join(projet, "audio"), exist_ok=True)
    print(f"mots du script retrouvés dans la transcription : {trouves}/{len(idx_l)} ({trouves / max(1, len(idx_l)):.0%})")
    for n, i in enumerate(scenes):
        a = max(0.0, debut_parole[i] - marge_av); b = min(duree, fin_parole[i] + marge_ap)
        if n > 0: a = max(a, coupes[n - 1])
        if n + 1 < len(scenes): b = min(b, coupes[n])
        base = os.path.join(projet, "audio", f"scene{i + 1:02d}")
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", fichier, "-ss", f"{a:.3f}", "-to", f"{b:.3f}",
                               "-af", "afade=t=in:d=0.02,areverse,afade=t=in:d=0.05,areverse",
                               "-c:a", "libmp3lame", "-q:a", "2", base + ".mp3"])
        ks = par_scene[i]
        dernier_sur = max((k for k in ks if k not in estimes), default=None)
        mots = []
        for k in ks:
            d, f = temps[k]
            d = min(max(d, debut_parole[i]), fin_parole[i]); f = min(max(f, d), fin_parole[i])
            if k in estimes and dernier_sur is not None and k > dernier_sur: f = fin_parole[i]   # fin de phrase estimée
            mots.append({"mot": legendes[k][1], "debut": round(d - a, 3), "fin": round(f - a, 3)})
        json.dump({"mots": mots}, open(base + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"  scène {i + 1:2d} : {a:6.2f} -> {b:6.2f} s (parole {debut_parole[i]:6.2f} -> {fin_parole[i]:6.2f})")
    manquants = [legendes[k][1] for k in idx_l if k in estimes]
    ajoutes = [trans[k][0] for k in idx_t if k not in utilises]
    if proches: print("  retrouvés à l'orthographe près :", ", ".join(proches))
    if manquants: print("  non retrouvés (à vérifier à l'écoute) :", " ".join(manquants))
    if ajoutes: print("  entendus en plus / autrement :", " ".join(ajoutes))
    return trouves / max(1, len(idx_l))


if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    cmd, projet = sys.argv[1], sys.argv[2]
    {"script": lambda: script(projet), "generer": lambda: generer(projet),
     "decouper": lambda: decouper(projet, sys.argv[3]),
     "aligner": lambda: aligner(projet, sys.argv[3], sys.argv[4])}[cmd]()
