"""022 · le duplicatum et l'ordonnance, dessinés simplement (aucune copie d'un document officiel) -> medias/duplicatum.png, medias/ordonnance.png, et l'étiquette de la boîte -> medias/etiquette.png"""
import math, os
from PIL import Image, ImageDraw, ImageFont

P = os.path.dirname(os.path.abspath(__file__)); POL = os.path.join(P, "..", "..", "polices"); L, H = 840, 1170; E = 2; f = lambda n, t: ImageFont.truetype(os.path.join(POL, n), t * E)
r = lambda *b: tuple(v * E for v in b)
def page(coul):
    im = Image.new("RGBA", (L * E, H * E)); d = ImageDraw.Draw(im); d.rounded_rectangle(r(8, 8, L - 8, H - 8), 18 * E, fill="#FFFFFF"); d.rounded_rectangle(r(26, 26, L - 26, H - 26), 10 * E, fill="#FFF9EA"); d.rounded_rectangle(r(50, 50, L - 50, H - 50), 6 * E, outline=coul, width=6 * E); d.rounded_rectangle(r(64, 64, L - 64, H - 64), 4 * E, outline=coul, width=2 * E); return im, d
im, d = page("#1E7A4C")
def centre(t, y, p, c, x=L / 2): d.text((x * E, y * E), t, font=p, fill=c, anchor="ma")
centre("TITRE FONCIER", 118, f("Inter-Black.otf", 84), "#16315F"); d.rounded_rectangle(r(170, 236, L - 170, 316), 40 * E, fill="#1E7A4C"); centre("DUPLICATUM", 250, f("Inter-ExtraBold.otf", 44), "#FFFFFF")
centre("Propriétaire", 356, f("Inter-SemiBold.otf", 34), "#5B6B88"); centre("Votre nom", 398, f("DMSerifDisplay-Italic.ttf", 74), "#16315F"); d.line(r(190, 496, L - 190, 496), fill="#B9C3D6", width=3 * E)
for i, w in enumerate((560, 610, 480)): d.rounded_rectangle(r(115, 540 + i * 40, 115 + w, 554 + i * 40), 7 * E, fill="#D5DCE8")
Q = [(150, 760), (395, 700), (470, 900), (215, 975)]; d.polygon([(x * E, y * E) for x, y in Q], fill="#E3F1DC"); d.line([(x * E, y * E) for x, y in Q + Q[:1]], fill="#F2B200", width=9 * E, joint="curve"); [d.ellipse(r(x - 13, y - 13, x + 13, y + 13), fill="#16315F") for x, y in Q]
x, y, R = 640, 850, 112; d.polygon([((x + (R if i % 2 else R * 0.88) * math.cos(i * math.pi / 24)) * E, (y + (R if i % 2 else R * 0.88) * math.sin(i * math.pi / 24)) * E) for i in range(48)], fill="#1E7A4C"); d.ellipse(r(x - 80, y - 80, x + 80, y + 80), outline="#FFFFFF", width=5 * E); d.line([(k[0] * E, k[1] * E) for k in ((x - 38, y + 2), (x - 10, y + 32), (x + 42, y - 32))], fill="#FFFFFF", width=17 * E, joint="curve")
centre("Exemple", 1030, f("Inter-SemiBold.otf", 32), "#8A97AF"); im.resize((L, H), Image.LANCZOS).save(os.path.join(P, "medias", "duplicatum.png"))
im, d = page("#8F2B1F"); centre("ORDONNANCE", 150, f("Inter-Black.otf", 92), "#16315F"); centre("du président", 280, f("DMSerifDisplay-Italic.ttf", 82), "#8F2B1F"); centre("du tribunal", 370, f("DMSerifDisplay-Italic.ttf", 82), "#8F2B1F"); d.line(r(190, 500, L - 190, 500), fill="#B9C3D6", width=3 * E)
for i, w in enumerate((610, 580, 610, 420)): d.rounded_rectangle(r(115, 550 + i * 46, 115 + w, 566 + i * 46), 8 * E, fill="#D5DCE8")
x, y, R = 590, 905, 118; d.ellipse(r(x - R, y - R, x + R, y + R), outline="#C8402F", width=12 * E); d.ellipse(r(x - 86, y - 86, x + 86, y + 86), outline="#C8402F", width=4 * E); d.line(r(x, y - 52, x, y + 52), fill="#C8402F", width=9 * E); d.line(r(x - 52, y - 32, x + 52, y - 32), fill="#C8402F", width=8 * E); d.line(r(x - 34, y + 54, x + 34, y + 54), fill="#C8402F", width=9 * E)
[d.arc(r(x + s * 52 - 24, y - 26, x + s * 52 + 24, y + 22), 0, 180, fill="#C8402F", width=8 * E) for s in (-1, 1)]; centre("Exemple", 1050, f("Inter-SemiBold.otf", 32), "#8A97AF"); im.resize((L, H), Image.LANCZOS).save(os.path.join(P, "medias", "ordonnance.png"))
im = Image.new("RGBA", (760 * E, 220 * E)); d = ImageDraw.Draw(im); d.rounded_rectangle(r(4, 4, 756, 216), 22 * E, fill="#FFC93C"); d.rounded_rectangle(r(18, 18, 742, 202), 14 * E, outline="#16315F", width=6 * E); d.text((380 * E, 108 * E), "PAPIERS", font=f("Inter-Black.otf", 142), fill="#16315F", anchor="mm"); im.resize((760, 220), Image.LANCZOS).save(os.path.join(P, "medias", "etiquette.png"))
