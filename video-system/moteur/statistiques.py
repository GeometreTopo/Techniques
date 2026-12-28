#!/usr/bin/env python3
"""Statistiques des vidéos de la Page Facebook et du compte Instagram, lues chez Meta à chaque appel. Seul le dernier compte de vues, public, est gardé (journal/vues.json).

    python3 moteur/statistiques.py               vidéos publiées depuis 30 jours, puis ce qui marche (durée, heure) depuis juillet 2026
    python3 moteur/statistiques.py --jours 7
    python3 moteur/statistiques.py --elan        une vidéo est-elle en train de décoller ? Si oui, la suivante attend sur ce réseau (quelques lignes : à lancer à chaque cycle)

« moy. » : secondes regardées en moyenne ; « à 3 s » et « à 10 s » : part des gens encore là (Facebook). TikTok : connecteur Composio, TIKTOK_LIST_VIDEOS."""
import argparse, datetime, glob, json, os, statistics, sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import publier as p

DEPUIS = datetime.datetime(2026, 7, 1, tzinfo=p.FUSEAU)
# pour une vidéo programmée, Meta donne la date d'envoi : la vraie heure de sortie est dans nos fichiers de suivi
SORTIES = {e["video_id"]: datetime.datetime.fromisoformat(e["heure"]) for f in glob.glob(os.path.join(p.RACINE, "projets", "*", "publications.json")) for e in json.load(open(f, encoding="utf-8")) if e.get("video_id") and e.get("heure")}
METRIQUES_IG = "views,likes,comments,shares,saved,ig_reels_avg_watch_time"


def pages(chemin, champs):
    """Toutes les vidéos depuis DEPUIS, page par page."""
    r = p.graph("GET", chemin, params={"fields": champs, "limit": "50"})
    while True:
        for x in r.get("data", []):
            x["quand"] = datetime.datetime.strptime(x.get("created_time") or x["timestamp"], "%Y-%m-%dT%H:%M:%S%z").astimezone(p.FUSEAU)
            envoi, x["quand"] = x["quand"], SORTIES.get(x["id"], x["quand"])
            if envoi >= DEPUIS: yield x
        if not r.get("data") or envoi < DEPUIS or "next" not in r.get("paging", {}): return
        r = p.graph("GET", r["paging"]["next"])


def titre(texte): return next((l.strip() for l in (texte or "").splitlines() if l.strip()), "(sans texte)")


def facebook(v):
    if not v.get("published") or v.get("privacy", {}).get("value") not in (None, "EVERYONE"): return None      # ni programmée, ni story
    try: s = {x["name"]: x["values"][0]["value"] for x in p.graph("GET", f"{v['id']}/video_insights").get("data", []) if x.get("values")}
    except p.ErreurMeta: s = {}
    ret = s.get("post_video_retention_graph") or {}; soc = s.get("post_video_social_actions") or {}
    return {"id": v["id"], "reseau": "Facebook", "quand": v["quand"], "duree": v.get("length", 0), "vues": v.get("views", 0), "moy": s.get("post_video_avg_time_watched", 0) / 1000, "a3": ret.get("3"), "a10": ret.get("10"),
            "jaime": sum((s.get("post_video_likes_by_reaction_type") or {}).values()), "com": soc.get("COMMENT", 0), "part": soc.get("SHARE", 0), "titre": titre(v.get("description"))}


def instagram(m):
    if m.get("media_product_type") != "REELS": return None
    try: s = {x["name"]: x["values"][0]["value"] for x in p.graph("GET", f"{m['id']}/insights", params={"metric": METRIQUES_IG}).get("data", [])}
    except p.ErreurMeta: return None
    return {"id": m["id"], "reseau": "Instagram", "quand": m["quand"], "duree": 0, "vues": s.get("views", 0), "moy": s.get("ig_reels_avg_watch_time", 0) / 1000, "a3": None, "a10": None,
            "jaime": s.get("likes", 0), "com": s.get("comments", 0), "part": s.get("shares", 0) + s.get("saved", 0), "titre": titre(m.get("caption"))}


def elan(videos, avant, maintenant):
    """[(vidéo, fois la médiane, vues par jour, décolle ?)] pour les sorties de moins de 7 jours. Décolle : 3 fois la médiane du réseau, et encore 10 % de vues en plus par jour."""
    L = []
    for x in videos:
        age = (maintenant - x["quand"]).total_seconds() / 86400
        autres = [y["vues"] for y in videos if y["reseau"] == x["reseau"] and y["id"] != x["id"] and maintenant - y["quand"] > datetime.timedelta(days=1)]
        if not 0 < age <= 7 or len(autres) < 3: continue
        quand, vues = avant.get(x["id"], (None, 0)); ecoule = (maintenant - datetime.datetime.fromisoformat(quand)).total_seconds() / 86400 if quand else age
        if ecoule < 0.04 or not quand and age > 2: continue                      # relevé de moins d'une heure, ou aucun relevé d'une vidéo déjà ancienne : on ne juge pas
        fois, jour = x["vues"] / max(statistics.median(autres), 1), (x["vues"] - vues) / ecoule
        L.append((x, fois, jour, fois >= 3 and jour >= 0.1 * x["vues"]))
    return sorted(L, key=lambda e: -e[1])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("--jours", type=int, default=30); ap.add_argument("--elan", action="store_true"); a = ap.parse_args()
    page, ig = p.comptes()
    with ThreadPoolExecutor(8) as ex:
        fb = [x for x in ex.map(facebook, pages(f"{page}/videos", "id,created_time,length,views,description,published,privacy")) if x]
        rs = [x for x in ex.map(instagram, pages(f"{ig}/media", "id,caption,timestamp,media_product_type")) if x]
    if a.elan:
        ici, vues = datetime.datetime.now(p.FUSEAU), os.path.join(p.RACINE, "journal", "vues.json"); avant = json.load(open(vues, encoding="utf-8")) if os.path.exists(vues) else {}
        recentes = [x for x in fb + rs if ici - x["quand"] < datetime.timedelta(days=45)]; L = elan(recentes, avant, ici)
        for x, fois, jour, oui in L: print(f"{x['reseau']:9s} {x['quand']:%d/%m} {x['vues']:6d} vues, {fois:4.1f} × la médiane, {jour:+6.0f} par jour  {'DÉCOLLE' if oui else ''}  {x['titre'][:50]}")
        for r in ("Facebook", "Instagram"): print(f"{r} :", "LAISSER VIVRE, la suivante attend (docs/CYCLE-QUOTIDIEN.md, « Règle de l'élan »)" if any(oui and x["reseau"] == r for x, _, _, oui in L) else "publier comme prévu")
        json.dump({x["id"]: (ici.isoformat(timespec="minutes"), x["vues"]) for x in recentes}, open(vues, "w", encoding="utf-8"), indent=0); return
    limite = datetime.datetime.now(p.FUSEAU) - datetime.timedelta(days=a.jours); pc = lambda v: f"{v * 100:3.0f} %" if v is not None else "    –"
    print(f"\n{'date':12s} {'réseau':9s} {'durée':>5s} {'vues':>6s} {'moy.':>6s} {'à 3 s':>5s} {'à 10 s':>6s} {'♥':>4s} {'com':>3s} {'part':>4s}  titre")
    for x in sorted(fb + rs, key=lambda x: x["quand"], reverse=True):
        if x["quand"] < limite: break
        print(f"{x['quand']:%d/%m %H h %M} {x['reseau']:9s} {x['duree']:4.0f}s {x['vues']:6d} {x['moy']:5.1f}s {pc(x['a3'])} {pc(x['a10']):>6s} {x['jaime']:4d} {x['com']:3d} {x['part']:4d}  {x['titre'][:58]}")
    print(f"\nFacebook depuis juillet 2026 : {len(fb)} vidéos, médiane des vues")
    for nom, cle in (("durée", lambda x: ("moins de 15 s", "15 à 30 s", "30 à 60 s", "plus de 60 s")[(x["duree"] >= 15) + (x["duree"] >= 30) + (x["duree"] >= 60)]),
                     ("heure", lambda x: ("nuit 0-6 h", "matin 6-12 h", "après-midi 12-17 h", "soir 17-24 h")[(x["quand"].hour >= 6) + (x["quand"].hour >= 12) + (x["quand"].hour >= 17)])):
        g = {}
        for x in fb: g.setdefault(cle(x), []).append(x)
        for k in sorted(g): print(f"  {nom:6s} {k:20s} {len(g[k]):3d} vidéos  {statistics.median(x['vues'] for x in g[k]):6.0f} vues  {statistics.median(x['moy'] for x in g[k]):4.1f} s regardées")
    print("Les plus vues :", *(f"{x['vues']} · {x['duree']:.0f} s · {x['titre'][:60]}" for x in sorted(fb, key=lambda x: -x["vues"])[:5]), sep="\n  ")


if __name__ == "__main__": main()
