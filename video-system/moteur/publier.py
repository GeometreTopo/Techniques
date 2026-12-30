#!/usr/bin/env python3
"""Publication d'une vidéo sur la Page Facebook « Géomètre Topo » et le compte Instagram @geometre_topo_ (API Graph de Meta).

Le jeton de Page n'est jamais écrit dans le dépôt ni dans la conversation. Le proxy de l'environnement l'ajoute aux requêtes
(secrets réseau de graph.facebook.com, rupload.facebook.com et graph-video.facebook.com). À défaut, la variable META_PAGE_TOKEN.
Les comptes visés sont dans marque/marque.json ("reseaux") : chaque envoi commence par vérifier que le jeton ouvre bien ces
deux comptes, sinon rien n'est envoyé. Mise en place et limites : docs/PUBLICATION.md.

  python3 moteur/publier.py projets/<p> --verifier     jeton, Page, compte Instagram, vidéo et texte (rien n'est envoyé)
  python3 moteur/publier.py projets/<p> --preparer     sortie/<p>/publication-meta.mp4 aux spécifications Meta (hors ligne)
  python3 moteur/publier.py projets/<p> --essai        Facebook : brouillon ; Instagram : vidéo envoyée, non publiée (24 h)
  python3 moteur/publier.py projets/<p>                publie sur Facebook et Instagram
  python3 moteur/publier.py projets/<p> --quand "2026-12-11 18:00"   heure du Cameroun : Facebook programmé ; Instagram
                                                       envoyé puis publié à l'heure dite si elle est à moins de 2 h (le
                                                       script attend), sinon à publier plus tard avec --conteneur (24 h)
  python3 moteur/publier.py projets/<p> --reseaux instagram --quand "…" --rendre    session neuve : refait d'abord le rendu
  python3 moteur/publier.py projets/<p> --conteneur ID publie sur Instagram une vidéo déjà envoyée
  python3 moteur/publier.py projets/<p> --url URL      Instagram va chercher la vidéo à cette adresse publique (video_url)
  python3 moteur/publier.py --rattrapage               Instagram : note le lien des Reels publiés par Buffer, publie les manquants
  python3 moteur/publier.py projets/<p> --copie-instagram   crée projets/<p>/instagram.mp4 (≤ 42 Mo), à versionner et pousser
Instagram : une vidéo fournie et versionnée (projets/<p>/video.mp4, poussée) part par son adresse GitHub publique ; sinon
le fichier est envoyé directement, voie que Meta réserve aux applications « Facebook Login for Business » (refus au hasard).
Chaque envoi est noté dans projets/<p>/publications.json (identifiants et liens publics, jamais de jeton).
"""
import argparse, datetime, glob, hashlib, json, os, re, shutil, struct, subprocess, sys, time, unicodedata
from zoneinfo import ZoneInfo

import requests

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARQUE = json.load(open(os.path.join(RACINE, "marque", "marque.json"), encoding="utf-8"))
CFG = MARQUE["reseaux"]
VERSION = CFG.get("graph_version", "v27.0")
GRAPH = f"https://graph.facebook.com/{VERSION}"
FUSEAU = ZoneInfo(CFG.get("fuseau", "Africa/Douala"))
JETON = os.environ.get("META_PAGE_TOKEN")            # facultatif : sinon, le proxy ajoute le secret réseau
REEL_FB_MAX = 90.0                                   # Reels Facebook publiés par l'API : 3 à 90 s
IG_MAX, LEGENDE_MAX, HASHTAGS_MAX = 15 * 60, 2200, 30
ATTENTE_MAX = 2 * 3600                               # Instagram : le script attend l'heure dite si elle est à moins de 2 h
MORCEAU_US, MORCEAUX_MAX = 1_000_000, 900            # son et image regroupés par seconde (voir morceaux())


class ErreurMeta(Exception):
    pass


def entetes(hote="graph"):
    """Authentification ajoutée par le script seulement si META_PAGE_TOKEN existe (rupload attend « OAuth »)."""
    if not JETON: return {}
    return {"Authorization": ("OAuth " if hote == "rupload" else "Bearer ") + JETON}


def reponse(r, quoi):
    try: d = r.json()
    except ValueError: d = {"texte": r.text[:300]}
    if r.status_code >= 400 or (isinstance(d, dict) and "error" in d):
        e = d.get("error", {}) if isinstance(d, dict) else {}
        msg = e.get("error_user_msg") or e.get("message") or d
        raise ErreurMeta(f"{quoi} : {msg} (HTTP {r.status_code}, code {e.get('code')}/{e.get('error_subcode')})")
    return d


def graph(methode, chemin, **kw):
    url = chemin if chemin.startswith("https://") else f"{GRAPH}/{chemin.lstrip('/')}"
    hote = "rupload" if "rupload.facebook.com" in url else "graph"
    h = {**entetes(hote), **kw.pop("headers", {})}
    r = requests.request(methode, url, headers=h, timeout=kw.pop("timeout", 120), **kw)
    return reponse(r, f"{methode} {url.split('?')[0].replace(GRAPH, '')}")


def norm(s):
    s = unicodedata.normalize("NFD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", s)


# ------------------------------------------------------------------ comptes visés
def comptes():
    """(id de la Page, id du compte Instagram), après vérification des noms. Le jeton doit être celui de la Page."""
    try:
        moi = graph("GET", "me", params={"fields": "id,name"})
    except ErreurMeta as e:
        if "active access token" in str(e) or "code 190" in str(e) or "code 2500" in str(e):
            raise ErreurMeta("aucun jeton valable : ajouter le jeton de la Page (docs/PUBLICATION.md)") from e
        raise
    if norm(moi.get("name")) != norm(CFG["facebook_page"]):
        raise ErreurMeta(f"le jeton ouvre « {moi.get('name')} », pas la Page « {CFG['facebook_page']} » "
                         "(il faut le jeton de cette Page, pris dans me/accounts)")
    ig = graph("GET", moi["id"], params={"fields": "instagram_business_account{id,username}"}).get("instagram_business_account")
    if not ig:
        raise ErreurMeta(f"aucun compte Instagram professionnel relié à la Page « {moi['name']} »")
    if (ig.get("username") or "").lower() != CFG["instagram"].lstrip("@").lower():   # nom exact
        raise ErreurMeta(f"la Page est reliée à @{ig.get('username')}, pas à @{CFG['instagram']}")
    print(f"comptes : Page Facebook « {moi['name']} » ({moi['id']}) et Instagram @{ig['username']} ({ig['id']})")
    return moi["id"], ig["id"]


# ------------------------------------------------------------------ vidéo et texte
def sonde(f):
    p = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
        "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels,bit_rate:"
        "stream_disposition=attached_pic", "-of", "json", f]))
    v = next(s for s in p["streams"] if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic"))
    a = next((s for s in p["streams"] if s["codec_type"] == "audio"), None)
    n, d = (int(x) for x in v["r_frame_rate"].split("/"))
    return {"duree": float(p["format"]["duration"]), "octets": int(p["format"]["size"]), "largeur": v["width"],
            "hauteur": v["height"], "ips": n / d, "video": v["codec_name"], "son": a and a["codec_name"],
            "son_hz": a and int(a.get("sample_rate", 0)), "pistes": len(p["streams"])}


def liste_edition(f):
    """Nombre de listes d'édition (atome elst) : Instagram les refuse."""
    with open(f, "rb") as fh: d = fh.read()
    i = d.find(b"moov")
    if i < 4: return 0
    n = int.from_bytes(d[i - 4:i], "big")
    return d.count(b"elst", i - 4, i - 4 + n)


def morceaux(f):
    """Plus grand nombre de morceaux (chunks, atome stco) d'une piste. Par défaut, ffmpeg entrelace image par image (environ
    30 morceaux par seconde) ; la copie Meta regroupe le son et l'image par seconde, comme les fichiers des téléphones."""
    n = 0
    with open(f, "rb") as fh:
        def boites(debut, fin):
            while debut + 8 <= fin:
                fh.seek(debut); taille, nom = struct.unpack(">I4s", fh.read(8)); entete = 8
                if taille == 1: taille, entete = struct.unpack(">Q", fh.read(8))[0], 16
                elif taille == 0: taille = fin - debut
                if taille < entete: return
                yield nom, debut + entete, debut + taille
                debut += taille
        def fouille(debut, fin):
            nonlocal n
            for nom, d, e in boites(debut, fin):
                if nom in (b"moov", b"trak", b"mdia", b"minf", b"stbl"): fouille(d, e)
                elif nom in (b"stco", b"co64"):
                    fh.seek(d + 4); n = max(n, struct.unpack(">I", fh.read(4))[0])
        fouille(0, os.path.getsize(f))
    return n


def cadence(src):
    """24 i/s reste à 24 (films « GTA » et « Bande-annonce ») : passer à 30 doublerait une image sur quatre, et la marche saccaderait."""
    ips = round(sonde(src)["ips"]); return ips if 23 <= ips <= 60 else 30


def preparer(projet, source=None, rendre=False):
    """Copie de la vidéo aux spécifications Meta : H.264 sans images B, GOP fermé de 2 s, AAC 128 kbit/s 48 kHz stéréo,
    son et image regroupés par seconde, moov en tête, sans liste d'édition ni vignette intégrée (la miniature est posée à part)."""
    nom = os.path.basename(projet.rstrip("/"))
    src = source or os.path.join(RACINE, "sortie", nom, "video.mp4")
    fournie = os.path.join(projet, "video.mp4")                    # vidéo fournie par le propriétaire (versionnée)
    if not source and not os.path.exists(src) and os.path.exists(fournie):
        os.makedirs(os.path.dirname(src), exist_ok=True)
        for f in ("video.mp4", "couverture.jpg"):
            if os.path.exists(os.path.join(projet, f)): shutil.copy2(os.path.join(projet, f), os.path.join(os.path.dirname(src), f))
    if not os.path.exists(src) and rendre and not source:          # session neuve : sortie/ n'est pas versionné
        print("rendu final de la vidéo (quelques minutes)…", flush=True)
        subprocess.check_call([sys.executable, os.path.join(RACINE, "moteur", "rendu.py"), projet], cwd=RACINE)
    if not os.path.exists(src): raise ErreurMeta(f"vidéo introuvable : {src} (lancer le rendu final, ou --rendre)")
    sb = os.path.join(projet, "storyboard.json")
    if not source and os.path.exists(sb) and os.path.getmtime(sb) > os.path.getmtime(src) + 60:
        print(f"attention : storyboard modifié après le rendu de {os.path.relpath(src, RACINE)} ; vérifier que c'est la "
              "dernière version (sinon relancer le rendu final, ou choisir la vidéo avec --video)")
    dest = os.path.join(os.path.dirname(src), "publication-meta.mp4")
    if not (os.path.exists(dest) and os.path.getmtime(dest) > os.path.getmtime(src)):
        print(f"préparation de {os.path.relpath(dest, RACINE)} (quelques minutes)…", flush=True)
        ips = cadence(src)
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", src, "-map", "0:v:0", "-map", "0:a:0", "-map_metadata", "-1",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-maxrate", "24M", "-bufsize", "48M",          # 25 Mbit/s au plus chez Instagram
                               "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", str(ips), "-g", str(2 * ips), "-keyint_min", str(2 * ips), "-sc_threshold", "0", "-bf", "0",
                               "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
                               "-chunk_duration", str(MORCEAU_US), "-movflags", "+faststart", "-use_editlist", "0", dest])
    elif morceaux(dest) > MORCEAUX_MAX:                             # copie faite avant le 14 déc. 2026 : regroupée sans réencoder
        print(f"regroupement par seconde de {os.path.relpath(dest, RACINE)} (sans réencodage)…", flush=True)
        tmp = dest[:-4] + "-regroupe.mp4"
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", dest, "-map", "0", "-c", "copy", "-map_metadata", "-1",
                               "-chunk_duration", str(MORCEAU_US), "-movflags", "+faststart", "-use_editlist", "0", tmp])
        os.replace(tmp, dest)
    return dest, controler(dest)


def controler(dest):
    """Spécifications Meta vérifiées sur le fichier qui part."""
    s = sonde(dest)
    defauts = []
    if not 3 <= s["duree"] <= IG_MAX: defauts.append(f"durée {s['duree']:.1f} s hors de 3 s à 15 min")
    if s["octets"] > 300e6: defauts.append("plus de 300 Mo")
    if s["video"] != "h264" or s["son"] != "aac" or s["son_hz"] > 48000: defauts.append("codecs")
    if not 23 <= s["ips"] <= 60: defauts.append(f"{s['ips']:.0f} i/s")
    if liste_edition(dest): defauts.append("liste d'édition")
    if defauts: raise ErreurMeta(f"{dest} ne respecte pas les spécifications Meta : {', '.join(defauts)}")
    print(f"vidéo : {s['largeur']}×{s['hauteur']}, {s['ips']:.0f} i/s, {s['duree']:.1f} s, {s['octets'] / 1e6:.1f} Mo"
          + ("" if s["duree"] <= REEL_FB_MAX else " (plus de 90 s : vidéo classique sur Facebook, Reel sur Instagram)"))
    return s


def copie_instagram(projet, source=None, max_mo=42):
    """projets/<p>/instagram.mp4 : copie aux normes Instagram, assez légère (≤ max_mo Mo) pour être versionnée. Son adresse
    publique GitHub sert de video_url : Instagram va la chercher, sans l'envoi direct que Meta refuse à notre application."""
    nom = os.path.basename(projet.rstrip("/"))
    src = source or os.path.join(RACINE, "sortie", nom, "video.mp4")
    if not os.path.exists(src): raise ErreurMeta(f"vidéo introuvable : {src} (lancer le rendu final)")
    duree = sonde(src)["duree"]
    kbit = int(min(8000, max_mo * 8e3 / duree * 0.92 - 128))      # plafond de débit : la taille reste sous max_mo
    dest = os.path.join(projet, "instagram.mp4")
    print(f"copie Instagram {os.path.relpath(dest, RACINE)} ({kbit} kbit/s au plus)…", flush=True)
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-i", src, "-map", "0:v:0", "-map", "0:a:0", "-map_metadata", "-1",
                           "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-maxrate", f"{kbit}k", "-bufsize", f"{2 * kbit}k",
                           "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", str(cadence(src)), "-g", str(2 * cadence(src)), "-keyint_min", str(2 * cadence(src)),
                           "-sc_threshold", "0", "-bf", "0", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
                           "-chunk_duration", str(MORCEAU_US), "-movflags", "+faststart", "-use_editlist", "0", dest])
    s = controler(dest)
    if s["octets"] > 95e6: raise ErreurMeta(f"{dest} : {s['octets'] / 1e6:.0f} Mo, trop lourd pour GitHub")
    couv = os.path.join(os.path.dirname(src), "couverture.jpg")
    if not source and not miniature_ms(projet) and os.path.exists(couv):     # vidéo sans couverture en ouverture
        shutil.copyfile(couv, os.path.join(projet, "couverture.jpg"))
        print(f"couverture Instagram {os.path.relpath(os.path.join(projet, 'couverture.jpg'), RACINE)} (à versionner aussi)")
    return dest, s


def legende(projet):
    f = os.path.join(projet, "publication.txt")
    if not os.path.exists(f): raise ErreurMeta(f"{f} manquant")
    t = open(f, encoding="utf-8").read().strip()
    nh, nm = len(re.findall(r"(?<!\w)#\w", t)), len(re.findall(r"(?<!\w)@\w", t))
    if len(t) > LEGENDE_MAX or nh > HASHTAGS_MAX or nm > 20:
        raise ErreurMeta(f"texte trop long pour Instagram : {len(t)} caractères, {nh} hashtags, {nm} mentions "
                         f"(maximum {LEGENDE_MAX}, {HASHTAGS_MAX}, 20)")
    print(f"texte : {len(t)} caractères, {nh} hashtags — « {t.splitlines()[0][:70]} »")
    return t


def miniature_ms(projet):
    """Instagram choisit la miniature par instant : la couverture occupe le début de nos vidéos."""
    for nom in ("storyboard.json", "video.json"):                  # video.json : vidéo fournie par le propriétaire
        f = os.path.join(projet, nom)
        if os.path.exists(f):
            couv = json.load(open(f, encoding="utf-8")).get("couverture_en_ouverture", 0)
            return int(min(couv / 2, 0.3) * 1000) if couv else 0
    return 0


# ------------------------------------------------------------------ envoi des fichiers
def envoyer(url, fichier):
    taille = os.path.getsize(fichier)
    with open(fichier, "rb") as fh:
        r = requests.post(url, data=fh, timeout=1800,
                          headers={**entetes("rupload"), "offset": "0", "file_size": str(taille)})
    d = reponse(r, "envoi de la vidéo")
    if d.get("success") is False: raise ErreurMeta(f"envoi de la vidéo refusé : {d}")


def attendre_facebook(vid, brouillon):
    for _ in range(90):
        try: st = graph("GET", vid, params={"fields": "status"}).get("status", {})
        except ErreurMeta: st = {}                       # vidéo déjà reçue et programmée, pas encore lisible (code 100/33) : s'arrêter ici la laisserait non notée, donc un doublon au prochain essai
        if st.get("video_status") == "error":
            raise ErreurMeta(f"Facebook n'a pas pu traiter la vidéo : {json.dumps(st, ensure_ascii=False)[:400]}")
        fini = st.get("processing_phase", {}).get("status") == "complete"
        if fini and (brouillon or st.get("publishing_phase", {}).get("status") in ("complete", "not_started", None)):
            return st
        time.sleep(10)
    print("Facebook : traitement encore en cours (la publication se terminera côté Meta)")


def facebook(page, fichier, duree, texte, etat, quand, couverture):
    """Reel (3 à 90 s) ou vidéo classique de la Page au-delà. etat : PUBLISHED, DRAFT ou SCHEDULED."""
    ia = bool(CFG.get("etiquette_ia", True))
    if duree <= REEL_FB_MAX:
        d = graph("POST", f"{page}/video_reels", json={"upload_phase": "start"})
        vid = d["video_id"]
        envoyer(d.get("upload_url") or f"https://rupload.facebook.com/video-upload/{VERSION}/{vid}", fichier)
        p = {"upload_phase": "finish", "video_id": vid, "video_state": etat, "description": texte,
             "is_ai_generated": str(ia).lower()}
        if etat == "SCHEDULED": p["scheduled_publish_time"] = str(int(quand.timestamp()))
        graph("POST", f"{page}/video_reels", data=p)
        sorte = "reel"
    else:
        p = {"description": texte}
        if etat == "DRAFT": p["published"] = "false"
        if etat == "SCHEDULED": p.update(published="false", scheduled_publish_time=str(int(quand.timestamp())))
        with open(fichier, "rb") as fh:
            r = requests.post(f"https://graph-video.facebook.com/{VERSION}/{page}/videos", data=p, timeout=1800,
                              files={"source": (os.path.basename(fichier), fh, "video/mp4")}, headers=entetes())
        vid = reponse(r, "vidéo Facebook")["id"]
        sorte = "video"
    attendre_facebook(vid, etat != "PUBLISHED")
    try:
        with open(couverture, "rb") as fh:
            graph("POST", f"{vid}/thumbnails", data={"is_preferred": "true"}, files={"source": ("couverture.jpg", fh, "image/jpeg")})
    except (ErreurMeta, OSError) as e:
        print(f"miniature Facebook non posée ({e}) : Facebook garde la sienne")
    try: lien = graph("GET", vid, params={"fields": "permalink_url"}).get("permalink_url", "")
    except ErreurMeta: lien = f"/reel/{vid}/"
    if lien.startswith("/"): lien = "https://www.facebook.com" + lien
    return {"reseau": "facebook", "type": sorte, "etat": etat, "video_id": vid, "lien": lien,
            **({"heure": quand.isoformat()} if etat == "SCHEDULED" else {})}


def url_publique(projet, noms=("instagram.mp4", "video.mp4")):
    """Adresse publique GitHub (figée sur le commit poussé) de projets/<p>/instagram.mp4 (copie Instagram versionnée), sinon de
    projets/<p>/video.mp4 (vidéo fournie, versionnée), si le fichier est poussé tel quel. None sinon.
    noms : autres fichiers cherchés dans cet ordre (couverture.jpg pour cover_url)."""
    def git(*a): return subprocess.run(["git", *a], cwd=os.path.dirname(RACINE), capture_output=True, text=True)
    amont = git("rev-parse", "@{u}").stdout.strip()            # branche suivie, sinon origin/<branche courante>
    if not amont: amont = git("rev-parse", "origin/" + git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()).stdout.strip()
    depot = re.search(r"github\.com[/:]([^/\s]+/[^/.\s]+)", git("remote", "get-url", "origin").stdout.strip())
    if not (amont and depot): return None
    for nom in noms:
        if not os.path.exists(os.path.join(projet, nom)): continue
        chemin = os.path.relpath(os.path.join(projet, nom), os.path.dirname(RACINE))
        if git("cat-file", "-e", f"{amont}:{chemin}").returncode or git("diff", "--quiet", amont, "--", chemin).returncode:
            continue
        url = f"https://raw.githubusercontent.com/{depot.group(1)}/{amont}/{chemin}"
        try: ok = requests.head(url, timeout=30, allow_redirects=True).status_code == 200
        except requests.RequestException: ok = False
        if ok: return url
    return None


def couverture_publique(projet):
    """Adresse publique de projets/<p>/couverture.jpg pour une vidéo qui commence sans sa couverture (pas de
    couverture_en_ouverture) : Instagram la montre dans la grille du profil et l'onglet Reels (cover_url). None sinon."""
    if miniature_ms(projet): return None
    return url_publique(projet, ("couverture.jpg",))


def instagram_envoyer(ig, fichier, texte, offset_ms, url=None, essais=2, couverture=None):
    """Conteneur Reel. Avec url, Instagram va chercher la vidéo publique (video_url) : c'est la voie sûre, car l'envoi
    direct (resumable) est réservé aux applications en « Facebook Login for Business » ; le nôtre est refusé au hasard.
    Un refus de traitement peut être passager (15 décembre 2026 : code 2207077 sur la 011, puis FINISHED avec un nouveau
    conteneur) : avec url, un nouveau conteneur est créé une fois avant d'abandonner. Rien n'est publié ici.
    couverture : adresse publique de l'image de couverture (cover_url), au premier essai seulement : le nouvel essai s'en
    passe et garde l'image de la vidéo à offset_ms."""
    p = {"media_type": "REELS", "caption": texte, "share_to_feed": "true", "thumb_offset": str(offset_ms), "is_ai_generated": str(bool(CFG.get("etiquette_ia", True))).lower()}
    for essai in range(1, essais + 1):
        image = {"cover_url": couverture} if couverture and essai == 1 else {}
        d = graph("POST", f"{ig}/media", data={**p, **image, **({"video_url": url} if url else {"upload_type": "resumable"})})
        cid = d["id"]
        if not url: envoyer(d.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{VERSION}/{cid}", fichier)
        for _ in range(60):
            st = graph("GET", cid, params={"fields": "status_code,status"})
            if st.get("status_code") == "FINISHED": return cid
            if st.get("status_code") in ("ERROR", "EXPIRED"): break
            time.sleep(15)
        else:
            raise ErreurMeta(f"Instagram : traitement trop long (conteneur {cid})")
        if url and essai < essais:
            print(f"Instagram : {st.get('status')} ; nouvel essai avec un nouveau conteneur", flush=True)
            continue
        raise ErreurMeta(f"Instagram n'a pas pu traiter la vidéo : {st.get('status')}")


def instagram_doublon(ig, texte):
    """Lien d'une publication récente du compte qui commence par le même texte (publiée à la main, par exemple), sinon None."""
    tete = norm(texte.splitlines()[0])[:60]
    for m in graph("GET", f"{ig}/media", params={"fields": "caption,permalink", "limit": "12"}).get("data", []):
        if tete and norm((m.get("caption") or "").strip().split("\n")[0])[:60] == tete:
            return m.get("permalink") or m.get("id")
    return None


def instagram_publier(ig, cid):
    mid = graph("POST", f"{ig}/media_publish", data={"creation_id": cid})["id"]
    lien = graph("GET", mid, params={"fields": "permalink"}).get("permalink", "")
    return {"reseau": "instagram", "etat": "PUBLISHED", "conteneur": cid, "media_id": mid, "lien": lien}


# ------------------------------------------------------------------ suivi
def journal(projet):
    f = os.path.join(projet, "publications.json")
    return f, (json.load(open(f, encoding="utf-8")) if os.path.exists(f) else [])


def noter(projet, entree):
    f, j = journal(projet)
    entree = {"date": datetime.datetime.now(FUSEAU).isoformat(timespec="seconds"), **entree}
    j.append(entree)
    json.dump(j, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{entree['reseau']} : {entree['etat']} {entree.get('lien') or entree.get('conteneur', '')}")


def heure_sortie(texte, sur_facebook):
    quand = datetime.datetime.strptime(texte, "%Y-%m-%d %H:%M").replace(tzinfo=FUSEAU)
    ecart = (quand - datetime.datetime.now(FUSEAU)).total_seconds()
    if ecart >= 29 * 86400 or (sur_facebook and ecart <= 600):   # 10 min : contrainte de Facebook seul
        raise ErreurMeta("l'heure doit être entre 10 min (Facebook) et 29 jours d'ici")
    if ecart <= 0:                                  # rappel parti en retard : Instagram publie tout de suite
        print(f"heure dépassée de {-ecart / 60:.0f} min : publication tout de suite", flush=True)
    return quand


def heure_meta(video_id, quand):
    """Change l'heure d'une vidéo programmée chez Meta, puis la relit."""
    graph("POST", video_id, data={"scheduled_publish_time": str(int(quand.timestamp()))})
    v = graph("GET", video_id, params={"fields": "scheduled_publish_time,published"}); lu = v.get("scheduled_publish_time")
    if v.get("published") or not lu or datetime.datetime.strptime(lu, "%Y-%m-%dT%H:%M:%S%z") != quand: raise ErreurMeta(f"heure inchangée chez Meta : {lu}")


def deplacer(projet, quand):
    """Change l'heure d'une vidéo déjà programmée sur Facebook, relue chez Meta avant d'être notée."""
    f, j = journal(projet); e = next((e for e in reversed(j) if e["reseau"] == "facebook" and e["etat"] == "SCHEDULED"), None)
    if not e: raise ErreurMeta("aucune vidéo programmée sur Facebook pour ce projet")
    heure_meta(e["video_id"], quand)
    e["heure"] = quand.isoformat(); json.dump(j, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"facebook : {os.path.basename(projet)} sortira le {quand:%d/%m/%Y à %H h %M}")


def garer(projet=None):
    """Ancienne version remplacée : un reel programmé ne redevient pas un brouillon chez Meta et ne se supprime qu'avec l'accord du propriétaire. On
    l'éloigne donc de 28 jours, la nuit. Sans projet : éloigne de nouveau celles dont la date approche (moins de 12 jours)."""
    maintenant = datetime.datetime.now(FUSEAU); loin = (maintenant + datetime.timedelta(days=28)).replace(hour=1, minute=0, second=0, microsecond=0)
    dossiers = [projet] if projet else sorted(os.path.dirname(f) for f in glob.glob(os.path.join(RACINE, "projets", "*", "publications.json")))
    n = 0
    for d in dossiers:
        f, j = journal(d); programmees = [e for e in j if e["reseau"] == "facebook" and e["etat"] == "SCHEDULED"]
        cibles = [e for e in programmees if not e.get("garee")][-1:] if projet else \
                 [e for e in programmees if e.get("garee") and datetime.datetime.fromisoformat(e["heure"]) - maintenant < datetime.timedelta(days=12)]
        if projet and not cibles: raise ErreurMeta("aucune vidéo programmée sur Facebook pour ce projet")
        for e in cibles:
            quand = loin + datetime.timedelta(minutes=10 * n); n += 1
            heure_meta(e["video_id"], quand)
            e.update(heure=quand.isoformat(), garee=True); json.dump(j, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(f"facebook : {os.path.basename(d)} garée au {quand:%d/%m/%Y à %H h %M}, jamais publiée")
    if not n: print("facebook : aucune ancienne version à éloigner")


def empreinte(fichier, texte):
    h = hashlib.sha256(texte.encode())
    with open(fichier, "rb") as fh:
        for bloc in iter(lambda: fh.read(1 << 20), b""): h.update(bloc)
    return h.hexdigest()[:16]


def deja_publie(projet, reseau, emp):
    return any(e["reseau"] == reseau and e.get("empreinte") == emp and e["etat"] in ("PUBLISHED", "SCHEDULED")
               for e in journal(projet)[1])


def en_retard():
    """Projets en ligne sur Facebook depuis plus de 10 min et absents d'Instagram, une fois passée leur heure Instagram (chaque réseau a la
    sienne, et une vidéo peut attendre : règle de l'élan). Une publication annulée ou supprimée sur Facebook n'est pas rattrapée."""
    limite = datetime.datetime.now(FUSEAU) - datetime.timedelta(minutes=10)
    for f in sorted(glob.glob(os.path.join(RACINE, "projets", "*", "publications.json"))):
        projet = os.path.dirname(f); j = journal(projet)[1]
        if any(e["reseau"] == "instagram" and e["etat"] in ("PUBLISHED", "DEJA_SUR_LE_COMPTE") for e in j): continue
        ig = next((e["heure"] for e in reversed(j) if e["reseau"] == "instagram" and e.get("heure")), None)
        if ig and datetime.datetime.fromisoformat(ig) >= limite: continue
        echues = [e for e in j if e["reseau"] == "facebook" and e.get("video_id") and e.get("heure") and datetime.datetime.fromisoformat(e["heure"]) < limite]
        if not echues: continue
        try:
            if graph("GET", echues[-1]["video_id"], params={"fields": "published"}).get("published"): yield projet
        except ErreurMeta as e: print(f"{os.path.basename(projet)} : pas de rattrapage, {e}")


# ------------------------------------------------------------------ commande
def main():
    ap = argparse.ArgumentParser(description="Publication Facebook et Instagram (API Graph de Meta)")
    ap.add_argument("projet", nargs="?")
    ap.add_argument("--rattrapage", action="store_true", help="Instagram : noter les Reels publiés par Buffer, publier ceux qui manquent")
    ap.add_argument("--verifier", action="store_true", help="vérifier jeton, comptes, vidéo et texte, sans rien envoyer")
    ap.add_argument("--preparer", action="store_true", help="préparer la vidéo aux spécifications Meta, hors ligne")
    ap.add_argument("--essai", action="store_true", help="Facebook en brouillon, Instagram envoyé sans publication")
    ap.add_argument("--quand", help="« AAAA-MM-JJ HH:MM », heure du Cameroun")
    ap.add_argument("--deplacer", action="store_true", help="Facebook : changer l'heure d'une vidéo déjà programmée (avec --quand)")
    ap.add_argument("--garer", action="store_true", help="Facebook : éloigner une version remplacée (avec un projet), ou toutes celles dont la date approche (sans projet)")
    ap.add_argument("--conteneur", help="publier sur Instagram une vidéo déjà envoyée (id du conteneur)")
    ap.add_argument("--reseaux", default="facebook,instagram")
    ap.add_argument("--video", help="vidéo source (défaut : sortie/<projet>/video.mp4, la pleine qualité)")
    ap.add_argument("--copie-instagram", action="store_true",
                    help="créer projets/<p>/instagram.mp4 (copie légère aux normes Instagram, à versionner et pousser)")
    ap.add_argument("--url", help="Instagram : adresse publique de la vidéo (video_url) au lieu de l'envoi direct")
    ap.add_argument("--encore", action="store_true", help="republier une vidéo déjà publiée")
    ap.add_argument("--sans-ia", action="store_true", help="vidéo de terrain sans voix ni image créée par IA : pas d'étiquette « contenu IA » (posée par défaut)")
    ap.add_argument("--rendre", action="store_true", help="refaire le rendu final s'il manque (session neuve)")
    a = ap.parse_args()
    if a.sans_ia: CFG["etiquette_ia"] = False
    if a.rattrapage:
        retard, echec = list(en_retard()), False
        if not retard: print("instagram : rien en retard")
        for p in retard:
            try: lien = instagram_doublon(comptes()[1], legende(p))        # publié par Buffer : on note le lien, rien à envoyer
            except ErreurMeta as e: sys.exit(f"publication arrêtée : {e}")
            if lien: noter(p, {"reseau": "instagram", "etat": "DEJA_SUR_LE_COMPTE", "lien": lien})
            else: echec |= bool(subprocess.run([sys.executable, __file__, p, "--reseaux", "instagram"]).returncode)
        sys.exit(echec)
    if a.garer:
        try: return garer(a.projet and os.path.abspath(a.projet))
        except ErreurMeta as e: sys.exit(f"publication arrêtée : {e}")
    if not a.projet: ap.error("indiquer un projet, ou --rattrapage")
    projet = os.path.abspath(a.projet); reseaux = {r.strip() for r in a.reseaux.split(",") if r.strip()}
    nom = os.path.basename(projet.rstrip("/"))
    try:
        if a.deplacer: return deplacer(projet, heure_sortie(a.quand, True))
        if a.conteneur:
            _, ig = comptes()
            pret = next((e for e in journal(projet)[1] if e.get("conteneur") == a.conteneur), {})
            lien = None if a.encore else instagram_doublon(ig, legende(projet))
            if lien:
                noter(projet, {"reseau": "instagram", "etat": "DEJA_SUR_LE_COMPTE", "lien": lien, "conteneur": a.conteneur}); return
            noter(projet, {**instagram_publier(ig, a.conteneur), **({"empreinte": pret["empreinte"]} if "empreinte" in pret else {})})
            return
        texte = legende(projet)
        if a.copie_instagram:
            copie_instagram(projet, a.video and os.path.abspath(a.video)); return
        copie_ig = os.path.join(projet, "instagram.mp4")
        if reseaux == {"instagram"} and not a.video and os.path.exists(copie_ig):
            fichier, s = copie_ig, controler(copie_ig)       # copie versionnée : ni rendu ni copie Meta
        else:
            fichier, s = preparer(projet, a.video and os.path.abspath(a.video), a.rendre)
        if a.preparer: return
        page, ig = comptes()
        if a.verifier:
            print("tout est prêt : rien n'a été envoyé"); return
        quand = None
        if a.quand: quand = heure_sortie(a.quand, "facebook" in reseaux)
        emp = empreinte(fichier, texte)
        couverture = os.path.join(os.path.dirname(fichier), "couverture.jpg")
        if "facebook" in reseaux:
            if deja_publie(projet, "facebook", emp) and not a.essai and not a.encore:
                print("facebook : déjà publiée (--encore pour republier)")
            else:
                etat = "DRAFT" if a.essai else ("SCHEDULED" if quand else "PUBLISHED")
                noter(projet, {**facebook(page, fichier, s["duree"], texte, etat, quand, couverture), "empreinte": emp,
                               "fichier": os.path.relpath(fichier, RACINE)})
        if "instagram" in reseaux:
            if deja_publie(projet, "instagram", emp) and not a.essai and not a.encore:
                print("instagram : déjà publiée (--encore pour republier)")
            elif quand and (quand - datetime.datetime.now(FUSEAU)).total_seconds() > 23 * 3600:
                print("instagram : l'envoi expire après 24 h ; relancer avec --reseaux instagram moins de 23 h avant l'heure")
            else:
                url = a.url or url_publique(projet)
                print(f"instagram : {'Instagram va chercher ' + url if url else 'envoi direct du fichier'}", flush=True)
                couv = couverture_publique(projet) if url else None
                if couv: print(f"instagram : couverture {couv}", flush=True)
                try:
                    cid = instagram_envoyer(ig, fichier, texte, miniature_ms(projet), url, couverture=couv)
                except ErreurMeta as e:
                    if url or "ProcessingFailedError" not in str(e): raise
                    raise ErreurMeta(f"{e} ; envoi direct refusé par Meta : donner une adresse publique de la vidéo (--url) "
                                     "ou publier à la main (docs/PUBLICATION.md)") from e
                reste = (quand - datetime.datetime.now(FUSEAU)).total_seconds() if quand else 0
                if a.essai or reste > ATTENTE_MAX:
                    expire = (datetime.datetime.now(FUSEAU) + datetime.timedelta(hours=24)).isoformat(timespec="minutes")
                    noter(projet, {"reseau": "instagram", "etat": "PRET", "conteneur": cid, "expire": expire, "empreinte": emp,
                                   **({"heure": quand.isoformat()} if quand else {})})
                    print(f"pour publier : python3 moteur/publier.py projets/{nom} --conteneur {cid}")
                else:
                    if reste > 0:
                        print(f"instagram : vidéo prête, publication à {quand:%H:%M} (dans {reste / 60:.0f} min)", flush=True)
                        time.sleep(reste)
                    lien = None if a.encore else instagram_doublon(ig, texte)
                    if lien:                                        # déjà publiée à la main : pas de doublon
                        noter(projet, {"reseau": "instagram", "etat": "DEJA_SUR_LE_COMPTE", "lien": lien, "conteneur": cid})
                    else:
                        noter(projet, {**instagram_publier(ig, cid), "empreinte": emp})
    except ErreurMeta as e:
        sys.exit(f"publication arrêtée : {e}")
    except requests.RequestException as e:
        sys.exit(f"publication arrêtée : réseau ({type(e).__name__})")


if __name__ == "__main__":
    main()
