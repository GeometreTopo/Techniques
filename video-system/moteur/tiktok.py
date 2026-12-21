#!/usr/bin/env python3
"""TikTok (@geometre_.topo_) : la vidéo du créneau et son texte, d'après tiktok/calendrier.json (12 h et 18 h).
Envoi par Composio (compte relié le 21 décembre 2026, clé de projet ajoutée par le proxy à backend.composio.dev) :
brouillon dans la boîte de réception TikTok, ou publication si TikTok l'accepte (docs/PUBLICATION.md, « TikTok »).
    python3 moteur/tiktok.py jour [AAAA-MM-JJ] [HH:MM]      prépare sortie/tiktok/<date>-<HH>h-<nom>.mp4 et .txt
    python3 moteur/tiktok.py envoyer [--publier]            envoie tout ce qui est échu et pas encore parti (brouillon par défaut)
    python3 moteur/tiktok.py envoyer AAAA-MM-JJ HH:MM [--publier]       envoie ce créneau, même s'il est déjà parti
Défaut de « jour » : aujourd'hui (heure du Cameroun), créneau de 12 h avant 15 h, sinon celui de 18 h.
    python3 moteur/tiktok.py liste                 le calendrier
Sources : « projet » = projets/<p>/instagram.mp4 ou video.mp4 ; « facebook » = vidéo de la Page, téléchargée en qualité
d'origine (yt-dlp). Fichier allégé comme la 012 (H.264, CRF 25, 2 Mb/s au plus) : TikTok réencode de toute façon.
"""
import datetime, json, os, re, shutil, subprocess, sys, tempfile
from zoneinfo import ZoneInfo

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAL = os.path.join(RACINE, 'tiktok', 'calendrier.json')
SORTIE = os.path.join(RACINE, 'sortie', 'tiktok')
SUIVI = os.path.join(RACINE, 'tiktok', 'publications.json')


def journal():
    return json.load(open(SUIVI, encoding='utf-8')) if os.path.exists(SUIVI) else []


def dus(maintenant):
    """Créneaux échus (à 15 min près) et pas encore partis. Le plus récent d'abord : une vidéo en échec ne bloque pas les autres."""
    partis = {(x['date'], x['heure']) for x in journal() if x['etat'] != 'FAILED'}
    limite = (maintenant + datetime.timedelta(minutes=15)).strftime('%Y-%m-%d %H:%M')
    cal = [(x['date'], x['heure']) for x in json.load(open(CAL, encoding='utf-8'))]
    return [c for c in reversed(cal) if ' '.join(c) <= limite and c not in partis]


def texte(e):
    """TikTok accepte 5 hashtags (« Maximum 5 hashtags ») et 2 200 caractères au plus : on garde les premiers."""
    t = e['texte']
    for m in reversed(list(re.finditer(r'\s*#\w+', t))[5:]): t = t[:m.start()] + t[m.end():]
    return t[:2200].rstrip()


def leger(src, dst):
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', src,
                    '-vf', "scale='max(720,iw)':-2",      # TikTok refuse moins de 360 px de large : une ancienne vidéo en fait 352
                    '-c:v', 'libx264', '-preset', 'slow',
                    '-crf', '25', '-maxrate', '2000k', '-bufsize', '4000k', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k',
                    '-movflags', '+faststart', dst], check=True)


def facebook(video_id, dst):
    ytdlp = [shutil.which('yt-dlp')] if shutil.which('yt-dlp') else ['uvx', 'yt-dlp']
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(ytdlp + ['-q', '--no-warnings', '-f', 'bv*[height<=1920]+ba/b', '--merge-output-format', 'mp4',
                                '-o', os.path.join(tmp, 'v.%(ext)s'), f'https://www.facebook.com/reel/{video_id}/'], check=True)
        leger(next(os.path.join(tmp, f) for f in os.listdir(tmp) if f.startswith('v.')), dst)


def jour(date, heure):
    cal = json.load(open(CAL, encoding='utf-8'))
    e = next((x for x in cal if x['date'] == date and x['heure'] == heure), None)
    if not e: print(f'rien au calendrier le {date} à {heure}'); return None, None
    os.makedirs(SORTIE, exist_ok=True)
    base = os.path.join(SORTIE, f"{date}-{heure[:2]}h-{e['nom']}")
    if not os.path.exists(base + '.mp4'):
        if e['source'] == 'projet':
            p = os.path.join(RACINE, 'projets', e['projet'])
            leger(next(os.path.join(p, f) for f in ('instagram.mp4', 'video.mp4') if os.path.exists(os.path.join(p, f))), base + '.mp4')
        else:
            facebook(e['facebook'], base + '.mp4')
    open(base + '.txt', 'w', encoding='utf-8').write(texte(e) + '\n')
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', base + '.mp4']))
    print(f"{date} {e['heure']} · {e['titre']}\n{base}.mp4 ({d:.0f} s, {os.path.getsize(base + '.mp4') / 1e6:.1f} Mo)\n{base}.txt")
    return e, base


def envoyer(date, heure, publier=False):
    import time, requests
    e, base = jour(date, heure)
    if not e: return
    T = json.load(open(os.path.join(RACINE, 'marque', 'marque.json'), encoding='utf-8'))['reseaux']['tiktok']

    def tiktok(chemin, corps):   # API TikTok par le relais Composio, qui ajoute le jeton du compte relié (clé de projet : proxy)
        r = requests.post('https://backend.composio.dev/api/v3/tools/execute/proxy', timeout=120, json={
            'connected_account_id': T['composio_compte'], 'user_id': T['composio_utilisateur'],
            'endpoint': 'https://open.tiktokapis.com' + chemin, 'method': 'POST', 'body': corps})
        d = r.json() or {}; x = d.get('data') or {}
        if r.status_code != 200 or (x.get('error') or {}).get('code', 'ok') != 'ok':
            sys.exit(f'TikTok refuse ({chemin}) : {json.dumps(d, ensure_ascii=False)[:600]}')
        return x.get('data') or {}

    data = open(base + '.mp4', 'rb').read(); n = len(data)
    assert n <= 64e6, 'plus de 64 Mo : il faudrait envoyer en plusieurs morceaux'
    src = {'source': 'FILE_UPLOAD', 'video_size': n, 'chunk_size': n, 'total_chunk_count': 1}
    if publier:
        info = tiktok('/v2/post/publish/creator_info/query/', {})
        assert 'PUBLIC_TO_EVERYONE' in info.get('privacy_level_options', []), f'publication publique refusée : {info}'
        init = tiktok('/v2/post/publish/video/init/', {'source_info': src, 'post_info': {
            'title': texte(e), 'privacy_level': 'PUBLIC_TO_EVERYONE', 'video_cover_timestamp_ms': 1000}})
    else:
        init = tiktok('/v2/post/publish/inbox/video/init/', {'source_info': src})
    requests.put(init['upload_url'], data=data, timeout=600,
                 headers={'Content-Type': 'video/mp4', 'Content-Range': f'bytes 0-{n - 1}/{n}'}).raise_for_status()
    for _ in range(40):          # TikTok traite la vidéo en quelques dizaines de secondes
        st = tiktok('/v2/post/publish/status/fetch/', {'publish_id': init['publish_id']})
        if st.get('status') in ('PUBLISH_COMPLETE', 'SEND_TO_USER_INBOX', 'FAILED'): break
        time.sleep(15)
    suivi = journal() + [{'date': date, 'heure': heure, 'nom': e['nom'], 'mode': 'publication' if publier else 'brouillon',
                          'publish_id': init['publish_id'], 'etat': st.get('status'), 'raison': st.get('fail_reason'),
                          'post': (st.get('publicaly_available_post_id') or [None])[0]}]
    json.dump(suivi, open(SUIVI, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('TikTok :', suivi[-1])
    if st.get('status') == 'FAILED': sys.exit(1)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'liste':
        for x in json.load(open(CAL, encoding='utf-8')): print(x['date'], x['heure'], x['source'], '·', x['titre'])
    elif len(sys.argv) > 1 and sys.argv[1] in ('jour', 'envoyer'):
        args = [a for a in sys.argv[2:] if not a.startswith('--')]
        now = datetime.datetime.now(ZoneInfo('Africa/Douala'))
        date = args[0] if args else now.date().isoformat()
        heure = args[1] if len(args) > 1 else ('12:00' if now.hour < 15 else '18:00')
        if sys.argv[1] == 'jour': jour(date, heure)
        else:
            creneaux = [(date, heure)] if args else dus(now)
            if not creneaux: print('TikTok : rien à envoyer')
            for d, h in creneaux: envoyer(d, h, '--publier' in sys.argv)
    else:
        print(__doc__)
