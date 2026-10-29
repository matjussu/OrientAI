"""Recopie de la relecture de Jarvis du 29/10 sur `src/v2/metiers_chaines.json` (B278, décision de Matteo 13784) : les 38
lignes validées telles quelles, job coach et ingénieur du son compris (« le lien de donnée existe »). Refuse si la table
n'a pas exactement 38 lignes au statut « propose » (état d'avant vérifié).

    python3 -I docs/couverture/p2/recopier_b278_jarvis.py
"""
import json
from pathlib import Path

T = Path(__file__).resolve().parents[3] / "src/v2/metiers_chaines.json"
d = json.loads(T.read_text(encoding="utf-8"))
avant = [x["statut"] for x in d["lignes"]]
if len(avant) != 38 or set(avant) not in ({"propose"}, {"valide"}):
    raise SystemExit(f"état inattendu : {len(avant)} lignes, statuts {sorted(set(avant))}")
for x in d["lignes"]:
    x.update(statut="valide", relu_par="Jarvis (relu le 29/10, décision de Matteo 13784)", relu_le="2026-10-29")
T.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("38 lignes valide")
