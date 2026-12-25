"""Orchestre des bandes-son originales (014, 015) : instruments d'échantillons libres (VCSL, FreePats, Karoryfer, via Lemo-Opuscar),
nappes de synthèse, bruitages Earshot, puis mélange avec la voix et niveau final (−15 LUFS, −1,5 dBTP au plus).

Se lance avec le python de Lemo-Opuscar (numpy, scipy, soundfile, échantillons) : ~/lemo-opuscar/.venv/bin/python"""
import json, math, os, subprocess, sys
from types import SimpleNamespace


def orchestre(total, sons, graine):
    """Outils de composition sur une durée `total` (s) ; `sons` : dossier des bruitages .wav. Le mélange se fait avec `finir`."""
    import numpy as np, soundfile as sf
    from scipy.signal import butter, sosfilt, fftconvolve
    sys.path.insert(0, os.path.expanduser("~/lemo-opuscar"))
    from core.audio import sampler as S
    SR = 48000; N = int((total + 0.5) * SR); rng = np.random.default_rng(graine); S.seed(graine)
    bus = {k: np.zeros((N, 2)) for k in ("voix", "musique", "salle", "sons", "ambiance")}
    def pose(b, x, t, g=1.0, pan=0.0):
        x = np.asarray(x, float); a = int(round(t * SR))
        if x.ndim == 1: x = np.stack([x * math.cos((pan + 1) * math.pi / 4), x * math.sin((pan + 1) * math.pi / 4)], 1) * 1.2
        if a < 0: x = x[-a:]; a = 0
        n = min(len(x), N - a)
        if n > 0: bus[b][a:a + n] += x[:n] * g
    f = lambda x, lo=None, hi=None, o=2: sosfilt(butter(o, [lo, hi] if lo and hi else (lo or hi), "band" if lo and hi else "high" if lo else "low", fs=SR, output="sos"), x, axis=0)
    cache = {}
    def son(nom, t, g=1.0, pan=0.0, pic=True, vit=1.0, dur=None):
        """Bruitage dont le point fort tombe à t (pic=False : son début). vit : vitesse de lecture (grave < 1 < aigu)."""
        if (nom, vit) not in cache:
            x, sr = sf.read(os.path.join(sons, nom + ".wav")); x = x.mean(1) if x.ndim > 1 else x
            cache[nom, vit] = np.interp(np.arange(0, len(x) - 1, vit * sr / SR), np.arange(len(x)), x)
        x = cache[nom, vit]
        if dur: x = x[:int(dur * SR)].copy(); k = min(len(x), int(0.08 * SR)); x[-k:] *= np.linspace(1, 0, k)
        pose("sons", x, t - (np.abs(x).argmax() / SR if pic else 0), g, pan)

    # ------------------------------------------------ instruments
    vus = {}
    def note(i, p, d, v):                                                      # même note, même force : relue une seule fois
        k = (i, p, round(d, 2), round(v * 12)); vus.setdefault(k, None)
        if vus[k] is None: vus[k] = S.note(i, p, d, vel=v)
        return vus[k]
    def frappe(i, var, v, tour=[0]):                                           # trois versions de chaque coup, à tour de rôle
        tour[0] += 1; k = (i, var, round(v * 10), tour[0] % 3)
        if k not in vus: vus[k] = S.hit(i, var, v)
        return vus[k]
    def env(n, a, r): e = np.ones(n); a, r = min(int(a * SR), n // 2), min(int(r * SR), n // 2); e[:a] = np.linspace(0, 1, a) ** 1.5; e[n - r:] *= np.linspace(1, 0, r) ** 1.5; return e
    def nappe(notes, t, d, g=0.05, ouvre=(260, 700), a=0.5, r=0.8):
        """Cordes graves de synthèse : dents de scie désaccordées dont le filtre s'ouvre."""
        g *= 2.1
        n = int(d * SR); tt = np.arange(n) / SR; x = np.zeros((n, 2))
        for p in notes:
            for c in range(7):
                y = 2 * ((S.hz(p) * 2 ** (rng.normal(0, 6) / 1200) * tt + rng.random()) % 1) - 1; pn = rng.uniform(-0.8, 0.8)
                x += np.stack([y * (1 - pn) / 2, y * (1 + pn) / 2], 1)
        A, Z = f(x, hi=ouvre[0]), f(x, hi=ouvre[1]); m = np.linspace(0, 1, n)[:, None]
        pose("musique", (A * (1 - m) + Z * m) * env(n, a, r)[:, None], t, g / len(notes) ** 0.5)
    def guitare(p, t, d=1.6, v=0.7, g=0.9, pan=-0.15, tremolo=0.35, crasse=1.6):
        x = note("electric_guitar", p, d, v); x = np.tanh(crasse * x / (np.abs(x).max() + 1e-9)) * np.abs(x).max()
        tt = np.arange(len(x)) / SR; x = f(x * (1 - tremolo * (0.5 + 0.5 * np.sin(2 * np.pi * 5.6 * tt))), 70, 3800)
        pose("musique", x, t, g, pan); pose("salle", x, t, g * 0.55, pan)
    def basse(p, t, d=0.5, v=0.7, g=0.95): pose("musique", f(note("electric_bass", p, d, v), hi=1400), t, g)
    def corde(p, t, d=0.9, v=0.55, g=0.5, pan=0.3): x = note("strumstick", p, d, v); pose("musique", x, t, g, pan); pose("salle", x, t, g * 0.35, pan)
    def harmonica(p, t, d, v=0.55, g=0.5):
        x = note("harmonica", p, d, v); tt = np.arange(len(x)) / SR; x = x * (1 - 0.18 * np.sin(2 * np.pi * 5.2 * tt) * np.minimum(1, tt / 0.6))
        pose("musique", x, t, g * 0.6, 0.12); pose("salle", x, t, g, 0.12)
    def pied(t, v=0.8, g=0.9):                                                  # grosse caisse d'orchestre + coup sourd
        x = frappe("gran_cassa", "hit", v)[:int(1.6 * SR)]; x = x * np.exp(-np.arange(len(x)) / SR / 0.45); pose("musique", x, t, g)
        tt = np.arange(int(0.4 * SR)) / SR; pose("musique", np.sin(2 * np.pi * np.cumsum(46 + 70 * np.exp(-tt * 30)) / SR) * np.exp(-tt * 9) * 0.5, t, g * v)
    def mains(t, v=0.7, g=0.75):
        x = frappe("claps", "group", v); pose("musique", x, t, g, -0.2); pose("musique", frappe("claps", "group", v * 0.9), t + 0.011, g * 0.8, 0.25); pose("salle", x, t, g * 0.5)
    def tom(t, v=0.7, var="low_mallet", g=0.8, pan=0.0): x = frappe("toms", var, v); pose("musique", x, t, g, pan); pose("salle", x, t, g * 0.3, pan)
    def grain(t, v=0.35, g=0.3): pose("musique", frappe("shaker", "down", v), t, g, 0.4)
    def impact(t, g=1.0):                                                       # un mot géant touche le sol
        son("choc", t, 0.42 * g, dur=1.6); son("presse_m", t, 0.50 * g); pied(t, 0.85, 0.75 * g)
    def chute(t, g=1.0): son("souffle", t - 0.07, 0.38 * g, vit=0.8); impact(t, g)

    def finir(voix, scenes, sortie):
        """voix : [(fichier, instant)] ou [(fichier, instant, début, fin)] pour n'en prendre qu'un extrait ; scenes : [(début, durée)]."""
        n = int(2.2 * SR); ir = np.stack([f(rng.standard_normal(n), 220, 4200) * np.exp(-np.arange(n) / SR / 0.42) for _ in range(2)], 1); ir /= np.sqrt((ir ** 2).sum(0)) * 1.6
        for c in (0, 1): bus["musique"][:, c] += fftconvolve(bus["salle"][:, c], ir[:, c])[:N]
        for fichier, instant, *coupe in voix:
            raw = subprocess.check_output(["ffmpeg", "-v", "error", *(["-ss", str(coupe[0]), "-to", str(coupe[1])] if coupe else []), "-i", fichier, "-af", "highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"])
            x = np.frombuffer(raw, np.float32).copy()
            if coupe: k = int(0.012 * SR); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
            pose("voix", x, instant, 1 / 1.2 / math.cos(math.pi / 4))
        rms = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
        v = bus["voix"]; parle = np.abs(v).max(1); parle = fftconvolve(parle, np.ones(2400) / 2400, "same") > 0.01
        if parle.any(): v *= 10 ** ((-17.0 - rms(v[parle])) / 20)                       # un essai peut être sans voix
        h = np.hanning(int(0.22 * SR)); e = np.clip(fftconvolve(parle.astype(float), h / h.sum(), "same"), 0, 1)[:, None]      # effacement sous la voix
        fond = bus["musique"] * (1 - 0.66 * e) * 0.84 + bus["sons"] * (1 - 0.46 * e) * 0.72 + bus["ambiance"]; x = v + fond
        for i, (d, l) in enumerate(scenes):                                         # voix au-dessus du fond : 7 dB au moins ; silences jamais vides
            q = slice(int(d * SR), int((d + l) * SR)); w = parle[q]
            if not w.any(): continue
            print(f"scène {i + 1:2d} : voix {rms(v[q][w]):6.1f}  fond sous la voix {rms(fond[q][w]):6.1f}  fond seul {rms(fond[q][~w]) if (~w).any() else 0:6.1f}")
        for k in bus: print(f"{k:9s} {rms(bus[k]):6.1f} dB efficace, crête {20 * np.log10(np.abs(bus[k]).max() + 1e-9):5.1f}")
        k = int(1.4 * SR); x[-k:] -= fond[-k:] * (1 - np.linspace(1, 0, k)[:, None] ** 1.2); x = x[:int(total * SR)]          # le fond s'éteint, la voix garde son niveau
        brut = sortie + ".wav"; sf.write(brut, np.clip(x * 0.5, -1, 1), SR, subtype="PCM_24")
        # niveau final : gain fixe (pas de pompage) puis limiteur, −15 LUFS et −1,5 dBTP au plus, une fois la vidéo encodée en AAC (elle ajoute environ 0,6 dB)
        mes = lambda f_: json.loads(subprocess.run(["ffmpeg", "-hide_banner", "-i", f_, "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr.rsplit("{", 1)[1].join(["{", ""]))
        g = -15.0 - float(mes(brut)["input_i"])
        for _ in range(3):
            subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", brut, "-af", f"volume={g:.2f}dB,aresample=192000,alimiter=limit=0.74:attack=4:release=60:level=false,aresample={SR}", "-c:a", "libmp3lame", "-b:a", "256k", sortie])
            m = mes(sortie); g += -15.0 - float(m["input_i"])
            if abs(float(m["input_i"]) + 15) < 0.3: break
        os.remove(brut); print("mixage :", m["input_i"], "LUFS, crête", m["input_tp"], "dBTP, dynamique", m["input_lra"], "LU")
    return SimpleNamespace(**locals())
