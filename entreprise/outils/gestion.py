"""Gestion des demandes, dossiers, créneaux et bilan. DONNEES = copie locale du dépôt privé.

python3 gestion.py DONNEES demande --source whatsapp --commune X --service SRV-05 --besoin "..."
python3 gestion.py DONNEES dossier DEM-2027-001
python3 gestion.py DONNEES creneau 2027-01-05 09:00 10:00 visite
python3 gestion.py DONNEES reserver 2027-01-05 09:00 DEM-2027-001
python3 gestion.py DONNEES libres
python3 gestion.py DONNEES bilan 2027-01 SORTIE.pdf
"""
import argparse
import datetime as dt
import json
import sys
from collections import Counter
from pathlib import Path
from zoneinfo import ZoneInfo

import commun

SOURCES = ("facebook", "whatsapp", "appel", "recommandation", "autre")


class Refus(Exception):
    pass


def aujourd_hui():
    return dt.datetime.now(ZoneInfo("Africa/Douala")).date()


def lire(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def ecrire(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def tous(racine, sous, motif):
    return [(p, lire(p)) for p in sorted((racine / sous).glob(motif))]


def suivant(racine, sous, prefixe, annee):
    nums = [int(p.stem[-3:]) for p in (racine / sous).glob(f"{prefixe}-{annee}-[0-9][0-9][0-9].json")]
    n = max(nums, default=0) + 1
    if n > 999:
        raise Refus(f"plus de 999 {prefixe} pour {annee} : élargir le format avant de continuer")
    return f"{prefixe}-{annee}-{n:03d}"


def nouvelle_demande(racine, source, commune, service, besoin, jour):
    if source not in SOURCES:
        raise Refus(f"source : {', '.join(SOURCES)}")
    if service not in commun.SERVICES:
        raise Refus(f"service inconnu : {service}")
    if not commune.strip() or not besoin.strip():
        raise Refus("commune et besoin obligatoires")
    ident = suivant(racine, "demandes", "DEM", jour.year)
    ecrire(racine / "demandes" / f"{ident}.json", {
        "id_demande": ident, "date_reception": jour.isoformat(), "source": source,
        "service_id": service, "commune": commune, "besoin": besoin, "statut": "nouvelle", "notes": ""})
    return ident


def ouvrir_dossier(racine, id_demande, jour):
    p = racine / "demandes" / f"{id_demande}.json"
    if not p.is_file():
        raise Refus(f"demande introuvable : {id_demande}")
    d = lire(p)
    if d["statut"] in ("transformee", "fermee"):
        raise Refus(f"demande déjà {d['statut']}")
    f = lire(commun.RACINE / "clients/modele-fiche-dossier.json")
    ident = suivant(racine, "dossiers", "DOS", jour.year)
    f.update(id=ident, id_demande=id_demande, source=d["source"], commune=d["commune"])
    f["lignes"][0]["service_id"] = d["service_id"]
    ecrire(racine / "dossiers" / f"{ident}.json", f)
    d["statut"] = "transformee"
    ecrire(p, d)
    return ident


def fichier_semaine(racine, jour):
    a, s, _ = jour.isocalendar()
    return racine / "creneaux" / f"{a}-S{s:02d}.json"


def ajouter_creneau(racine, jour, debut, fin, type_):
    h = dt.time.fromisoformat
    debut, fin = h(debut).strftime("%H:%M"), h(fin).strftime("%H:%M")
    if fin <= debut:
        raise Refus("la fin doit suivre le début")
    if type_ not in ("appel", "visite"):
        raise Refus("type : appel ou visite")
    p = fichier_semaine(racine, jour)
    s = lire(p) if p.exists() else {"fuseau": "Africa/Douala", "plages": []}
    for x in s["plages"]:
        if x["date"] == jour.isoformat() and debut < x["fin"] and x["debut"] < fin:
            raise Refus(f"chevauche {x['debut']}-{x['fin']}")
    s["plages"].append({"date": jour.isoformat(), "debut": debut, "fin": fin, "type": type_,
                        "statut": "libre", "id_demande": None})
    s["plages"].sort(key=lambda x: (x["date"], x["debut"]))
    ecrire(p, s)


def reserver(racine, jour, debut, id_demande):
    fiche = racine / "demandes" / f"{id_demande}.json"
    if not fiche.is_file():
        raise Refus(f"demande introuvable : {id_demande}")
    debut = dt.datetime.strptime(debut, "%H:%M").strftime("%H:%M")   # accepte 9:00
    p = fichier_semaine(racine, jour)
    s = lire(p) if p.exists() else {"plages": []}
    for x in s["plages"]:
        if x["date"] == jour.isoformat() and x["debut"] == debut:
            if x["statut"] != "libre":
                raise Refus(f"plage déjà {x['statut']}")
            x.update(statut="reserve", id_demande=id_demande)
            ecrire(p, s)
            d = lire(fiche)
            if d["statut"] in ("nouvelle", "qualifiee"):
                d["statut"] = "rdv_planifie"
                ecrire(fiche, d)
            return
    raise Refus("aucune plage à cette heure")


def libres(racine, depuis):
    return [x for _, s in tous(racine, "creneaux", "*.json") for x in s["plages"]
            if x["statut"] == "libre" and x["date"] >= depuis.isoformat()]


def bilan(racine, mois):
    """Chiffres du mois AAAA-MM, calculés depuis les fiches."""
    demandes = [d for _, d in tous(racine, "demandes", "DEM-*.json")
                if str(d.get("date_reception", "")).startswith(mois)]
    dossiers = [f for _, f in tous(racine, "dossiers", "DOS-*.json")]
    total = lambda fs: sum(l.get("montant_fcfa") or 0 for f in fs for l in f["lignes"])
    envoyes = [f for f in dossiers if str(f.get("date_envoi_devis") or "").startswith(mois)]
    acceptes = [f for f in dossiers if str(f.get("date_acceptation") or "").startswith(mois)]
    return {"demandes": len(demandes), "par_source": dict(Counter(d["source"] for d in demandes)),
            "devis_envoyes": len(envoyes), "montant_envoye": total(envoyes),
            "devis_acceptes": len(acceptes), "montant_accepte": total(acceptes)}


def bilan_pdf(b, mois, sortie):
    from reportlab.lib.units import mm
    from mise_en_page import G, T, P, ecrire as pdf, entete, tableau
    lignes = [[P("Indicateur", G), P("Valeur", G)], [P("Demandes reçues"), P(b["demandes"])]]
    lignes += [[P(f"dont {s}"), P(n)] for s, n in sorted(b["par_source"].items())]
    lignes += [[P("Devis envoyés"), P(b["devis_envoyes"])],
               [P("Montant des devis envoyés (FCFA)"), P(f"{b['montant_envoye']:,}".replace(",", " "))],
               [P("Devis acceptés"), P(b["devis_acceptes"])],
               [P("Montant accepté (FCFA)"), P(f"{b['montant_accepte']:,}".replace(",", " "))]]
    pdf(sortie, f"Bilan {mois}", entete() + [P(f"BILAN MENSUEL {mois}", T), tableau(lignes, [120 * mm, 50 * mm])])


def main(argv=None):
    a = argparse.ArgumentParser()
    a.add_argument("donnees", type=Path)
    s = a.add_subparsers(dest="cmd", required=True)
    d = s.add_parser("demande")
    for x in ("source", "commune", "service", "besoin"):
        d.add_argument(f"--{x}", required=True)
    s.add_parser("dossier").add_argument("id_demande")
    c = s.add_parser("creneau")
    c.add_argument("date", type=dt.date.fromisoformat)
    for x in ("debut", "fin", "type"):
        c.add_argument(x)
    r = s.add_parser("reserver")
    r.add_argument("date", type=dt.date.fromisoformat)
    r.add_argument("debut")
    r.add_argument("id_demande")
    s.add_parser("libres")
    b = s.add_parser("bilan")
    b.add_argument("mois")
    b.add_argument("sortie", type=Path)
    o = a.parse_args(argv)
    try:
        if commun.dans_le_depot(o.donnees / "x"):
            raise Refus("les données réelles ne vont pas dans le dépôt public")
        if o.cmd == "demande":
            print(nouvelle_demande(o.donnees, o.source, o.commune, o.service, o.besoin, aujourd_hui()))
        elif o.cmd == "dossier":
            print(ouvrir_dossier(o.donnees, o.id_demande, aujourd_hui()))
        elif o.cmd == "creneau":
            ajouter_creneau(o.donnees, o.date, o.debut, o.fin, o.type)
        elif o.cmd == "reserver":
            reserver(o.donnees, o.date, o.debut, o.id_demande)
        elif o.cmd == "libres":
            for x in libres(o.donnees, aujourd_hui()):
                print(x["date"], x["debut"], x["fin"], x["type"])
        else:
            dt.date.fromisoformat(o.mois + "-01")
            if commun.dans_le_depot(o.sortie):
                raise Refus("sortie dans le dépôt public")
            bilan_pdf(bilan(o.donnees, o.mois), o.mois, o.sortie)
            print(o.sortie)
    except (Refus, ValueError) as ex:
        sys.exit(f"Refusé : {ex}")


if __name__ == "__main__":
    main()
