"""020 · l'écran du contrôleur au plan 5 : l'index appuie, le deuxième point s'enregistre et se relie au premier. python3 ecrans.py CONTROLEUR.png DOSSIER"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter
B = Image.open(sys.argv[1]).convert("RGB"); O = sys.argv[2]; os.makedirs(O, exist_ok=True); K = 3; P1, P2 = (150, 470), (307, 423); J = (255, 208, 0); doux = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1.0, max(0.0, u)))
for f in range(60):
    t = f / 24; c = Image.new("RGBA", (B.width * K, B.height * K)); d = ImageDraw.Draw(c); k = lambda p: (p[0] * K, p[1] * K); u = doux((t - 0.90) / 0.42)
    def rond(p, r, coul): d.ellipse([p[0] * K - r * K, p[1] * K - r * K, p[0] * K + r * K, p[1] * K + r * K], fill=coul)
    if u > 0: q = tuple(P1[i] + (P2[i] - P1[i]) * u for i in (0, 1)); d.line([k(P1), k(q)], fill=(20, 24, 30, 170), width=9 * K); d.line([k(P1), k(q)], fill=(*J, 255), width=5 * K)
    rond(P1, 12, (20, 24, 30, 200)); rond(P1, 9, (*J, 255)); r = (t - 0.88) / 0.55
    if 0 < r < 1: R = 16 + 46 * r; d.ellipse([(P2[0] - R) * K, (P2[1] - R) * K, (P2[0] + R) * K, (P2[1] + R) * K], outline=(255, 255, 255, int(230 * (1 - r))), width=int(5 * K * (1 - 0.6 * r)))
    if r > 0: rond(P2, 13, (20, 24, 30, 200)); rond(P2, 10, (*J, 255))
    i = B.convert("RGBA"); i.alpha_composite(c.resize(B.size, Image.LANCZOS)); i.convert("RGB").save(f"{O}/e_{f:04d}.png")
print("écrans prêts", O)
