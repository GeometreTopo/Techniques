"""Charte des PDF : Liberation Serif 13 pt, bleu nuit sur blanc, filets fins, aucun aplat."""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

import commun

NUIT = colors.HexColor(commun.NUIT_HEX)
POLICES = Path("/usr/share/fonts/truetype/liberation")
LOGO = commun.RACINE / "marque/logo-bleu-nuit.png"
LARGEUR = 170 * mm

pdfmetrics.registerFont(TTFont("LS", str(POLICES / "LiberationSerif-Regular.ttf")))
pdfmetrics.registerFont(TTFont("LSB", str(POLICES / "LiberationSerif-Bold.ttf")))
pdfmetrics.registerFontFamily("LS", normal="LS", bold="LSB", italic="LS", boldItalic="LSB")

N = ParagraphStyle("n", fontName="LS", fontSize=13, leading=16.5, textColor=NUIT)
G = ParagraphStyle("g", parent=N, fontName="LSB")
NOIR = ParagraphStyle("noir", parent=N, textColor=colors.black)
T = ParagraphStyle("t", parent=G, fontSize=15, leading=19, alignment=1, spaceBefore=6, spaceAfter=6)


def P(texte, style=N):
    return Paragraph(escape(str(texte)), style)


def espace(h=4):
    return Spacer(1, h * mm)


def image(chemin, largeur, hauteur_max):
    w, h = ImageReader(str(chemin)).getSize()
    e = min(largeur / w, hauteur_max / h)
    return Image(str(chemin), width=w * e, height=h * e, hAlign="LEFT")


def entete(signataire=None, style=N):
    flux = [image(LOGO, 50 * mm, 22 * mm)] if LOGO.exists() else [P("GÉOMÈTRE TOPO", T)]
    # le nom du signataire vient de la fiche (hors dépôt), jamais du code public
    qui = f"{signataire} · Géomètre-Topographe" if signataire else "Géomètre-Topographe"
    flux += [espace(2), P(qui, style), P("Yaoundé, Cameroun · WhatsApp : +237 697 813 446", style), espace(3)]
    return flux


def tableau(lignes, largeurs, *extra):
    t = Table(lignes, colWidths=largeurs, repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, NUIT),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), *extra]))
    return t


def ecrire(sortie, titre, flux):
    SimpleDocTemplate(str(sortie), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                      topMargin=15 * mm, bottomMargin=15 * mm,
                      title=titre, author="Géomètre Topo").build(flux)
