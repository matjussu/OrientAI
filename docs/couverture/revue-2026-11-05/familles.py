"""Familles de « manque de fond » (élément nécessaire absent), par mots clés, ordre de priorité fixe.
Lit themes/defauts_themes.jsonl de l'analyse Large 4. Reproductible, sans modèle."""
import json,re,sys
from collections import defaultdict
SRC=sys.argv[1]
FAM=[
 ('transparence', r"année des données|session|historique|prénom|appareil|serveur|se tromper|vérifier les chiffres|prestataire|navigateur|2023 à 2025|quelle année|commande peut effacer"),
 ('situation_reorientation', r"réorient|en cours d'année|ECTS|attestation|formation continue|CPF|transition profession|reconversion|26 ans|ADPF|licence visée|épuis|à bout|va mal"),
 ('cout_aides', r"coût|frais|CVEC|bourse|gratuit|prix|budget|rémunér|payé|exonér|montant|€|reste à charge|privé"),
 ('profil_admis', r"profil des admis|mentions|part de bac|bacs? pro|bacs? techno|niveau (réellement )?attendu|bacheliers"),
 ('nature_diplome_selectivite', r"grade de licence|diplôme national|non sélecti|sélecti|BUT d'un BTS|ne fait pas monter"),
 ('suites_alternatives', r"suite|alternativ|BUT|bachelor|BTS|licence pro|école d'ingénieur|débouché|PC,|voie|pharmacie|apprentissage|alternance|piste|formation"),
 ('procedure_calendrier', r"calendrier|procédure|démarche|dossier|épreuve|candidat|modalités|admission|scolarité|seuil|10 vœux|spécialités"),
 ('reforme', r"dispense|réforme|LPE"),
 ('insertion_salaire', r"insertion|salaire|emploi|chômage"),
]
rows=[json.loads(l) for l in open(SRC)]
for modele in ('ref','l4'):
    g=[r for r in rows if r['modele']==modele and r['theme']=='manque_fond' and r['cadre']=='paire']
    tours=defaultdict(set); juges=defaultdict(lambda: defaultdict(set)); autre=[]
    for r in g:
        f=next((n for n,p in FAM if re.search(p,r['explication'],re.I)),'autre')
        tours[f].add(r['id']); juges[f][r['id']].add(r['juge'])
        if f=='autre': autre.append(r['explication'][:90])
    print(f"== {modele} : {len(g)} défauts, {len({r['id'] for r in g})} réponses")
    for n,_ in FAM+[('autre','')]:
        deux=sum(1 for v in juges[n].values() if len(v)==2)
        print(f"  {n:28} {len(tours[n]):3} réponses (deux juges : {deux})  {sorted(tours[n]) if modele=='ref' else ''}")
    if modele=='ref': print('  autre :',autre)
