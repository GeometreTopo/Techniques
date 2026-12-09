#!/usr/bin/env python3
"""Moteur de rendu motion design GÉOMÈTRE TOPO (9:16, 1080x1920, 30 i/s).

Usage : python3 render_video.py storyboard.json out_dir
Entrées : storyboard.json (voir references/storyboard-schema.md), MP3/WAV de voix par scène,
          images (illustrations), logo PNG.
Sorties : out_dir/video.mp4, out_dir/cover.png, out_dir/cover.jpg
"""
import sys, os, json, math, subprocess, random
import numpy as np, skia

W, H, FPS = 1080, 1920, 30
BLEU = skia.Color(13, 27, 75)
BLANC = skia.ColorWHITE
FONT_DIR = "/usr/share/fonts/opentype/inter/"

def col(h, a=255):
    h = h.lstrip("#"); return skia.Color(int(h[0:2],16), int(h[2:4],16), int(h[4:6],16), a)

def font(size, bold=True):
    p = FONT_DIR + ("Inter-ExtraBold.otf" if bold else "Inter-Regular.otf")
    if not os.path.exists(p): p = FONT_DIR + ("Inter-Bold.otf" if bold else "Inter-Regular.otf")
    return skia.Font(skia.Typeface.MakeFromFile(p), size)

# ---------- easings ----------
def clamp(x): return max(0.0, min(1.0, x))
def ease_out(t): t = clamp(t); return 1 - (1-t)**3
def ease_in_out(t): t = clamp(t); return 3*t*t - 2*t**3
def overshoot(t, s=1.70158): t = clamp(t)-1; return t*t*((s+1)*t+s)+1

def probe_duration(path):
    out = subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration",
                                   "-of","csv=p=0",path]).decode().strip()
    return float(out)

# ---------- texte ----------
def wrap(text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur+" "+w).strip()
        if f.measureText(t) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def draw_text(c, text, x, y, size, color, bold=True, align="center", maxw=900, alpha=1.0,
              shadow=True, line_h=1.18, reveal=1.0):
    f = font(size, bold); lines = wrap(text, f, maxw)
    total = sum(len(l) for l in lines) or 1; shown = int(total*reveal + 0.5); cnt = 0
    p = skia.Paint(AntiAlias=True, Color=color); p.setAlphaf(alpha)
    for i, l in enumerate(lines):
        part = l[:max(0, min(len(l), shown-cnt))]; cnt += len(l)
        if not part: continue
        w = f.measureText(l)
        px = x - w/2 if align=="center" else x
        py = y + i*size*line_h
        if shadow:
            sp = skia.Paint(AntiAlias=True, Color=skia.Color(0,0,0,int(90*alpha)))
            c.drawString(part, px+3, py+4, f, sp)
        c.drawString(part, px, py, f, p)
    return len(lines)*size*line_h

# ---------- images ----------
_cache = {}
def load_img(path):
    if path not in _cache:
        img = skia.Image.open(path)
        if img is None: raise FileNotFoundError(path)
        _cache[path] = img
    return _cache[path]

def draw_cover_img(c, path, t, kb=("in",0.08), rect=(0,0,W,H), radius=0, alpha=1.0):
    img = load_img(path); iw, ih = img.width(), img.height()
    rx, ry, rw, rh = rect
    s = max(rw/iw, rh/ih)
    mode, amt = kb
    z = 1 + (amt*t if mode=="in" else amt*(1-t) if mode=="out" else 0)
    dw, dh = iw*s*z, ih*s*z
    px = rx + (rw-dw)/2 + (amt*40*(t-.5) if mode=="pan" else 0)
    py = ry + (rh-dh)/2
    c.save()
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(rx,ry,rw,rh), radius, radius)
    c.clipRRect(rr, doAntiAlias=True)
    p = skia.Paint(AntiAlias=True); p.setAlphaf(alpha)
    c.drawImageRect(img, skia.Rect.MakeXYWH(px,py,dw,dh), skia.SamplingOptions(skia.FilterMode.kLinear), p)
    c.restore()

def draw_logo(c, path, cx, cy, width, alpha=1.0, scale=1.0):
    if not path or not os.path.exists(path): return
    img = load_img(path); s = width/img.width()*scale
    p = skia.Paint(AntiAlias=True); p.setAlphaf(alpha)
    c.drawImageRect(img, skia.Rect.MakeXYWH(cx-img.width()*s/2, cy-img.height()*s/2, img.width()*s, img.height()*s),
                    skia.SamplingOptions(skia.FilterMode.kLinear), p)

# ---------- fonds ----------
def draw_bg(c, kind, t, pal):
    bg, acc = col(pal["bg"]), col(pal["accent"])
    c.drawColor(bg)
    if kind == "grid":   # grille topographique
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2, Color=skia.Color(255,255,255,28))
        off = (t*40) % 90
        for x in range(-90, W+90, 90): c.drawLine(x+off, 0, x+off, H, p)
        for y in range(-90, H+90, 90): c.drawLine(0, y+off, W, y+off, p)
    elif kind == "contours":   # courbes de niveau
        p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3, Color=skia.Color(255,255,255,30))
        for k in range(14):
            path = skia.Path(); r0 = 120 + k*95 + math.sin(t*1.2+k)*10
            for a in range(0, 361, 6):
                rad = math.radians(a)
                r = r0 + 28*math.sin(3*rad + k*.7 + t*.8) + 16*math.sin(5*rad - t*.6)
                x, y = W*0.65 + r*math.cos(rad), H*0.4 + r*1.25*math.sin(rad)
                (path.moveTo if a == 0 else path.lineTo)(x, y)
            path.close(); c.drawPath(path, p)
    elif kind == "gradient":
        sh = skia.GradientShader.MakeLinear([(0,0),(0,H)], [col(pal["bg"]), col(pal.get("bg2", pal["bg"]))])
        c.drawPaint(skia.Paint(Shader=sh))
    # bandeau accent fin
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 10), skia.Paint(Color=acc))

# ---------- scènes ----------
def scene_frame(c, sc, t, T, st, pal, logo):
    """t = temps local (s), T = durée scène. Dessine le contenu d'une scène."""
    typ = sc.get("type", "text")
    p_in = ease_out(t/0.45)
    acc, white = col(pal["accent"]), BLANC
    anim = sc.get("anim", "rise")
    if typ in ("image", "image_text"):
        img = sc["image"]
        if sc.get("frame", False):   # cadre d'interface seulement si utile
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(60,300,960,1000),40,40), skia.Paint(Color=skia.Color(255,255,255,255)))
            draw_cover_img(c, img, t/T, kb=tuple(sc.get("kenburns",["in",0.06])), rect=(80,320,920,960), radius=28)
        else:
            draw_cover_img(c, img, t/T, kb=tuple(sc.get("kenburns",["in",0.08])))
            sh = skia.GradientShader.MakeLinear([(0,H*0.55),(0,H)], [skia.Color(13,27,75,0), skia.Color(13,27,75,235)])
            c.drawRect(skia.Rect.MakeWH(W,H), skia.Paint(Shader=sh))
    if typ == "stat":   # chiffre clé animé
        val = float(sc["value"]); shown = val*ease_out(t/1.2)
        txt = f"{shown:.0f}" if val == int(val) else f"{shown:.1f}"
        draw_text(c, txt, W/2, 800, 300, acc, maxw=980, alpha=p_in)
        draw_text(c, sc.get("unit","").strip(), W/2, 940, 96, white, maxw=900, alpha=p_in)
        draw_text(c, sc.get("label",""), W/2, 1060, 60, white, bold=False, maxw=900, alpha=p_in)
    if typ == "text":
        # mot-clé central : titre éclaté en lignes qui montent en cascade
        lines = sc.get("lines", [sc.get("title","")])
        y = 700
        for i, l in enumerate(lines):
            tt = clamp((t - i*0.18)/0.5); a = ease_out(tt)
            dy = (1-overshoot(tt))*-70 if anim=="pop" else (1-ease_out(tt))*90
            h = draw_text(c, l, W/2, y+dy, sc.get("size",110), acc if i==0 and sc.get("accent_first",True) else white,
                          maxw=940, alpha=a)
            y += h + 20
    if typ == "cta":
        draw_logo(c, logo, W/2, 760, 760, alpha=ease_out(t/0.6), scale=0.85+0.15*overshoot(t/0.8))
        draw_text(c, sc.get("title","Abonnez-vous et partagez cette vidéo."), W/2, 1130, 70, white, alpha=ease_out((t-0.4)/0.5))
        if sc.get("contact"):
            draw_text(c, sc["contact"], W/2, 1330, 56, acc, alpha=ease_out((t-0.8)/0.5))
    # titre court au-dessus d'une image (si fourni)
    if sc.get("title") and typ in ("image","image_text"):
        draw_text(c, sc["title"], W/2, 1230, 84, white, maxw=940, alpha=p_in)
    # sous-titres : chaque phrase parlée est visible, mot par mot
    if sc.get("caption") and typ != "cta":
        words = sc["caption"].split(); wts = sc.get("_wt")
        n = len(words); spent = 0.0
        # temps de voix effectif dans la scène
        t0, t1 = sc["_voice"]
        k = clamp((t - t0)/max(0.01, (t1 - t0)))
        # progression pondérée par la longueur des mots
        weights = [len(w)+1 for w in words]; tot = sum(weights)
        acc_w = 0; cur = 0
        for i, w in enumerate(weights):
            acc_w += w
            if k*tot >= acc_w - w*0.5: cur = i+1
        if t >= t0: cur = max(cur, 1)
        # fenêtre de 6 mots
        a = max(0, cur-6) if cur>6 else 0
        chunk = " ".join(words[a:cur]) if cur else ""
        if chunk:
            f = font(60); lines = wrap(chunk, f, 900)
            y0 = sc.get("caption_y", 1640)
            bw = max(f.measureText(l) for l in lines)+60; bh = len(lines)*72+40
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(W/2-bw/2, y0-60, bw, bh), 28, 28),
                        skia.Paint(Color=skia.Color(13,27,75,215)))
            for i, l in enumerate(lines):
                draw_text(c, l, W/2, y0 + i*72, 60, white, shadow=False)

TRANS_T = 0.4
def composite(base_a, base_b, kind, k):
    """Transition entre deux images numpy (H,W,4)."""
    k = ease_in_out(k)
    if kind == "push":
        off = int(W*k); out = np.empty_like(base_a)
        out[:, :W-off] = base_a[:, off:]; out[:, W-off:] = base_b[:, :off]; return out
    if kind == "wipe":
        x = int(W*k); out = base_a.copy(); out[:, :x] = base_b[:, :x]; return out
    if kind == "zoom":
        # zoom-through : A grossit puis fondu vers B
        return (base_a*(1-k) + base_b*k).astype(np.uint8)
    return (base_a*(1-k) + base_b*k).astype(np.uint8)   # fondu enchaîné

def render_scene_image(sc, t, T, pal, logo):
    surf = skia.Surface(W, H); c = surf.getCanvas()
    draw_bg(c, sc.get("bg", "grid"), t, pal)
    scene_frame(c, sc, t, T, None, pal, logo)
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)

def main(sb_path, out):
    os.makedirs(out, exist_ok=True)
    base = os.path.dirname(os.path.abspath(sb_path))
    sb = json.load(open(sb_path, encoding="utf-8"))
    pal = sb.get("palette", {"bg": "#0D1B4B", "bg2": "#122a6b", "accent": "#F2B705"})
    logo = os.path.join(base, sb["logo"]) if sb.get("logo") else None
    pre, gap, tail = sb.get("pre", 0.5), sb.get("gap", 0.55), sb.get("tail", 3.0)
    scenes, t_cursor = sb["scenes"], 0.0
    for i, sc in enumerate(scenes):   # durées d'après les audios
        if sc.get("audio"):
            sc["audio"] = os.path.join(base, sc["audio"]); d = probe_duration(sc["audio"])
        else: d = sc.get("duration", 3.0)
        lead = pre if i == 0 else gap
        sc["_start"] = t_cursor; sc["_voice"] = (lead*0 + 0.25, 0.25 + d)
        sc["_dur"] = d + 0.25 + (tail if i == len(scenes)-1 else gap)
        sc["_voice_at"] = t_cursor + 0.25
        t_cursor += sc["_dur"]
        for k in ("image",):
            if sc.get(k): sc[k] = os.path.join(base, sc[k])
    total = t_cursor
    # --- rendu vidéo (silencieux) ---
    cmd = ["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
           "-an","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",
           os.path.join(out,"_silent.mp4")]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    n = int(total*FPS)
    for f in range(n):
        T_abs = f/FPS
        idx = max(i for i, s in enumerate(scenes) if s["_start"] <= T_abs)
        sc = scenes[idx]; t = T_abs - sc["_start"]
        img = render_scene_image(sc, t, sc["_dur"], pal, logo)
        # transition de sortie vers la scène suivante
        if idx+1 < len(scenes) and sc["_dur"] - t < TRANS_T:
            nxt = scenes[idx+1]
            img_b = render_scene_image(nxt, 0.0, nxt["_dur"], pal, logo)
            img = composite(img, img_b, sc.get("transition", "fade"), 1-(sc["_dur"]-t)/TRANS_T)
        pr.stdin.write(img.tobytes())
    pr.stdin.close(); pr.wait()
    # --- audio ---
    inputs, filt, labels = [], [], []
    for i, sc in enumerate(scenes):
        if not sc.get("audio"): continue
        inputs += ["-i", sc["audio"]]; k = len(labels)
        ms = int(sc["_voice_at"]*1000)
        filt.append(f"[{k+1}:a]silenceremove=start_periods=1:start_threshold=-45dB,aresample=48000,adelay={ms}|{ms}[v{k}]")
        labels.append(f"[v{k}]")
    fc = ";".join(filt) + (";" if filt else "")
    fc += "".join(labels) + f"amix=inputs={len(labels)}:normalize=0:dropout_transition=0,asplit=2[vsc][vmix];"
    fc += f"[0:a]volume=0.05,lowpass=f=600,afade=t=in:d=1.5,afade=t=out:st={total-2}:d=2[mus];"
    fc += "[mus][vsc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[duck];"
    fc += "[duck][vmix]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[aout]"
    subprocess.check_call(["ffmpeg","-y","-f","lavfi","-i",f"anoisesrc=d={total}:c=pink:r=48000:a=0.5"] + inputs +
        ["-i", os.path.join(out,"_silent.mp4"), "-filter_complex", fc, "-map", f"{len(labels)+1}:v", "-map", "[aout]",
         "-c:v","copy","-c:a","aac","-b:a","192k","-ar","48000","-t",str(total), os.path.join(out,"video.mp4")])
    os.remove(os.path.join(out,"_silent.mp4"))
    # --- couverture ---
    cv = sb.get("cover")
    if cv: make_cover(cv, base, out, pal, logo)
    print(json.dumps({"video": os.path.join(out,"video.mp4"), "duree_s": round(total,2)}))

def make_cover(cv, base, out, pal, logo):
    surf = skia.Surface(W, H); c = surf.getCanvas(); acc = col(pal["accent"])
    draw_bg(c, "contours", 0, pal)
    if cv.get("image"):
        draw_cover_img(c, os.path.join(base, cv["image"]), 0.5, kb=("in",0), rect=(60,520,960,760), radius=36)
    draw_text(c, cv.get("kicker","ATTENTION !"), W/2, 300, 120, acc, maxw=980)
    draw_text(c, cv["title"], W/2, 1380, 96, BLANC, maxw=960)
    if cv.get("stamp"):
        c.save(); c.rotate(-8, W/2, 900)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(220,830,640,150),20,20),
                    skia.Paint(Color=skia.Color(200,30,30,235)))
        draw_text(c, cv["stamp"], W/2, 940, 90, BLANC, shadow=False); c.restore()
    draw_logo(c, logo, W/2, 1700, 520)
    img = surf.makeImageSnapshot()
    img.save(os.path.join(out,"cover.png"), skia.kPNG)
    from PIL import Image
    Image.open(os.path.join(out,"cover.png")).convert("RGB").save(os.path.join(out,"cover.jpg"), quality=92)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
