"""Rejeu hors ligne du vérificateur de chiffres (vf.verifier, vf.mal_nommes) sur les 4 réponses réécrites en voix A
(pièce ~/projets/_orientai-ref/lot-v2-2026-10-13/voix-exemples-4-reponses-3-voix.json), avec les valeurs d'outils archivées
de leurs tours (recette v2i du 12/10). Lecture seule, gratuit. Usage : python docs/v2/mesures/verif_voix_a.py"""
import json, sys
sys.path.insert(0, '.')
from src.v2 import verificateur as vf
L = [json.loads(l) for l in open('results/multiversion/2026-10-12_recette_v2i/v2i__vertical.jsonl')]
ex = json.load(open('/home/matteo_linux/projets/_orientai-ref/lot-v2-2026-10-13/voix-exemples-4-reponses-3-voix.json'))
for e in ex:
    cid, tour = e['id'].rsplit('.', 1)
    tour = int(tour)
    tours = sorted([x for x in L if x['id'] == cid and (x['turn'] or 0) <= tour], key=lambda x: x['turn'] or 0)
    valeurs = [v for x in tours for o in x['trace']['outils'] for v in o.get('valeurs', [])]
    msgs = [x['question'] for x in tours]
    eleve = vf.chiffres_eleve(msgs)
    for cle in ('orig', 'A'):
        r = vf.verifier(e[cle], valeurs, eleve)
        na = [c.get('texte') or c.get('brut') or c for c in r.get('non_adosses', [])]
        mn = vf.mal_nommes(e[cle], r.get('adosses', []), valeurs) if 'adosses' in r else []
        print(f"{e['id']:12} {cle:4} valeurs={len(valeurs):3} non_adossés={len(r.get('non_adosses',[]))} mal_nommés={len(mn)}")
        for c in r.get('non_adosses', []):
            print('     NA', {k: c[k] for k in c if k in ('valeur', 'unite', 'ligne', 'brut')} if isinstance(c, dict) else c)
        for c in mn:
            print('     MN', {k: c[k] for k in c if k in ('valeur', 'attendu', 'ligne', 'libelle')} if isinstance(c, dict) else c)
