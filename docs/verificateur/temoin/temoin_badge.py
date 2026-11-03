"""Ce que l'élève voit en observation (relecture de Jarvis de la PR #307, 02/11) : les tours du témoin rejoués hors ligne
dans les deux modes, et, pour chacun, la trame `done.verification` du moteur (`src/api/forme.py`) et les garanties.
Rend `badge_entrees.json`, que `badgeVerifie` et `panneauVerifie` du site (OrientAI_Platform origin/main 40551f0,
`src/lib/clairiere/reponse.ts`, le vrai code, compilé par esbuild) lisent ensuite. Résultat : `badge.txt`.

Usage, depuis la racine du dépôt : python docs/verificateur/temoin/temoin_badge.py <base_etape_c.sqlite>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from temoin_brouillons_reels import RECETTE, TOURS, _outils, _rejouer  # noqa: E402

from src.api import forme  # noqa: E402


def main(base: Path) -> None:
    vrais = _outils(base)
    tours = {d["id"]: d for d in map(json.loads, RECETTE.open(encoding="utf-8"))
             if d["id"] in TOURS and (d.get("turn") or 0) == 0}
    sortie = []
    for id_ in TOURS:
        for mode in ("actif", "observation"):
            r, _, _ = _rejouer(tours[id_], vrais, mode)
            t = r["trace"]
            sortie.append({"id": id_, "mode": mode, "garantie_adosses": t["garantie_adosses"],
                           "garantie_citations": t["garantie_citations"],
                           "non_adosses_servis": [c["texte"] if "texte" in c else c["valeur"]
                                                  for c in t["verification_finale"]["non_adosses"]],
                           "verification": forme.verification(t, r["reponse"])})
    (Path(__file__).parent / "badge_entrees.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n",
                                                              encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
