"""Audio de synthèse, libre de droits : musique de fond et bruitages synchronisés (pop, coche, tampon, frappe, clic…).

Tout est calculé (numpy), aucune banque de sons externe : rien à télécharger, aucun droit à gérer.
"""
import math, wave
import numpy as np

SR = 48000


def ecrire_wav(p, x, sr=SR):
    x = np.asarray(x, dtype=np.float64)
    st = x if x.ndim == 2 else np.repeat(x[:, None], 2, axis=1)
    st = (np.clip(st, -1, 1) * 32767).astype(np.int16)
    with wave.open(p, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(st.tobytes())


def _bruit(n, f0, f1, rng, sr=SR):
    """Bruit filtré dans la bande [f0, f1] (par FFT)."""
    x = rng.standard_normal(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / sr)
    X[(f < f0) | (f > f1)] = 0
    y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)


def _glissando(f0, f1, d, vitesse, sr=SR):
    t = np.arange(int(d * sr)) / sr
    f = f1 + (f0 - f1) * np.exp(-t * vitesse)
    return t, np.sin(2 * np.pi * np.cumsum(f) / sr)


def _note(f, d, sr=SR):
    t = np.arange(int(d * sr)) / sr
    return t, np.sin(2 * np.pi * f * t)


def son(nom, var=0, sr=SR):
    rng = np.random.default_rng(17 + var)
    if nom == "pop":
        t, s = _glissando(950, 330, 0.13, 32); return s * np.exp(-t * 36) * 0.8 + _bruit(len(t), 2000, 7000, rng) * np.exp(-t * 160) * 0.12
    if nom == "message":
        t = np.arange(int(0.2 * sr)) / sr
        s = np.sin(2 * np.pi * np.cumsum(650 + 600 * (1 - np.exp(-t * 40))) / sr)
        return s * np.exp(-t * 22) * 0.7
    if nom == "ding":
        t = np.arange(int(0.75 * sr)) / sr
        s = np.sin(2 * np.pi * 1567.98 * t) + 0.35 * np.sin(2 * np.pi * 2349.32 * t) + 0.12 * np.sin(2 * np.pi * 3135.96 * t)
        return s * np.minimum(1, t / 0.003) * np.exp(-t * 6.5) * 0.45
    if nom == "erreur":
        t, s = _glissando(240, 170, 0.22, 10); s = s + 0.3 * np.sin(2 * np.pi * 3 * np.cumsum(170 + 70 * np.exp(-t * 10)) / sr)
        return s * np.minimum(1, t / 0.005) * np.exp(-t * 14) * 0.6
    if nom == "tampon":
        t, s = _glissando(120, 46, 0.45, 22)
        x = s * np.exp(-t * 11) * 1.0 + _bruit(len(t), 90, 1400, rng) * np.exp(-t * 30) * 0.55 + _bruit(len(t), 2000, 6000, rng) * np.exp(-t * 90) * 0.25
        return x * 0.9
    if nom == "papier":
        n = int(0.34 * sr); t = np.arange(n) / sr
        return _bruit(n, 1500, 7000, rng) * np.sin(np.pi * t / t[-1]) ** 2 * 0.38
    if nom == "frappe":
        n = int(0.04 * sr); t = np.arange(n) / sr
        return (_bruit(n, 1800, 8000, rng) * np.exp(-t * 210) * 0.55 + np.sin(2 * np.pi * (1100 + 150 * (var % 5)) * t) * np.exp(-t * 320) * 0.35)
    if nom == "clic":
        n = int(0.11 * sr); t = np.arange(n) / sr; x = _bruit(n, 2500, 9000, rng) * np.exp(-t * 420) * 0.7
        k = int(0.065 * sr); x[k:] += _bruit(n - k, 2500, 9000, rng) * np.exp(-t[:n - k] * 420) * 0.4
        return x
    if nom == "alerte":
        out = []
        for f, d in ((784, 0.13), (587.3, 0.18)):
            t, s = _note(f, d); s = s + 0.25 * np.sin(2 * np.pi * 3 * f * t)
            out.append(s * np.minimum(1, t / 0.006) * np.minimum(1, (d - t) / 0.03) * 0.42); out.append(np.zeros(int(0.035 * sr)))
        return np.concatenate(out)
    if nom == "trace":
        n = int(1.2 * sr); t = np.arange(n) / sr
        return _bruit(n, 2500, 6500, rng) * (0.55 + 0.45 * np.sin(2 * np.pi * 9 * t)) * np.sin(np.pi * t / t[-1]) ** 0.5 * 0.18
    if nom == "glisse":
        n = int(0.5 * sr); t = np.arange(n) / sr
        x = _bruit(n, 500, 3500, rng) * (t / t[-1]) ** 1.5 * np.exp(-np.maximum(0, t - 0.42) * 40) * 0.3
        return x + np.sin(2 * np.pi * np.cumsum(300 + 400 * t / t[-1]) / sr) * 0.12 * (t / t[-1])
    if nom == "grave":
        n = int(1.3 * sr); t = np.arange(n) / sr
        return (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 82.4 * t)) * np.sin(np.pi * t / t[-1]) ** 2 * 0.5
    if nom == "whoosh":
        n = int(0.55 * sr); t = np.arange(n) / sr; x = np.zeros(n)
        for f0, f1, g in ((300, 1200, 1.0), (1200, 3500, 0.6)):
            x += _bruit(n, f0, f1, rng) * g
        return x * np.sin(np.pi * t / t[-1]) ** 2 * 0.32
    raise KeyError(nom)


def piste_bruitages(p, evenements, duree, sr=SR):
    """evenements : [(instant_s, nom, volume)] -> fichier WAV stéréo de la durée de la vidéo."""
    out = np.zeros(int((duree + 1.5) * sr)); cache = {}
    for i, (T, nom, vol) in enumerate(sorted(evenements)):
        cle = (nom, i % 6 if nom == "frappe" else 0)
        if cle not in cache: cache[cle] = son(nom, var=cle[1])
        s = cache[cle]; a = int(max(0.0, T) * sr); b = min(len(out), a + len(s))
        if a < len(out): out[a:b] += s[:b - a] * vol
    pk = np.abs(out).max()
    if pk > 0.95: out *= 0.95 / pk
    ecrire_wav(p, out, sr)


def _mf(m): return 440.0 * 2 ** ((m - 69) / 12)


def synth_musique(p, duree, sr=SR, tempo=96):
    """Fond musical sans droits : nappe (la m – fa – do – sol), arpège pincé, basse douce, batterie légère
    qui entre après 2 mesures et sort 2 mesures avant la fin."""
    temps = 60 / tempo; mesure = 4 * temps
    n = int((duree + 3) * sr); out = np.zeros(n)
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    nb = int(duree / mesure) + 2; rng = np.random.default_rng(3)
    clap = _bruit(int(0.2 * sr), 900, 5000, rng); shk = _bruit(int(0.08 * sr), 6000, 14000, rng)
    tk, kick = _glissando(150, 46, 0.32, 28); kick = kick * np.exp(-tk * 9)
    for i in range(nb):
        a = int(i * mesure * sr); acc = prog[i % 4]
        L = int((mesure + 0.9) * sr); t = np.arange(L) / sr
        env = np.minimum(1, t / 0.7) * np.where(t < mesure, 1.0, np.exp(-(t - mesure) * 5))
        nappe = sum(np.sin(2 * np.pi * _mf(m - 12) * t) + 0.35 * np.sin(2 * np.pi * 2 * _mf(m - 12) * t + 0.3)
                    + 0.12 * np.sin(2 * np.pi * 3 * _mf(m - 12) * t + 0.7) for m in acc)
        b = min(n, a + L); out[a:b] += (env * nappe * 0.05)[:b - a]
        motif = [0, 1, 2, 1, 0, 2, 1, 2]
        for j in range(8):
            s0 = a + int(j * temps / 2 * sr); f = _mf(acc[motif[j]] + 12); Lp = int(0.5 * sr); tt = np.arange(Lp) / sr
            pl = (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * 7.5) * (0.045 if j % 2 == 0 else 0.032)
            b = min(n, s0 + Lp)
            if s0 < n: out[s0:b] += pl[:b - s0]
        for j in range(4):
            s0 = a + int(j * temps * sr); Lb = int(temps * sr); tt = np.arange(Lb) / sr
            ba = np.sin(2 * np.pi * _mf(acc[0] - 24) * tt) * np.exp(-tt * 3) * 0.10
            b = min(n, s0 + Lb)
            if s0 < n: out[s0:b] += ba[:b - s0]
        if 2 <= i < nb - 3:
            for j in range(4):
                s0 = a + int(j * temps * sr)
                if j % 2 == 0:
                    b = min(n, s0 + len(kick))
                    if s0 < n: out[s0:b] += kick[:b - s0] * 0.30
                else:
                    tt = np.arange(len(clap)) / sr; cl = clap * np.exp(-tt * 28) * 0.06
                    b = min(n, s0 + len(cl))
                    if s0 < n: out[s0:b] += cl[:b - s0]
            for j in range(8):
                s0 = a + int(j * temps / 2 * sr); tt = np.arange(len(shk)) / sr
                sh = shk * np.exp(-tt * 55) * (0.035 if j % 2 else 0.018)
                b = min(n, s0 + len(sh))
                if s0 < n: out[s0:b] += sh[:b - s0]
    out = out / (np.abs(out).max() + 1e-9) * 0.6
    ecrire_wav(p, out[:int((duree + 1) * sr)], sr)
