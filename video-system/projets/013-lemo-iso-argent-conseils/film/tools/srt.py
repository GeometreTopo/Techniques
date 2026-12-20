"""Burned-in subtitles exported as out/subtitles_fr.srt (from timeline.json)."""
import json, os
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TL = json.load(open(os.path.join(D, 'timeline.json'), encoding='utf-8'))
ts = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"
out = [f"{i + 1}\n{ts(c['t0'])} --> {ts(c['t1'])}\n{c['text']}\n" for i, c in enumerate(TL['SUBS'])]
os.makedirs(os.path.join(D, 'out'), exist_ok=True)
open(os.path.join(D, 'out', 'subtitles_fr.srt'), 'w', encoding='utf-8').write('\n'.join(out)); print(len(out), 'cues')
