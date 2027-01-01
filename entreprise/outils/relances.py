"""Liste les relances dues. N'envoie rien.   python3 relances.py DOSSIER_DES_FICHES [--date AAAA-MM-JJ]"""
import argparse
import datetime as dt
import sys
from zoneinfo import ZoneInfo

import commun


def dues(fiches, jour):
    """Pour chaque devis envoyé : la dernière échéance atteinte et pas encore faite."""
    res = []
    for _, f in fiches:
        if f["statut"] != "devis_envoye":
            continue
        age = (jour - commun.date_iso(f["date_envoi_devis"])).days
        faites = f.get("relances_faites", [])
        atteintes = [j for j in commun.STATUTS["relances_jours"] if age >= j]
        if atteintes and atteintes[-1] not in faites:
            res.append((f["id"], atteintes[-1], age))
    return res


def main():
    a = argparse.ArgumentParser()
    a.add_argument("dossier")
    a.add_argument("--date", type=dt.date.fromisoformat,
                   default=dt.datetime.now(ZoneInfo("Africa/Douala")).date())
    o = a.parse_args()
    fiches, erreurs = commun.charger(o.dossier)
    for ident, palier, age in dues(fiches, o.date):
        print(f"{ident} : relance J+{palier} (devis envoyé il y a {age} jours)")
    for x in erreurs:
        print("ERREUR", x, file=sys.stderr)
    print(f"{len(fiches)} fiche(s) lue(s), {len(erreurs)} erreur(s).")
    return 1 if erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
