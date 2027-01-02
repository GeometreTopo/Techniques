"""Produit un devis ou une proforma en PDF.   python3 devis.py FICHE.json SORTIE.pdf"""
import datetime as dt
import json
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from reportlab.lib.units import mm

from reportlab.platypus import KeepTogether

import commun
from mise_en_page import G, NOIR, T, ecrire, entete, espace, tableau
from mise_en_page import P as paragraphe

TYPES = {"devis": ("DEV", "DEVIS", "le présent devis"), "proforma": ("PRO", "PROFORMA", "la présente proforma")}


def P(texte, style=NOIR):
    """Charte des devis et proformas : titres et filets bleu nuit, texte courant noir."""
    return paragraphe(texte, style)


def manques(f):
    """Ce qui empêche d'émettre le document."""
    e = []
    if f.get("type_document") not in TYPES:
        e.append("type_document : devis ou proforma")
    if not f.get("lignes"):
        e.append("aucune ligne")
    for l in f.get("lignes", []):
        if l.get("service_id") not in commun.SERVICES:
            e.append(f"service inconnu : {l.get('service_id')}")
        if not l.get("designation"):
            e.append("désignation vide")
        if not commun.entier_positif(l.get("montant_fcfa")):
            e.append(f"montant à définir ({l.get('service_id')})")
    for champ in ("montant_valide_par", "validite_jours", "conditions", "commune",
                  "civilite", "destinataire", "objet"):
        if not f.get(champ):
            e.append(f"champ vide : {champ}")
    parts = [x.get("pourcent") for x in f.get("echeancier", [])]
    if any(not x.get("libelle") for x in f.get("echeancier", [])):
        e.append("échéancier : libellé vide")
    if not parts or not all(commun.entier_positif(p) for p in parts) or sum(parts) != 100:
        e.append("échéancier : des pourcentages entiers dont la somme fait 100")
    return e


def fcfa(n):
    return f"{n:,}".replace(",", " ")


def echeances(total, echeancier):
    """Montant de chaque tranche ; la dernière absorbe l'arrondi."""
    parts = [total * x["pourcent"] // 100 for x in echeancier[:-1]]
    return parts + [total - sum(parts)]


def produire(f, sortie, jour):
    prefixe, titre, formule = TYPES[f["type_document"]]
    numero = f["id"].replace("DOS", prefixe)
    total = sum(l["montant_fcfa"] for l in f["lignes"])
    flux = entete(f.get("signataire"), NOIR)
    if f.get("fictif"):
        flux += [P("EXEMPLE FICTIF, SANS VALEUR", T)]
    flux += [P(f"{titre} n° {numero}", T), P(f"Yaoundé, le {jour:%d/%m/%Y}"),
             P(f"À : {f['destinataire']}"), P(f"Objet : {f['objet']}", G),
             P(f"Commune : {f['commune']} · Référence : {f.get('reference_parcelle') or 'à préciser'}"),
             espace(), P(f"{f['civilite']},"),
             P("Suite à votre demande, nous vous proposons les prestations détaillées ci-dessous."), espace()]
    lignes = [[P("Lot", G), P("Désignation", G), P("Montant (FCFA)", G)]]
    sections = {}
    for l in f["lignes"]:
        sections.setdefault(l.get("section") or "PRESTATIONS", []).append(l)
    styles, lot = [], 0
    for nom, du_lot in sections.items():
        styles.append(("SPAN", (0, len(lignes)), (-1, len(lignes))))
        lignes.append([P(nom, G), "", ""])
        for l in du_lot:
            lot += 1
            lignes.append([P(lot), P(l["designation"]), P(fcfa(l["montant_fcfa"]))])
        styles.append(("SPAN", (0, len(lignes)), (1, len(lignes))))
        lignes.append([P("Sous-total", G), "", P(fcfa(sum(l["montant_fcfa"] for l in du_lot)), G)])
    styles.append(("SPAN", (0, len(lignes)), (1, len(lignes))))
    lignes.append([P("MONTANT DE LA PRESTATION", G), "", P(fcfa(total), G)])
    de = "de " if total % 10**6 == 0 else ""
    flux += [tableau(lignes, [20 * mm, 110 * mm, 40 * mm], *styles), espace(),
             P(f"Arrêté {formule}" if prefixe == "DEV" else f"Arrêtée {formule}", G),
             P(f"à la somme de {commun.en_lettres(total)} ({fcfa(total)}) {de}francs CFA."), espace()]
    paiement = [[P("Modalités de paiement", G), P("%", G), P("Montant (FCFA)", G)]]
    for x, m in zip(f["echeancier"], echeances(total, f["echeancier"])):
        paiement.append([P(x["libelle"]), P(x["pourcent"]), P(fcfa(m))])
    flux += [KeepTogether(tableau(paiement, [110 * mm, 20 * mm, 40 * mm])), espace()]
    if f.get("pieces_a_fournir"):
        flux += [tableau([[P("Pièces à fournir", G)]] + [[P(x)] for x in f["pieces_a_fournir"]], [170 * mm]),
                 espace(2), P("Ces pièces dépendent de l'étape où se trouve le dossier."), espace()]
    flux += [P(f"Validité : {f['validite_jours']} jours. Conditions : {f['conditions']}"), espace(),
             P("Veuillez agréer l'expression de notre haute considération."), espace(6),
             tableau([[P("Bon pour accord (date et signature)"), P("Le Géomètre-Topographe")],
                      [espace(18), ""]], [85 * mm, 85 * mm])]
    ecrire(sortie, f"{titre} {numero}", flux)
    return total


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    source, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    fiche = json.loads(source.read_text(encoding="utf-8"))
    e = commun.controler(fiche, source) + manques(fiche)
    if commun.dans_le_depot(sortie) and not fiche.get("fictif"):
        e.append("sortie dans le dépôt public")
    if e:
        sys.exit("Document refusé :\n- " + "\n- ".join(e))
    jour = dt.datetime.now(ZoneInfo("Africa/Douala")).date()
    print(f"{sortie} : total {fcfa(produire(fiche, sortie, jour))} FCFA")


if __name__ == "__main__":
    main()
