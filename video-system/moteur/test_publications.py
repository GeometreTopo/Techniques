#!/usr/bin/env python3
"""Vérifie, sans rien publier, le rattrapage Instagram (publier.py --rattrapage) que le rappel lance seul."""
import datetime, os, sys
import publier

hier = (datetime.datetime.now(publier.FUSEAU) - datetime.timedelta(days=1)).isoformat()
demain = (datetime.datetime.now(publier.FUSEAU) + datetime.timedelta(days=1)).isoformat()
fb = lambda heure, vid: {'reseau': 'facebook', 'etat': 'SCHEDULED', 'heure': heure, 'video_id': vid}
faux = {'002-achat-terrain-5-elements': [fb(hier, 'ligne'), {'reseau': 'instagram', 'etat': 'PROGRAMME_BUFFER'}],   # à contrôler
        '008-terrain-perdu-dette-maintenue': [fb(hier, 'ligne'), {'reseau': 'instagram', 'etat': 'PROGRAMME_BUFFER', 'heure': demain}],  # Instagram attend son heure
        '003-implantation-batiment': [fb(demain, 'ligne')],                                                         # pas encore
        '004-leve-bornes-courbes-niveau': [fb(hier, 'ligne'), {'reseau': 'instagram', 'etat': 'PUBLISHED'}],        # publiée
        '005-acheter-terrain-cadastre': [fb(hier, 'annulee')]}                                                      # annulée
publier.journal = lambda p: (None, faux.get(os.path.basename(p), []))
publier.graph = lambda m, vid, **k: {'published': vid == 'ligne'}
assert [os.path.basename(p) for p in publier.en_retard()] == ['002-achat-terrain-5-elements']

notes, envois = [], []                                       # publié par Buffer : le lien est noté ; absent : envoi par l'API Meta
publier.comptes = lambda: ('page', 'ig')
publier.noter = lambda p, e: notes.append((os.path.basename(p), e['etat'], e['lien']))
publier.subprocess.run = lambda c, **k: envois.append(c) or type('R', (), {'returncode': 0})
sys.argv = ['publier.py', '--rattrapage']
for lien in ('https://instagram/reel/x', None):
    publier.instagram_doublon = lambda ig, t: lien
    try: publier.main()
    except SystemExit as e: assert not e.code
assert notes == [('002-achat-terrain-5-elements', 'DEJA_SUR_LE_COMPTE', 'https://instagram/reel/x')]
assert len(envois) == 1 and envois[0][-2:] == ['--reseaux', 'instagram']

import json, tempfile                                        # une sortie Facebook déplacée : relue chez Meta, puis notée ; refusée si Meta n'a pas changé l'heure
quand = (datetime.datetime.now(publier.FUSEAU) + datetime.timedelta(days=2)).replace(microsecond=0)
with tempfile.TemporaryDirectory() as t:
    f = os.path.join(t, 'publications.json'); json.dump([fb(demain, 'v1')], open(f, 'w')); publier.journal = lambda p: (f, json.load(open(f)))
    for lu, bon in ((quand, True), (quand + datetime.timedelta(hours=1), False)):
        publier.graph = lambda m, v, **k: {'published': False, 'scheduled_publish_time': lu.astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S%z')}
        json.dump([fb(demain, 'v1')], open(f, 'w'))
        try: publier.deplacer(t, quand); assert bon
        except publier.ErreurMeta: assert not bon
        assert json.load(open(f))[0]['heure'] == (quand.isoformat() if bon else demain)

heures = {}                                                  # versions remplacées : garées à 28 jours, puis éloignées de nouveau quand la date approche, jamais celle qui sort
def graph(m, v, data=None, **k):
    if data: heures[v] = datetime.datetime.fromtimestamp(int(data['scheduled_publish_time']), datetime.timezone.utc)
    return {'published': False, 'scheduled_publish_time': heures[v].strftime('%Y-%m-%dT%H:%M:%S%z')}
publier.graph = graph
with tempfile.TemporaryDirectory() as t:
    p = os.path.join(t, 'projets', 'x'); os.makedirs(p); f = os.path.join(p, 'publications.json'); json.dump([fb(demain, 'v1')], open(f, 'w')); publier.RACINE = t
    publier.garer(p); j = json.load(open(f)); assert j[0]['garee'] and list(heures) == ['v1'] and 27 < (heures['v1'] - datetime.datetime.now(datetime.timezone.utc)).days + 1 < 30
    j[0]['heure'] = demain; json.dump(j + [fb(demain, 'v2')], open(f, 'w')); publier.garer(); assert list(heures) == ['v1'] and json.load(open(f))[1]['heure'] == demain
    try: publier.garer(p); assert list(heures) == ['v1', 'v2']
    except publier.ErreurMeta: assert False
print('publications : tout est bon')
