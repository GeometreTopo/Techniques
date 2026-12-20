"""013 · score, foley and voice → out/mix.wav (48 kHz stereo), from timeline.json and events.json.
Run with the Lemo-Opuscar library's Python:  "$LIB/.venv/bin/python" film/mix.py   (LIB in the environment)
Music: marimba, kalimba, shaker, woodblock, upright bass pizzicato (the style's acoustic palette), 100 bpm.
Two near-silences: after line 1 (the money alone) and the instant before the legend. Music ducked ~8 dB under the voice."""
import os, sys, json
import numpy as np, soundfile as sf
LIB = os.environ.get('LIB') or os.path.expanduser('~/lemo-opuscar'); sys.path.insert(0, LIB)
from core.audio import sampler as S
from core.audio.sfx import SR, add, compress, limit, whoosh, thump, ding, pop, click, lp, hp, bp, noise, norm

D = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(D)
TL = json.load(open(os.path.join(D, 'timeline.json'), encoding='utf-8')); K = TL['K']; DUR = TL['END']
EV = json.load(open(os.path.join(D, 'events.json')))['ev']
N = int(DUR * SR) + SR
S.seed(13); rng = np.random.default_rng(13)
st = {k: np.zeros((N, 2), np.float32) for k in ('music', 'foley', 'amb', 'voice')}
def put(k, x, t, g=1., pan=0.): add(st[k], np.asarray(x, np.float32), t, g, pan)
def mar(p, t, v=.6, d=1.2, pan=-.15, g=1.): put('music', S.note('marimba', p, d, vel=v), t, g, pan)
def kal(p, t, v=.6, d=1.6, pan=.2, g=1.): put('music', S.note('kalimba', p, d, vel=v), t, g, pan)
def bas(p, t, v=.7, d=.9, g=1.): put('music', S.note('upright_bass_pizz', p, d, vel=v), t, g, 0)
def hit(inst, var, t, v=.6, pan=0., g=1.): put('music', S.hit(inst, var, vel=v), t, g, pan)

B = .6; BAR = 2.4
CH = {'D': ['D3', 'A3', 'D4', 'F#4'], 'A': ['A2', 'E3', 'A3', 'C#4'], 'Bm': ['B2', 'F#3', 'B3', 'D4'], 'G': ['G2', 'D3', 'G3', 'B3']}
ROOT = {'D': 'D2', 'A': 'A1', 'Bm': 'B1', 'G': 'G1'}
PROG = ['D', 'A', 'Bm', 'G']
def groove(t0, t1, v=.5, shaker=True, bass=True, arp=True):
    b = 0; t = t0
    while t < t1 - 1e-6:
        ch = PROG[int((t - t0) // BAR) % 4]
        if bass and b % 4 == 0: bas(ROOT[ch], t, .62)
        if bass and b % 4 == 2: bas(CH[ch][0], t, .45)
        if arp: mar(CH[ch][[2, 3, 1, 3][b % 4]], t, v * (1 if b % 2 == 0 else .7), .8, pan=-.2, g=.8)
        if shaker:
            hit('shaker', 'down', t, .32, .35, .5); hit('shaker', 'up', t + B / 2, .22, .35, .4)
        t += B; b += 1

# ---------- A: coins (one kalimba note each, accelerating), plates on their words ----------
PENTA = ['D4', 'E4', 'F#4', 'A4', 'B4', 'D5', 'E5', 'F#5', 'A5', 'B5']
coins = [e for e in EV if e['type'] in ('coin', 'note')]
for i, e in enumerate(coins): kal(PENTA[min(i, 9) if i < 10 else 5 + (i % 5)], e['t'], .55 - .012 * min(i, 20), 1.0, pan=.3 * np.sin(i), g=.75)
groove(round(K['TITLE0'] / B) * B, K['L1END'] - .05, .45, shaker=True)
for e in EV:
    if e['type'] == 'plate': mar(['D3', 'F#3', 'A3', 'B3'][e['i'] - 1], e['t'], .7, 1.4, pan=0, g=1.)
# ---------- silence: the money alone (music stops; birds only) ----------
# ---------- B: advice ----------
kal('A4', K['CONSEILS'], .7, 1.8, g=.9); kal('D5', K['CONSEILS'] + .3, .6, 1.6, g=.8)
groove(K['ROUTE0'], K['L2END'] + .3, .38, shaker=True, bass=True)
for e in EV:
    if e['type'] == 'step': kal(['F#5', 'A5', 'D6'][e['i']], e['t'], .7, 1.4, pan=.1, g=.9)
# ---------- C: verified and followed ----------
groove(K['L2END'] + .3, K['CONTACT0'] - .05, .34, shaker=True, bass=True, arp=True)
for e in EV:
    if e['type'] == 'check': kal('D6', e['t'], .55, 1.8, g=.7); kal('A5', e['t'] + .1, .45, 1.6, g=.6)
# ---------- D: pull-out, one note per station, final chord under the legend ----------
for i, p in enumerate(['D5', 'F#5', 'A5', 'D6']): kal(p, K['CONTACT0'] + .15 + i * .3, .6, 1.8, pan=-.3 + .2 * i, g=.85)
for p in ['D3', 'A3', 'D4', 'F#4', 'A4']: mar(p, K['LEGEND'], .55, 3.5, g=.75)
bas('D2', K['LEGEND'], .7, 2.5)
for i in range(6): hit('shaker', 'down', K['LEGEND'] + .6 + i * B, .2, .35, .35)

# ---------- foley (by material): coin clinks, wooden plates, bornes into earth, blocks, ticks, paper ----------
def clink(f=2600):
    d = .25; t = np.arange(int(d * SR)) / SR
    x = sum(a * np.sin(2 * np.pi * f * r * t + rng.random() * 6) * np.exp(-t / tau) for r, tau, a in [(1, .09, 1), (2.76, .05, .5), (5.4, .03, .25)])
    return norm(x + hp(noise(d), 4000) * np.exp(-t / .003) * .3)
for e in EV:
    t = e['t']
    if e['type'] == 'coin': put('foley', clink(2300 + 400 * rng.random()), t, .32, .2 * rng.standard_normal())
    elif e['type'] == 'note': put('foley', norm(bp(noise(.12), 900, 4500) * np.exp(-np.arange(int(.12 * SR)) / SR / .02)), t, .25)
    elif e['type'] == 'plate': put('foley', thump(.8, 90), t, .5); put('foley', click(.6, .6), t + .02, .25)
    elif e['type'] == 'guide': put('foley', pop(.8), t, .35)
    elif e['type'] == 'route': put('foley', click(1.4, .8), t, .4)
    elif e['type'] == 'step': put('foley', ding(.6), t, .22)
    elif e['type'] == 'borne': put('foley', thump(.9, 60), t, .6, -.2 + .15 * e['i']); put('foley', norm(lp(noise(.18), 700) * np.exp(-np.arange(int(.18 * SR)) / SR / .04)), t + .01, .3)
    elif e['type'] in ('floor', 'roof'): put('foley', thump(.8, 110), t, .45); put('foley', click(.8, .7), t + .03, .3)
    elif e['type'] == 'lot': put('foley', click(1.1 + .1 * e['i'], .5), t, .22, .3)
    elif e['type'] == 'check': put('foley', ding(.7), t, .3)
    elif e['type'] == 'pullout': put('foley', whoosh(.9, .9), t - .1, .35)
    elif e['type'] == 'legend': put('foley', norm(bp(noise(.35), 1500, 6000) * np.sin(np.pi * np.arange(int(.35 * SR)) / (.35 * SR))), t, .2)

# ---------- ambience: light wind + birds, very low (high band kept down under speech) ----------
wind = lp(np.cumsum(noise(DUR + 1)) * .02, 500); wind = norm(wind - np.convolve(wind, np.ones(4800) / 4800, 'same')) * .5
st['amb'][:len(wind), 0] += wind[:N] * .05; st['amb'][:len(wind), 1] += wind[:N] * .05
for i in range(int(DUR / 2.3)):
    t0 = 1 + i * 2.3 + rng.random(); d = .12; tt = np.arange(int(d * SR)) / SR
    chirp = np.sin(2 * np.pi * (3200 + 900 * np.sin(tt * 60)) * tt) * np.sin(np.pi * tt / d) ** 2
    put('amb', chirp, t0, .025, rng.uniform(-.7, .7))

# ---------- voice (voix E), compressed, placed per timeline ----------
for v in TL['V']:
    x, sr = sf.read(os.path.join(P, v['file']), dtype='float32')
    if x.ndim > 1: x = x.mean(1)
    if sr != SR:
        import soxr; x = soxr.resample(x, sr, SR)
    x = compress(norm(x, .9), .3, 3.0); put('voice', x, v['at'], 1.0, 0)

# ---------- mix: music ducked ~8 dB under the voice; balance by RMS ----------
vo = np.abs(st['voice']).mean(1); env = np.convolve(vo, np.ones(int(.12 * SR)) / int(.12 * SR), 'same')
duck = 1 - .6 * np.clip(env / (env.max() * .25 + 1e-9), 0, 1)
duck = np.convolve(duck, np.ones(int(.08 * SR)) / int(.08 * SR), 'same')[:, None]
rms = lambda x: np.sqrt((x ** 2).mean() + 1e-12)
voice = st['voice'] / (rms(st['voice'][st['voice'] != 0]) + 1e-9) * .12
music = S.room(st['music'], size=.35, mix=.14) if hasattr(S, 'room') else st['music']
music = music[:N] / (rms(music) + 1e-9) * .045 * duck
foley = st['foley'] / (rms(st['foley']) + 1e-9) * .03 * (.75 + .25 * duck)
amb = st['amb'] * .8
mix = voice + music + foley + amb
mix = limit(mix / (np.abs(mix).max() + 1e-9) * .89, .89)
os.makedirs(os.path.join(D, 'out'), exist_ok=True)
sf.write(os.path.join(D, 'out', 'mix.wav'), mix[:int(DUR * SR)].astype(np.float32), SR)
print('mix.wav', round(DUR, 2), 's; instruments:', S.credits(['marimba', 'kalimba', 'shaker', 'upright_bass_pizz']) if hasattr(S, 'credits') else '')
