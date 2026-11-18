"""V3b couche 1 : ENTREE_MAX des témoins de prod, mesuré au banc « après » (décision de Jarvis sur B473, 18/11 : chaque
lot pose son seuil = plus haute entrée du 1er appel au cerveau mesurée + 150 ; un dépassement seul n'est pas un retour
arrière). Lit le `.jsonl` du banc (champ `appels`, premier appel au modèle du cerveau, ni le filtre ni l'embedding), le
compare question par question au banc « avant » du 18/11, écrit `entree_max.json` à côté du `.jsonl`.

    .venv/bin/python docs/catalogue/v3b/lanceurs/entree_max.py results/multiversion/<tag>/<version>__v3b_couche1.jsonl
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[4]
AVANT = DEPOT / "results/multiversion/2026-11-18_v3b_avant/v2w__v3b_couche1.jsonl"
MARGE = 150                      # B473, décision de Jarvis du 18/11
CERVEAU = "zai-glm-5-3"          # modèle du cerveau au banc (REGLE du banc « avant », section 2)


def premiers(chemin: Path) -> dict[str, int]:
    out = {}
    for brut in chemin.read_text(encoding="utf-8").splitlines():
        l = json.loads(brut)
        cerveau = [a for a in l.get("appels") or [] if a.get("modele") == CERVEAU]
        if not cerveau or not isinstance(cerveau[0].get("entree"), int):
            raise SystemExit(f"{l.get('id')} : aucun appel au cerveau mesuré")
        out[l["id"]] = cerveau[0]["entree"]
    if not out:
        raise SystemExit(f"{chemin} : aucune conversation (une mesure sur zéro élément échoue)")
    return out


def main() -> None:
    apres_f = Path(sys.argv[1])
    apres, avant = premiers(apres_f), premiers(AVANT)
    version = {json.loads(b)["version"] for b in apres_f.read_text(encoding="utf-8").splitlines()}
    if len(version) != 1:
        raise SystemExit(f"plusieurs versions dans {apres_f} : {version}")
    d = {"version": version.pop(), "mesure": str(apres_f.relative_to(DEPOT)), "conversations": len(apres),
         "entree_min": min(apres.values()), "entree_max_mesuree": max(apres.values()), "marge": MARGE,
         "entree_max": max(apres.values()) + MARGE, "avant_min_max": [min(avant.values()), max(avant.values())],
         "ecart_par_question": {k: apres[k] - avant[k] for k in sorted(apres) if k in avant}}
    (apres_f.parent / "entree_max.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(d, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
