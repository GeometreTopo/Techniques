#!/usr/bin/env python3
"""Le calendrier éditorial : contrôle, fiche du jour, page du propriétaire.

    python3 moteur/planning.py                       contrôle : citations retrouvées dans calendrier/textes/, sorties régulières, styles et thèmes qui changent
    python3 moteur/planning.py jour [AAAA-MM-JJ]     la fiche à produire et ses heures de sortie (sans date : la première vidéo prévue qui n'est pas encore programmée)
    python3 moteur/planning.py page                  sortie/calendrier/calendrier.html
    python3 moteur/planning.py fin                   combien de jours il reste ; ALERTE un mois avant la fin, tant que la suite n'est pas écrite

calendrier/calendrier.json : une vidéo par ligne, quatre par semaine depuis janvier (mardi, jeudi, samedi, dimanche ; une fête garde sa date). reserve.json : les autres, prêtes à prendre une place. « styles » : le principal d'abord. « film » : ce que le propriétaire filme ; « repli » : la mise en scène si rien n'est arrivé.
calendrier/faits.json : ce que l'on a le droit de dire (« dit »), la citation exacte et son texte officiel. Un fait nouveau s'ajoute avec son texte, puis on relance le contrôle."""
import datetime as dt, json, math, os, re, sys, unicodedata

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, "calendrier"); PC = os.path.join(D, "calendrier.json")
CALCULS = {"M1": round(20 * 25 * math.sin(math.radians(60))) == 433, "M2": round(100 / math.hypot(1, 0.2), 1) == 98.1, "M3": round(200 * math.sin(math.radians(1)), 1) == 3.5, "M4": 3 ** 2 + 4 ** 2 == 5 ** 2,
           "M5": 100 * 100 == 10_000 == 100 * 10 * 10, "M6": 500 * 6 // 10 == 300, "M8": (50_000 + 250 * 2_500, 50_000 + 250 * 5_000) == (675_000, 1_300_000), "M9": 20 * 5 == 100, "M10": (10_000_000 * 5 // 100, 10_000_000 * 3 // 100) == (500_000, 300_000)}

HEURES = ("10:00", "12:30", "18:00", "21:00")
# sa répartition du 31 décembre 2026 : part des vidéos en %, puis comment faire la voix
VOIX = {"Rose": (45, "ElevenLabs, seulement si account_get_usage ne dit plus « free » ; sinon E ou F, celle que l'on n'a pas entendue la fois d'avant"), "H": (30, "voix_libre.py --modele voxcpm-femme-chaude"),
        "Grand-père": (15, "voix_libre.py --modele pere-age"), "Propriétaire": (5, "voix_libre.py --modele proprietaire-voxcpm ; « Géomaître Topo » dans texte_voix"), "F": (5, "voix_libre.py --modele voxcpm-femme-percutante, ou E : voxcpm-femme")}


def lire(p):
    with open(p, encoding="utf-8") as f: return f.read()


def nu(t):
    """lettres et chiffres seuls ; I, l, 1 et ! confondus, comme dans les textes scannés"""
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", t.lower()).encode("ascii", "ignore").decode().translate(str.maketrans("l1!|", "iiii")))


def ecrire(cal):
    with open(PC + ".tmp", "w", encoding="utf-8") as f: f.write("[\n" + ",\n".join(json.dumps(e, ensure_ascii=False) for e in sorted(cal, key=lambda e: e["date"])) + "\n]\n")
    os.replace(PC + ".tmp", PC)


def heures(date, cal):
    """Une heure différente par réseau. D'une vidéo à l'autre, chaque réseau passe par les quatre heures ; un cran de plus par semaine, pour qu'un jour ne garde jamais la sienne."""
    s = lambda d: (d - dt.date(2026, 12, 28)).days // 7; j = dt.date.fromisoformat(date); rang = sum(e["date"] < date and s(dt.date.fromisoformat(e["date"])) == s(j) for e in cal)
    return {r: HEURES[(rang + s(j) + k) % 4] for k, r in enumerate(("facebook", "instagram", "tiktok"))}


def controler(cal, faits, styles, textes):
    P = []; J = [dt.date.fromisoformat(e["date"]) for e in cal]
    if len(set(J)) != len(J) or J != sorted(J): P.append("deux vidéos le même jour, ou jours en désordre")
    P += [f"{a} : plus de trois jours sans vidéo ensuite" for a, b in zip(J, J[1:]) if (b - a).days > 3]
    for i, f in faits.items():
        morceaux = [m for m in re.split(r"\s*(?:…|\[[^\]]*\])\s*", f["citation"]) if len(nu(m)) > 6]
        if "texte" in f and not (morceaux and all(nu(m) in textes[f["texte"]] for m in morceaux)): P.append(f"fait {i} : citation introuvable dans {f['texte']}")
        if "texte" not in f and not CALCULS.get(i, bool(f["lien"])): P.append(f"fait {i} : ni texte, ni calcul, ni lien")
    for a, e in zip([None, *cal], cal):
        q = f"{e['date']} « {e['titre'][:40]} »"; prevue = e["statut"] == "prevue"
        P += [f"{q} : style inconnu {s}" for s in e["styles"] if s not in styles] + [f"{q} : fait inconnu {i}" for i in e["faits"] if i not in faits]
        if prevue and not e["faits"]: P.append(f"{q} : aucun fait vérifié")
        if prevue and (not e.get("scene") or len(e["titre"]) > 66): P.append(f"{q} : mise en scène absente ou titre trop long")
        if e["format"] not in ("motion", "filmee", "mixte") or prevue and (e["format"] != "motion") != bool(e.get("film")): P.append(f"{q} : format et tournage ne vont pas ensemble")
        if a and prevue and a["styles"][0] == e["styles"][0]: P.append(f"{q} : même style que la vidéo précédente")
        if a and prevue and a["theme"] == e["theme"]: P.append(f"{q} : même thème que la vidéo précédente")
        if a and a.get("blague") and e.get("blague"): P.append(f"{q} : deux plaisanteries de suite")
        if a and e.get("voix") and a.get("voix") == e["voix"]: P.append(f"{q} : même voix que la vidéo précédente")
        if re.search(r"\bconformes?\b", json.dumps(e, ensure_ascii=False), re.I): P.append(f"{q} : mot « conforme »")
    v = [e["voix"] for e in cal if e.get("voix")]
    P += [f"voix {k} : {v.count(k)} vidéos sur {len(v)}, il en veut {part} %" for k, (part, _) in VOIX.items() if abs(v.count(k) - len(v) * part / 100) > 1] + [f"voix inconnue : {k}" for k in set(v) - set(VOIX)]
    return P


def fin(cal, jour):
    """(alerte ?, phrase). La suite s'écrit dans le même calendrier : dès qu'il va plus loin qu'un mois, l'alerte se tait."""
    d = dt.date.fromisoformat(cal[-1]["date"]); n = (d - jour).days
    return n <= 31, f"ALERTE : le calendrier finit le {d:%d/%m/%Y}, dans {n} jours ; la suite n'est pas prête" if n <= 31 else f"Calendrier écrit jusqu'au {d:%d/%m/%Y} : il reste {n} jours, alerte à partir du {d - dt.timedelta(30):%d/%m/%Y}"


def noter(date, numero, h):
    """la vidéo « numero » prend ce jour, aux heures h ; muet si rien n'y était prévu"""
    cal = json.loads(lire(PC)); e = next((e for e in cal if e["date"] == date), None)
    if e: e.update(projet=numero, statut="programmee", heures=h); ecrire(cal)
    return e


def fiche(cal, faits, date):
    e = next((e for e in cal if (e["date"] == date if date else e["statut"] == "prevue")), None)
    if not e: sys.exit("aucune vidéo à ce jour dans le calendrier")
    print(f"{e['date']} · {' + '.join(e['styles'])} · {e['format']} · {e['theme']} · {', '.join(f'{r} {h}' for r, h in (e.get('heures') or heures(e['date'], cal)).items())}\n{e['titre']}\nMessage : {e['message']}")
    if e.get("voix"): print(f"Voix : {e['voix']} ({VOIX[e['voix']][1]})")
    for k, t in (("blague", "Pour ouvrir, avec le sourire"), ("scene", "Mise en scène"), ("film", "À filmer par le propriétaire"), ("repli", "Si rien n'est arrivé"), ("vu", "Vu ailleurs"), ("fort", "Temps fort")):
        if e.get(k): print(f"{t} : {e[k]}")
    for i in e["faits"]: f = faits[i]; print(f"\n[{i}] {f['dit']}\n  {f['source']}, {f['article']} : « {f['citation']} »\n  à relire dans calendrier/textes/{f.get('texte', '(calcul ou site)')} {f['lien']}")


def page(cal, faits, styles):
    import base64, glob, io, subprocess
    from PIL import Image
    def webp(im):
        b = io.BytesIO(); im.convert("RGB").resize((216, 384), Image.LANCZOS).save(b, "WEBP", quality=62, method=6); return b.getvalue()
    def image(video, t): return Image.open(io.BytesIO(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", video, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], check=True, capture_output=True).stdout))
    css = {f"s-{s['cle']}": webp(image(os.path.join(R, "marque/styles", s["cle"] + ".mp4"), s["image"])) for s in styles.values()}; V = os.path.join(D, "vignettes"); os.makedirs(V, exist_ok=True)
    for n in sorted({e["projet"] for e in cal if e.get("projet")}):              # la vraie couverture, gardée en petit : sortie/ ne survit pas à la session
        p = os.path.join(V, n + ".webp"); src = [c for d in ("projets", "sortie") for c in glob.glob(os.path.join(R, d, n + "-*", "couverture.jpg")) if "brouillon" not in c and "voix-e" not in c]
        if not os.path.exists(p) and src:
            with open(p, "wb") as f: f.write(webp(Image.open(src[0])))
        if os.path.exists(p):
            with open(p, "rb") as f: css["p-" + n] = f.read()
    attente = lambda n: [{"facebook": "Facebook", "instagram": "Instagram", "tiktok": "TikTok"}[p["reseau"]] for f in glob.glob(os.path.join(R, "projets", f"{n}-*", "publications.json")) for p in json.loads(lire(f)) if p.get("etat") == "BROUILLON_BUFFER"]
    vus = {i for e in cal for i in e["faits"]}; cles = {s["nom"]: s["cle"] for s in styles.values()}
    d = {"jours": [{**e, "attente": attente(e["projet"]) if e.get("projet") else [], "heures": e.get("heures") or (heures(e["date"], cal) if e["statut"] == "prevue" else None), "image": ["p-" + e["projet"]] if "p-" + str(e.get("projet")) in css else ["s-" + cles[s] for s in e["styles"]]} for e in cal], "faits": {i: {k: f[k] for k in ("dit", "source", "article", "citation", "lien")} for i, f in faits.items() if i in vus},
         "styles": [{k: s[k] for k in ("cle", "nom", "accroche")} for s in styles.values()]}
    h = lire(os.path.join(D, "modele.html")).replace("/*IMAGES*/", "\n".join(f".{k}{{background-image:url(data:image/webp;base64,{base64.b64encode(b).decode()})}}" for k, b in css.items()))
    h = h.replace("/*DONNEES*/", json.dumps(d, ensure_ascii=False).replace("<", "\\u003c")); s = os.path.join(R, "sortie/calendrier"); os.makedirs(s, exist_ok=True); s = os.path.join(s, "calendrier.html")
    with open(s, "w", encoding="utf-8") as f: f.write(h)
    print(f"{s} : {len(h) // 1024} Ko, {len(d['jours'])} vidéos, {len(vus)} faits employés")


if __name__ == "__main__":
    a = sys.argv[1:]; cal, faits = json.loads(lire(PC)), json.loads(lire(os.path.join(D, "faits.json"))); styles = {s["nom"]: s for s in json.loads(lire(os.path.join(R, "marque/styles/styles.json")))}
    if a[:1] == ["fin"]: print(fin(cal, dt.date.today())[1]); sys.exit()
    if a[:1] == ["jour"]: sys.exit(fiche(cal, faits, a[1] if len(a) > 1 else None))
    textes = {t: nu(lire(os.path.join(D, "textes", t))) for t in {f["texte"] for f in faits.values() if "texte" in f}}; P = controler(cal, faits, styles, textes)
    if P: sys.exit("\n".join(P) + f"\n{len(P)} point(s) à corriger")
    print(f"Calendrier bon : {len(cal)} vidéos du {cal[0]['date']} au {cal[-1]['date']}, {len(faits)} faits, chaque citation retrouvée dans son texte"); print(fin(cal, dt.date.today())[1])
    if a[:1] == ["page"]: page(cal, faits, styles)
