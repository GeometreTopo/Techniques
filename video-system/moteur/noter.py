#!/usr/bin/env python3
"""Après une programmation : note la vidéo partout d'un seul coup (projet, calendrier TikTok, historique, calendrier de trois mois).

    python3 moteur/noter.py projets/019-le-tour-du-terrain-en-foret 2027-01-05 --video ID --instagram ID --tiktok ID \\
        --texte texte-tiktok.txt --couverture 3000 --message "Le message en une phrase" --style Figé --voix E

Heures : celles du calendrier, une par réseau (planning.py jour) ; « 2027-01-05 18:00 » les met toutes à 18 h.
Identifiants : ceux de Buffer (Facebook est déjà noté par publier.py). L'ancienne vidéo TikTok du même jour passe au premier jour libre : la commande affiche
sa publication Buffer et sa nouvelle date, à reporter dans Buffer AVANT de programmer la nouvelle (`--ancienne` : seulement l'afficher, sans rien écrire)."""
import argparse, datetime as dt, json, os, re, sys

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MOIS = "janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc.".split()


def lire(p):
    with open(p, encoding="utf-8") as f: return f.read()


def ecrire(p, texte):
    with open(p + ".tmp", "w", encoding="utf-8") as f: f.write(texte)
    os.replace(p + ".tmp", p)


def inserer(page, numero, jour, reste):
    """Range « | numero | date | reste | » à sa date dans le tableau de l'historique."""
    L = page.split("\n"); an = apres = None
    if any(l.startswith(f"| {numero} |") for l in L): sys.exit(f"historique : la {numero} y est déjà")
    for i, l in enumerate(L):
        m = re.match(r"\| [\d, ]+ \| (\d+)(?:er)? (\S+?)(?: (\d{4}))? \|", l)
        if not m or m[2] not in MOIS: continue
        a = int(m[3] or an)
        if dt.date(a, MOIS.index(m[2]) + 1, int(m[1])) > jour: apres = i; break
        an, apres = a, i + 1
    date = f"{jour.day}{'er' if jour.day == 1 else ''} {MOIS[jour.month - 1]}" + ("" if jour.year == an else f" {jour.year}")
    L.insert(apres, f"| {numero} | {date} | {reste} |"); return "\n".join(L)


def deplacer(cal, date):
    """(ancienne entrée du jour ou None, premier jour sans vidéo ensuite : des vidéos déjà datées plus loin ne laissent pas de trou)"""
    pris = {e["date"] for e in cal}; libre = dt.date.fromisoformat(date)
    while libre.isoformat() in pris: libre += dt.timedelta(1)
    return next((e for e in cal if e["date"] == date), None), libre.isoformat()


def main(a):
    from planning import PC, heures, noter
    date, _, une = a.quand.partition(" "); jour = dt.date.fromisoformat(date); h = {r: une for r in ("facebook", "instagram", "tiktok")} if une else heures(date, json.loads(lire(PC))); iso = {r: f"{date}T{v}:00+01:00" for r, v in h.items()}; pc = os.path.join(R, "tiktok/calendrier.json"); cal = json.loads(lire(pc))
    vieille, libre = deplacer(cal, date); print(f"À déplacer dans Buffer : {vieille['buffer']} « {vieille['titre']} » -> brouillon le {libre}T18:00:00+01:00" if vieille else "Aucune ancienne vidéo TikTok ce jour-là"); print("Heures :", ", ".join(f"{r} {v}" for r, v in iso.items()))
    if a.ancienne: return
    if not all((a.video, a.instagram, a.tiktok, a.texte, a.message, a.style, a.voix)): sys.exit("il manque --video, --instagram, --tiktok, --texte, --message, --style ou --voix")
    nom = os.path.basename(os.path.normpath(a.projet)); numero = nom[:3]; ph = os.path.join(R, "journal/historique.md"); page = inserer(lire(ph), numero, jour, f"{a.message} | {a.style} | {a.voix} | programmée")
    pp = os.path.join(a.projet, "publications.json"); pub = json.loads(lire(pp)) if os.path.exists(pp) else []; note = dt.datetime.now(dt.timezone(dt.timedelta(hours=1))).isoformat(timespec="seconds")
    pub += [{"date": note, "reseau": r, "etat": "PROGRAMME_BUFFER", "buffer": b, "heure": iso[r]} for r, b in (("instagram", a.instagram), ("tiktok", a.tiktok))]
    if vieille: vieille["date"] = libre
    texte = lire(a.texte).strip(); cal.append({"date": date, "heure": h["tiktok"], "source": "projet", "projet": nom, "nom": nom, "titre": texte.split("\n")[0], "texte": texte, "video_buffer": a.video, "couverture_ms": a.couverture, "buffer": a.tiktok})
    for p, v in ((pp, pub), (pc, sorted(cal, key=lambda e: (e["date"], e["heure"])))): ecrire(p, json.dumps(v, ensure_ascii=False, indent=1))
    ecrire(ph, page); print("Calendrier de trois mois :", "jour noté" if noter(date, numero, h) else "ce jour n'y est pas"); print(f"{nom} : notée (projet, calendrier TikTok, historique) ; {len(cal)} vidéos TikTok, dernière le {max(e['date'] for e in cal)}")


if __name__ == "__main__" and len(sys.argv) > 1:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("projet"); p.add_argument("quand"); p.add_argument("--ancienne", action="store_true"); p.add_argument("--couverture", type=int, default=0)
    for n in ("video", "instagram", "tiktok", "texte", "message", "style", "voix"): p.add_argument("--" + n)
    main(p.parse_args())
elif __name__ == "__main__":                                                   # sans argument : contrôle du rangement par date
    T = "| N° | Sortie |\n|---|---|\n| 002 | 14 déc. 2026 | a |\n| 008 | 28 déc. | b |\n| 010 | 2 janv. 2027 | c |\n| 012 | 6 janv. | d |\n| 016 | réserve | e |"; J = dt.date
    ordre = lambda d: [l.split(" | ")[0][2:] + " " + l.split(" | ")[1] for l in inserer(T, "099", d, "x").split("\n")[2:]]
    assert ordre(J(2026, 12, 29))[2] == "099 29 déc." and ordre(J(2027, 1, 1))[2] == "099 1er janv. 2027" and ordre(J(2027, 1, 7))[4] == "099 7 janv." and ordre(J(2026, 12, 1))[0].startswith("099 1er déc.")
    assert deplacer([{"date": "2027-02-08"}, {"date": "2026-12-30"}, {"date": "2026-12-29"}], "2026-12-29") == ({"date": "2026-12-29"}, "2026-12-31"); print("noter.py : tout est bon")
