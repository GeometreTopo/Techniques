#!/usr/bin/env python3
"""Vérifie, sans rien publier, ce que les rappels envoient seuls : créneaux TikTok échus, 5 hashtags, rattrapage Instagram."""
import datetime, json, os, re
import publier, tiktok

cal = json.load(open(tiktok.CAL, encoding='utf-8'))
for e in cal:
    t = tiktok.texte(e)
    assert len(re.findall(r'#\w+', t)) <= 5 and 0 < len(t) <= 2200, e['nom']
    if len(re.findall(r'#\w+', e['texte'])) <= 5: assert t == e['texte'].rstrip(), e['nom']      # rien d'autre ne change

fuseau = publier.FUSEAU
tiktok.journal = lambda: [{'date': cal[0]['date'], 'heure': cal[0]['heure'], 'etat': 'SEND_TO_USER_INBOX'},
                          {'date': cal[1]['date'], 'heure': cal[1]['heure'], 'etat': 'FAILED'}]
quand = datetime.datetime.strptime(f"{cal[2]['date']} {cal[2]['heure']}", '%Y-%m-%d %H:%M').replace(tzinfo=fuseau)
c = [(x['date'], x['heure']) for x in cal]
assert tiktok.dus(quand - datetime.timedelta(minutes=8)) == [c[2], c[1]]      # rappel 8 min avant ; échec repris, envoyé ignoré
assert tiktok.dus(quand - datetime.timedelta(minutes=30)) == [c[1]]

hier = (datetime.datetime.now(fuseau) - datetime.timedelta(days=1)).isoformat()
demain = (datetime.datetime.now(fuseau) + datetime.timedelta(days=1)).isoformat()
fb = lambda heure, vid: {'reseau': 'facebook', 'etat': 'SCHEDULED', 'heure': heure, 'video_id': vid}
faux = {'002-achat-terrain-5-elements': [fb(hier, 'ligne')],                                                        # manquée
        '003-implantation-batiment': [fb(demain, 'ligne')],                                                         # pas encore
        '004-leve-bornes-courbes-niveau': [fb(hier, 'ligne'), {'reseau': 'instagram', 'etat': 'PUBLISHED'}],        # publiée
        '005-acheter-terrain-cadastre': [fb(hier, 'annulee')]}                                                      # annulée
publier.journal = lambda p: (None, faux.get(os.path.basename(p), []))
publier.graph = lambda m, vid, **k: {'published': vid == 'ligne'}
assert [os.path.basename(p) for p in publier.en_retard()] == ['002-achat-terrain-5-elements']
print('publications : tout est bon')
