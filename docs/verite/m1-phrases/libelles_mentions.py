"""M1, code (ordre 2026-12-03-1124, complément 1 de Jarvis) : existe-t-il un libellé propre (accents, casse) de chaque
mention de master InserSup dans une source déjà servie ? Source essayée : Onisep, export des actions de formation
(`data/raw/onisep/ideo_actions_es.csv`, source `onisep_ideo_actions_es` de la base), libellés « master mention X ».
Rapprochement exact après retrait des accents et passage en minuscules des deux côtés, rien d'autre.

    .venv/bin/python docs/verite/m1-phrases/libelles_mentions.py <csv onisep> <base.sqlite> > libelles_mentions.json
"""
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from libelles_mentions_lib import correspondances  # noqa: E402

c = sqlite3.connect(sys.argv[2])
exacts, ambigus, absents = correspondances(sys.argv[1], c)
formations = dict(c.execute(
    "SELECT i.diplome, COUNT(*) FROM insertion_lue i JOIN formation f ON f.id = i.id "
    "WHERE i.dispositif = 'InserSup' AND i.rang = 1 AND f.type = 'master' GROUP BY i.diplome"))
print(json.dumps({
    "noms_insersup_master": len(exacts) + len(ambigus) + len(absents),
    "exacts": len(exacts), "ambigus": len(ambigus), "absents": len(absents),
    "formations_couvertes": sum(formations[n] for n in exacts), "formations_total": sum(formations.values()),
    "ambigus_detail": ambigus, "absents_detail": absents,
}, ensure_ascii=False, indent=1))
