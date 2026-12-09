#!/usr/bin/env python3
"""Voix off Géomètre Topo.

  python3 moteur/voix.py script   projets/<p>             -> projets/<p>/script-voix.txt (à coller dans ElevenLabs)
  python3 moteur/voix.py generer  projets/<p>             -> audio/sceneNN.mp3 + sceneNN.json (horodatage mot à mot)
  python3 moteur/voix.py decouper projets/<p> voix.mp3    -> découpe une voix off unique en audio/sceneNN.mp3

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


if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    cmd, projet = sys.argv[1], sys.argv[2]
    {"script": lambda: script(projet), "generer": lambda: generer(projet),
     "decouper": lambda: decouper(projet, sys.argv[3])}[cmd]()
