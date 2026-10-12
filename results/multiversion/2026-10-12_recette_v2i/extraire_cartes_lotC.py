"""Cartes du vertical lues par le juge le 26/09 (lot C, judge_v2, graine v2-lotC-2026-09-26), extraites des lots archivés,
pour la lecture S du banc de recette (ordre 2026-10-12-1748, décision de Jarvis). Aucun appel d'API.
    python3 -I results/multiversion/2026-10-12_recette_v2i/extraire_cartes_lotC.py
Sortie : cartes_lotC_2026-09-26.json (à côté). Une conversation dont les tâches portent deux blocs différents est refusée."""
import glob
import hashlib
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
J = RACINE / "results/multiversion/2026-09-26_v2c/judge_v2"
MARQUE = "CONTENU DES FICHES :\n"
mapping = json.loads((J / "label_mapping.json").read_text(encoding="utf-8"))
cartes, lots = {}, {}
for lj in sorted(glob.glob(str(J / "lots/vertical_*.json"))):
    lots[Path(lj).name] = hashlib.sha256(Path(lj).read_bytes()).hexdigest()
    for t in json.loads(Path(lj).read_text(encoding="utf-8"))["taches"]:
        cid, p = mapping[t["oid"]]["id"], t["prompt"]
        i = p.find(MARQUE)
        if i < 0:
            continue
        bloc = p[i + len(MARQUE):]
        if cartes.setdefault(cid, bloc) != bloc:
            raise SystemExit(f"{cid} : deux blocs de cartes différents dans les lots du 26/09")
out = {"source": "results/multiversion/2026-09-26_v2c/judge_v2/lots (graine v2-lotC-2026-09-26, consigne de nommage)",
       "lots_sha256": lots, "conversations": len(cartes), "cartes": cartes}
sortie = Path(__file__).with_name("cartes_lotC_2026-09-26.json")
sortie.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
print(len(cartes), "conversations", hashlib.sha256(sortie.read_bytes()).hexdigest()[:12])
