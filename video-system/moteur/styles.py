#!/usr/bin/env python3
"""Catalogue des styles de vidéo : marque/styles/styles.json (textes) + un extrait muet de 3 s par style.

    python3 moteur/styles.py                                        planche.jpg, CATALOGUE.md et sortie/styles/catalogue-styles.mp4
    ~/lemo-opuscar/.venv/bin/python moteur/styles.py musique        musique originale du film (à refaire si le nombre de styles change)

Nouveau style : une fiche de plus dans styles.json et son extrait <cle>.mp4 (540 × 960, 30 i/s, 3 s, sans son)."""
import json, os, subprocess, sys, tempfile

ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.dirname(ICI); D = os.path.join(RACINE, "marque", "styles"); sys.path.insert(0, ICI)
STYLES = json.load(open(os.path.join(D, "styles.json"), encoding="utf-8")); MUSIQUE = os.path.join(D, "musique.mp3"); BLOC = 3.0
NUIT, JAUNE, BLANC, CREME = "#0B1640", "#F6B90B", "#FFFFFF", "#F6F1E6"


def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def fiche():
    t = ["# Catalogue des styles de vidéo", "", "Dites le nom du style avec votre texte (« fais-la en Illustrepolice »). Sans précision, on prend celui qui sert le mieux le sujet,",
         "jamais le même deux jours de suite. Les styles se mélangent : la 016 est un Terrain avec des lettres Illustrepolice.", ""]
    for i, s in enumerate(STYLES, 1):
        t += [f"## {i}. {s['nom']}", f"*Modèle : {s['modele']}*", "", s["description"], "", f"- **Pourquoi le choisir** : {s['pourquoi']}", f"- **Pour quels sujets** : {s['pour']}",
              f"- **À savoir** : {s['a_savoir']}", f"- Moteur : {s['moteur']}", ""]
    open(os.path.join(D, "CATALOGUE.md"), "w", encoding="utf-8").write("\n".join(t))


def planche(tmp):
    import skia
    from outils import boite, couleur, dessine_texte, image
    z = 1.6875; L, C = 1080, 3; w = 320; h = 569; pas = h + 188; rangs = -(-len(STYLES) // C); H = 236 + rangs * pas + 24     # une vignette = 540 px, la largeur des extraits
    s = skia.Surface(round(L * z), round(H * z)); c = s.getCanvas(); c.scale(z, z); c.clear(couleur(CREME)); N, J = couleur(NUIT), couleur(JAUNE)
    dessine_texte(c, "NOS STYLES DE VIDÉO", 540, 104, 78, N, J, "Black", ombre=False); dessine_texte(c, "Dites son nom avec votre texte, et la vidéo est faite dans ce style.", 540, 166, 31, N, J, "Medium", maxw=1060, ombre=False)
    for i, st in enumerate(STYLES):
        x = 30 + (i % C) * (w + 30); y = 214 + (i // C) * pas; f = os.path.join(tmp, st["cle"] + ".png"); ff("-ss", str(st["image"]), "-i", os.path.join(D, st["cle"] + ".mp4"), "-frames:v", "1", f)
        boite(c, (x, y, w, h), couleur(BLANC), 22); im = image(f); c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), 22, 22), True)
        c.drawImageRect(im, skia.Rect.MakeXYWH(x, y, w, h), skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint(AntiAlias=True)); c.restore()
        c.drawCircle(x + 34, y + 34, 26, skia.Paint(AntiAlias=True, Color=J)); dessine_texte(c, str(i + 1), x + 34, y + 45, 31, N, N, "Black", ombre=False)
        dessine_texte(c, st["nom"], x + w / 2, y + h + 50, 42 if len(st["nom"]) < 13 else 38, N, J, "Black", ombre=False); dessine_texte(c, st["accroche"], x + w / 2, y + h + 88, 25, N, J, "Medium", maxw=w + 4, ombre=False, interligne=1.2)
    s.makeImageSnapshot().save(os.path.join(D, "planche.jpg"), skia.kJPEG, 90)


def film(tmp):
    import skia
    from outils import couleur, dessine_texte
    sortie = os.path.join(RACINE, "sortie", "styles"); os.makedirs(sortie, exist_ok=True); N, J, B = couleur(NUIT), couleur(JAUNE), couleur(BLANC); parties = []; fen = skia.Rect.MakeXYWH(180, 70, 720, 1280)
    for i, st in enumerate([None, *STYLES]):
        s = skia.Surface(1080, 1920); c = s.getCanvas(); c.clear(N); png, mp4 = os.path.join(tmp, f"{i:02d}.png"), os.path.join(tmp, f"{i:02d}.mp4")
        if st:
            c.drawRRect(skia.RRect.MakeRectXY(fen, 34, 34), skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear))
            dessine_texte(c, f"{i}/{len(STYLES)}", 540, 1428, 38, J, J, "Bold", ombre=False); dessine_texte(c, st["nom"], 540, 1544, 122, B, J, "Black", maxw=1060, ombre=False)
            dessine_texte(c, st["accroche"], 540, 1628, 46, J, J, "Bold", maxw=960, ombre=False, interligne=1.2); dessine_texte(c, "Vidéo " + st["modele"] if st["modele"][0] == "0" else st["modele"].capitalize(), 540, 1780, 34, couleur("#AEB9DA"), J, "Medium", ombre=False)
        else: dessine_texte(c, "NOS STYLES DE *VIDÉO*", 540, 860, 150, B, J, "Black", maxw=900, ombre=False, interligne=1.05); dessine_texte(c, "Dites son nom, et la vidéo est faite dans ce style.", 540, 1290, 46, B, J, "Medium", maxw=860, ombre=False, interligne=1.3)
        s.makeImageSnapshot().save(png, skia.kPNG); fond = ["-f", "lavfi", "-i", f"color=0x0B1640:s=1080x1920:r=30:d={BLOC}"]
        vid = ["-i", os.path.join(D, st["cle"] + ".mp4")] if st else []; ch = "[2]scale=720:1280:flags=lanczos[v];[0][v]overlay=180:70[f];[f][1]overlay" if st else "[0][1]overlay"
        ff(*fond, "-i", png, *vid, "-filter_complex", ch, "-t", str(BLOC), "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", mp4); parties.append(f"file '{mp4}'")
    liste = os.path.join(tmp, "liste.txt"); open(liste, "w").write("\n".join(parties)); d = BLOC * len(parties)
    ff("-f", "concat", "-safe", "0", "-i", liste, "-i", MUSIQUE, "-map", "0:v", "-map", "1:a", "-t", str(d), "-c:v", "libx264", "-preset", "slow", "-crf", "22", "-maxrate", "3000k", "-bufsize", "6000k", "-pix_fmt", "yuv420p",
       "-af", f"afade=t=out:st={d - 0.6}:d=0.6", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", os.path.join(sortie, "catalogue-styles.mp4"))


def musique():
    """80 à la minute : un accord par style, une mesure de 3 s."""
    from orchestre import orchestre
    B = BLOC / 4; tot = BLOC * (len(STYLES) + 1); o = orchestre(tot, os.path.join(RACINE, "projets", "014-un-piege-ne-se-voit-pas", "sons"), 80)
    G = [("G", "G1", "G2", ["D3", "G3", "B3", "D4"]), ("D", "D2", "A2", ["D3", "F#3", "A3", "D4"]), ("Em", "E2", "B2", ["E3", "G3", "B3", "E4"]), ("C", "C2", "G2", ["E3", "G3", "C4", "E4"])]
    o.nappe(["G1", "D2", "G2"], 0.0, BLOC, 0.05, (220, 2200), 0.3, 0.05); o.guitare("G2", 0.0, 2.8, 0.9, 0.9)
    for i in range(3): o.son("clou", i * B, 0.3, dur=0.3)
    for m in range(len(STYLES)):
        t0 = BLOC * (m + 1); _, r1, r5, acc = G[m % 4]; o.impact(t0, 0.55); o.son("glisse", t0 - 0.16, 0.16, pic=False, vit=1.6); o.nappe([r1, *acc[1:3]], t0, BLOC + 0.1, 0.022, (300, 900), 0.1, 0.25); o.guitare(r1.replace("1", "2"), t0, 2.6, 0.7, 0.55, -0.3, 0.25)
        for b in range(4):
            t = t0 + b * B; (o.pied(t, 0.85, 0.85) if b % 2 == 0 else o.mains(t, 0.7, 0.8)); o.basse(r5 if b == 2 else r1, t, 0.4, 0.75, 0.95)
            if b == 2: o.pied(t + 0.5 * B, 0.5, 0.45)
            for j in range(2): o.grain(t + j * B / 2, 0.36, 0.28); o.corde(acc[(0, 2, 3, 2, 1, 2, 3, 1)[2 * b + j]], t + j * B / 2, 0.8, 0.5, 0.45, 0.3)
    o.finir([], [(0.0, tot)], MUSIQUE)


if __name__ == "__main__":
    if sys.argv[1:] == ["musique"]: sys.exit(musique())
    with tempfile.TemporaryDirectory() as tmp: fiche(); planche(tmp); film(tmp)
    print(os.path.join(D, "planche.jpg"), os.path.join(RACINE, "sortie", "styles", "catalogue-styles.mp4"), sep="\n")
