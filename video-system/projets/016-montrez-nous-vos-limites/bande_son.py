"""016 · bande-son : voix, musique et bruitages posés sur l'image -> audio/mixage.mp3 (« mixage » du storyboard).

  python3 projets/016-…/bande_son.py caler       après un changement de voix : les coupes tombent sur un temps (0,6 s) ou un demi-temps
  python3 projets/016-…/bande_son.py chrono      instants des scènes et des mots (chrono.json)
  bash projets/014-un-piege-ne-se-voit-pas/sons.sh       bruitages (Earshot, calculés), communs avec la 014
  ~/lemo-opuscar/.venv/bin/python projets/016-…/bande_son.py mix

Mi mineur tant que la limite est introuvable ; tout s'arrête sur « aucun » ; la borne lance la musique en sol majeur."""
import json, math, os, sys

P = os.path.dirname(os.path.abspath(__file__)); CHRONO = os.path.join(P, "chrono.json"); sys.path.insert(0, os.path.join(P, "..", "..", "moteur")); B = 0.6


def caler():
    import rendu
    f = os.path.join(P, "storyboard.json"); sb = json.load(open(f, encoding="utf-8")); S = sb["scenes"]
    ecrire = lambda: json.dump(sb, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    mini = {1: 0.30, 2: 0.55, 3: 0.12, 4: 0.12, 5: 0.12, 6: 0.55, 9: 0.25}     # respiration voulue après la scène
    borne = lambda v: next(v.scenes[6]["_debut"] + a for w, a, _ in v.scenes[6]["_mots"] if rendu.normalise(w) == "borne")
    for i in range(1, 10):
        S[i - 1]["pause"] = mini.get(i, 0.0); ecrire(); v = rendu.Video(P); s = v.scenes[i - 1]
        fin = s["_debut"] + s["_duree"] - (borne(v) if i > 6 else 0.0)
        S[i - 1]["pause"] = round(mini.get(i, 0.0) + math.ceil(fin / (B / 2) - 1e-6) * B / 2 - fin, 3); ecrire()


def chrono():
    import rendu
    v = rendu.Video(P); r = []
    for i, s in enumerate(v.scenes):
        r.append({"debut": s["_debut"], "duree": s["_duree"], "voix": [os.path.relpath(s["_audio"], P), s["_debut"] + s["_voix"]],
                  "mots": [[rendu.normalise(m), round(s["_debut"] + a, 3)] for m, a, _ in s["_mots"] if rendu.normalise(m)]})
        print(f"{i + 1:2d}  {s['_debut']:6.2f}  {s['_duree']:5.2f}  " + " ".join(f"{m}:{a - s['_debut']:.2f}" for m, a in r[-1]["mots"]))
    json.dump({"total": v.total, "scenes": r}, open(CHRONO, "w", encoding="utf-8"), ensure_ascii=False, indent=0); print("total", round(v.total, 2))


def mix():
    from orchestre import orchestre
    C = json.load(open(CHRONO, encoding="utf-8")); tot = C["total"]; o = orchestre(tot, os.path.join(P, "sons"), 16)
    pose, son, nappe, guitare, basse, corde, harmonica, pied, mains, tom, grain, impact, S, SR, np = (o.pose, o.son, o.nappe, o.guitare, o.basse, o.corde, o.harmonica, o.pied, o.mains, o.tom, o.grain, o.impact, o.S, o.SR, o.np)
    T = lambda i: C["scenes"][i - 1]["debut"]
    W = lambda i, mot, dt=0.0: next(a for m, a in C["scenes"][i - 1]["mots"] if m == mot) + dt
    for n, g in (("vent", 0.12), ("oiseaux", 0.12)):                            # le terrain respire
        x, _ = o.sf.read(os.path.join(P, "sons", n + ".wav")); x = x if x.ndim > 1 else np.stack([x, x], 1)
        for a, z in ((0.0, T(6)), (T(8), tot)): y = x[:int((z - a) * SR)].copy(); pose("ambiance", y * o.env(len(y), 0.1, 0.25)[:, None], a, g)
    # 1 et 2 : la question, puis la limite qui se trace et s'efface
    son("boom", 0.02, 0.6, pic=False); guitare("E2", 0.0, 2.6, 0.9, 1.0, tremolo=0.5); nappe(["E1", "B1", "E2"], 0.0, T(3), 0.045, (180, 700), 0.1, 0.1)
    harmonica("E4", W(1, "vous"), T(2) - W(1, "vous") + 0.5, 0.5, 0.30); pied(W(1, "vous"), 0.7, 0.7)
    m = W(2, "montreznous"); son("glisse", m, 0.35, pic=False, vit=0.5); l = W(2, "limites")
    for i in range(4): son("clou", m + 0.31 * i, 0.26, (-0.5, 0.5, 0.5, -0.4)[i], dur=0.3); guitare(("B2", "D3", "E3", "G3")[i], m + 0.31 * i, 0.8, 0.5, 0.5)
    son("grue", l - 0.05, 0.40); impact(l, 1.0); son("retour", l + 0.75, 0.30, pic=False, dur=0.6)
    # 3 à 5 : trois coups, de plus en plus lourds
    for i, (s, mot, n) in enumerate(((3, "arbre", "E2"), (4, "mur", "G2"), (5, "chemin", "A2"))):
        t = W(s, mot); son("vif", T(s) + 0.02, 0.26, (-0.4, 0, 0.4)[i]); impact(t, 0.75 + 0.2 * i); son("slam", t, 0.35 + 0.08 * i); basse(n, t, 0.9, 0.7, 1.0); tom(t + 0.3, 0.5 + 0.1 * i, g=0.5); nappe([n, "B2"], T(s), 1.2, 0.035, (160, 900), 0.05, 0.1)
    # 6 : rayés tous les trois, la musique se tait
    a = W(6, "aucun")
    for i in range(3): son("arrache", a + 0.18 * i, 0.32, (-0.3, 0, 0.3)[i], pic=False, dur=0.35, vit=1.2); mains(a + 0.18 * i + 0.05, 0.7, 0.7)
    son("tampon", W(6, "limite"), 0.60); pied(W(6, "limite"), 0.8, 0.8); nappe(["E1", "B1"], T(6), W(6, "limite") - T(6), 0.03, (150, 400))
    # 7 à 10 : la borne plantée lance le groove
    b = W(7, "borne"); nappe(["D2", "A2", "D3"], T(7), b - T(7) + 0.05, 0.050, (220, 2200), 0.4, 0.05); son("cymbale_inv", b - 1.55, 0.32, pic=False); son("montee", b - 1.6, 0.22, pic=False)
    impact(b, 1.35); son("clou", b + 0.02, 0.55); son("sub", b + 0.1, 0.35); pose("musique", S.hit("clash", "crash", 0.8)[:int(3 * SR)], b, 0.55)
    ACC = {"Em": ["E3", "G3", "B3", "E4"], "C": ["E3", "G3", "C4", "E4"], "G": ["D3", "G3", "B3", "D4"], "D": ["D3", "F#3", "A3", "D4"]}
    GR = [("G", "G1", "G2"), ("D", "D2", "A2"), ("Em", "E2", "B2"), ("C", "C2", "G2")]; wa = W(10, "whatsapp")
    fin = b + math.floor((wa + 1.7 - b) / (2 * B)) * 2 * B
    if fin < wa + 0.6: fin += B
    i = 0
    while b + i * B < fin - 0.1:
        t = b + i * B; acc, r1, r5 = GR[(i // 4) % 4]
        if i % 2 == 0: pied(t, 0.85, 0.85); (pied(t + 0.75 * B, 0.5, 0.45) if i % 4 == 2 else None)
        else: mains(t, 0.75, 0.85)
        grain(t, 0.4, 0.3); grain(t + B / 2, 0.3, 0.26); basse(r5 if i % 4 == 2 else r1, t, 0.34, 0.75, 0.95)
        for j, k in enumerate(((0, 2), (3, 2), (1, 2), (3, 1))[i % 4]): corde(ACC[acc][k], t + j * B / 2, 0.7, 0.55 if j == 0 else 0.42, 0.50, 0.35)
        if i % 4 == 0: guitare(r1.replace("1", "2"), t, 2.2, 0.75, 0.62, -0.3, 0.25); nappe([r1, *ACC[acc][1:3]], t, 4 * B + 0.1, 0.022, (300, 900), 0.1, 0.25)
        i += 1
    for s, mot in ((8, "mesuree"), (8, "posee"), (8, "reportee")): son("declic", W(8, mot, -0.12), 0.40); son("presse_m", W(8, mot), 0.45)
    son("page", W(8, "reportee"), 0.35, pic=False); son("tampon", W(8, "plan"), 0.5)
    for mot in ("geometre", "topo"): impact(W(9, mot), 0.9); son("grondement", W(9, "geometre"), 0.30)
    son("vif", W(9, "pose"), 0.26); son("vif", wa, 0.28); son("message", wa + 0.12, 0.34, pic=False)
    pied(fin, 1.0, 1.1); mains(fin, 0.95, 1.0); guitare("G2", fin, 3.0, 0.95, 1.1, -0.2, 0.3); guitare("D3", fin + 0.02, 3.0, 0.8, 0.7, 0.2, 0.3); basse("G1", fin, 2.4, 0.9, 1.0); pose("musique", S.hit("clash", "crash", 0.8), fin, 0.5)
    for p in ("G3", "B3", "D4", "G4"): corde(p, fin + 0.03, 2.4, 0.7, 0.6)
    nappe(["G1", "D2", "G2", "B2", "D3"], fin, tot - fin + 0.3, 0.040, (900, 260), 0.02, 1.2)
    o.finir([(os.path.join(P, s["voix"][0]), s["voix"][1]) for s in C["scenes"]], [(s["debut"], s["duree"]) for s in C["scenes"]], os.path.join(P, "audio", "mixage.mp3"))


if __name__ == "__main__": {"caler": caler, "chrono": chrono, "mix": mix}[sys.argv[1]]()
