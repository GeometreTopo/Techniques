"""Produit le PDF d'un devis.   python3 devis.py FICHE.json SORTIE.pdf"""
import datetime as dt
import json
import sys
from pathlib import Path
from xml.sax.saxutils import escape
from zoneinfo import ZoneInfo

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

import commun

NUIT = colors.HexColor("#0D1B4B")
POLICES = Path("/usr/share/fonts/truetype/liberation")


def manques(f):
    """Ce qui empêche d'émettre le devis."""
    e = []
    if not f.get("lignes"):
        e.append("aucune ligne")
    for l in f.get("lignes", []):
        if not l.get("designation"):
            e.append("désignation vide")
        if not commun.entier_positif(l.get("montant_fcfa")):
            e.append(f"montant à définir ({l.get('service_id')})")
    for champ in ("montant_valide_par", "validite_jours", "conditions", "commune"):
        if not f.get(champ):
            e.append(f"champ vide : {champ}")
    return e


def fcfa(n):
    return f"{n:,}".replace(",", " ")


def produire(fiche, sortie, jour):
    pdfmetrics.registerFont(TTFont("LS", str(POLICES / "LiberationSerif-Regular.ttf")))
    pdfmetrics.registerFont(TTFont("LSB", str(POLICES / "LiberationSerif-Bold.ttf")))
    n = ParagraphStyle("n", fontName="LS", fontSize=13, leading=17, textColor=NUIT)
    g = ParagraphStyle("g", parent=n, fontName="LSB")
    t = ParagraphStyle("t", parent=g, fontSize=18, leading=23)
    P = lambda x, s=n: Paragraph(escape(str(x)), s)
    numero = fiche["id"].replace("DOS", "DEV")
    flux = [P("GÉOMÈTRE TOPO", t), P("Yaoundé, Cameroun · WhatsApp / appel : +237 697 813 446"), Spacer(1, 8*mm)]
    if fiche.get("fictif"):
        flux += [P("EXEMPLE FICTIF, SANS VALEUR", g), Spacer(1, 4*mm)]
    flux += [P(f"Devis n° {numero}", g),
             P(f"Date : {jour:%d/%m/%Y} · Validité : {fiche['validite_jours']} jours"),
             P(f"Commune : {fiche['commune']} · Référence : {fiche.get('reference_parcelle') or 'à préciser'}"),
             Spacer(1, 6*mm)]
    lignes = [[P("Prestation", g), P("Désignation", g), P("Montant (FCFA)", g)]]
    for l in fiche["lignes"]:
        lignes.append([P(commun.SERVICES[l["service_id"]]["nom"]), P(l["designation"]), P(fcfa(l["montant_fcfa"]))])
    total = sum(l["montant_fcfa"] for l in fiche["lignes"])
    lignes.append([P("Total", g), "", P(fcfa(total), g)])
    tableau = Table(lignes, colWidths=[45*mm, 85*mm, 40*mm], repeatRows=1)
    tableau.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, NUIT), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                 ("SPAN", (0, -1), (1, -1))]))
    flux += [tableau, Spacer(1, 6*mm), P(f"Conditions : {fiche['conditions']}")]
    SimpleDocTemplate(str(sortie), pagesize=A4, leftMargin=20*mm, rightMargin=20*mm,
                      title=f"Devis {numero}", author="Géomètre Topo").build(flux)
    return total


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    source, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    fiche = json.loads(source.read_text(encoding="utf-8"))
    e = commun.controler(fiche, source) + manques(fiche)
    if commun.DEPOT in sortie.resolve().parents and not fiche.get("fictif"):
        e.append("sortie dans le dépôt public")
    if e:
        sys.exit("Devis refusé :\n- " + "\n- ".join(e))
    jour = dt.datetime.now(ZoneInfo("Africa/Douala")).date()
    print(f"{sortie} : total {fcfa(produire(fiche, sortie, jour))} FCFA")


if __name__ == "__main__":
    main()
