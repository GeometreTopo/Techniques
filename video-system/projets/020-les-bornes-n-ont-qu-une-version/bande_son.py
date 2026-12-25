"""020 · bande-son : forêt, pas, pointe sur le fer, contrôleur ; une note par borne, et l'accord complet quand le trait ferme la parcelle.

  bash projets/020-…/sons.sh                                                   bruitages (Earshot)
  ~/lemo-opuscar/.venv/bin/python projets/020-…/bande_son.py [audio] [--sans-voix]   -> DOSSIER/calage.json et DOSSIER/mixage.mp3 (audio-manon : la voix de Manon)

Mi mineur (chacun sa version) qui s'ouvre en sol majeur (les bornes n'en ont qu'une) ; 84 à la minute."""
import json, math, os, sys

P = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(P, "..", "..", "moteur")); B = 60 / 84; AUDIO = next((a for a in sys.argv[1:] if a[0] != "-"), "audio")          # une voix par dossier
DUREES = (3.4, 2.7, 3.1, 2.8, 2.4, 2.8, 1.6, 2.6, 5.8); N = [round(d * 24) for d in DUREES]; N[8] += 30; D = [sum(N[:i]) / 24 for i in range(len(N) + 1)]; TOT = D[-1]          # comme montage.py
PAS = {1: (0.208, 0.750, 1.417, 1.750), 3: (0.250, 0.792, 1.458, 2.000, 2.667), 6: (0.250, 0.792, 1.458, 2.000, 2.667)}                                             # talon posé, mesuré sur l'animation
# voix : (instant dans le film, premier mot, dernier mot) dans la voix enregistrée ; la longue phrase est dite en trois fois, sur les images qu'elle décrit
VOIX = ((0.40, "Vous", "terrain"), (1.65, "Le", "clair"), (3.80, "La", "claire"), (6.45, "Appelez", "géomètre"), (7.95, "Même", "tour"), (14.95, "Et", "heures"), (17.30, "vous", "endroit"), (23.90, "et", "exacte"), (26.00, "Contactez", "Topo"))
BORNES = (D[0] + 2.65, D[3] + 2.25, D[6] + 0.95, D[8] + 0.10)                        # pointe posée sur le fer (1, 2, 3) ; homme debout à la borne 4
COINS = [D[8] + t for t in (2.36, 2.92, 3.225, 3.53, 4.10)]                          # le trait part, passe chaque borne, se ferme


def caler():
    """Découpe la voix enregistrée selon VOIX, au point le plus calme entre deux mots, et écrit audio/calage.json : les mots à l'écran, un par un (montage.py --mots) ; un mot trop bref s'affiche avec le suivant."""
    import subprocess, numpy as np
    src = os.path.join(P, AUDIO, "voix-complete.mp3"); M = [(m["start"], m["end"]) for m in json.load(open(os.path.join(P, AUDIO, "voix-complete.mots.json"), encoding="utf-8"))["words"]]; T = open(os.path.join(P, "script-voix.txt"), encoding="utf-8").read().split(); assert len(M) == len(T), (len(M), len(T))
    x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", src, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"]), np.float32); e = np.convolve(x ** 2, np.ones(480) / 480, "same"); calme = lambda a, b: a + float(np.argmin(e[int(a * 16000):max(int(a * 16000) + 1, int(b * 16000))])) / 16000
    nu = lambda t: t.strip(".,?! ").replace("'", "’"); V, L, k = [], [], 0
    o = np.r_[0, np.sqrt(np.convolve(x ** 2, np.ones(320) / 320, "same")) > 0.008, 0].astype(int); B = (np.flatnonzero(np.diff(o)) / 16000).reshape(-1, 2).tolist(); R = [B[0]]          # quand elle parle vraiment : Whisper fait commencer trop tôt un mot dit après une pause
    for a, b in B[1:]: R[-1:] = [[R[-1][0], b]] if a - R[-1][1] < 0.09 else [R[-1], [a, b]]
    dans = lambda t: any(c <= t < d for c, d in R)                               # un bord déjà dans le son ne bouge pas (un mot peut avoir un creux en son milieu)
    M = [(a if dans(a) else next((c for c, d in R if a < c < b + 0.12), a), b if dans(b) else next((d for c, d in reversed(R) if a < d < b), b)) for a, b in M]
    for q in range(1, len(M)): a = max(M[q][0], M[q - 1][0] + 0.08); M[q] = (a, max(M[q][1], a + 0.08))
    for t, d, f in VOIX:
        i = next(q for q in range(k, len(T)) if nu(T[q]) == d); j = next(q for q in range(i, len(T)) if nu(T[q]) == f); k = j + 1
        a = calme(M[i - 1][1] - 0.02, M[i][0] + 0.02) if i and M[i][0] - M[i - 1][1] < 0.15 else max(0, M[i][0] - 0.05); b = calme(M[j][1] - 0.02, M[k][0] + 0.02) if k < len(T) and M[k][0] - M[j][1] < 0.15 else min(len(x) / 16000, M[j][1] + 0.12)
        t -= M[i][0] - a; V.append((src, t, a, b)); print(f"voix {t:5.2f} -> {t + b - a:5.2f} : {' '.join(T[i:j + 1])}"); g = [[t + M[q][0] - a, t + (M[q + 1][0] if q < j else M[q][1] + 0.28) - a, nu(T[q])] for q in range(i, j + 1)]
        while (q := next((q for q, w in enumerate(g[:-1]) if w[1] - w[0] < 0.17), None)) is not None: g[q:q + 2] = [[g[q][0], g[q + 1][1], g[q][2] + " " + g[q + 1][2]]]
        L += g if f != VOIX[-1][2] else []                                          # la dernière phrase se lit déjà : logo et numéro
    json.dump({"mots": [[round(a, 3), round(b, 3), m] for a, b, m in L]}, open(os.path.join(P, AUDIO, "calage.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1); return V


def mix(voix=True):
    from orchestre import orchestre
    o = orchestre(TOT, os.path.join(P, "sons"), 20); pose, son, note, nappe, pied, tom, impact, SR, np = o.pose, o.son, o.note, o.nappe, o.pied, o.tom, o.impact, o.SR, o.np
    def joue(i, p, t, d, v, g, pan=0.0, salle=0.4, a=None): x = note(i, p, d, v); x = x * o.env(len(x), a, min(0.8, d * 0.4))[:, None] if a and x.ndim > 1 else x * o.env(len(x), a, min(0.8, d * 0.4)) if a else x; pose("musique", x, t, g, pan); pose("salle", x, t, g * salle, pan)
    piano = lambda p, t, v=0.5, g=0.8, d=3.0, pan=0.05: joue("upright", p, t, d, v, g, pan, 0.60)          # piano droit CC0 ; le « piano » de la banque (Salamander) exige une mention d'auteur
    corde = lambda i, p, t, d, v=0.45, g=0.5, pan=0.0, a=0.5: joue(i, p, t, d, v, g, pan, 0.5, a)
    for n, g, a, z in (("oiseaux", 0.30, 0.3, 0.8), ("plein_vent", 0.10, 0.6, 0.8), ("arbres", 0.16, 0.6, 0.8)):          # le lieu
        x, sr = o.sf.read(os.path.join(P, "sons", n + ".wav")); x = x if x.ndim > 1 else np.stack([x, x], 1); x = np.tile(x, (math.ceil(TOT * SR / len(x)), 1))[:int(TOT * SR)].copy(); pose("ambiance", x * o.env(len(x), a, z)[:, None], 0, g)
    for p, T in PAS.items():                                                         # ses pas, dans les feuilles
        for k, t in enumerate(T): g = (0.26 + 0.08 * k) if p == 1 else 0.24; son("feuilles1", D[p - 1] + t, g, (-0.15, 0.15)[k % 2], vit=0.92 + 0.07 * (k % 3), dur=0.6); son("terre", D[p - 1] + t, g * 0.30, 0, vit=1.25, dur=0.25)
    for k in range(5): son("feuilles2", D[5] + 0.35 + 0.52 * k, 0.17, (0.5, -0.5)[k % 2], vit=0.70 + 0.05 * k, dur=0.5)                     # le maïs frôle la caméra
    for k, t in enumerate(BORNES[:3]): son("pointe", t, 0.46, 0.05, vit=0.72, dur=0.4); son("terre", t, 0.20, 0, vit=0.9, dur=0.4); pied(t, 0.42 + 0.14 * k, 0.30 + 0.15 * k)
    son("frotte", D[1] + 2.15, 0.16, 0.2); son("doigt", D[1] + 0.87, 0.22, 0.15); son("bip", D[1] + 0.90, 0.13, 0.15)
    son("doigt", D[4] + 0.86, 0.40, 0.0); son("bip", D[4] + 0.90, 0.20, 0.0, vit=1.0); son("ok", D[4] + 1.02, 0.17, 0.0, pic=False)
    son("frotte", D[7] + 0.35, 0.18, -0.2); [(son("tape", D[7] + t, g, -0.05, vit=0.85, dur=0.35), son("terre", D[7] + t, g * 0.35, 0, vit=0.8, dur=0.3)) for t, g in ((1.80, 0.44), (2.30, 0.54))]
    son("souffle_grave", D[8] + 0.9, 0.26, 0, vit=0.8); son("souffle", D[8] + 1.5, 0.14, 0.1, vit=0.7)

    # musique : violoncelles tenus, une note de piano par borne, battement discret pendant la marche, silence avant la voix de la borne 4, montée, accord
    A = ((0.0, D[2], ("E2", "B2")), (D[2], D[4], ("C2", "G2")), (D[4], D[6] + 0.95, ("A2", "E3")))
    for d, f, L in A: [corde(i, p, d, f - d + 0.5, 0.42, 0.34, q, 0.9) for (i, q), p in zip((("contrabass", -0.2), ("cellos", 0.2)), L)]
    corde("violas", "B3", D[2] + 0.2, D[4] - D[2], 0.35, 0.20, 0.35, 1.2); corde("violas", "C4", D[4], D[6] + 0.95 - D[4], 0.40, 0.24, 0.35, 1.0)
    M = ("G4", "B4", "D5", "G5")
    for k, t in enumerate(BORNES[:3]): piano(M[k], t, 0.62, 0.95, 4.0); piano(M[k].replace("4", "3").replace("5", "4"), t, 0.45, 0.55, 4.0, -0.15); [piano(M[j], t + (j - k - 1) * B / 2 + B * 1.0, 0.34, 0.45, 2.5, 0.2) for j in range(k)]          # les notes des bornes déjà levées répondent
    t = D[2] + 0.02; n = 0
    while t < D[6] + 0.3:                                                            # battement : contrebasse pincée, de plus en plus présent
        u = (t - D[2]) / (D[6] - D[2]); r = "C2" if t < D[4] else "A1"; joue("contrabass_pizz", r if n % 4 != 2 else ("G2" if t < D[4] else "E2"), t, 0.8, 0.45 + 0.25 * u, 0.42 + 0.30 * u, 0, 0.2); (o.grain(t + B / 2, 0.25 + 0.15 * u, 0.12 + 0.12 * u) if n > 3 else None); t += B; n += 1
    corde("violins_trem", "E4", D[5], D[6] + 0.95 - D[5], 0.35, 0.17, 0.3, 1.2); corde("violins_trem", "A4", D[5] + 1.2, D[6] - D[5] - 0.3, 0.35, 0.14, -0.3, 1.0)
    piano("G5", BORNES[3], 0.5, 0.75, 4.0)
    for i, p, q, g in (("contrabass", "D2", -0.2, 0.40), ("cellos", "D3", 0.2, 0.36), ("violas", "A3", 0.35, 0.30), ("violins", "F#4", -0.3, 0.26), ("violins", "D5", 0.25, 0.20)): corde(i, p, D[8] + 0.05, COINS[4] - D[8], 0.50, g, q, 2.2)          # montée sur la dominante
    corde("violins_trem", "A4", D[8] + 1.2, COINS[4] - D[8] - 1.2, 0.45, 0.20, 0.0, 1.6)
    for k, t in enumerate(COINS[:4]): piano(M[k], t, 0.66 + 0.06 * k, 0.95, 3.0, 0.1 * k); son("pointe", t, 0.16, 0.2 * (k - 1.5), vit=0.9, dur=0.3)
    f = COINS[4]; pied(f, 0.85, 0.85); son("scintille", f + 0.05, 0.16, pic=False); [piano(p, f + 0.012 * j, 0.72, 0.85, 4.5, -0.3 + 0.12 * j) for j, p in enumerate(("G2", "D3", "G3", "B3", "D4", "G4", "B4", "D5", "G5"))]
    for i, p, q, g in (("contrabass", "G1", -0.2, 0.42), ("cellos", "G2", 0.2, 0.38), ("cellos", "D3", 0.1, 0.30), ("violas", "B3", 0.35, 0.28), ("violins", "D4", -0.3, 0.26), ("violins", "G4", 0.25, 0.24), ("violins", "B4", -0.1, 0.16)): corde(i, p, f, TOT - f + 0.4, 0.5, g, q, 0.05)
    for b, g in (("musique", 1.75), ("salle", 1.75), ("sons", 1.7), ("ambiance", 2.6)): o.bus[b] *= g          # la forêt et la musique restent présentes entre les phrases
    V = caler() if voix else []
    o.finir(V, [(D[i], D[i + 1] - D[i]) for i in range(9)], os.path.join(P, AUDIO, "mixage.mp3"))


if __name__ == "__main__": mix("--sans-voix" not in sys.argv)
