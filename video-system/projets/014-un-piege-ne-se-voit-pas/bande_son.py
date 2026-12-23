"""014 · bande-son du film : voix, musique et bruitages posés sur l'image -> audio/mixage.mp3 (« mixage » du storyboard).

  python3 projets/014-un-piege-ne-se-voit-pas/bande_son.py chrono       instants des scènes et des mots (chrono.json)
  bash projets/014-un-piege-ne-se-voit-pas/sons.sh                      bruitages (earshot, calculés, sans enregistrement tiers)
  ~/lemo-opuscar/.venv/bin/python projets/014-…/bande_son.py mix        mixage (instruments CC0 : VCSL, FreePats, Karoryfer)

Musique originale, 100 à la noire. Mi mineur tant que le piège menace, sol majeur dès que le droit se lève (scène 8).
La guitare répond à la voix dans ses silences ; la musique s'arrête net sur « Arrêtez tout »."""
import json, math, os, subprocess, sys

P = os.path.dirname(os.path.abspath(__file__)); CHRONO = os.path.join(P, "chrono.json"); SONS = os.path.join(P, "sons")


def chrono():
    sys.path.insert(0, os.path.join(P, "..", "..", "moteur"))
    import rendu
    v = rendu.Video(P)
    json.dump({"total": v.total, "scenes": [{"debut": s["_debut"], "duree": s["_duree"], "voix": s["_audio"] and [os.path.relpath(s["_audio"], P), s["_debut"] + s["_voix"]],
                                             "mots": [[rendu.normalise(m), round(s["_debut"] + a, 3), round(s["_debut"] + b, 3)] for m, a, b in s["_mots"] if rendu.normalise(m)]}
                                            for s in v.scenes]}, open(CHRONO, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    for i, s in enumerate(v.scenes): print(f"{i + 1:2d}  {s['_debut']:6.2f}  {s['_duree']:5.2f}")


def mix():
    import numpy as np, soundfile as sf
    from scipy.signal import butter, sosfilt, fftconvolve
    sys.path.insert(0, os.path.expanduser("~/lemo-opuscar"))
    from core.audio import sampler as S
    C = json.load(open(CHRONO, encoding="utf-8")); SR = 48000; N = int((C["total"] + 0.5) * SR); rng = np.random.default_rng(14); S.seed(14)
    bus = {k: np.zeros((N, 2)) for k in ("voix", "musique", "salle", "sons", "ambiance")}
    B = 0.6                                                                    # une noire
    T = lambda i: C["scenes"][i - 1]["debut"]
    def W(i, mot, n=1, dt=0.0):                                                # instant d'un mot de la scène i
        c = [a for m, a, _ in C["scenes"][i - 1]["mots"] if m == mot]
        if len(c) < n: raise KeyError((i, mot, [m for m, _, _ in C["scenes"][i - 1]["mots"]]))
        return c[n - 1] + dt

    def pose(b, x, t, g=1.0, pan=0.0):
        x = np.asarray(x, float); a = int(round(t * SR))
        if x.ndim == 1: x = np.stack([x * math.cos((pan + 1) * math.pi / 4), x * math.sin((pan + 1) * math.pi / 4)], 1) * 1.2
        if a < 0: x = x[-a:]; a = 0
        n = min(len(x), N - a)
        if n > 0: bus[b][a:a + n] += x[:n] * g
    f = lambda x, lo=None, hi=None, o=2: sosfilt(butter(o, [lo, hi] if lo and hi else (lo or hi), "band" if lo and hi else "high" if lo else "low", fs=SR, output="sos"), x, axis=0)
    cache = {}
    def son(nom, t, g=1.0, pan=0.0, pic=True, vit=1.0, dur=None):
        """Bruitage dont le point fort tombe à t (pic=False : son début). vit : vitesse de lecture (grave < 1 < aigu)."""
        if (nom, vit) not in cache:
            x, sr = sf.read(os.path.join(SONS, nom + ".wav")); x = x.mean(1) if x.ndim > 1 else x
            cache[nom, vit] = np.interp(np.arange(0, len(x) - 1, vit * sr / SR), np.arange(len(x)), x)
        x = cache[nom, vit]
        if dur: x = x[:int(dur * SR)].copy(); k = min(len(x), int(0.08 * SR)); x[-k:] *= np.linspace(1, 0, k)
        pose("sons", x, t - (np.abs(x).argmax() / SR if pic else 0), g, pan)

    # ------------------------------------------------ instruments
    vus = {}
    def note(i, p, d, v):                                                      # même note, même force : relue une seule fois
        k = (i, p, round(d, 2), round(v * 12)); vus.setdefault(k, None)
        if vus[k] is None: vus[k] = S.note(i, p, d, vel=v)
        return vus[k]
    def frappe(i, var, v, tour=[0]):                                           # trois versions de chaque coup, à tour de rôle
        tour[0] += 1; k = (i, var, round(v * 10), tour[0] % 3)
        if k not in vus: vus[k] = S.hit(i, var, v)
        return vus[k]
    def env(n, a, r): e = np.ones(n); a, r = min(int(a * SR), n // 2), min(int(r * SR), n // 2); e[:a] = np.linspace(0, 1, a) ** 1.5; e[n - r:] *= np.linspace(1, 0, r) ** 1.5; return e
    def nappe(notes, t, d, g=0.05, ouvre=(260, 700), a=0.5, r=0.8):
        """Cordes graves de synthèse : dents de scie désaccordées dont le filtre s'ouvre."""
        g *= 2.1
        n = int(d * SR); tt = np.arange(n) / SR; x = np.zeros((n, 2))
        for p in notes:
            for c in range(7):
                y = 2 * ((S.hz(p) * 2 ** (rng.normal(0, 6) / 1200) * tt + rng.random()) % 1) - 1; pn = rng.uniform(-0.8, 0.8)
                x += np.stack([y * (1 - pn) / 2, y * (1 + pn) / 2], 1)
        A, Z = f(x, hi=ouvre[0]), f(x, hi=ouvre[1]); m = np.linspace(0, 1, n)[:, None]
        pose("musique", (A * (1 - m) + Z * m) * env(n, a, r)[:, None], t, g / len(notes) ** 0.5)
    def guitare(p, t, d=1.6, v=0.7, g=0.9, pan=-0.15, tremolo=0.35, crasse=1.6):
        x = note("electric_guitar", p, d, v); x = np.tanh(crasse * x / (np.abs(x).max() + 1e-9)) * np.abs(x).max()
        tt = np.arange(len(x)) / SR; x = f(x * (1 - tremolo * (0.5 + 0.5 * np.sin(2 * np.pi * 5.6 * tt))), 70, 3800)
        pose("musique", x, t, g, pan); pose("salle", x, t, g * 0.55, pan)
    def basse(p, t, d=0.5, v=0.7, g=0.95): pose("musique", f(note("electric_bass", p, d, v), hi=1400), t, g)
    def corde(p, t, d=0.9, v=0.55, g=0.5, pan=0.3): x = note("strumstick", p, d, v); pose("musique", x, t, g, pan); pose("salle", x, t, g * 0.35, pan)
    def harmonica(p, t, d, v=0.55, g=0.5):
        x = note("harmonica", p, d, v); tt = np.arange(len(x)) / SR; x = x * (1 - 0.18 * np.sin(2 * np.pi * 5.2 * tt) * np.minimum(1, tt / 0.6))
        pose("musique", x, t, g * 0.6, 0.12); pose("salle", x, t, g, 0.12)
    def pied(t, v=0.8, g=0.9):                                                  # grosse caisse d'orchestre + coup sourd
        x = frappe("gran_cassa", "hit", v)[:int(1.6 * SR)]; x = x * np.exp(-np.arange(len(x)) / SR / 0.45); pose("musique", x, t, g)
        tt = np.arange(int(0.4 * SR)) / SR; pose("musique", np.sin(2 * np.pi * np.cumsum(46 + 70 * np.exp(-tt * 30)) / SR) * np.exp(-tt * 9) * 0.5, t, g * v)
    def mains(t, v=0.7, g=0.75):
        x = frappe("claps", "group", v); pose("musique", x, t, g, -0.2); pose("musique", frappe("claps", "group", v * 0.9), t + 0.011, g * 0.8, 0.25); pose("salle", x, t, g * 0.5)
    def tom(t, v=0.7, var="low_mallet", g=0.8, pan=0.0): x = frappe("toms", var, v); pose("musique", x, t, g, pan); pose("salle", x, t, g * 0.3, pan)
    def grain(t, v=0.35, g=0.3): pose("musique", frappe("shaker", "down", v), t, g, 0.4)
    def impact(t, g=1.0):                                                       # un mot géant touche le sol
        son("choc", t, 0.42 * g, dur=1.6); son("presse_m", t, 0.50 * g); pied(t, 0.85, 0.75 * g)
    def chute(t, g=1.0): son("souffle", t - 0.07, 0.38 * g, vit=0.8); impact(t, g)

    # ------------------------------------------------ 1. un terrain se voit, un piège, non
    pg = W(1, "piege")
    for n_, g_ in (("vent", 0.10), ("oiseaux", 0.12)):
        x, _ = sf.read(os.path.join(SONS, n_ + ".wav")); x = x if x.ndim > 1 else np.stack([x, x], 1)
        for a, z in ((0.0, T(2)), (T(8), T(9)), (T(11), T(12)), (T(13), C["total"])):
            y = x[:int((z - a) * SR)].copy(); pose("ambiance", y * env(len(y), 0.15, 0.25)[:, None], a, g_)
    son("boom", 0.03, 0.75, pic=False); pied(0.0, 1.0, 1.0); guitare("E2", 0.0, 2.6, 0.9, 1.1, tremolo=0.5); harmonica("E4", 0.15, pg - 0.3, 0.5, 0.32)
    nappe(["E1", "B1", "E2"], 0.0, T(2) + 0.1, 0.050, (180, 620), 0.1, 0.4)
    son("cymbale_inv", pg - 1.62, 0.34, pic=False)
    son("grue", pg - 0.05, 0.42); son("braam", pg + 0.45, 0.62, vit=0.982); impact(pg + 0.02, 1.0); son("sub", pg + 0.1, 0.4); harmonica("G4", pg + 0.35, T(2) - pg - 0.3, 0.5, 0.28)

    # ------------------------------------------------ 2 à 4. les pièges : mi mineur, tension qui monte
    def pouls(a, z, notes, v0=0.30, v1=0.42, gr=True):                          # croches étouffées, comme une aiguille
        t, i = a, 0
        while t < z - 0.05:
            u = (t - a) / max(z - a, 1e-6); basse(notes[int(i // 4) % len(notes)], t, 0.26, v0 + (v1 - v0) * u, 1.25 if i % 2 == 0 else 0.85)
            if gr: grain(t, 0.34 + 0.2 * u, 0.42 if i % 2 else 0.30)
            t += B / 2; i += 1
    a, z = T(2), T(3); pouls(a, z, ["E2", "E2", "G2", "E2"]); nappe(["E1", "B1"], a, z - a, 0.030, (150, 380))
    chute(W(2, "l'argent")); son("pieces", W(2, "l'argent") + 0.10, 0.20, 0.3); son("feutre", W(2, "pas"), 0.30, pic=False, dur=0.30, vit=1.25); mains(W(2, "pas", dt=0.02))
    chute(W(2, "confiance")); son("feutre", W(2, "moins"), 0.30, pic=False, dur=0.30, vit=1.25); mains(W(2, "moins", dt=0.02))
    chute(W(2, "bornes")); son("clou", W(2, "bornes") + 0.02, 0.30); son("vif", W(2, "proprietaire", dt=-0.02), 0.28); son("tampon", W(2, "proprietaire", dt=0.12), 0.60); pied(W(2, "proprietaire", dt=0.10), 0.7, 0.7)
    for t, p in ((W(2, "la") - 0.32, "G2"), (W(2, "la") - 0.10, "A2"), (W(2, "et") - 0.32, "B2"), (W(2, "et") - 0.10, "A2")): guitare(p, t, 0.8, 0.6, 0.55)
    a, z = T(3), T(4); r2, r3 = W(3, "titre", dt=-0.42), W(3, "dette", dt=-0.40)
    pouls(a, r2, ["C2", "C2", "D2", "D2"]); pouls(r2, r3, ["A1", "A1"], gr=False); nappe(["C2", "G2"], a - 0.1, r2 - a + 0.3, 0.036, (160, 520), 0.15); nappe(["A1", "E2", "C3"], r2 - 0.1, r3 - r2 + 0.2, 0.036, (160, 520), 0.12); nappe(["B0", "F#1", "B1"], r3 - 0.05, z - r3 + 0.1, 0.055, (120, 520), 0.05)
    for t, p, d in ((r2 - 0.12, "C3", 0.7), (r2 + 0.10, "B2", 0.7), (r3 - 0.42, "A2", 0.8), (r3 - 0.18, "G2", 0.9), (r3 + 0.02, "F#2", 1.4)): guitare(p, t, d, 0.62, 0.62)
    for i, (m, dt) in enumerate((("vendu", 0.0), ("trois", 0.04), ("fois", 0.04))): son("marteau", W(3, m, dt=dt), 0.70 + 0.08 * i, (-0.25, 0.25, 0)[i]); pied(W(3, m, dt=dt), 0.75, 0.7 + 0.1 * i); son("tampon", W(3, m, dt=dt), 0.35)
    chute(W(3, "titre")); son("arrache", W(3, "retire", dt=0.05), 0.55, pic=False, dur=0.7); son("vif", W(3, "retire", dt=0.12), 0.35)
    chute(W(3, "dette"), 1.25); son("sub", W(3, "dette", dt=0.1), 0.42); son("grille", W(3, "reste", dt=0.10), 0.72); pied(W(3, "reste", dt=0.10), 0.95, 0.9); son("grondement", W(3, "reste", dt=0.2), 0.35)
    a, stop = T(4), W(4, "arretez", dt=-0.10); L1, L2 = W(4, "le", dt=-0.10), W(4, "fera", dt=-0.30)
    pouls(a, L1, ["E2", "E2"], 0.40, 0.45); pouls(L1, L2, ["F#2", "G2"], 0.45, 0.5); pouls(L2, stop - 0.1, ["A2", "B2"], 0.5, 0.6)
    nappe(["E1", "B1", "E2"], a, stop - a, 0.045, (170, 1500), 0.3, 0.03); son("montee", stop - 1.70, 0.30, pic=False)
    chute(W(4, "presse"), 0.8); son("machoire", W(4, "presse", dt=0.18), 0.30, pic=False, dur=0.4, vit=0.9); son("metal", W(4, "presse", dt=0.57), 0.50, dur=1.0); pied(W(4, "presse", dt=0.57), 0.8, 0.8)
    son("clochette", L1 + 0.15, 0.20); son("vif", L1 + 0.08, 0.25); son("scintille", W(4, "beau", dt=0.08), 0.30); son("bulle", L2 + 0.05, 0.42); son("vif", W(4, "apres", dt=0.58), 0.42, 0.5)
    son("bandes", stop - 0.16, 0.35, pic=False, dur=0.4); impact(stop + 0.09, 1.35); son("slam", stop + 0.09, 0.62); impact(W(4, "tout", dt=0.0), 1.45); son("slam", W(4, "tout", dt=0.0), 0.72); son("sub", W(4, "tout", dt=0.12), 0.5)
    for b_ in ("musique", "ambiance"):                                          # silence : seule la résonance des coups reste
        i0, i1 = int((W(4, "tout") + 0.50) * SR), int(T(5) * SR); k = int(0.25 * SR); bus[b_][i0:i0 + k] *= np.linspace(1, 0, k)[:, None]; bus[b_][i0 + k:i1] = 0

    # ------------------------------------------------ 5 et 6. trois portes, puis l'acte
    a = T(5); D = [W(5, "cadastre", dt=-0.18), W(5, "conservation", dt=-0.18), W(5, "notaire", dt=-0.18)]; z = T(6)
    for i in range(3): son("rouleau", a + 0.10 + 0.13 * i, 0.30, (-0.5, 0, 0.5)[i], vit=0.8); son("presse_m", a + 0.30 + 0.13 * i, 0.45, (-0.5, 0, 0.5)[i]); tom(a + 0.30 + 0.13 * i, 0.55 + 0.1 * i, g=0.6)
    chute(W(5, "trois"), 0.7)
    def arpege(a, z, acc, v=0.44, g=0.80):
        t, i = a, 0
        while t < z - 0.08: corde(acc[(0, 2, 1, 2, 3, 2, 1, 2)[i % 8]], t, 0.8, v * (1.15 if i % 4 == 0 else 0.9), g, 0.3 if i % 2 else 0.1); t += B / 2; i += 1
    ACC = {"Em": ["E3", "G3", "B3", "E4"], "C": ["E3", "G3", "C4", "E4"], "G": ["D3", "G3", "B3", "D4"], "D": ["D3", "F#3", "A3", "D4"], "Am": ["E3", "A3", "C4", "E4"]}
    for t, p in ((D[1] - 0.45, "E3"), (D[1] - 0.22, "D3"), (D[2] - 0.62, "G2"), (D[2] - 0.40, "A2"), (D[2] - 0.18, "B2"), (z - 0.62, "D3"), (z - 0.40, "B2"), (z - 0.18, "G2")): guitare(p, t, 0.9, 0.6, 0.58)
    for x0, x1, acc, bs in ((a + 0.45, D[0], "Em", "E2"), (D[0], D[1], "C", "C2"), (D[1], D[2], "Am", "A1"), (D[2], z, "G", "G1")):
        arpege(x0, x1, ACC[acc]); basse(bs, x0, 1.6, 0.6, 0.9); nappe([bs, ACC[acc][1], ACC[acc][2]], x0, x1 - x0 + 0.1, 0.026, (220, 700), 0.2, 0.3)
    for t in D: son("vif", t + 0.18, 0.26); son("porte", t + 0.22, 0.42, pic=False, dur=1.1, vit=1.15); pied(t + 0.18, 0.55, 0.55)
    son("punaise", W(5, "ou"), 0.40, dur=0.5); chute(W(5, "ou"), 0.75); chute(W(5, "qui"), 0.75); son("souffle_grave", W(5, "cache", dt=-0.05), 0.24); son("loquet", W(5, "cache", dt=0.06), 0.55); pied(W(5, "cache", dt=0.06), 0.7, 0.7)
    son("page", W(5, "l'acte", dt=-0.25), 0.30, pic=False); son("tampon", W(5, "l'acte", dt=0.22), 0.55); pied(W(5, "l'acte", dt=0.20), 0.75, 0.75)
    a, z = T(6), T(7); nappe(["E1", "B1", "G2"], a, z - a, 0.040, (180, 600), 0.1, 0.3); basse("E2", a, 1.4, 0.6, 0.9); chute(W(6, "vente")); son("tampon", W(6, "nulle", dt=0.0), 0.85); son("slam", W(6, "nulle", dt=0.0), 0.50); impact(W(6, "nulle"), 1.15); guitare("E2", W(6, "nulle"), 1.4, 0.8, 0.8)

    # ------------------------------------------------ 7. six marches qui montent
    a, z = T(7), T(8); nappe(["C2", "G2", "E3"], a, W(7, "il") - a, 0.028, (200, 500)); son("souffle", W(7, "titre", dt=-0.1), 0.30, vit=0.7); basse("C2", a, 1.6, 0.55, 0.9)
    m0 = W(7, "s'obtient")
    for i, p in enumerate(("E4", "F#4", "G4", "A4", "B4", "D5")):
        t = m0 + 0.2 * i; corde(p, t, 1.0, 0.55 + 0.05 * i, 0.70, 0.1); pose("musique", S.note("glockenspiel", p.replace("4", "5").replace("D5", "D6"), 1.0, vel=0.4), t, 0.16, 0.25); son("coup_bois", t, 0.32 + 0.04 * i); tom(t, 0.40 + 0.08 * i, g=0.5)
    nappe(["D2", "A2", "D3", "F#3"], m0, z - m0 + 0.2, 0.055, (240, 2400), 0.3, 0.1); son("cymbale_inv", z - 1.6, 0.26, pic=False); son("montee", z - 1.7, 0.26, pic=False)
    for i in range(3): tom(z - 0.9 + 0.3 * i, 0.55 + 0.12 * i, g=0.7)

    # ------------------------------------------------ groove « pieds et mains » en sol majeur
    GR = [("G", "G1", "G2"), ("D", "D2", "A2"), ("Em", "E2", "B2"), ("C", "C2", "G2")]
    def groove(t0, z, fort=1.0, melodie=True, silence=()):
        n = int(math.ceil((z - t0) / B - 0.05))
        for i in range(n):
            t = t0 + i * B; acc, r1, r5 = GR[(i // 4) % 4]
            if t > z - 0.1: break
            if i % 2 == 0: pied(t, 0.85 * fort, 0.85); (pied(t + 0.75 * B, 0.5 * fort, 0.45) if i % 4 == 2 else None)
            else: mains(t, 0.75 * fort, 0.85)
            grain(t, 0.4, 0.3); grain(t + B / 2, 0.3, 0.26)
            basse(r1, t, 0.34, 0.75, 0.95) if i % 4 in (0, 1, 3) else basse(r5, t, 0.34, 0.7, 0.9)
            if melodie:
                for j, k in enumerate(((0, 2), (3, 2), (1, 2), (3, 1))[i % 4]): corde(ACC[acc][k], t + j * B / 2, 0.7, 0.55 if j == 0 else 0.42, 0.50, 0.35)
            if i % 4 == 0: guitare({"G": "G2", "D": "D2", "Em": "E2", "C": "C2"}[acc], t, 2.2, 0.75, 0.62, -0.3, 0.25); nappe([r1, *ACC[acc][1:3]], t, 4 * B + 0.1, 0.022, (300, 900), 0.1, 0.25)
    a, dr = T(8), W(8, "droit", dt=0.12)
    son("vif", W(8, "inscrit", dt=-0.02), 0.22); son("vif", W(8, "livre", dt=-0.02), 0.24, 0.2); son("livre", W(8, "livre", dt=0.0), 0.55, pic=False, vit=0.55); son("page", W(8, "livre", dt=0.35), 0.40, pic=False, vit=0.7); son("souffle_grave", W(8, "livre", dt=0.35), 0.30); son("presse_m", W(8, "livre", dt=0.72), 0.55)
    nappe(["G1", "D2", "G2", "B2"], a, dr - a + 0.05, 0.036, (200, 1300), 0.3, 0.05); harmonica("D4", a + 0.1, dr - a - 0.15, 0.5, 0.22); son("cymbale_inv", dr - 1.62, 0.30, pic=False)
    pose("musique", S.hit("clash", "crash", 0.75)[:int(3 * SR)], dr, 0.55); impact(dr, 1.2); son("scintille", dr + 0.05, 0.22)
    groove(dr, T(11) - 0.02)
    oe = C["scenes"][8]["mots"][2][1]                                          # « l'œil » : troisième mot
    chute(W(9, "gardez"), 0.6); chute(oe, 0.8); son("oeil", oe + 0.12, 0.28, dur=0.4); chute(W(9, "borne"), 0.65); son("clou", W(9, "borne") + 0.02, 0.18)
    son("rouleau", W(9, "deplace", dt=0.05), 0.45, 0.4, vit=0.6); son("presse_m", W(9, "deplace", dt=0.38), 0.35, 0.5)
    for i in range(5): son("coup_bois", W(10, "juste", dt=0.06 * i), 0.38, -0.4 + 0.2 * i); son("presse_m", W(10, "juste", dt=0.06 * i), 0.26)
    for i in range(4): son("clou", W(10, "endroit", dt=-0.05 + 0.09 * i), 0.24, (-0.5, 0.5, 0.5, -0.5)[i], dur=0.3)
    son("souffle_grave", W(10, "vraie", dt=-0.1), 0.26); chute(W(10, "pente"), 0.8)
    for i in range(5): son("presse_m", W(10, "pente", dt=0.22 + 0.07 * i), 0.34, -0.4 + 0.2 * i, vit=1.0 - 0.05 * i)

    # ------------------------------------------------ 11 et 12. voir le piège : le métier
    a, z = T(11), T(12); q = W(11, "piege"); lv = W(11, "voir", dt=-0.45)
    guitare("E2", a, 2.8, 0.85, 1.0, tremolo=0.5); nappe(["E1", "B1", "E2"], a, z - a, 0.050, (180, 700), 0.05, 0.1); harmonica("E4", a + 0.1, q - a, 0.5, 0.30); harmonica("G4", q + 0.1, max(0.6, lv - q), 0.5, 0.28); harmonica("B4", lv + 0.1, z - lv - 0.1, 0.5, 0.16)
    son("grue", a + 0.7, 0.36); son("braam", q + 0.45, 0.50, vit=0.982); impact(q, 0.8); son("feutre", lv, 0.24, pic=False, dur=0.40, vit=0.8); son("scintille", W(11, "voir", dt=0.42), 0.26)
    for i in range(3): son("coeur", a + 0.5 + i * 1.0, 0.30) if a + 0.5 + i < z - 0.3 else None
    me = W(12, "metier"); chute(me, 0.8); pose("musique", S.hit("clash", "crash", 0.7)[:int(2.5 * SR)], me, 0.28); groove(me, T(13) - 0.02)
    t, i = me + 0.12 + 0.05, 0
    while t < T(13) - 0.05: son(("declic", "declic2")[i % 2], t, 0.34 if t < me + 0.6 else 0.5, (-0.3, 0.3)[i % 2]); t += 0.15; i += 1

    # ------------------------------------------------ 13 et 14. la marque et l'appel
    a = T(13); son("grondement", a + 0.35, 0.38); impact(a + 0.42, 1.2); impact(a + 0.60, 0.9); pose("musique", S.hit("clash", "crash", 0.85)[:int(3 * SR)], a + 0.42, 0.55)
    wa = W(14, "whatsapp"); fin = a + 0.42 + math.floor((wa + 1.9 - a - 0.42) / (4 * B)) * 4 * B
    if fin < wa + 0.7: fin += 2 * B
    groove(a + 0.42, fin)
    son("souffle_grave", W(13, "votre", 2, -0.15), 0.28); son("presse_m", W(13, "projet", dt=0.35), 0.5); son("bois", W(13, "projet", dt=0.1), 0.4)
    son("vif", wa - 0.02, 0.28); son("message", wa + 0.12, 0.34, pic=False); son("vif", wa + 0.30, 0.22, 0.3)
    pied(fin, 1.0, 1.1); mains(fin, 0.95, 1.0); guitare("G2", fin, 3.0, 0.95, 1.1, -0.2, 0.3); guitare("D3", fin + 0.02, 3.0, 0.8, 0.7, 0.2, 0.3); basse("G1", fin, 2.4, 0.9, 1.0); pose("musique", S.hit("clash", "crash", 0.8), fin, 0.5)
    for p in ("G3", "B3", "D4", "G4"): corde(p, fin + 0.03, 2.4, 0.7, 0.6)
    nappe(["G1", "D2", "G2", "B2", "D3"], fin, C["total"] - fin + 0.3, 0.040, (900, 260), 0.02, 1.2)

    # ------------------------------------------------ réverbération, voix, niveaux
    n = int(2.2 * SR); ir = np.stack([f(rng.standard_normal(n), 220, 4200) * np.exp(-np.arange(n) / SR / 0.42) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0)) * 1.6
    for c in (0, 1): bus["musique"][:, c] += fftconvolve(bus["salle"][:, c], ir[:, c])[:N]
    for s in C["scenes"]:
        if not s["voix"]: continue
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", os.path.join(P, s["voix"][0]), "-af", "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"])
        pose("voix", np.frombuffer(raw, np.float32), s["voix"][1], 1 / 1.2 / math.cos(math.pi / 4))
    rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
    v = bus["voix"]; parle = np.abs(v).max(1); parle = fftconvolve(parle, np.ones(2400) / 2400, "same") > 0.01
    v *= 10 ** ((-17.0 - rms(v[parle])) / 20)
    h = np.hanning(int(0.22 * SR)); e = np.clip(fftconvolve(parle.astype(float), h / h.sum(), "same"), 0, 1)[:, None]      # effacement sous la voix
    fond = bus["musique"] * (1 - 0.66 * e) * 0.84 + bus["sons"] * (1 - 0.46 * e) * 0.72 + bus["ambiance"]; x = v + fond
    for i, s in enumerate(C["scenes"]):                                         # voix au-dessus du fond : 7 dB au moins ; silences jamais vides
        q = slice(int(s["debut"] * SR), int((s["debut"] + s["duree"]) * SR)); w = parle[q]
        print(f"scène {i + 1:2d} : voix {rms(v[q][w]):6.1f}  fond sous la voix {rms(fond[q][w]):6.1f}  fond seul {rms(fond[q][~w]) if (~w).any() else 0:6.1f}")
    for k in bus: print(f"{k:9s} {rms(bus[k]):6.1f} dB efficace, crête {20 * np.log10(np.abs(bus[k]).max() + 1e-9):5.1f}")
    k = int(1.4 * SR); x[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.2; x = x[:int(C["total"] * SR)]
    brut = os.path.join(P, "audio", "_mix.wav"); sf.write(brut, np.clip(x * 0.5, -1, 1), SR, subtype="PCM_24")
    # niveau final : gain fixe (pas de pompage) puis limiteur, −15 LUFS et −1,5 dBTP au plus
    mes = lambda f_: json.loads(subprocess.run(["ffmpeg", "-hide_banner", "-i", f_, "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr.rsplit("{", 1)[1].join(["{", ""]))
    g = -15.0 - float(mes(brut)["input_i"]); sortie = os.path.join(P, "audio", "mixage.mp3")
    for _ in range(3):
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", brut, "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.80:attack=4:release=60:level=false,aresample={SR}", "-c:a", "libmp3lame", "-b:a", "256k", sortie])
        m = mes(sortie); g += -15.0 - float(m["input_i"])
        if abs(float(m["input_i"]) + 15) < 0.3: break
    os.remove(brut); print("mixage :", m["input_i"], "LUFS, crête", m["input_tp"], "dBTP, dynamique", m["input_lra"], "LU")


if __name__ == "__main__": {"chrono": chrono, "mix": mix}[sys.argv[1]]()
