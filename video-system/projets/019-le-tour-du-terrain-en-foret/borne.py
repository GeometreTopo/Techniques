"""019 · plan « borne » : la borne du propriétaire (marque/borne/) à la place du poteau blanc et rouge que le modèle vidéo avait dessiné.

  python3 projets/019-…/borne.py                    medias/borne-avant.mp4 (plan animé, mât GNSS posé) -> medias/borne.mp4, environ 1 min
  python3 projets/019-…/borne.py essai 0.3,1.0,3.2  quelques instants dans essai-borne.jpg

Méthode, à reprendre pour tout objet exact dans un plan animé : 1. suivre le sol image par image (ECC, repère de l'image fixe) ; 2. reconstruire le fond derrière l'ancien objet avec l'image en cours ;
3. poser l'objet détouré, sa terre et son ombre ; 4. filmer : gros plan, la pointe se pose sur le fer, la caméra recule. Coordonnées en pixels de medias/ia-borne.jpg (1080 x 1920)."""
import cv2, numpy as np, multiprocessing as mp, os, subprocess, sys

ICI = os.path.dirname(os.path.abspath(__file__)) + "/"; MARQUE = ICI + "../../marque/"; W, H = 1080, 1920; IPS, N = 30, 124; Y, X = np.mgrid[0:H, 0:W].astype(np.float32); cv2.setNumThreads(1)
E, ROD = 0.35, (751.0, 1494.0)                                         # échelle de la borne, sommet du fer
Q, X0, Y0, LR, HR = 2.0, 560, 1320, 430, 550                           # la pièce posée est calculée en double définition : coin et taille
ZG, OG = 1.85, (690.0, 480.0)                                          # gros plan : agrandissement, place du fer à l'écran
POSE, BIP, RECUL = 0.46, 0.70, (1.30, 2.30)                            # pointe posée, mesure, recul de la caméra (s)
doux = lambda x: (lambda u: u * u * (3 - 2 * u))(np.clip(x, 0, 1)); flou = lambda m, s: cv2.GaussianBlur(m, (0, 0), s)


def lire(f):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout; return np.frombuffer(b, np.uint8).reshape(-1, H, W, 3)


def suivre(T):
    """Mouvement du poteau (affine, image fixe -> image k) et décalage du mât juste au-dessus."""
    gris = lambda i: flou(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY), 2); pt = lambda i: cv2.resize(i, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA); fixe = gris(cv2.imread(ICI + "medias/ia-borne.jpg")); D = np.diag([2.0, 2.0, 1.0])
    m = np.zeros((H, W), np.uint8); m[1385:1830, 640:910] = 255; A = np.eye(2, 3, dtype=np.float32); C = np.float64([[662, 1400, 1], [884, 1400, 1], [760, 1800, 1]]); P = []
    for im in T:                                                        # toujours comparé à l'image fixe : pas de dérive
        _, A = cv2.findTransformECC(pt(fixe), pt(gris(im)), A, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-5), pt(m), 5); P.append((C @ (D @ np.vstack([A, [0, 0, 1]]) @ np.linalg.inv(D))[:2].T).ravel())
    n = 4; w = np.exp(-0.5 * (np.arange(-n, n + 1) / 1.8) ** 2); w /= w.sum(); lisse = lambda v, mode, **k: np.convolve(np.pad(v, n, mode=mode, **k), w, "valid"); P = np.array(P)
    M = np.stack([(np.linalg.inv(C) @ q.reshape(3, 2)).T for q in np.stack([lisse(P[:, i], "reflect", reflect_type="odd") for i in range(6)], 1)]); ref = fixe[1250:1372, 718:784].astype(np.float32); d = []
    for im, a in zip(T, M):
        c = cv2.matchTemplate(cv2.warpAffine(gris(im), a.astype(np.float32), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)[1250:1372, 694:808].astype(np.float32), ref, cv2.TM_CCOEFF_NORMED)[0]; d.append(int(c.argmax()) - 24.0)
    return M, lisse(np.array(d), "edge")


def borne():
    """La borne et sa terre (image d'origine) et son masque, dans le même repère."""
    r = cv2.imread(MARQUE + "borne/borne.png", cv2.IMREAD_UNCHANGED); im = cv2.imread(MARQUE + "borne/borne-terre-rouge.jpg").astype(np.float32); m = np.zeros(im.shape[:2], np.float32); m[255:255 + r.shape[0], 350:350 + r.shape[1]] = r[..., 3] / 255; return im, m


def fond(im):
    """L'ancien poteau (662-884 x 1395-1806) effacé : le sol de droite est recopié (sans miroir), l'arrière-plan reste flou."""
    o = im.copy(); v = np.linspace(0, 1, 56)[None, :, None]; o[1230:1356, 723:779] = o[1230:1356, 706:722].mean(1, keepdims=True) * (1 - v) + o[1230:1356, 780:796].mean(1, keepdims=True) * v      # le mât
    g, d, h, b = 616, 892, 1350, 1838; n = d - g; F = 44                                 # F : fondu de raccord
    dr = im[h:b, d:1080]; L = dr.shape[1]; pas = L - F; out = np.zeros((b - h, n + F, 3), np.float32); poids = np.zeros((1, n + F, 1), np.float32); fin = n + F; i = 0
    while fin > 0:
        deb = fin - L; r = np.minimum(np.clip((np.arange(L) + 1) / F, 0, 1), np.clip((L - np.arange(L)) / F, 0, 1))[None, :, None].astype(np.float32); m = np.roll(dr, 0 if i == 0 else 17 * i, 0); x0 = max(0, deb); out[:, x0:fin] += (m * r)[:, x0 - deb:]; poids[:, x0:fin] += r[:, x0 - deb:]; fin -= pas; i += 1
    out /= np.maximum(poids, 1e-3); q = np.clip((np.arange(n + F) - n) / F, 0, 1)[None, :, None]; out[:, n:] = out[:, n:] * (1 - q[:, n:]) + im[h:b, d:d + F] * q[:, n:]
    ga = im[h:b, g - 8:g + 10].mean(1, keepdims=True); ga = flou(np.repeat(ga, 3, 1), 6)[:, 1:2]; y = np.clip((np.arange(h, b) - 1545) / 40, 0, 1)[:, None, None]; mi = im[h:b, g - 62:g][:, ::-1]; mi = np.concatenate([mi, mi[:, ::-1]] * 4, 1)[:, :n + F]      # bord gauche : feuilles en miroir au sol, teinte moyenne plus haut
    ga = ga * (1 - y) + mi * y; u = np.clip((np.arange(n + F) - 38) / 70, 0, 1)[None, :, None]; u = u * u * (3 - 2 * u); out = ga * (1 - u) + out * u; o[h:b, g:d + F] = out
    bas = np.clip((Y - 1535) / 50, 0, 1)[..., None]; o = o * bas + (0.10 * o + 0.90 * flou(o, 20)) * (1 - bas); gx = np.where(Y < 1735, g + 4, np.minimum(g + 4 + (Y - 1735) * 2.6, 655)); la = np.where(Y < 1735, 32, 14)
    a = np.clip((X - gx) / la, 0, 1) * np.clip((d + F - 14 - X) / 26, 0, 1) * np.clip((Y - 1322) / 56, 0, 1) * np.clip((b - 8 - Y) / 14, 0, 1); a = a * a * (3 - 2 * a); return o, a[..., None]


def fixes():
    """Terre rouge et borne, en double définition (elles ne changent pas d'une image à l'autre)."""
    w, h = int(LR * Q), int(HR * Q); b, m = borne(); e = E * Q; ox, oy = (ROD[0] - X0) * Q - 658 * e, (ROD[1] - Y0) * Q - 272 * e; B = np.float32([[e, 0, ox], [0, e, oy]]); Yy, Xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t, bm = (cv2.warpAffine(flou(i, 0.5), B, (w, h), flags=cv2.INTER_AREA, borderMode=d) for i, d in ((b, cv2.BORDER_REFLECT), (m, cv2.BORDER_CONSTANT)))
    gr = flou(np.random.default_rng(3).standard_normal((h, w)).astype(np.float32), 9); gr /= gr.std(); g2 = flou(np.random.default_rng(5).standard_normal((h, w)).astype(np.float32), 5); g2 /= g2.std(); d = ((Xx - (ox + 655 * e)) / (162 * Q)) ** 2 + ((Yy - (oy + 1080 * e)) / (76 * Q)) ** 2
    an = np.clip((1.0 - d + 0.12 * gr) / 0.46, 0, 1) * np.clip((Xx - (653 - X0) * Q + 3.5 * Q * g2) / (14 * Q), 0, 1) * np.clip((Yy - (oy + 850 * e)) / (30 * Q), 0, 1)
    om = flou(cv2.warpAffine(bm, np.float32([[1, 0, 12 * Q], [0, 1, 7 * Q]]), (w, h)), 7 * Q) * np.clip((Yy - (oy + 880 * e)) / (60 * Q), 0, 1); hv = np.clip((Yy - (ROD[1] - Y0) * Q) / (330 * Q), 0, 1)[..., None]
    return t * np.float32([0.76, 0.78, 0.82]), an[..., None], om[..., None], t * np.float32([0.88, 0.875, 0.865]) * (1.03 - 0.13 * hv), bm[..., None]


def piece(im, Mk, fx):
    """La pièce à poser, avec le fond reconstruit à partir de l'image en cours (mêmes teintes, même mouvement)."""
    st = cv2.warpAffine(im, Mk.astype(np.float32), (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT).astype(np.float32); f, zf = fond(st); w, h = int(LR * Q), int(HR * Q); A = np.float32([[1 / Q, 0, X0], [0, 1 / Q, Y0]])
    r = lambda i: cv2.warpAffine(i, A, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); f, zf = r(f), r(zf[..., 0]); t, an, om, bi, bm = fx; o = f * (1 - an) + t * an; o = o * (1 - 0.40 * om); o = o * (1 - bm) + bi * bm; return o, np.maximum(np.maximum(zf, an[..., 0]), bm[..., 0])


def litiere(frame):
    """Premier plan flou sous le bord de l'image : la litière de feuilles de sa scène, aux couleurs du plan."""
    l = cv2.imread(MARQUE + "personnages/homme-casquette/de-dos-borne.jpg")[1165:1312, 655:1060]; l = cv2.resize(l, (1240, 450), interpolation=cv2.INTER_CUBIC).astype(np.float32); ref = frame[1700:1915].reshape(-1, 3).astype(np.float32); q = l.reshape(-1, 3)
    l = (l - q.mean(0)) / q.std(0) * ref.std(0) * 0.85 + ref.mean(0) * 0.94; a, b = flou(l, 4), flou(l, 13); u = np.clip(np.arange(450) / 330, 0, 1)[:, None, None]; return np.clip(a * (1 - u) + b * u, 0, 255).astype(np.float32)


def cadre(t, M0, M):
    """Caméra : point du plan animé -> écran (agrandissement u, décalage v)."""
    u0 = ZG / np.sqrt(abs(np.linalg.det(M0[:, :2]))); u0g = u0 * (1 + 0.045 * np.clip(t / RECUL[1], 0, 1)); v0 = np.float64(OG) - u0g * (M0 @ [*ROD, 1]); s = doux((t - RECUL[0]) / (RECUL[1] - RECUL[0])); u = np.exp(np.log(u0g) * (1 - s)); k = (u - 1) / (u0g - 1); return u, v0 * k


PIECE = {}


def garder(k, v):
    if len(PIECE) > 3: PIECE.clear()
    PIECE[k] = v; return v


def une(t, D):
    T, M, axe, fx, lit = D; tau = 0 if t < 1.7 else min(len(T) - 1, max(0.0, (t - 1.7) ** 2 / 1.4 if t < 2.4 else t - 2.05) * IPS); k = int(round(tau)); Mk = M[k]; u, v = cadre(t, M[0], Mk); U = np.float64([[u, 0, v[0]], [0, u, v[1]]])
    pc, pa = PIECE.get(k) or garder(k, piece(T[k], Mk, fx)); im = cv2.warpAffine(T[k], U, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); bord = u * 1920 + v[1]
    if bord < H + 60 * u:                                               # le gros plan descend plus bas que l'image : premier plan flou
        L = np.float64([[u, 0, u * -70 + v[0]], [0, u, u * 1846 + v[1]]]); l = cv2.warpAffine(lit, L, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); a = np.clip((np.arange(H) - (u * 1852 + v[1])) / (58 * u), 0, 1)[:, None, None]; a = a * a * (3 - 2 * a); im = im * (1 - a) + l * a
    V = U @ np.vstack([Mk, [0, 0, 1]]); G = V @ np.float64([[1 / Q, 0, X0], [0, 1 / Q, Y0], [0, 0, 1]]); mou = 0.75 * np.clip((1.9 - u) / 0.9, 0, 1); fl = cv2.INTER_AREA if u < 1.6 else cv2.INTER_LINEAR
    o, a = pc, pa
    if u < 1.55: o, a = flou(pc, 0.55 * Q / u * 0.8), flou(pa, 0.55 * Q / u * 0.8)
    o, a = cv2.warpAffine(o, G, (W, H), flags=cv2.INTER_LINEAR), cv2.warpAffine(a, G, (W, H), flags=cv2.INTER_LINEAR)
    if mou > 0.2: o, a = flou(o, mou), flou(a, mou)
    im = im * (1 - a[..., None]) + o * a[..., None]; ech = np.sqrt(abs(np.linalg.det(V[:, :2]))); p1, p2 = V @ [np.polyval(np.polyfit([330, 1405], [737.5, 750], 1), 1250) + axe[k], 1250, 1], V @ [*ROD, 1]
    d = 118 * (1 - np.clip(t / POSE, 0, 1)) ** 2.1 if t < POSE else 0.0; q = (p1[0] - p2[0]) / (p1[1] - p2[1]); fin = p2[1] - d + 2 * ech; hx = lambda y: p2[0] + q * (y - p2[1]); demi, pte = 18.0 * ech, 46 * ech; y0 = (V @ [738, 1150, 1])[1]
    b0, b1 = int(max(0, y0)), int(min(H, fin + 2)); Yb, Xb = Y[b0:b1], X[b0:b1]; ax = p2[0] + q * (Yb - p2[1]); l = np.where(Yb > fin - pte, demi * np.clip((fin - Yb) / pte, 0, 1) ** 0.75 * 0.86 + 1.4 * ech, demi); w = (Xb - ax) / np.maximum(l, 0.5)
    am = np.clip((1 - abs(w)) * l + 0.5, 0, 1) * np.clip((Yb - y0) / (24 * ech), 0, 1); vol = 0.30 + 0.70 * np.exp(-((w + 0.38) / 0.30) ** 2) + 0.22 * np.exp(-((w - 0.72) / 0.16) ** 2); c = np.float32([66, 62, 60]) * vol[..., None] * 0.94 + 9
    ac = np.float32([158, 157, 156]) * (0.26 + 0.74 * np.exp(-((w + 0.3) / 0.42) ** 2))[..., None]; z = np.clip((Yb - (fin - pte)) / (1.5 * ech), 0, 1)[..., None]; bg = np.exp(-((Yb - (fin - pte - 5 * ech)) / (5 * ech)) ** 8)[..., None]; c = c * (1 - bg) + c * 1.75 * bg; c = c * (1 - z) + ac * z
    im[b0:b1] = im[b0:b1] * (1 - am[..., None]) + c * am[..., None]
    for j in range(2):                                                  # la mesure : deux ondes bleues partent du fer
        e = (t - BIP - 0.16 * j) / 0.75
        if 0 < e < 1:
            r = (16 + 175 * (1 - (1 - e) ** 2.4)) * ech / 1.85; c0 = V @ [ROD[0], ROD[1] + 6, 1]; dd = np.sqrt((X - c0[0]) ** 2 + ((Y - c0[1]) / 0.40) ** 2); an = np.clip(1 - abs(dd - r) / (5.5 * ech / 1.85), 0, 1) * (1 - e) ** 1.1; im = im * (1 - an[..., None]) + np.float32([255, 214, 150]) * an[..., None]
    return im


def image(a):
    t, D = a; n = 9 if RECUL[0] + 0.12 < t < RECUL[1] - 0.12 else 1; return np.clip(sum(une(t + (j / n - 0.45) / IPS * (n > 1) * 0.6, D) for j in range(n)) / n, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    T = lire(ICI + "medias/borne-avant.mp4")[:80]; D = (T, *suivre(T), fixes(), litiere(T[0]))
    if len(sys.argv) > 2:
        cv2.imwrite(ICI + "essai-borne.jpg", np.concatenate([cv2.resize(image((float(t), D)), (540, 960), interpolation=cv2.INTER_AREA) for t in sys.argv[2].split(",")], 1), [1, 90]); sys.exit()
    f = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(IPS), "-i", "-", "-an", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", ICI + "medias/borne.mp4"], stdin=subprocess.PIPE)
    def tache(k): return image((k / IPS, D))
    with mp.get_context("fork").Pool(4) as p:
        for im in p.imap(tache, range(N), chunksize=2): f.stdin.write(im.tobytes())
    f.stdin.close(); f.wait()
