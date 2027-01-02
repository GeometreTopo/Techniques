"""Lecture et contrôle des fiches. Les vraies fiches vivent hors de ce dépôt public."""
import datetime as dt
import json
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent          # entreprise/
DEPOT = RACINE.parent
STATUTS = json.loads((RACINE / "statuts.json").read_text(encoding="utf-8"))
SERVICES = {s["id"]: s for s in json.loads(
    (RACINE / "catalogue/services.json").read_text(encoding="utf-8"))["services"]}
ID_DOSSIER = re.compile(r"DOS-\d{4}-\d{3}")


def entier_positif(v):
    return isinstance(v, int) and not isinstance(v, bool) and v > 0


def date_iso(v):
    try:
        return dt.date.fromisoformat(v)
    except (TypeError, ValueError):
        return None


def controler(fiche, chemin):
    """Renvoie la liste des erreurs d'une fiche (vide si elle est bonne)."""
    e = []
    ident = str(fiche.get("id", ""))
    if not ID_DOSSIER.fullmatch(ident):
        e.append("id attendu au format DOS-AAAA-NNN")
    elif Path(chemin).stem != ident:
        e.append("le nom du fichier doit être l'id")
    statut = fiche.get("statut")
    if statut not in STATUTS["dossier"]:
        e.append(f"statut inconnu : {statut}")
    for l in fiche.get("lignes", []):
        if l.get("service_id") not in SERVICES:
            e.append(f"service inconnu : {l.get('service_id')}")
        m = l.get("montant_fcfa")
        if m is not None and not entier_positif(m):
            e.append(f"montant invalide : {m!r}")
    if statut == "devis_envoye" and not date_iso(fiche.get("date_envoi_devis")):
        e.append("date_envoi_devis (AAAA-MM-JJ) obligatoire quand le devis est envoyé")
    if statut in ("accepte", "en_cours", "livre") and not date_iso(fiche.get("date_acceptation")):
        e.append("date_acceptation (AAAA-MM-JJ) obligatoire une fois le devis accepté")
    dans_le_depot = DEPOT in Path(chemin).resolve().parents
    if dans_le_depot and not fiche.get("fictif"):
        e.append("fiche réelle dans le dépôt public : la déplacer hors du dépôt")
    return e


def charger(dossier):
    """Charge toutes les fiches ; renvoie (bonnes, erreurs)."""
    bonnes, erreurs = [], []
    for p in sorted(Path(dossier).glob("DOS-*.json")):
        try:
            f = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError) as ex:
            erreurs.append(f"{p.name} : illisible ({ex})")
            continue
        e = controler(f, p)
        erreurs += [f"{p.name} : {x}" for x in e]
        if not e:
            bonnes.append((p, f))
    return bonnes, erreurs


PARCOURS = json.loads((RACINE / "parcours/procedures.json").read_text(encoding="utf-8"))
NUIT_HEX = "#0D1B4B"


def dans_le_depot(chemin):
    return DEPOT in Path(chemin).resolve().parents


UNITES = ("zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize "
          "quatorze quinze seize dix-sept dix-huit dix-neuf").split()
DIZAINES = {2: "vingt", 3: "trente", 4: "quarante", 5: "cinquante", 6: "soixante", 8: "quatre-vingt"}


def _sous_cent(n):
    if n < 20:
        return UNITES[n]
    d, u = divmod(n, 10)
    if d in (7, 9):
        d, u = d - 1, u + 10
    base = DIZAINES[d]
    if u == 0:
        return base
    if u in (1, 11) and d != 8:
        return f"{base} et {UNITES[u]}"
    return f"{base}-{UNITES[u]}"


def _sous_mille(n, final):
    c, r = divmod(n, 100)
    mots = []
    if c:
        mots.append("cent" if c == 1 else f"{UNITES[c]} cent" + ("s" if not r and final else ""))
    if r:
        mots.append(_sous_cent(r) + ("s" if r == 80 and final else ""))
    return " ".join(mots)


def en_lettres(n):
    """Entier positif (< un milliard) écrit en français."""
    if n == 0:
        return "zéro"
    if not 0 < n < 10**9:
        raise ValueError("montant hors limites")
    millions, r = divmod(n, 10**6)
    milliers, unites = divmod(r, 1000)
    mots = []
    if millions:
        mots.append(_sous_mille(millions, True) + (" million" if millions == 1 else " millions"))
    if milliers:
        mots.append("mille" if milliers == 1 else _sous_mille(milliers, False) + " mille")
    if unites:
        mots.append(_sous_mille(unites, True))
    return " ".join(mots)
