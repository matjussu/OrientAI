"""Relecture simulée sur une COPIE de la base (mesure de couverture « état relu », jamais une décision) : les liens
`propose` des règles nommées passent `valide`, relu_par « simulation ». Procédé du checkpoint du 07/10 (base
4e615e08b4e9), retrouvé par comparaison avec 8403a226d37b et versionné ici : 640 correspondance_for_sante_2026 et 102
onisep_formation_min_requise, tous ; rncp_code_rome : 55 sur 86 seulement, critère non retrouvé. Sans effet sur c1/c5 :
ces liens sont de nature rncp_vise, et metier_lu ne lit que accessible_avec (définition de la vue, lue le 07/10).

    python3 -I simuler_relecture.py <base> <copie> <regle> [<regle> ...]
"""
import shutil
import sqlite3
import sys
from collections import Counter

base, copie, regles = sys.argv[1], sys.argv[2], sys.argv[3:]
if not regles:
    sys.exit("au moins une règle")
shutil.copyfile(base, copie)
con = sqlite3.connect(copie)
avant = Counter(r for (r,) in con.execute(
    f"SELECT regle_id FROM lien WHERE statut = 'propose' AND regle_id IN ({', '.join('?' * len(regles))})", regles))
con.execute(f"UPDATE lien SET statut = 'valide', relu_par = 'simulation', relu_le = '2026-10-07' WHERE statut = "
            f"'propose' AND regle_id IN ({', '.join('?' * len(regles))})", regles)
con.commit()
for r in regles:
    print(f"{r} : {avant.get(r, 0)} liens propose -> valide")
if not sum(avant.values()):
    sys.exit("aucun lien simulé : la mesure « relue » serait la mesure « construite »")
