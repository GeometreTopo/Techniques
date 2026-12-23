import sys, numpy as np, skia
sys.path.insert(0, "/home/user/Techniques/video-system/moteur"); import lettres as L
def masque(lignes, sortie, nx=900, ny=1600):
    """lignes : [(texte, largeur en fraction, y du bas en fraction, étirement)] -> relief 0..1 sur la grille du sol"""
    s = skia.Surface(nx, ny); c = s.getCanvas(); c.clear(skia.ColorBLACK); p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
    for t, lg, y, et in lignes:
        m, h = L.ajuste(t, lg * nx); x = (nx - lg * nx) / 2
        for _, q, lx, _ in m.lettres: r = skia.Path(q); r.transform(skia.Matrix().setScale(h, h * et).postTranslate(x + lx * h, y * ny)); c.drawPath(r, p)
    A = s.makeImageSnapshot().toarray()[..., 0].astype(np.float32) / 255; np.save(sortie, A); return A
if __name__ == "__main__":
    E = 9 / 13; Y = lambda y: 0.5 + (y - 0.5) * E      # le cadre montre 9 m sur les 13 du terrain
    A = masque([("PIÈGE", 0.86 * E, Y(0.60), 1.55)], sys.argv[1] + "/m_piege.npy", 1170, 2080)
    m, h = L.ajuste("PIÈGE", 0.86 * E * 1170); x0 = (1170 - 0.86 * E * 1170) / 2; b = [0] + [int(x0 + (m.lettres[i][2] + m.lettres[i - 1][2] + m.lettres[i - 1][3]) / 2 * h) for i in range(1, 5)] + [1170]
    np.save(sys.argv[1] + "/m_lettres.npy", np.stack([np.where((np.arange(1170) >= b[i]) & (np.arange(1170) < b[i + 1]), A, 0) for i in range(5)]).astype(np.float32))
    f = lambda t: 0 if t <= 0 else 1 if t >= 1 else t * t * (1.25 - 0.25 * t)       # chute qui accélère
    open(sys.argv[1] + "/temps.csv", "w").write("\n".join(",".join(f"{f((n + 1 - 2 * j) / 5):.4f}" for j in range(5)) for n in range(13)))
    masque([("GÉOMÈTRE", 0.88 * E, Y(0.275), 1.5), ("TOPO", 0.88 * E, Y(0.53), 1.0)], sys.argv[1] + "/m_nom.npy", 1170, 2080)
