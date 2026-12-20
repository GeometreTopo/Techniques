"""Timeline of film 013, from the voice: where each line is placed, the cue words, the subtitle cues.
python3 film/tools/timeline.py   (from the project folder)  →  film/timeline.json
The voice is audio/sceneNN.wav (voix E, VoxCPM2, copied from audio-libre/scenes) with its word times (sceneNN.json)."""
import json, os, re, difflib, subprocess, unicodedata

P = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))      # project folder
SC = os.path.join(P, 'audio')                                                       # voix E retenue (copie de audio-libre/scenes)
SB = json.load(open(os.path.join(P, 'storyboard.json'), encoding='utf-8'))
LINES = [s['sous_titre'] for s in SB['scenes']]                                       # with *emphasis*

START = 1.0                     # first word of line 1 (the coins fall before)
GAPS = [1.15, .55, .6]          # silence after lines 1, 2, 3 (the breath before « Il vous faut… » is the longest)
HOLD = 4.6                      # legend held after the last word


def norm(w): return re.sub(r"[^a-z0-9']", '', unicodedata.normalize('NFD', w.lower()).encode('ascii', 'ignore').decode())


def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))


def mapped(expected, heard):
    """One time per expected word: heard words matched in order (difflib), the gaps filled by interpolation."""
    E, Hn = [norm(w) for w in expected], [norm(w['text']) for w in heard]
    t = [None] * len(E)
    for a, b, n in difflib.SequenceMatcher(None, E, Hn, autojunk=False).get_matching_blocks():
        for i in range(n): t[a + i] = (heard[b + i]['start'], heard[b + i]['end'])
    if len(E) == len(Hn):                                                                 # same count: index mapping fills the rest
        for i in range(len(E)):
            if t[i] is None: t[i] = (heard[i]['start'], heard[i]['end'])
    known = [i for i in range(len(E)) if t[i]]
    for i in range(len(E)):
        if t[i] is None:
            lo = max([k for k in known if k < i], default=None); hi = min([k for k in known if k > i], default=None)
            a = t[lo][1] if lo is not None else heard[0]['start']; b = t[hi][0] if hi is not None else heard[-1]['end']
            n = (hi if hi is not None else len(E)) - (lo if lo is not None else -1)
            f = (i - (lo if lo is not None else -1)) / n; s = a + (b - a) * f; t[i] = (s, s + (b - a) / n)
    return t


V, at = [], 0.0
for i, line in enumerate(LINES):
    j = json.load(open(os.path.join(SC, f'scene{i + 1:02d}.json'), encoding='utf-8'))
    words = line.replace('*', '').split()
    tm = mapped(words, j['words'])
    if i == 0: at = START - tm[0][0]
    else: at = V[-1]['end'] + GAPS[i - 1] - tm[0][0]
    w = [{'w': words[k], 't0': round(at + tm[k][0], 3), 't1': round(at + tm[k][1], 3)} for k in range(len(words))]
    V.append({'file': f'audio/scene{i + 1:02d}.wav', 'at': round(at, 3), 'len': dur(os.path.join(SC, f'scene{i + 1:02d}.wav')),
              'start': w[0]['t0'], 'end': w[-1]['t1'], 'words': w, 'line': line})


def word(li, key, n=1, field='t0'):
    c = 0
    for w in V[li]['words']:
        if norm(w['w']).startswith(norm(key)):
            c += 1
            if c == n: return w[field]
    raise SystemExit(f'cue word not found: {key} in line {li + 1}')


L1, L2, L3, L4 = range(4)
K = {}
K['TITLE0'] = word(L1, 'Avoir'); K['HOOK1'] = max(1.9, word(L1, "l'argent"))
K['SEC'] = word(L1, 'sécurité'); K['LOT'] = word(L1, 'lotissement'); K['CON'] = word(L1, 'construction'); K['AUT'] = word(L1, 'autre')
K['L1END'] = V[L1]['end']; K['L2START'] = V[L2]['start']
K['CONSEILS'] = word(L2, 'conseils'); K['ROUTE0'] = word(L2, 'conseils', field='t1')
K['STEP1'] = word(L2, 'accompagner'); K['STEP2'] = word(L2, 'chaque'); K['STEP3'] = word(L2, 'étape', field='t1') + .05
K['L2END'] = V[L2]['end']
K['GT'] = word(L3, 'Géomètre'); K['VERIF0'] = word(L3, 'terrain'); K['VERIF'] = word(L3, 'vérifié'); K['VERIF1'] = word(L3, 'vérifié', field='t1')
b0, b3 = word(L3, 'terrain'), word(L3, 'vérifié') + .1
K['BORNES'] = [round(b0 + (b3 - b0) * f, 3) for f in (0, .33, .66, 1)]
K['SUIVI0'] = word(L3, 'projet'); K['SUIVI'] = word(L3, 'suivi')
K['FLOORS'] = [round(K['SUIVI0'] + .05, 3), round((K['SUIVI0'] + K['SUIVI']) / 2 + .05, 3), round(K['SUIVI'] + .15, 3)]
K['LOTCUT0'] = K['SUIVI0']; K['LOTCUT1'] = V[L3]['end'] + .2
K['SUIVI1'] = V[L3]['end'] + .3
K['CONTACT0'] = V[L4]['start'] - .1; K['LEGEND'] = word(L4, 'Géomètre') - .15
END = round(V[L4]['end'] + HOLD, 2)
K = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in K.items()}


# subtitle cues: one line each, cut where the sentence breathes (written out, so no cue ends on « pour » or « de »)
CUES = [["Avoir de l'argent ne suffit pas", "pour réussir un projet", "de sécurité foncière, de lotissement,", "de construction ou autre."],
        ["Il vous faut de bons conseils", "pour vous accompagner à chaque étape."],
        ["Avec Géomètre Topo,", "votre terrain est vérifié", "et votre projet est suivi."],
        ["Contactez Géomètre Topo sur WhatsApp."]]


def chunks_fixed(words, li):
    out, k = [], 0
    for c in CUES[li]:
        n = len(c.split()); out.append(words[k:k + n]); k += n
    assert k == len(words) and all(' '.join(x['w'] for x in o) == c for o, c in zip(out, CUES[li])), f'cues of line {li + 1} do not match the script'
    return out


def chunks(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if w['w'].endswith(',') or w['w'].endswith('.'): out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for c in out:
        while len(' '.join(x['w'] for x in c)) > 38:
            best = min(range(1, len(c)), key=lambda k: abs(len(' '.join(x['w'] for x in c[:k])) - len(' '.join(x['w'] for x in c[k:]))))
            res.append(c[:best]); c = c[best:]
        res.append(c)
    # merge a short tail (< 14 characters) into the previous cue when it still fits
    merged = []
    for c in res:
        if merged and len(' '.join(x['w'] for x in c)) < 14 and len(' '.join(x['w'] for x in merged[-1] + c)) <= 40: merged[-1] = merged[-1] + c
        else: merged.append(c)
    return merged


def parts(text, line):
    em = set(norm(w) for seg in re.findall(r'\*([^*]+)\*', line) for w in seg.split())
    out = []
    for i, w in enumerate(text.split()):
        s = ('' if i == 0 else ' ') + w; e = norm(w) in em
        if out and out[-1]['em'] == e: out[-1]['s'] += s
        else: out.append({'s': s, 'em': e})
    return out


SUBS = []
for li, v in enumerate(V):
    cs = chunks_fixed(v['words'], li)
    nxt = V[li + 1]['start'] - .05 if li + 1 < len(V) else END - .3
    for ci, c in enumerate(cs):
        t0 = c[0]['t0'] - .05
        t1 = cs[ci + 1][0]['t0'] - .05 if ci + 1 < len(cs) else min(nxt, c[-1]['t1'] + .6)
        if li == len(V) - 1 and ci == len(cs) - 1: t1 = min(END - .3, c[-1]['t1'] + 1.6)
        text = ' '.join(x['w'] for x in c)
        SUBS.append({'t0': round(t0, 3), 't1': round(t1, 3), 'text': text, 'parts': parts(text, v['line'])})

json.dump({'END': END, 'K': K, 'V': [{k: x[k] for k in ('file', 'at', 'len', 'start', 'end')} for x in V], 'SUBS': SUBS},
          open(os.path.join(P, 'film', 'timeline.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'END {END} s')
for s in SUBS: print(f"  {s['t0']:6.2f}–{s['t1']:6.2f}  {s['text']}")
print({k: K[k] for k in ('SEC', 'LOT', 'CON', 'AUT', 'L1END', 'CONSEILS', 'STEP1', 'STEP2', 'STEP3', 'VERIF', 'SUIVI', 'CONTACT0', 'LEGEND')})
