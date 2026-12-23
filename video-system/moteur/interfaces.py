"""Éléments animés v2 : personnages, icônes, interfaces (conversation, alerte, commentaire, bouton), infographie
(barres, checklist), objets de la ville (épingle, panneau), et planification des bruitages.

Catalogue « 1000 idées » : 887 chat qui raconte, 901 clavier qui tape, 911 pop-up d'alerte, 986 CTA en bouton animé,
991 écran de fin avec checklist, 35 plan avec punaises. Catalogue « 10 000 effets » : 5651 icône animée,
7944/7952 curseur et clic, 7992 graphique en barres, 8040 pin de carte, 5681 coche animée.
"""
import math
import skia
from outils import clamp, ease_out, ease_in_out, overshoot, lerp, couleur, segments, mise_en_lignes, boite, dessine_texte, mesure_texte
from dessins import police, dessine_icone, dessine_personne, dessine_curseur, _etoile, rogne
from monde import centre

W, H = 1080, 1920


def rebond(t):
    t = clamp(t)
    if t < 1 / 2.75: return 7.5625 * t * t
    if t < 2 / 2.75: t -= 1.5 / 2.75; return 7.5625 * t * t + 0.75
    if t < 2.5 / 2.75: t -= 2.25 / 2.75; return 7.5625 * t * t + 0.9375
    t -= 2.625 / 2.75; return 7.5625 * t * t + 0.984375


def texte_gauche(c, texte, x, y, taille, coul, graisse="SemiBold", maxw=500, interligne=1.22, alpha=1.0):
    """Texte aligné à gauche, première ligne de base en y. Renvoie la hauteur occupée."""
    f = police(taille, graisse); lignes = mise_en_lignes(segments(texte), f, maxw); esp = f.measureText(" ")
    p = skia.Paint(AntiAlias=True, Color=coul); p.setAlphaf(alpha)
    for li, l in enumerate(lignes):
        px = x
        for mot, acc, w in l:
            c.drawString(mot, px, y + li * taille * interligne, f, p); px += w + esp
    return len(lignes) * taille * interligne


def largeur_lignes(texte, taille, graisse, maxw):
    f = police(taille, graisse); lignes = mise_en_lignes(segments(texte), f, maxw); esp = f.measureText(" ")
    return max((sum(w for _, _, w in l) + esp * (len(l) - 1)) for l in lignes) if lignes else 0, len(lignes)


class Interfaces:
    """Mixin de la classe Video (rendu.py)."""

    # ------------------------------------------------------------ objets plantés dans la ville
    def point_monde(self, ref):
        if isinstance(ref, str): return self.monde.lieu(ref)["centre"]
        return centre(self.monde.parcelle(ref))

    def extras_monde(self, sc, t):
        ex = []
        for el in sc.get("elements", []):
            if el.get("type") != "panneau": continue
            t0 = self.instant(sc, el.get("debut"), 0.3)
            if t < t0: continue
            x, y = self.point_monde(el["parcelle"]) if "parcelle" in el else self.point_monde(el["lieu"]) if "lieu" in el else (el["x"], el["y"])
            dx, dy = el.get("position", [0, 0])
            ex.append((x + dx, y + dy, lambda c, P, el=el, k=t - t0, x=x + dx, y=y + dy: self.panneau(c, P, el, k, x, y)))
        return ex

    def panneau(self, c, P, el, k, x, y):
        """Panneau planté (« TERRAIN À VENDRE ») : poteaux et planche face caméra, il pousse du sol."""
        z = P.z; X, Y = P.p(x, y, 0); s = overshoot(k / 0.55)
        if s <= 0.01: return
        lignes = el.get("texte", "À VENDRE").split("\n")
        fs = max(11.0, 25 * z); f = police(fs, "Black")
        tw = max(f.measureText(l) for l in lignes); w = tw + fs * 1.3; h = fs * 1.22 * len(lignes) + fs * 0.7
        hp = 62 * z
        c.save(); c.translate(X, Y); c.scale(s, s)
        c.drawOval(skia.Rect.MakeXYWH(-w * 0.45, -fs * 0.3, w * 0.9, fs * 0.6), skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 60)))
        pot = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(2.0, fs * 0.22), Color=couleur("#6B4A2A"))
        c.drawLine(-w * 0.3, 0, -w * 0.3, -hp, pot); c.drawLine(w * 0.3, 0, w * 0.3, -hp, pot)
        r = skia.Rect.MakeXYWH(-w / 2, -hp - h, w, h)
        c.drawRRect(skia.RRect.MakeRectXY(r.makeOffset(0, fs * 0.15), fs * 0.25, fs * 0.25), skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 70)))
        c.drawRRect(skia.RRect.MakeRectXY(r, fs * 0.25, fs * 0.25), skia.Paint(AntiAlias=True, Color=self.C["blanc"]))
        c.drawRRect(skia.RRect.MakeRectXY(r, fs * 0.25, fs * 0.25), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style,
                    StrokeWidth=max(1.5, fs * 0.14), Color=self.C[el.get("couleur", "rouge")]))
        for i, l in enumerate(lignes):
            c.drawString(l, -f.measureText(l) / 2, -hp - h + fs * 0.35 + fs * 1.22 * (i + 0.82), f,
                         skia.Paint(AntiAlias=True, Color=self.C[el.get("couleur", "rouge")]))
        c.restore()

    def el_epingle(self, c, sc, el, k, a, P):
        """Épingle de carte qui tombe sur un lieu (idée n°35), numérotée ; se coche en vert sur un mot."""
        e2 = dict(el); e2.setdefault("decalage", [0, 0])
        x, y = self.position(e2, P); r = el.get("taille", 44)
        yy = y - (1 - rebond(k / 0.7)) * 320
        tc = self.instant(sc, el.get("coche"), None); t_sc = self._t
        coche = tc is not None and t_sc >= tc
        col = self.C["vert"] if coche else self.C[el.get("couleur", "accent")]
        pt = skia.Paint(); pt.setAlphaf(a * clamp(k / 0.15)); c.saveLayer(None, pt)
        c.drawOval(skia.Rect.MakeXYWH(x - r * 0.6, y - r * 0.18, r * 1.2, r * 0.36), skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 90)))
        goutte = skia.Path(); goutte.moveTo(x, yy)
        goutte.cubicTo(x - r * 0.9, yy - r * 0.95, x - r * 0.95, yy - r * 2.1, x, yy - r * 2.1)
        goutte.cubicTo(x + r * 0.95, yy - r * 2.1, x + r * 0.9, yy - r * 0.95, x, yy)
        c.drawPath(goutte, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 80), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 6)))
        c.drawPath(goutte, skia.Paint(AntiAlias=True, Color=col))
        cx, cy = x, yy - r * 1.35
        c.drawCircle(cx, cy, r * 0.58, skia.Paint(AntiAlias=True, Color=self.C["blanc"]))
        if coche:
            kc = ease_out((t_sc - tc) / 0.35)
            p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=r * 0.16, StrokeCap=skia.Paint.kRound_Cap,
                           StrokeJoin=skia.Paint.kRound_Join, Color=self.C["vert"])
            rogne(p, kc)
            pa = skia.Path(); pa.moveTo(cx - r * 0.3, cy); pa.lineTo(cx - r * 0.08, cy + r * 0.22); pa.lineTo(cx + r * 0.32, cy - r * 0.22)
            c.drawPath(pa, p)
        elif el.get("numero") is not None:
            f = police(r * 0.8); n = str(el["numero"])
            c.drawString(n, cx - f.measureText(n) / 2, cy + r * 0.29, f, skia.Paint(AntiAlias=True, Color=self.C["fond"]))
        elif el.get("icone"):
            dessine_icone(c, el["icone"], cx, cy, r * 0.85, self.C["fond"], epaisseur=10)
        if el.get("texte") and k > 0.4:
            ka = ease_out((k - 0.4) / 0.35); f = police(el.get("taille_texte", 30), "ExtraBold"); tw = f.measureText(el["texte"])
            cote = el.get("cote", 1); bx = cx + cote * (r * 0.9) + (0 if cote > 0 else -tw - 36)
            pt2 = skia.Paint(); pt2.setAlphaf(ka); c.saveLayer(None, pt2)
            boite(c, (bx, cy - 26, tw + 36, 52), self.C["fond"], rayon=26, ombre=True, contour=col)
            c.drawString(el["texte"], bx + 18, cy + 11, f, skia.Paint(AntiAlias=True, Color=self.C["blanc"]))
            c.restore()
        c.restore()

    # ------------------------------------------------------------ icône et personnage
    def el_icone(self, c, sc, el, k, a, P):
        x, y = self.position(el, P, (W / 2, 800)); taille = el.get("taille", 170)
        s = overshoot(k / 0.45) if el.get("anim", "pop") == "pop" else 1.0
        pt = skia.Paint(); pt.setAlphaf(a * clamp(k / 0.2)); c.saveLayer(None, pt)
        c.translate(x, y); c.scale(s, s)
        if el.get("fond", "blanc"):
            if el.get("pulse", True):
                pr = (k % 1.6) / 1.6
                c.drawCircle(0, 0, taille * (0.62 + 0.35 * pr), skia.Paint(AntiAlias=True, Color=couleur(self.pal[el.get("anneau", "accent")], 110 * (1 - pr))))
            c.drawCircle(0, 6, taille * 0.62, skia.Paint(AntiAlias=True, Color=skia.Color(0, 0, 0, 70),
                                                        MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 10)))
            c.drawCircle(0, 0, taille * 0.62, skia.Paint(AntiAlias=True, Color=self.C[el.get("fond", "blanc")]))
        dessine_icone(c, el["nom"], 0, 0, taille * 0.74, self.C[el.get("couleur", "fond")], k=clamp(k / el.get("duree_trace", 0.8)),
                      coul_plein=self.C[el.get("plein", "accent")], epaisseur=el.get("epaisseur", 7.5))
        if el.get("legende"):
            dessine_texte(c, el["legende"], 0, taille * 0.62 + 58, el.get("taille_legende", 40), self.C["blanc"], self.C["accent"], "ExtraBold",
                          maxw=420, alpha=clamp((k - 0.3) / 0.3))
        c.restore()

    def el_personne(self, c, sc, el, k, a, P):
        """Personnage vectoriel (pieds en x, y) : rôle, émotion, geste, bulle de parole, prénom de rôle sous les pieds."""
        e2 = dict(el); e2.setdefault("decalage", [0, 40])
        x, y = self.position(e2, P, (W / 2, 1330)); taille = el.get("taille", 520); t_sc = self._t
        anim = el.get("anim", "pop")
        if anim == "pop":
            s = overshoot(k / 0.5); c.translate(x, y); c.scale(s, s); c.translate(-x, -y)
        elif anim in ("gauche", "droite"):
            c.translate((1 - ease_out(k / 0.6)) * (-760 if anim == "gauche" else 760), 0)
        elif anim == "monte":
            c.translate(0, (1 - ease_out(k / 0.55)) * 420)
        tg = self.instant(sc, el.get("geste_debut"), None)
        kg = ease_in_out((t_sc - tg) / 0.4) if tg is not None else ease_in_out((k - 0.25) / 0.45)
        geste = el.get("geste", "repos")
        if el.get("geste_apres"):          # changement de geste : les mains reviennent au repos, puis le nouveau geste
            tsw = self.instant(sc, el["geste_apres"].get("debut"), None)
            if tsw is not None and t_sc >= tsw:
                if t_sc < tsw + 0.3: kg *= 1 - ease_in_out((t_sc - tsw) / 0.3)
                else: geste = el["geste_apres"].get("geste", "repos"); kg = ease_in_out((t_sc - tsw - 0.3) / 0.4)
        emo = el.get("emotion", "neutre")
        if el.get("emotion_apres"):
            te = self.instant(sc, el["emotion_apres"].get("debut"), None)
            if te is not None and t_sc >= te: emo = el["emotion_apres"]["emotion"]
        graine = (sum(map(ord, el.get("role", ""))) % 7) * 0.37 + el.get("graine", 0)
        dessine_personne(c, x, y, taille, el.get("role", "acheteur"), emo, geste, t=self._T + graine, kg=kg,
                         miroir=el.get("miroir", False), alpha=a * clamp(k / 0.18), graine=graine)
        if el.get("nom"):
            f = police(el.get("taille_nom", 30), "ExtraBold"); tw = f.measureText(el["nom"])
            fond, txt, _ = self.styles(el.get("style_nom", "clair"))
            boite(c, (x - tw / 2 - 20, y + 14, tw + 40, 50), fond, rayon=25, ombre=True)
            c.drawString(el["nom"], x - tw / 2, y + 50, f, skia.Paint(AntiAlias=True, Color=txt))
        if el.get("bulle"):
            tb = self.instant(sc, el.get("bulle_debut"), self.instant(sc, el.get("debut"), 0) + 0.5)
            tf = self.instant(sc, el.get("bulle_fin"), None)
            ab = a * (1 - ease_in_out((t_sc - tf) / 0.25)) if tf is not None and t_sc > tf else a
            if t_sc >= tb and ab > 0.01: self.bulle(c, el, x, y - taille * 1.02, t_sc - tb, ab)

    def bulle(self, c, el, x, y, k, a):
        """Bulle de parole au-dessus d'un personnage."""
        texte = el["bulle"]; taille = el.get("taille_bulle", 38)
        lw, n = largeur_lignes(texte, taille, "ExtraBold", 440)
        w, h = lw + 56, n * taille * 1.2 + 40
        cote = -1 if el.get("miroir") else 1
        bx = min(max(x + cote * 30 - (0 if cote > 0 else w), 40), W - 40 - w); by = y - h - 30
        s = overshoot(k / 0.4)
        c.save(); ox, oy = (x, y); c.translate(ox, oy); c.scale(s, s); c.translate(-ox, -oy)
        pt = skia.Paint(); pt.setAlphaf(a * clamp(k / 0.15)); c.saveLayer(None, pt)
        coul = self.C[el.get("couleur_bulle", "blanc")]
        queue = skia.Path(); queue.moveTo(x + cote * 10, by + h - 2); queue.lineTo(x + cote * 60, by + h - 2); queue.lineTo(x + cote * 4, y - 6); queue.close()
        boite(c, (bx, by, w, h), coul, rayon=28)
        c.drawPath(queue, skia.Paint(AntiAlias=True, Color=coul))
        dessine_texte(c, texte, bx + w / 2, by + 20 + taille * 0.88, taille, self.C["fond"], self.C["rouge"], "ExtraBold", maxw=440, ombre=False)
        c.restore(); c.restore()

    # ------------------------------------------------------------ interfaces
    def el_chat(self, c, sc, el, k, a, P):
        """Conversation de messagerie (idée n°887) : en-tête, bulles qui arrivent sur les mots, indicateur de frappe."""
        x, y = el.get("x", W / 2), el.get("y", 640); w = el.get("largeur", 800); hcorps = el.get("hauteur", 560); t_sc = self._t
        c.translate(0, (1 - ease_out(k / 0.5)) * 140)
        pt = skia.Paint(); pt.setAlphaf(a * clamp(k / 0.25)); c.saveLayer(None, pt)
        x0 = x - w / 2
        boite(c, (x0, y, w, 120 + hcorps), self.C["blanc"], rayon=38)
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y, w, 120 + hcorps), 38, 38), True)
        c.drawRect(skia.Rect.MakeXYWH(x0, y, w, 120), skia.Paint(Color=self.C["fond2"]))
        c.drawRect(skia.Rect.MakeXYWH(x0, y + 120, w, hcorps), skia.Paint(Color=couleur("#EEF2F8")))
        c.restore()
        c.drawCircle(x0 + 74, y + 60, 38, skia.Paint(AntiAlias=True, Color=couleur(el.get("couleur_avatar", "#C8463C"))))
        dessine_icone(c, "personne", x0 + 74, y + 64, 52, self.C["blanc"], coul_plein=self.C["blanc"], epaisseur=8)
        c.drawString(el.get("titre", "Vendeur"), x0 + 132, y + 56, police(40, "ExtraBold"), skia.Paint(AntiAlias=True, Color=self.C["blanc"]))
        c.drawCircle(x0 + 142, y + 84, 8, skia.Paint(AntiAlias=True, Color=self.C["vert"]))
        c.drawString(el.get("statut", "en ligne"), x0 + 158, y + 94, police(26, "SemiBold"), skia.Paint(AntiAlias=True, Color=couleur("#FFFFFF", 200)))
        yy = y + 150; taille = el.get("taille", 38)
        for j, m in enumerate(el.get("messages", [])):
            tm = self.instant(sc, m.get("debut"), self.instant(sc, el.get("debut"), 0) + 0.7 + 1.1 * j)
            moi = m.get("de", "eux") == "moi"
            if t_sc < tm:
                if not moi and t_sc > tm - 0.7:      # « … est en train d'écrire »
                    bx = x0 + 34; boite(c, (bx, yy, 128, 70), self.C["blanc"], rayon=35, ombre=False)
                    for d in range(3):
                        ph = math.sin(t_sc * 9 - d * 0.8) * 0.5 + 0.5
                        c.drawCircle(bx + 34 + d * 30, yy + 35 - ph * 8, 9, skia.Paint(AntiAlias=True, Color=couleur("#8C96AA")))
                break
            km = t_sc - tm; lw, n = largeur_lignes(m["texte"], taille, "SemiBold", w * 0.66)
            bw, bh = lw + 56, n * taille * 1.22 + 40
            bx = x0 + w - 34 - bw if moi else x0 + 34
            s = overshoot(km / 0.35); ox = bx + (bw if moi else 0)
            c.save(); c.translate(ox, yy + bh); c.scale(s, s); c.translate(-ox, -(yy + bh))
            boite(c, (bx, yy, bw, bh), couleur("#D7F5DF") if moi else self.C["blanc"], rayon=30, ombre=False)
            if m.get("alerte"): c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(bx, yy, bw, bh), 30, 30),
                                            skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5, Color=self.C["rouge"]))
            texte_gauche(c, m["texte"], bx + 28, yy + 20 + taille * 0.86, taille, self.C["fond"], "SemiBold", maxw=w * 0.66)
            c.restore()
            yy += bh + 22
        c.restore()

    def el_alerte(self, c, sc, el, k, a, P):
        """Fenêtre d'alerte (idée n°911) : bandeau rouge, icône qui se trace, secousse à l'ouverture, bouton."""
        x, y = el.get("x", W / 2), el.get("y", 700); w = el.get("largeur", 860); t_sc = self._t
        taille = el.get("taille", 46); lw, n = largeur_lignes(el.get("texte", ""), taille, "Bold", w - 110)
        hc = 140 + n * taille * 1.2 + (150 if el.get("bouton") else 50)
        s = overshoot(k / 0.4); sec = math.sin(k * 40) * 2.2 * (1 - clamp(k / 0.5))
        c.translate(x, y + hc / 2); c.rotate(sec); c.scale(s, s); c.translate(-x, -(y + hc / 2))
        pt = skia.Paint(); pt.setAlphaf(a * clamp(k / 0.15)); c.saveLayer(None, pt)
        x0 = x - w / 2
        boite(c, (x0, y, w, hc), self.C["blanc"], rayon=34)
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y, w, hc), 34, 34), True)
        c.drawRect(skia.Rect.MakeXYWH(x0, y, w, 116), skia.Paint(Color=self.C[el.get("couleur", "rouge")])); c.restore()
        dessine_icone(c, el.get("icone", "alerte"), x0 + 78, y + 58, 74, self.C["blanc"], k=clamp(k / 0.6), coul_plein=self.C["blanc"], epaisseur=9)
        c.drawString(el.get("titre", "ALERTE"), x0 + 140, y + 76, police(54, "Black"), skia.Paint(AntiAlias=True, Color=self.C["blanc"]))
        dessine_texte(c, el.get("texte", ""), x, y + 116 + 40 + taille * 0.86, taille, self.C["fond"], self.C["rouge"], "Bold",
                      maxw=w - 110, ombre=False)
        if el.get("bouton"):
            tclic = self.instant(sc, el.get("clic"), None)
            self.bouton_dessin(c, el["bouton"], x, y + hc - 88, 42, "sombre", None, t_sc, tclic, icone=el.get("icone_bouton"))
        c.restore()

    def el_commentaire(self, c, sc, el, k, a, P):
        """Champ de commentaire (idée n°901) : le mot s'écrit lettre par lettre, clic sur Envoyer, commentaire publié."""
        y = el.get("y", 980); w = el.get("largeur", 920); x0 = W / 2 - w / 2; h = 132; t_sc = self._t
        texte = el.get("texte", "ACHAT")
        t_f = self.instant(sc, el.get("frappe"), self.instant(sc, el.get("debut"), 0) + 0.45)
        t_e = self.instant(sc, el.get("envoi"), None)
        pas = el.get("pas", 0.14); n = int(clamp((t_sc - t_f) / (pas * len(texte))) * len(texte) + 1e-6) if t_sc >= t_f else 0
        envoye = t_e is not None and t_sc >= t_e
        c.translate(0, (1 - ease_out(k / 0.5)) * 160)
        pt = skia.Paint(); pt.setAlphaf(a * clamp(k / 0.25)); c.saveLayer(None, pt)
        if envoye:      # commentaire publié, au-dessus du champ
            kp = ease_out((t_sc - t_e - 0.1) / 0.45)
            if kp > 0:
                py = y - 200 + (1 - kp) * 120
                pt2 = skia.Paint(); pt2.setAlphaf(kp); c.saveLayer(None, pt2)
                boite(c, (x0 + 40, py, w - 80, 150), self.C["blanc"], rayon=34)
                c.drawCircle(x0 + 118, py + 75, 42, skia.Paint(AntiAlias=True, Color=self.C["fond2"]))
                dessine_icone(c, "personne", x0 + 118, py + 80, 58, self.C["blanc"], coul_plein=self.C["blanc"], epaisseur=8)
                c.drawString("Vous · à l'instant", x0 + 182, py + 58, police(28, "SemiBold"), skia.Paint(AntiAlias=True, Color=couleur("#6B7488")))
                c.drawString(texte, x0 + 182, py + 116, police(54, "Black"), skia.Paint(AntiAlias=True, Color=self.C["fond"]))
                kc = overshoot((t_sc - t_e - 0.55) / 0.4)
                if kc > 0:
                    c.save(); c.translate(x0 + w - 130, py + 75); c.scale(kc, kc)
                    dessine_icone(c, "coeur", 0, 0, 64, self.C["rouge"], coul_plein=self.C["rouge"]); c.restore()
                c.restore()
        boite(c, (x0, y, w, h), self.C["blanc"], rayon=h / 2)
        c.drawCircle(x0 + 72, y + h / 2, 44, skia.Paint(AntiAlias=True, Color=self.C["fond2"]))
        dessine_icone(c, "personne", x0 + 72, y + h / 2 + 5, 60, self.C["blanc"], coul_plein=self.C["blanc"], epaisseur=8)
        fx, fw = x0 + 136, w - 136 - 130
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(fx, y + 22, fw, h - 44), (h - 44) / 2, (h - 44) / 2),
                    skia.Paint(AntiAlias=True, Color=couleur("#EEF2F8")))
        if n == 0 or envoye:
            c.drawString(el.get("invite", "Ajouter un commentaire…"), fx + 30, y + h / 2 + 13, police(36, "Medium"),
                         skia.Paint(AntiAlias=True, Color=couleur("#8C96AA")))
        else:
            f = police(54, "Black"); tx = texte[:n]
            c.drawString(tx, fx + 30, y + h / 2 + 19, f, skia.Paint(AntiAlias=True, Color=self.C["fond"]))
            if (t_sc * 2.2) % 1 < 0.6:
                cx = fx + 36 + f.measureText(tx)
                c.drawLine(cx, y + h / 2 - 30, cx, y + h / 2 + 30, skia.Paint(AntiAlias=True, StrokeWidth=5, Color=self.C["accent"]))
        bx, by = x0 + w - 66, y + h / 2
        presse = envoye and t_sc - t_e < 0.15
        r = 46 * (0.88 if presse else 1.0)
        c.drawCircle(bx, by, r, skia.Paint(AntiAlias=True, Color=self.C["accent"] if n >= len(texte) or envoye else couleur("#C9D1E3")))
        dessine_icone(c, "envoyer", bx + 3, by, 52, self.C["fond"], coul_plein=self.C["fond"])
        if t_e is not None:
            self.curseur_clic(c, bx, by, t_sc, t_e)
        c.restore()

    def curseur_clic(self, c, bx, by, t_sc, t_clic):
        """Curseur qui arrive sur (bx, by), clique à t_clic (onde), puis s'efface."""
        kd = ease_in_out((t_sc - (t_clic - 0.55)) / 0.5)
        if kd <= 0 or t_sc > t_clic + 0.9: return
        cx, cy = lerp(bx + 190, bx + 6, kd), lerp(by + 260, by + 8, kd)
        if t_sc >= t_clic:
            ko = clamp((t_sc - t_clic) / 0.5)
            c.drawCircle(bx, by, 40 + 90 * ko, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6,
                                                          Color=couleur("#FFFFFF", 220 * (1 - ko))))
        pt = skia.Paint(); pt.setAlphaf(1 - clamp((t_sc - t_clic - 0.5) / 0.4)); c.saveLayer(None, pt)
        dessine_curseur(c, cx, cy, 62, presse=t_clic <= t_sc < t_clic + 0.15)
        c.restore()

    def bouton_dessin(self, c, texte, x, y, taille, style, icone, t_sc, t_clic, apres=None, pulse=True):
        fond, txt, _ = self.styles(style)
        if t_clic is not None and apres and t_sc >= t_clic + 0.15: texte = apres
        f = police(taille, "ExtraBold"); tw = f.measureText(texte); ic = taille * 1.15 if icone else 0
        w, h = tw + ic + taille * (1.9 if icone else 1.5), taille * 2.0
        s = 1 + (0.035 * math.sin(t_sc * 5.5) if pulse else 0)
        if t_clic is not None and t_clic <= t_sc < t_clic + 0.15: s = 0.92
        if pulse:
            pr = (t_sc % 1.4) / 1.4
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2 - 30 * pr, y - h / 2 - 30 * pr, w + 60 * pr, h + 60 * pr),
                                              h / 2 + 30 * pr, h / 2 + 30 * pr), skia.Paint(AntiAlias=True, Color=skia.ColorSetA(fond, int(120 * (1 - pr)))))
        c.save(); c.translate(x, y); c.scale(s, s)
        boite(c, (-w / 2, -h / 2, w, h), fond, rayon=h / 2)
        x0 = -w / 2 + taille * (0.75 if icone else 0.75)
        if icone:
            dessine_icone(c, icone, x0 + ic / 2, 0, ic, txt, coul_plein=txt, epaisseur=9); x0 += ic + taille * 0.4
        c.drawString(texte, x0, taille * 0.36, f, skia.Paint(AntiAlias=True, Color=txt))
        c.restore()
        if t_clic is not None: self.curseur_clic(c, x + w * 0.22, y + h * 0.1, t_sc, t_clic)
        return w, h

    def el_bouton(self, c, sc, el, k, a, P):
        """Bouton d'appel à l'action (idée n°986) : pulsation, curseur et clic sur un mot, libellé après clic."""
        x, y = el.get("x", W / 2), el.get("y", 1200)
        s = overshoot(k / 0.45); c.translate(x, y); c.scale(s, s); c.translate(-x, -y)
        pt = skia.Paint(); pt.setAlphaf(a * clamp(k / 0.2)); c.saveLayer(None, pt)
        self.bouton_dessin(c, el["texte"], x, y, el.get("taille", 46), el.get("style", "vert"), el.get("icone"), self._t,
                           self.instant(sc, el.get("clic"), None), apres=el.get("apres"), pulse=el.get("pulse", True))
        c.restore()

    def el_notification(self, c, sc, el, k, a, P):
        """Notification qui glisse depuis le haut (idée n°888) : icône, titre, texte."""
        y = el.get("y", 330); w = el.get("largeur", 900); x0 = W / 2 - w / 2
        c.translate(0, -(1 - ease_out(k / 0.5)) * 260)
        pt = skia.Paint(); pt.setAlphaf(a * clamp(k / 0.2)); c.saveLayer(None, pt)
        lw, n = largeur_lignes(el.get("texte", ""), 36, "SemiBold", w - 220)
        h = 110 + n * 44
        boite(c, (x0, y, w, h), self.C["blanc"], rayon=36)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 + 30, y + 30, 110, 110), 28, 28), skia.Paint(AntiAlias=True, Color=self.C[el.get("couleur", "accent")]))
        dessine_icone(c, el.get("icone", "document"), x0 + 85, y + 85, 78, self.C["fond"], k=clamp(k / 0.7), coul_plein=self.C["blanc"])
        c.drawString(el.get("titre", ""), x0 + 170, y + 72, police(42, "ExtraBold"), skia.Paint(AntiAlias=True, Color=self.C["fond"]))
        texte_gauche(c, el.get("texte", ""), x0 + 170, y + 120, 36, couleur("#4A5570"), "SemiBold", maxw=w - 220)
        c.restore()

    def el_loi(self, c, sc, el, k, a, P):
        """Carte « texte de loi » : bandeau avec la référence du texte et la pastille d'article, citation exacte entre
        guillemets dont les lignes apparaissent l'une après l'autre ; les *mots clés* reçoivent un coup de surligneur
        (effet n°1169) à l'instant "surligne" (s ou "@mot"). "note" : précision en petit sous la citation."""
        x = el.get("x", W / 2); y = el.get("y", 760); w = el.get("largeur", 920); x0 = x - w / 2; t_sc = self._t
        taille = el.get("taille", 44); pad = 46; interl = 1.26
        ref, art, note = el.get("reference", ""), el.get("article", ""), el.get("note")
        fa = police(34, "Black"); wa = fa.measureText(art) + 44 if art else 0
        fr = police(32, "Bold"); lref = mise_en_lignes(segments(ref), fr, w - 2 * pad - 96 - wa - 20)
        hb = max(128, 50 + len(lref) * 40 + 30)
        fc = police(taille, "Bold"); cit = "« " + el.get("citation", "").strip() + " »"
        lcit = mise_en_lignes(segments(cit), fc, w - 2 * pad); esp = fc.measureText(" ")
        fn = police(30, "SemiBold"); lnote = mise_en_lignes(segments(note), fn, w - 2 * pad) if note else []
        hc = hb + pad * 0.9 + len(lcit) * taille * interl + (len(lnote) * 38 + 18 if lnote else 0) + pad * 0.6
        c.translate(0, (1 - ease_out(k / 0.5)) * 90)
        pt = skia.Paint(); pt.setAlphaf(a * clamp(k / 0.25)); c.saveLayer(None, pt)
        boite(c, (x0, y, w, hc), couleur("#FBF8F1"), rayon=30)
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, y, w, hc), 30, 30), True)
        c.drawRect(skia.Rect.MakeXYWH(x0, y, w, hb), skia.Paint(Color=self.C["fond"]))
        c.drawRect(skia.Rect.MakeXYWH(x0, y + hb, 12, hc - hb), skia.Paint(Color=self.C["accent"]))
        fp = police(300, "Black"); c.drawString("§", x0 + w - 190, y + hc + 40, fp, skia.Paint(AntiAlias=True, Color=skia.Color(13, 27, 75, 14)))
        c.restore()
        c.drawCircle(x0 + pad + 40, y + hb / 2, 44, skia.Paint(AntiAlias=True, Color=self.C["fond2"]))
        dessine_icone(c, el.get("icone", "balance"), x0 + pad + 40, y + hb / 2, 58, self.C["accent"], k=clamp(k / 0.7), epaisseur=8)
        yr = y + hb / 2 - (len(lref) - 1) * 20 + 12
        for li, ligne in enumerate(lref):
            c.drawString(" ".join(m for m, _, _ in ligne), x0 + pad + 104, yr + li * 40, fr, skia.Paint(AntiAlias=True, Color=self.C["blanc"]))
        if art:
            ka = overshoot((k - 0.2) / 0.4)
            if ka > 0:
                ax = x0 + w - pad - wa / 2; c.save(); c.translate(ax, y + hb / 2); c.scale(ka, ka)
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-wa / 2, -32, wa, 64), 32, 32), skia.Paint(AntiAlias=True, Color=self.C["accent"]))
                c.drawString(art, -fa.measureText(art) / 2, 12, fa, skia.Paint(AntiAlias=True, Color=self.C["fond"]))
                c.restore()
        t0 = t_sc - k; ts = self.instant(sc, el.get("surligne"), None)
        ts = ts if ts is not None else t0 + 0.45 + 0.16 * len(lcit) + 0.25
        yy = y + hb + pad * 0.9 + taille * 0.86; ia = 0
        for li, ligne in enumerate(lcit):
            kl = ease_out((k - 0.35 - 0.16 * li) / 0.35)
            if kl <= 0: break
            px = x0 + pad + 8; py = yy + li * taille * interl + (1 - kl) * 24
            for j, (mot, ac, mw) in enumerate(ligne):
                if ac:
                    kk = ease_out((t_sc - ts - 0.12 * ia) / 0.35); ia += 1
                    if kk > 0:
                        # le surligneur couvre le mot sans les guillemets ni la ponctuation finale, et relie deux mots surlignés
                        coeur = mot.replace("« ", "").replace(" »", ""); fin = coeur.rstrip(".,;:")
                        dx = fc.measureText(mot[:mot.index(coeur)]) if coeur in mot else 0
                        suite = j + 1 < len(ligne) and ligne[j + 1][1] and fin == coeur
                        hw = fc.measureText(fin) + (esp if suite else 0)
                        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px + dx - 8, py - taille * 0.95, (hw + 16) * kk, taille * 1.2), 9, 9),
                                    skia.Paint(AntiAlias=True, Color=skia.ColorSetA(self.C["accent"], 235)))
                p = skia.Paint(AntiAlias=True, Color=self.C["fond"]); p.setAlphaf(kl)
                c.drawString(mot, px, py, fc, p); px += mw + esp
        if lnote:
            kn = clamp((k - 0.5 - 0.16 * len(lcit)) / 0.4)
            yn = yy + len(lcit) * taille * interl - taille * 0.86 + 18 + 30
            for li, ligne in enumerate(lnote):
                p = skia.Paint(AntiAlias=True, Color=couleur("#5A6684")); p.setAlphaf(kn)
                c.drawString(" ".join(m for m, _, _ in ligne), x0 + pad + 8, yn + li * 38, fn, p)
        c.restore()

    # ------------------------------------------------------------ infographie
    def el_barres(self, c, sc, el, k, a, P):
        """Comparaison en barres (effet n°7992), sans chiffres inventés : les longueurs disent l'écart."""
        y = el.get("y", 1020); w = el.get("largeur", 900); x0 = W / 2 - w / 2; t_sc = self._t; items = el["items"]
        hc = (110 if el.get("titre") else 40) + len(items) * 150
        c.translate(0, (1 - ease_out(k / 0.5)) * 120)
        pt = skia.Paint(); pt.setAlphaf(a * clamp(k / 0.25)); c.saveLayer(None, pt)
        boite(c, (x0, y, w, hc), self.C["blanc"], rayon=34)
        yy = y + 40
        if el.get("titre"):
            c.drawString(el["titre"], x0 + 44, yy + 44, police(44, "ExtraBold"), skia.Paint(AntiAlias=True, Color=self.C["fond"])); yy += 70
        t_base = self.instant(sc, el.get("debut"), 0)
        for j, it in enumerate(items):
            tj = self.instant(sc, it.get("debut"), t_base + 0.35 + 0.5 * j); kk = ease_out((t_sc - tj) / 0.9)
            fond, _, _ = self.styles(it.get("style", "sombre"))
            c.drawString(it["label"], x0 + 44, yy + 40, police(38, "Bold"), skia.Paint(AntiAlias=True, Color=self.C["fond"]))
            bw = w - 88
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 + 44, yy + 62, bw, 52), 26, 26), skia.Paint(AntiAlias=True, Color=couleur("#E7EBF3")))
            if kk > 0:
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 + 44, yy + 62, max(52, bw * it["valeur"] / 100 * kk), 52), 26, 26),
                            skia.Paint(AntiAlias=True, Color=fond))
                if it.get("marque") and kk > 0.9:
                    f = police(34, "Black"); tw = f.measureText(it["marque"])
                    bx = x0 + 44 + bw * it["valeur"] / 100 + 20
                    c.drawString(it["marque"], min(bx, x0 + w - 44 - tw), yy + 100, f, skia.Paint(AntiAlias=True, Color=fond if bx + tw < x0 + w - 44 else self.C["blanc"]))
            yy += 150
        c.restore()

    def el_checklist(self, c, sc, el, k, a, P):
        """Liste finale cochée en cascade (idée n°991)."""
        y = el.get("y", 560); w = el.get("largeur", 900); x0 = W / 2 - w / 2; t_sc = self._t; items = el["items"]
        pas_l = el.get("interligne", 96); hc = (120 if el.get("titre") else 40) + len(items) * pas_l + 20
        c.translate(0, (1 - ease_out(k / 0.5)) * 140)
        pt = skia.Paint(); pt.setAlphaf(a * clamp(k / 0.25)); c.saveLayer(None, pt)
        boite(c, (x0, y, w, hc), self.C["blanc"], rayon=36)
        yy = y + 36
        if el.get("titre"):
            dessine_texte(c, el["titre"], W / 2, yy + 50, 50, self.C["fond"], self.C["rouge"], "Black", maxw=w - 80, ombre=False); yy += 90
        t_base = self.instant(sc, el.get("debut"), 0)
        for j, it in enumerate(items):
            it = it if isinstance(it, dict) else {"texte": it}
            tj = self.instant(sc, it.get("debut"), t_base + el.get("depart", 0.45) + el.get("pas", 0.32) * j)
            ka = ease_out((t_sc - tj + 0.25) / 0.3); kc = ease_out((t_sc - tj) / 0.3)
            if ka <= 0: yy += pas_l; continue
            pt2 = skia.Paint(); pt2.setAlphaf(ka); c.saveLayer(None, pt2)
            bx, by = x0 + 50, yy + 14
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(bx, by, 60, 60), 16, 16),
                        skia.Paint(AntiAlias=True, Color=self.C["vert"] if kc > 0 else couleur("#E7EBF3")))
            if kc > 0:
                p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=9, StrokeCap=skia.Paint.kRound_Cap,
                               StrokeJoin=skia.Paint.kRound_Join, Color=self.C["blanc"])
                rogne(p, kc)
                pa = skia.Path(); pa.moveTo(bx + 15, by + 31); pa.lineTo(bx + 26, by + 43); pa.lineTo(bx + 46, by + 18); c.drawPath(pa, p)
            if it.get("icone"):
                dessine_icone(c, it["icone"], bx + 112, by + 30, 54, self.C["fond"], coul_plein=self.C["accent"], epaisseur=8)
                tx = bx + 160
            else:
                tx = bx + 92
            c.drawString(it["texte"], tx, by + 46, police(el.get("taille", 44), "ExtraBold"), skia.Paint(AntiAlias=True, Color=self.C["fond"]))
            c.restore(); yy += pas_l
        c.restore()

    def el_equation(self, c, sc, el, k, a, P):
        """Addition d'étape (vidéo 007) : [terme 1] + [terme 2] = [RÉSULTAT], chaque morceau sur son mot.
        "termes": [{"texte", "icone", "debut"}], "resultat": {"texte", "icone", "debut", "couleur"}, "y" (centre de la première
        ligne, défaut 360), "taille" (texte des termes, défaut 40). Des termes trop larges pour une ligne passent l'un sous l'autre."""
        t_sc = self._t; y = el.get("y", 360); tl = el.get("taille", 40); termes = el.get("termes", []); res = el.get("resultat")
        f = police(tl, "ExtraBold"); hp = tl + 54; sl = 76                      # hauteur d'une pastille, place d'un signe
        t_el = self.instant(sc, el.get("debut"), 0)
        quand = lambda d, j: self.instant(sc, d, t_el + 0.6 * j)
        pt = skia.Paint(); pt.setAlphaf(a); c.saveLayer(None, pt)

        def pastille(x0, yc, texte, icone, kk, resultat=False, coul="accent"):
            if kk <= 0: return
            ff = police(tl * 1.22, "Black") if resultat else f; h = hp * (1.2 if resultat else 1.0); d_ic = h - 22
            w = ff.measureText(texte) + (d_ic + 66 if icone else 64)
            s = overshoot(kk / 0.42) * (1 + (0.35 * (1 - ease_out(kk / 0.3)) if resultat else 0))
            c.save(); c.translate(x0 + w / 2, yc); c.scale(s, s); c.translate(-(x0 + w / 2), -yc)
            p2 = skia.Paint(); p2.setAlphaf(clamp(kk / 0.18)); c.saveLayer(None, p2)
            if resultat and kk < 0.9:                                            # onde lumineuse à l'arrivée
                r = ease_out(kk / 0.9)
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 - 26 * r, yc - h / 2 - 26 * r, w + 52 * r, h + 52 * r),
                            h / 2 + 26 * r, h / 2 + 26 * r), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style,
                            StrokeWidth=8, Color=couleur(self.pal[coul], int(200 * (1 - r)))))
            boite(c, (x0, yc - h / 2, w, h), self.C[coul] if resultat else self.C["blanc"], rayon=h / 2)
            tx = x0 + 32
            if icone:
                cx = x0 + 11 + d_ic / 2
                c.drawCircle(cx, yc, d_ic / 2, skia.Paint(AntiAlias=True, Color=self.C["fond"] if not resultat else self.C["blanc"]))
                dessine_icone(c, icone, cx, yc, d_ic * 0.62, self.C["blanc"] if not resultat else self.C["fond"],
                              k=clamp(kk / 0.6), coul_plein=self.C["accent"], epaisseur=max(5, d_ic * 0.09))
                tx = x0 + d_ic + 34
            c.drawString(texte, tx, yc + (tl * 1.22 if resultat else tl) * 0.36, ff, skia.Paint(AntiAlias=True, Color=self.C["fond"]))
            c.restore(); c.restore()
            return w

        def signe(x, yc, s, kk):
            if kk <= 0: return
            r = 30 * overshoot(kk / 0.4)
            c.drawCircle(x, yc, r, skia.Paint(AntiAlias=True, Color=self.C["fond"]))
            p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=7, StrokeCap=skia.Paint.kRound_Cap, Color=self.C["accent"])
            if s == "+": c.drawLine(x - r * 0.45, yc, x + r * 0.45, yc, p); c.drawLine(x, yc - r * 0.45, x, yc + r * 0.45, p)
            else: c.drawLine(x - r * 0.45, yc - r * 0.2, x + r * 0.45, yc - r * 0.2, p); c.drawLine(x - r * 0.45, yc + r * 0.2, x + r * 0.45, yc + r * 0.2, p)

        largeurs = [f.measureText(tm["texte"]) + ((hp - 22) + 66 if tm.get("icone") else 64) for tm in termes]
        une_ligne = sum(largeurs) + sl * (len(termes) - 1) <= 1000
        yl = y
        if une_ligne:
            x = W / 2 - (sum(largeurs) + sl * (len(termes) - 1)) / 2
            for j, (tm, w) in enumerate(zip(termes, largeurs)):
                kk = t_sc - quand(tm.get("debut"), j)
                if j: signe(x - sl / 2, yl, "+", kk)
                pastille(x, yl, tm["texte"], tm.get("icone"), kk); x += w + sl
        else:
            for j, (tm, w) in enumerate(zip(termes, largeurs)):
                kk = t_sc - quand(tm.get("debut"), j)
                if j: signe(W / 2, yl - hp / 2 - 38, "+", kk)
                pastille(W / 2 - w / 2, yl, tm["texte"], tm.get("icone"), kk)
                if j < len(termes) - 1: yl += hp + 76
        if res:
            kk = t_sc - quand(res.get("debut"), len(termes)); hr = hp * 1.2
            ff = police(tl * 1.22, "Black"); wr = ff.measureText(res["texte"]) + ((hr - 22) + 66 if res.get("icone") else 64)
            yr = yl + hp / 2 + 34 + hr / 2; x = W / 2 - (wr + sl) / 2
            signe(x + sl / 2 - 8, yr, "=", kk)
            pastille(x + sl, yr, res["texte"], res.get("icone"), kk, resultat=True, coul=res.get("couleur", "accent"))
        c.restore()

    # ------------------------------------------------------------ bruitages
    def planifier_sons(self):
        """Bruitages synchronisés sur les apparitions (instant absolu, type, volume)."""
        ev = []
        for sc in self.scenes:
            d0 = sc["_debut"]
            for j, el in enumerate(sc.get("elements", [])):
                ty = el.get("type")
                if el.get("muet"): continue          # bruitages coupés (ex. pops sur un mot important de la voix)
                t0 = self.instant(sc, el.get("debut"), 0.3 if ty in ("trace", "surbrillance", "emprise", "cloture", "fil", "panneau") else 0.2 + 0.25 * j)
                if t0 < 0: continue                  # élément déjà là avant le début de la scène (repris de la précédente) : muet
                T0 = d0 + t0
                if ty in ("titre", "etiquette", "badge", "icone", "personne", "texte", "panneau", "notification", "bouton"):
                    ev.append((T0, "pop", 0.55))
                elif ty == "epingle":
                    ev.append((T0 + 0.25, "pop", 0.6))
                    tc = self.instant(sc, el.get("coche"), None)
                    if tc is not None: ev.append((d0 + tc, "ding", 0.45))
                elif ty == "tampon": ev.append((T0 + 0.22, "tampon", 1.0))
                elif ty == "document":
                    ev.append((T0, "papier", 0.8)); ev.append((T0 + 0.55, "tampon", 0.45))
                elif ty == "loi":
                    ev.append((T0, "papier", 0.7))
                    ts = self.instant(sc, el.get("surligne"), None)
                    if ts is not None: ev.append((d0 + ts, "trace", 0.3))
                elif ty == "liste":
                    for i, it in enumerate(el["items"]):
                        ti = self.instant(sc, it.get("debut"), self.instant(sc, el.get("debut"), 0.2) + 0.5 * i)
                        ev.append((d0 + ti, "ding" if it.get("icone", "ok") == "ok" else "erreur", 0.5))
                elif ty == "checklist":
                    tb = self.instant(sc, el.get("debut"), 0)
                    for i, it in enumerate(el["items"]):
                        it = it if isinstance(it, dict) else {}
                        ti = self.instant(sc, it.get("debut"), tb + el.get("depart", 0.45) + el.get("pas", 0.32) * i)
                        ev.append((d0 + ti, "ding", 0.42))
                elif ty == "chat":
                    for i, m in enumerate(el.get("messages", [])):
                        tm = self.instant(sc, m.get("debut"), self.instant(sc, el.get("debut"), 0) + 0.7 + 1.1 * i)
                        ev.append((d0 + tm, "message", 0.6))
                elif ty == "alerte":
                    ev.append((T0, "alerte", 0.55))
                    tcl = self.instant(sc, el.get("clic"), None)
                    if tcl is not None: ev.append((d0 + tcl, "clic", 0.8))
                elif ty == "commentaire":
                    tf = self.instant(sc, el.get("frappe"), t0 + 0.45); pas = el.get("pas", 0.14)
                    for i in range(len(el.get("texte", "ACHAT"))): ev.append((d0 + tf + i * pas, "frappe", 0.55))
                    te = self.instant(sc, el.get("envoi"), None)
                    if te is not None: ev += [(d0 + te, "clic", 0.8), (d0 + te + 0.15, "message", 0.6), (d0 + te + 0.6, "pop", 0.4)]
                elif ty == "trace":
                    ev.append((T0, "trace", 0.35)); dur = el.get("duree", 1.6)
                    for b in range(4): ev.append((T0 + dur * b / 4 + 0.25, "pop", 0.35))
                elif ty == "chiffre": ev.append((T0, "pop", 0.6))
                elif ty == "barres":
                    tb = self.instant(sc, el.get("debut"), 0)
                    for i, it in enumerate(el["items"]):
                        ti = self.instant(sc, it.get("debut"), tb + 0.35 + 0.5 * i); ev.append((d0 + ti, "glisse", 0.5))
                elif ty == "emprise": ev.append((T0, "grave", 0.6))
                elif ty == "plan_courbes":          # images réelles : mesures du levé, tracé des courbes, bornes
                    tp = el.get("points", 0)
                    if tp: ev += [(T0 + 0.15 + tp * 0.85 * i / 6, "pop", 0.22) for i in range(6)]
                    kc = el.get("courbes_debut", tp * 0.55 if tp else 0.0); ev.append((T0 + kc, "trace", 0.4))
                    if el.get("parcelle", True):
                        kp = el.get("parcelle_debut", kc + el.get("courbes", 1.6) * 0.75); ev.append((T0 + kp, "trace", 0.35))
                        ev += [(T0 + kp + el.get("duree_parcelle", 1.0) * b / 5 + 0.1, "pop", 0.3) for b in range(5)]
                elif ty == "cible": ev += [(T0, "trace", 0.35), (T0 + 0.5, "pop", 0.45)]
                elif ty == "equation":
                    te = self.instant(sc, el.get("debut"), 0)
                    for i, tm in enumerate(el.get("termes", [])):
                        ti = self.instant(sc, tm.get("debut"), te + 0.6 * i)
                        if ti >= 0: ev.append((d0 + ti, "pop", 0.5))          # termes repris de la scène précédente : muets
                    if el.get("resultat"):
                        tr = self.instant(sc, el["resultat"].get("debut"), te + 0.6 * len(el.get("termes", [])))
                        ev += [(d0 + tr, "pop", 0.45), (d0 + tr + 0.12, "ding", 0.5)]
                elif ty == "contour":
                    ev.append((T0, "trace", 0.4)); n = len(el.get("points", []))
                    if el.get("sommets"): ev += [(T0 + el.get("duree", 1.2) * i / max(1, n), "pop", 0.3) for i in range(n)]
                if ty == "bouton" and el.get("clic"):
                    tcl = self.instant(sc, el.get("clic"), None)
                    if tcl is not None: ev.append((d0 + tcl, "clic", 0.8))
            if sc.get("fond") == "video" and hasattr(self, "plans_scene"):     # détail qui sort de la carte ou y rentre
                for j, (p, dp, _) in enumerate(self.plans_scene(sc)):
                    if j and p.get("entree") in ("portail", "retour"): ev.append((d0 + dp, "whoosh", 0.5))
                    for m in p.get("mouvements") or []:          # vol de la caméra (pas les zooms lents)
                        if m.get("duree", 1.2) <= 2.0 and not m.get("muet"): ev.append((d0 + self.instant(sc, m.get("debut"), dp), "whoosh", 0.35))
        if hasattr(self, "sons_chantier"): ev += self.sons_chantier()
        return ev
