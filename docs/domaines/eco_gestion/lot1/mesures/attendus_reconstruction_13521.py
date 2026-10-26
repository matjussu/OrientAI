"""Attendus de la reconstruction de la base après la décision 13521 (3 A), tirés de la base du lot sur laquelle la
référence de dérive est figée (26/10). Écrit la liste avant la reconstruction, pour qu'elle se lise contre :
- liens `paysage_mention_master` du périmètre éco, `propose` ici, attendus `valide` (Matteo (13521)) ;
- faits portés par les noeuds InserSup de ces liens : ils existent déjà, leur valeur ne doit pas bouger ;
- faits attendus hors de la référence à cause de 3 A : aucun (la décision change le statut des liens, pas les faits).
Toute autre différence à la reconstruction est une dérive à expliquer avant de réécrire la référence.

    python -I attendus_reconstruction_13521.py <base.sqlite> <sortie.json>
"""
import hashlib
import json
import sqlite3
import sys

base, sortie = sys.argv[1:3]
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
liens = con.execute("SELECT l.de, l.vers, l.ordre FROM lien l JOIN formation f ON f.id = l.de WHERE l.regle_id = "
                    "'paysage_mention_master' AND l.statut = 'propose' AND f.domaine = 'eco_gestion' "
                    "ORDER BY 1, 3").fetchall()
autres = con.execute("SELECT count(*) FROM lien WHERE regle_id = 'paysage_mention_master' AND statut = 'propose'").fetchone()[0]
vers = sorted({v for _, v, _ in liens})
faits = con.execute(f"SELECT source_id, millesime, portee, indicateur, horizon_mois FROM fait WHERE portee IN "
                    f"({','.join('?' * len(vers))}) ORDER BY 3, 4, 2", vers).fetchall()
d = {"base": hashlib.sha256(open(base, "rb").read()).hexdigest()[:12], "decision": "13521, 3 A",
     "liens_attendus_valide": {"nombre": len(liens), "masters": len({d for d, _, _ in liens}),
                               "liens_propose_hors_eco": autres - len(liens),
                               "liste": [list(x) for x in liens]},
     "faits_portes_inchanges": {"nombre": len(faits), "noeuds": len(vers), "liste": [list(x) for x in faits]},
     "faits_attendus_hors_reference": {"nombre": 0, "liste": []}}
json.dump(d, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print({k: (v["nombre"] if isinstance(v, dict) and "nombre" in v else v) for k, v in d.items()},
      "masters", d["liens_attendus_valide"]["masters"], "hors éco", d["liens_attendus_valide"]["liens_propose_hors_eco"])
