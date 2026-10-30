"""Lecture de R3 (avenant R3 de REGLE.md, lecture écrite d'avance) : échéances par version, sur les tours joués par les
DEUX versions, séparément pour le vertical (D8) et pour l'éco ; même fonction `echeances` que les contrôles de R2
(`controles_code_v2t.py`). Aucun appel. Sortie : `rejeu_r3.json`.

    python results/multiversion/2026-10-30_recette_v2t/compter_r3.py
"""
import importlib.util
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.argv = sys.argv[:1]
_s = importlib.util.spec_from_file_location("controles_v2t", ICI / "controles_code_v2t.py")
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)
TAG = ICI.parent / "2026-10-30_r3_v2t"


def verdict(e_t: int, e_s: int) -> str:
    ecart = e_t - e_s
    return "non imputable" if ecart <= 1 else ("échec confirmé" if ecart >= 3 else "non concluant")


def lire_vertical(v: str) -> dict:
    lignes = [json.loads(x) for x in (TAG / f"{v}__vertical.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    return {(r["id"], r["turn"]): r for r in lignes if not r.get("error")}


def lire_eco(v: str) -> dict:
    out = {}
    for f in sorted((ICI / "r3_eco").glob(f"reponses_r3_eco_*_{v}.json")):
        for t in C._lire_lanceur(str(f.relative_to(ICI))):
            if t["answer"] or t["error"]:
                out[(t["id"], t["turn"])] = t
    return out


res = {}
for banc, lire in (("vertical", lire_vertical), ("eco", lire_eco)):
    lus = {v: lire(v) for v in ("v2t", "v2s")}
    communs = sorted(set(lus["v2t"]) & set(lus["v2s"]))
    ech = {v: sorted(C.echeances([lus[v][k] for k in communs])) for v in lus}
    e = {v: len(ech[v]) for v in ech}
    res[banc] = {"tours_communs": len(communs), "E": e, "tours_en_echeance": ech,
                 "hors_lecture_un_seul_cote": {v: sorted(f"{a}.{b}" for a, b in set(lus[v]) - set(communs)) for v in lus},
                 "ecart": e["v2t"] - e["v2s"], "verdict": verdict(e["v2t"], e["v2s"])}
(ICI / "rejeu_r3.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
