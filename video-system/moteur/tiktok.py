#!/usr/bin/env python3
"""TikTok (@Geometre_Topo_) : la vidéo du jour et son texte, d'après tiktok/calendrier.json (une vidéo par jour, 18 h).
TikTok ne laisse publier en public par son API que les applications auditées (docs/PUBLICATION.md, « TikTok ») : le
propriétaire publie lui-même ; cet outil lui prépare le fichier et le texte.
    python3 moteur/tiktok.py jour [AAAA-MM-JJ]     prépare sortie/tiktok/<date>-<nom>.mp4 et .txt (défaut : aujourd'hui, Cameroun)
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
    if not e: print(f'rien au calendrier le {date}'); return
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


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'liste':
        for x in json.load(open(CAL, encoding='utf-8')): print(x['date'], x['heure'], x['source'], '·', x['titre'])
    elif len(sys.argv) > 1 and sys.argv[1] == 'jour':
        jour(sys.argv[2] if len(sys.argv) > 2 else datetime.datetime.now(ZoneInfo('Africa/Douala')).date().isoformat())
    else:
        print(__doc__)
