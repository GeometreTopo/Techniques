#!/usr/bin/env python3
"""Contrôle de la voix d'une vidéo finie : sa bande son est transcrite par Whisper large-v3 puis comparée au script.

    .venv-voix/bin/python moteur/controle_voix.py projets/<p> [sortie/<p>/video.mp4]

Affiche ce qui est entendu, phrase par phrase, puis les mots du script manquants ou entendus autrement, scène par scène.
Ce contrôle porte sur la vidéo telle qu'elle sera publiée : la découpe en scènes peut couper un mot que la voix seule
contient, et des bruitages peuvent en masquer un (vidéo 007 : « sécurisé », « terrien », « morcellement » coupés,
« cadastre » masqué). Il ne remplace pas l'écoute du propriétaire. Premier usage : modèle large-v3 téléchargé (environ 3 Go).
"""
import sys, os, re, subprocess, difflib, warnings

warnings.filterwarnings("ignore")
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from voix import charger, texte_parle, _norm, _ressemble


def entendre(video):
    """Mots horodatés de la bande son ; les morceaux détachés (« l » + « 'argent », « abonnez » + « -vous ») sont recollés."""
    import numpy as np
    from faster_whisper import WhisperModel
    brut = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                          capture_output=True, check=True).stdout
    w = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 2)
    son = np.frombuffer(brut, dtype=np.float32)

    def passe(debut, fin, sur=False):
        segs, _ = w.transcribe(son[int(debut * 16000):int(fin * 16000)], language="fr", word_timestamps=True,
                               condition_on_previous_text=False, beam_size=5)
        mots = []
        for s in segs:
            if sur and (s.no_speech_prob > 0.4 or s.avg_logprob < -0.6): continue        # musique prise pour de la parole
            for m in s.words or []:
                t = m.word.strip()
                if not t: continue
                if mots and (t[0] in "'’-" or mots[-1][2][-1] in "'’"):
                    mots[-1] = (mots[-1][0], debut + float(m.end), mots[-1][2] + t)
                else:
                    mots.append((debut + float(m.start), debut + float(m.end), t))
        return mots

    fin = len(son) / 16000
    mots = passe(0, fin)
    # une phrase courte, seule après plusieurs secondes de musique, est parfois sautée (vidéo 020) : ces trous sont réécoutés à part
    trous = [(a, b) for a, b in zip([0.0] + [m[1] for m in mots], [m[0] for m in mots] + [fin]) if b - a > 2.5]
    return sorted(mots + [m for a, b in trous for m in passe(a, b, True)])


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    projet = sys.argv[1].rstrip("/")
    video = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ICI, "..", "sortie", os.path.basename(projet), "video.mp4")
    mots = entendre(video)
    if not mots: sys.exit("Aucun mot entendu dans la bande son.")
    phrases, cur = [], [mots[0]]
    for a, b in zip(mots, mots[1:]):
        if b[0] - a[1] > 0.3: phrases.append(cur); cur = [b]
        else: cur.append(b)
    phrases.append(cur)
    print("Entendu dans", os.path.relpath(video))
    for p in phrases: print(f"  {p[0][0]:6.2f}-{p[-1][1]:6.2f} : " + " ".join(m[2] for m in p))

    sb, _ = charger(projet)
    script = [(i + 1, m) for i, sc in enumerate(sb["scenes"]) for m in texte_parle(sc).split() if _norm(m)]
    a = [_norm(m) for _, m in script]
    r = [_norm(m[2]) for m in mots]
    ecarts = []
    for tag, a1, a2, b1, b2 in difflib.SequenceMatcher(None, a, r, autojunk=False).get_opcodes():
        if tag == "equal" or tag == "insert": continue
        jb = b1
        for ia in range(a1, a2):
            j = next((jj for jj in range(jb, min(b2, jb + 2)) if _ressemble(a[ia], r[jj], 0.8)), None)
            if j is not None: jb = j + 1; continue          # orthographe voisine : le mot est dit
            ecarts.append((script[ia][0], script[ia][1], " ".join(m[2] for m in mots[b1:b2]) or "rien"))
    print()
    if not ecarts:
        print(f"Tous les mots du script sont entendus ({len(a)}/{len(a)}).")
        return
    print(f"{len(ecarts)} mot(s) du script non entendus ({len(a) - len(ecarts)}/{len(a)}) :")
    for sc, m, ent in ecarts: print(f"  scène {sc} : « {re.sub(r'[.,;:!?]+$', '', m)} » (entendu à la place : {ent})")
    sys.exit(1)


if __name__ == "__main__":
    main()
