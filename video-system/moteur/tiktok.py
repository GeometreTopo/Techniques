#!/usr/bin/env python3
"""TikTok (@Geometre_Topo_) : la vidéo du jour et son texte, d'après tiktok/calendrier.json (une vidéo par jour, 18 h).
Envoi par Composio (compte relié le 21 décembre 2026, clé de projet ajoutée par le proxy à backend.composio.dev) :
brouillon dans la boîte de réception TikTok, ou publication si TikTok l'accepte (docs/PUBLICATION.md, « TikTok »).
    python3 moteur/tiktok.py jour [AAAA-MM-JJ]     prépare sortie/tiktok/<date>-<nom>.mp4 et .txt (défaut : aujourd'hui, Cameroun)
    python3 moteur/tiktok.py envoyer [AAAA-MM-JJ] [--publier]   envoie la vidéo du jour sur TikTok (brouillon par défaut)
    python3 moteur/tiktok.py liste                 le calendrier
Sources : « projet » = projets/<p>/instagram.mp4 ou video.mp4 ; « facebook » = vidéo de la Page, téléchargée en qualité
d'origine (yt-dlp). Fichier allégé comme la 012 (H.264, CRF 25, 2 Mb/s au plus) : TikTok réencode de toute façon.
"""
import datetime, json, os, shutil, subprocess, sys, tempfile
from zoneinfo import ZoneInfo

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAL = os.path.join(RACINE, 'tiktok', 'calendrier.json')
SORTIE = os.path.join(RACINE, 'sortie', 'tiktok')


def leger(src, dst):
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', src, '-c:v', 'libx264', '-preset', 'slow',
                    '-crf', '25', '-maxrate', '2000k', '-bufsize', '4000k', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k',
                    '-movflags', '+faststart', dst], check=True)


def facebook(video_id, dst):
    ytdlp = [shutil.which('yt-dlp')] if shutil.which('yt-dlp') else ['uvx', 'yt-dlp']
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(ytdlp + ['-q', '--no-warnings', '-f', 'bv*[height<=1920]+ba/b', '--merge-output-format', 'mp4',
                                '-o', os.path.join(tmp, 'v.%(ext)s'), f'https://www.facebook.com/reel/{video_id}/'], check=True)
        leger(next(os.path.join(tmp, f) for f in os.listdir(tmp) if f.startswith('v.')), dst)


def jour(date):
    cal = json.load(open(CAL, encoding='utf-8'))
    e = next((x for x in cal if x['date'] == date), None)
    if not e: print(f'rien au calendrier le {date}'); return None, None
    os.makedirs(SORTIE, exist_ok=True)
    base = os.path.join(SORTIE, f"{date}-{e['nom']}")
    if not os.path.exists(base + '.mp4'):
        if e['source'] == 'projet':
            p = os.path.join(RACINE, 'projets', e['projet'])
            leger(next(os.path.join(p, f) for f in ('instagram.mp4', 'video.mp4') if os.path.exists(os.path.join(p, f))), base + '.mp4')
        else:
            facebook(e['facebook'], base + '.mp4')
    open(base + '.txt', 'w', encoding='utf-8').write(e['texte'][:2200] + '\n')     # TikTok : 2 200 caractères au plus
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', base + '.mp4']))
    print(f"{date} {e['heure']} · {e['titre']}\n{base}.mp4 ({d:.0f} s, {os.path.getsize(base + '.mp4') / 1e6:.1f} Mo)\n{base}.txt")
    return e, base


def envoyer(date, publier=False):
    import hashlib, requests
    e, base = jour(date)
    if not e: return
    B = 'https://backend.composio.dev/api/v3'                     # la clé de projet est ajoutée par le proxy, jamais ici
    T = json.load(open(os.path.join(RACINE, 'marque', 'marque.json'), encoding='utf-8'))['reseaux']['tiktok']
    data = open(base + '.mp4', 'rb').read()
    r = requests.post(f'{B}/files/upload/request', json={'toolkit_slug': 'tiktok', 'tool_slug': 'TIKTOK_UPLOAD_VIDEO',
                      'filename': os.path.basename(base) + '.mp4', 'mimetype': 'video/mp4', 'md5': hashlib.md5(data).hexdigest()}, timeout=60)
    r.raise_for_status(); f = r.json()
    requests.put(f['new_presigned_url'], data=data, headers={'Content-Type': 'video/mp4'}, timeout=600).raise_for_status()
    r = requests.post(f"{B}/tools/execute/TIKTOK_UPLOAD_VIDEO", timeout=600, json={
        'connected_account_id': T['composio_compte'], 'user_id': T['composio_utilisateur'],
        'arguments': {'file_to_upload': {'name': os.path.basename(base) + '.mp4', 'mimetype': 'video/mp4', 's3key': f['key']},
                      'caption': e['texte'][:2200], 'publish': publier}})
    out = r.json()
    if not out.get('successful'): sys.exit(f"TikTok refuse : {out.get('error')}")
    print('TikTok :', json.dumps(out.get('data'), ensure_ascii=False)[:800])


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'liste':
        for x in json.load(open(CAL, encoding='utf-8')): print(x['date'], x['heure'], x['source'], '·', x['titre'])
    elif len(sys.argv) > 1 and sys.argv[1] in ('jour', 'envoyer'):
        args = [a for a in sys.argv[2:] if not a.startswith('--')]
        date = args[0] if args else datetime.datetime.now(ZoneInfo('Africa/Douala')).date().isoformat()
        jour(date) if sys.argv[1] == 'jour' else envoyer(date, '--publier' in sys.argv)
    else:
        print(__doc__)
