"""Textures du personnage, du GNSS et de la borne, tirées des avatars Rocketbox (MIT) et des planches du propriétaire."""
import cv2, numpy as np
R = "/home/user/microsoft/microsoft-rocketbox/Assets/Avatars/"; M = "/home/user/Techniques/video-system/marque/"; O = "/tmp/claude-0/s/735348525586/scratchpad/b3d/tex/"; U = "/root/.claude/uploads/3aacd0d5-103f-5497-8ff1-ab9db35bb4bf/"
lum = lambda i: i @ np.float32([0.114, 0.587, 0.299]); flou = lambda m, s: cv2.GaussianBlur(m, (0, 0), s)
from PIL import Image
lire = lambda f: np.asarray(Image.open(f).convert("RGB")).astype(np.float32)[..., ::-1]
def teinter(im, masque, coul, gamma=1.0, base=None):
    """Remplace la couleur en gardant plis et grain : coul (BVR) x (luminance / moyenne)^gamma."""
    l = lum(im); m = l[masque > 0.5].mean() if base is None else base; n = np.float32(coul) * (np.clip(l / m, 0.15, 2.4) ** gamma)[..., None]; k = masque[..., None]; return im * (1 - k) + n * k
b = lire(R + "Adults/Male_Adult_11/Textures/m001_body_color.tga"); H, W = b.shape[:2]; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); u, v = X / W * 700, Y / H * 700; B, G, Rr = b[..., 0], b[..., 1], b[..., 2]
cote = (u < 216) | (u > 487); peau = cote & (v > 405) & (Rr - B > 28) & (Rr > 95); peau = cv2.morphologyEx(peau.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((25, 25))); peau = flou((peau & (cote & (v > 412))).astype(np.float32), 2)
jean = (cote & (v < 326) & (B > Rr + 4)).astype(np.uint8); jean = flou(cv2.morphologyEx(jean, cv2.MORPH_CLOSE, np.ones((31, 31))).astype(np.float32), 1.5); pieds = (((v > 486) & ((u > 158) & (u < 226) | (u > 474) & (u < 542))) | ((v > 604) & (u > 158) & (u < 542))) & (Rr - B > 6) & (peau < 0.4)
pieds &= ~((u > 256) & (u < 446) & (v > 594) & (v < 680)); pieds = flou(cv2.morphologyEx(pieds.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9))).astype(np.float32), 1.5); chemise = flou((((u > 224) & (u < 474) & (v < 602)) | ((u > 262) & (u < 440) & (v > 598) & (v < 674)) | (cote & (v > 304) & (v < 424))).astype(np.float32), 2) * (1 - peau) * (1 - jean)
o = teinter(b, chemise, (222, 204, 206), 0.42); o = teinter(o, peau, (44, 66, 104), 1.15); o = teinter(o, jean, (158, 100, 58), 0.8)
sym = np.minimum(u, 700 - u); pieds = (((sym > 156) & (sym < 226) & (v > 486)) | ((sym > 156) & (sym < 272) & (v > 598))) & (peau < 0.4) & (chemise < 0.3); pieds = flou(pieds.astype(np.float32), 1.5); o = teinter(o, pieds, (58, 60, 62), 0.45)          # ses chaussures de cuir sombre
cv2.imwrite(O + "corps.jpg", np.clip(o, 0, 255), [1, 94])
h = lire(R + "Adults/Male_Adult_12/Textures/m007_head_color.tga"); h = np.clip(h * (1 + 0.42 * np.clip((lum(h) - 34) / 26, 0, 1))[..., None], 0, 255)
q = h.shape[0] / 1000; mb = np.zeros(h.shape[:2], np.uint8); g_ = [(305, 325), (324, 330), (334, 400), (356, 440), (398, 456), (436, 444), (446, 400), (452, 380), (484, 367), (500, 370)]; b_ = [(500, 532), (440, 527), (370, 507), (328, 472), (309, 420)]; bouche = [(452, 401), (500, 394), (548, 401), (545, 424), (528, 438), (500, 434), (472, 438), (455, 424)]          # barbe courte de sa planche : favoris, mâchoire, menton, moustache
sy = lambda L: [(1000 - x, y) for x, y in L][::-1]; cv2.fillPoly(mb, [np.int32(np.float32(g_ + sy(g_) + sy(b_) + b_) * q)], 255); cv2.fillPoly(mb, [np.int32(np.float32(bouche) * q)], 0); rs = np.random.default_rng(5); gr = flou(rs.normal(0, 1, h.shape[:2]).astype(np.float32), 1.3); gr = np.clip(0.5 + 0.9 * gr / gr.std() * 0.35, 0, 1)
mb = flou(mb.astype(np.float32) / 255, 7 * q / 2) * (0.58 + 0.34 * gr); h = h * (1 - mb[..., None]) + np.float32([17, 19, 25]) * mb[..., None]; cv2.imwrite(O + "tete.jpg", np.clip(h, 0, 255).astype(np.uint8), [1, 94])
for s, d in (("Adults/Male_Adult_11/Textures/m001_body_normal.tga", "corps-n.png"), ("Adults/Male_Adult_12/Textures/m007_head_normal.tga", "tete-n.png")): cv2.imwrite(O + d, cv2.resize(lire(R + s), (1024, 1024), interpolation=cv2.INTER_AREA))
# GNSS : le contrôleur redressé, les décalcomanies
g = cv2.imread(M + "gnss/mat-planche.jpg"); r = cv2.imread(M + "gnss/recepteur-planche.jpg")
def redresser(im, q, w, h): return cv2.warpPerspective(im, cv2.getPerspectiveTransform(np.float32(q), np.float32([[0, 0], [w, 0], [w, h], [0, h]])), (w, h), flags=cv2.INTER_AREA)
c = redresser(g, [[848, 702], [1126, 712], [1078, 1222], [812, 1186]], 560, 1040); k = np.zeros(c.shape[:2], np.uint8); k[(c.min(2) > 120) & ((X[:1040, :560] - 280) ** 2 / 252 ** 2 + (Y[:1040, :560] - 520) ** 2 / 492 ** 2 > 1.28)] = 1; c[cv2.dilate(k, np.ones((9, 9))) > 0] = (30, 29, 28); cv2.imwrite(O + "controleur.png", c); cv2.imwrite(O + "panneau.png", redresser(r, [[176, 178], [363, 178], [355, 243], [190, 243]], 560, 200))
l = r[52:92, 196:358]; al = np.clip((250 - l.min(2).astype(np.float32)) / 120, 0, 1); cv2.imwrite(O + "logo-bleu.png", cv2.resize(np.dstack([np.full(l.shape[:2], 150), np.full(l.shape[:2], 62), np.full(l.shape[:2], 22), al * 255]).astype(np.uint8), None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC))
l = cv2.rotate(g[692:818, 184:212], cv2.ROTATE_90_COUNTERCLOCKWISE); al = np.clip((l.min(2).astype(np.float32) - 110) / 110, 0, 1); cv2.imwrite(O + "logo-blanc.png", cv2.resize(np.dstack([np.full(l.shape[:2], 235)] * 3 + [al * 255]).astype(np.uint8), None, fx=6, fy=6, interpolation=cv2.INTER_CUBIC))
# borne : sa face, redressée ; le dessus
p = cv2.imread(M + "borne/borne-terre-rouge.jpg"); f = redresser(p, [[500, 345], [752, 392], [782, 1130], [384, 1010]], 512, 1024); f = np.clip(f.astype(np.float32) * np.float32([0.74, 0.77, 0.80]), 0, 255).astype(np.uint8); cv2.imwrite(O + "borne-face.png", f)
e = f.astype(np.float32); br = ((e[..., 2] - e[..., 0]) > 42).astype(np.uint8); br = cv2.dilate(cv2.morphologyEx(br, cv2.MORPH_OPEN, np.ones((3, 3))), np.ones((21, 21))); br[:, :230] = 0; k = flou(br.astype(np.float32), 5)[..., None]; src = np.concatenate([f[:, :256][:, ::-1], f[:, :256]], 1)[::-1]; cv2.imwrite(O + "borne-net.png", np.clip(f * (1 - k) + src * k, 0, 255).astype(np.uint8))        # sans la brindille
cv2.imwrite(O + "borne-dessus.png", redresser(p, [[545, 300], [745, 292], [815, 335], [700, 372]], 400, 400)); print("textures prêtes", o.shape)
