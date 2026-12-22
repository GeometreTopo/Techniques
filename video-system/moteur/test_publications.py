#!/usr/bin/env python3
"""Vérifie, sans rien publier, le rattrapage Instagram (publier.py --rattrapage) que le rappel lance seul."""
import datetime, os, sys
import publier

hier = (datetime.datetime.now(publier.FUSEAU) - datetime.timedelta(days=1)).isoformat()
demain = (datetime.datetime.now(publier.FUSEAU) + datetime.timedelta(days=1)).isoformat()
fb = lambda heure, vid: {'reseau': 'facebook', 'etat': 'SCHEDULED', 'heure': heure, 'video_id': vid}
faux = {'002-achat-terrain-5-elements': [fb(hier, 'ligne'), {'reseau': 'instagram', 'etat': 'PROGRAMME_BUFFER'}],   # à contrôler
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
print('publications : tout est bon')
