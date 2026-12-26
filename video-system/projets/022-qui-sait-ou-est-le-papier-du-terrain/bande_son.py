"""022 · bande-son : voix, musique et bruitages posés sur l'image -> audio/mixage.mp3 (« mixage » du storyboard).

  bash projets/022-…/sons.sh                                             bruitages (Earshot)
  python3 projets/022-…/bande_son.py chrono                              instants des scènes et des mots (chrono.json, lu aussi par blender/film.py)
  ~/lemo-opuscar/.venv/bin/python projets/022-…/bande_son.py mix

108 à la minute. On cherche sur la pointe des pieds (mi mineur, notes piquées) ; tout s'arrête sur « Perdu ? » ; le matin de la nouvelle année arrive en sol majeur, avec les mains."""
import json, math, os, sys

P = os.path.dirname(os.path.abspath(__file__)); CHRONO = os.path.join(P, "chrono.json"); sys.path.insert(0, os.path.join(P, "..", "..", "moteur")); B = 60 / 108


def chrono():
    import rendu
    v = rendu.Video(P); r = []
    for i, s in enumerate(v.scenes):
        r.append({"debut": s["_debut"], "duree": s["_duree"], "voix": [os.path.relpath(s["_audio"], P), s["_debut"] + s["_voix"]], "mots": [[rendu.normalise(m), round(s["_debut"] + a, 3)] for m, a, _ in s["_mots"] if rendu.normalise(m)]})
        print(f"{i + 1:2d}  {s['_debut']:6.2f}  {s['_duree']:5.2f}  " + " ".join(f"{m}:{a - s['_debut']:.2f}" for m, a in r[-1]["mots"]))
    json.dump({"total": v.total, "scenes": r}, open(CHRONO, "w", encoding="utf-8"), ensure_ascii=False, indent=0); print("total", round(v.total, 2))


def mix():
    from orchestre import orchestre
    C = json.load(open(CHRONO, encoding="utf-8")); tot = C["total"]; o = orchestre(tot, os.path.join(P, "sons"), 22); pose, son, nappe, note, pied, mains, grain, impact, tom = o.pose, o.son, o.nappe, o.note, o.pied, o.mains, o.grain, o.impact, o.tom
    T = lambda i: C["scenes"][i - 1]["debut"] if i <= len(C["scenes"]) else tot; W = lambda i, mot, dt=0.0, n=1: [a for m, a in C["scenes"][i - 1]["mots"] if m == mot][n - 1] + dt
    kal = lambda p, t, v=0.6, g=0.9, pan=0.25: (pose("musique", note("kalimba", p, 1.4, v), t, g, pan), pose("salle", note("kalimba", p, 1.4, v), t, g * 0.3, pan)); mar = lambda p, t, v=0.6, g=0.8, pan=-0.2, d=0.8: pose("musique", note("marimba", p, d, v), t, g, pan); bas = lambda p, t, v=0.75, g=1.0, d=0.7: pose("musique", note("upright_bass_pizz", p, d, v), t, g)

    def cherche(a, z, fort=1.0):
        """Sur la pointe des pieds : basse piquée, marimba qui hésite."""
        riff = (("E4", None, "G4", "B4", None, "A4", "G4", None), ("D4", None, "F#4", "A4", None, "G4", "F#4", None)); i = 0
        while a + i * B / 2 < z - 0.08:
            t = a + i * B / 2; n = riff[(i // 8) % 2][i % 8]; k = i % 4
            if n: mar(n, t, 0.6, 0.78 * fort, d=0.25)
            if k == 0: bas(("E2", "D2")[(i // 8) % 2], t, 0.7, 0.9 * fort, 0.35)
            if k == 2: bas(("B1", "A1")[(i // 8) % 2], t, 0.6, 0.75 * fort, 0.3)
            grain(t, 0.30 if i % 2 else 0.20, 0.25); i += 1

    G = {"G": ("G1", "D2", ["G4", "B4", "D5", "G5"]), "C": ("C2", "G2", ["G4", "C5", "E5", "G5"]), "D": ("D2", "A1", ["F#4", "A4", "D5", "F#5"]), "Em": ("E2", "B1", ["G4", "B4", "E5", "G5"])}
    def fete(a, z, plein=1.0, depart=0, batterie=True):
        """Le matin de la nouvelle année : kalimba en cascade, basse, mains."""
        i = 0
        while a + i * B < z - 0.1:
            t = a + i * B; r1, r5, acc = G[("G", "C", "Em", "D")[(depart + i // 4) % 4]]
            for j, k in enumerate(((0, 2), (1, 3), (2, 1), (3, 2))[i % 4]): kal(acc[k], t + j * B / 2, 0.66 if j == 0 else 0.5, 0.85 * plein)
            if i % 2 == 0: mar(acc[0], t, 0.55, 0.6 * plein); bas(r5 if i % 4 == 2 else r1, t, 0.78, 1.0 * plein)
            if batterie:
                if i % 2 == 0: pied(t, 0.75, 0.55 * plein)
                else: mains(t, 0.55, 0.5 * plein)
                grain(t + B / 2, 0.36, 0.28)
            i += 1

    # 1 : le toit s'ouvre, la question
    son("page", 0.0, 0.34, pic=False); son("bois", 0.05, 0.42, -0.1, pic=False); son("souffle_air", 0.02, 0.34, pic=False); cherche(0.35, T(2)); impact(W(1, "papier", -0.05), 0.5); son("vif", W(1, "terrain", 0.1), 0.2)
    # 2 : de pièce en pièce ; un interrupteur, et rien
    m, v, a = W(2, "matelas"), W(3, "valise"), W(4, "l'armoire"); cherche(T(2), T(5) - 0.1, 1.05)
    for x, p in ((m, -0.35), (v, 0.3)): son("inter", x - 0.28, 0.5, p)
    son("drap", m - 0.08, 0.6, -0.3, pic=False); son("pouf", m + 1.32, 0.3, -0.3); tom(m + 1.4, 0.5, "low_mallet", 0.45); son("loquet", v - 0.1, 0.55, 0.2); son("drap", v + 0.05, 0.5, 0.3, pic=False, vit=1.2); son("pouf", v + 0.1, 0.34, 0.25); son("file", a - 0.02, 0.3, 0.35, pic=False); son("carton", a + 0.68, 0.7, 0.35); son("coup_bois", a + 0.88, 0.25, 0.35)
    # 3 : la boîte de biscuits
    c = W(5, "foncier"); son("inter", T(5) + 0.05, 0.5, 0.3); nappe(["G2", "D3", "B3"], T(5), W(6, "perdu") - T(5) - 0.1, 0.026, (300, 900), 0.3, 0.12); son("bouchon", c - 0.03, 0.8, 0.2); son("metal", c + 0.72, 0.16, 0.4); [kal(n, c + 0.12 + 0.09 * i, 0.6, 0.9) for i, n in enumerate(("G4", "B4", "D5", "G5", "B5"))]; son("scintille", c + 0.15, 0.24, 0.3, pic=False); u = W(5, "seul", -0.05); impact(u, 0.95); mains(u, 0.7, 0.7); son("appareil", W(5, "nom"), 0.5, 0.45)
    for i, n in enumerate(("G4", None, "D5", "B4", None, "D5", "E5", "B4", "C5", None, "G4", "E5", None, "D5", "B4", None)):
        t = c + 0.75 + i * B / 2
        if n and t < W(6, "perdu") - 0.35: kal(n, t, 0.5, 0.75); (bas(("G1", "C2")[(i // 8) % 2], t, 0.65, 0.8) if i % 8 == 0 else None)
    # 4 : tout s'arrête, le vent l'emporte ; le tribunal
    q = W(6, "perdu"); son("eteint", q - 0.02, 0.7); impact(q, 1.05); son("drapeau", q + 0.05, 0.55, 0.3, pic=False); son("souffle_air", q + 0.08, 0.6, 0.4, pic=False); son("vent", q + 0.2, 0.32, 0.3, pic=False); j = W(6, "ordonnance"); nappe(["E2", "B2", "G3"], q + 0.5, T(7) - q - 0.4, 0.036, (260, 720), 0.6, 0.35); son("juge", j - 0.04, 0.9); impact(j - 0.04, 0.6); son("porte", j - 0.10, 0.34, pic=False); son("page", j + 0.12, 0.42, 0.1, pic=False); son("juge", W(6, "tribunal", -0.04), 0.7, 0.1)
    for i, n in enumerate(("E3", "B3", "G3", "B3")): mar(n, W(6, "autre") + 0.1 + i * B, 0.5, 0.6, d=0.9)
    # 5 : le soleil se lève, la famille se retrouve
    e = T(7) + 0.25; son("montee", e, 0.22); fete(e, T(9), 1.0); son("oiseaux", T(7) + 0.6, 0.16, 0.3, pic=False); [son("pouf", T(7) + 0.95 + 0.28 * k, 0.34, -0.4 + 0.4 * k) for k in range(3)]; d, p = W(7, "donnezlui"), W(7, "place"); son("page", d - 0.35, 0.4, -0.2, pic=False); son("coffret", p + 0.10, 0.75); impact(p + 0.10, 0.6)
    for k, x in enumerate((W(8, "ceux"), W(8, "vous"), W(8, "aimez"), W(8, "ou"))): son("clochette", x, 0.26, -0.45 + 0.3 * k, vit=(1.0, 1.12, 1.26, 1.5)[k])
    # 6 : quatre bornes, la limite, le toit se referme
    b = W(9, "bornes") - 0.05; fete(T(9), W(10, "whatsapp") + 0.1, 0.95, 2); [(son("clou", b + 0.2 * k + 0.1, 0.5, -0.5 + 0.33 * k), kal(("G4", "B4", "D5", "G5")[k], b + 0.2 * k + 0.1, 0.7, 1.0)) for k in range(4)]; son("bandes", W(9, "savez"), 0.32, 0.1, pic=False); g, w = W(10, "geometre"), W(10, "whatsapp"); son("vif", g - 0.4, 0.26, -0.3); impact(g, 0.55)
    fin = w + 0.40; son("souffle_air", w - 0.5, 0.3, pic=False); son("coffret", fin, 0.85); impact(fin, 1.1); son("message", w + 0.75, 0.34, pic=False); pied(fin, 0.9, 0.9); mains(fin, 0.8, 0.8); bas("G1", fin, 0.9, 1.15, 1.4); [(kal(n, fin + 0.05 * i, 0.7, 1.0), mar(n, fin + 0.05 * i, 0.6, 0.8, d=1.6)) for i, n in enumerate(("G4", "B4", "D5", "G5"))]; nappe(["G2", "D3", "G3", "B3"], fin, tot - fin + 0.3, 0.030, (900, 280), 0.02, 1.0)
    o.finir([(os.path.join(P, s["voix"][0]), s["voix"][1]) for s in C["scenes"]], [(s["debut"], s["duree"]) for s in C["scenes"]], os.path.join(P, "audio", "mixage.mp3"))


if __name__ == "__main__": {"chrono": chrono, "mix": mix}[sys.argv[1]]()
