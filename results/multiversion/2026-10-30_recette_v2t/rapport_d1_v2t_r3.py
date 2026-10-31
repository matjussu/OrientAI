"""D1 de la recette v2t après le rejeu ciblé R3 (lecture écrite avant le second passage du juge, D1_AVANT_DECISION.md) :
les 79 tours du premier passage, où les 25 tours des 15 conversations de R3 sont remplacés DES DEUX CÔTÉS par leurs
verdicts du second passage (même juge, mêmes cartes) et leurs traces de R3. Mêmes fonctions que `rapport_d1_v2t.py`.
Aucun appel. Sortie : `rapport_d1_v2t_r3.json`.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
R3 = ICI.parent / "2026-10-30_r3_v2t"
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))


def _module(nom, chemin):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    sys.modules[nom] = m
    spec.loader.exec_module(m)
    return m


rj4 = _module("rj4", RACINE / "docs/cerveau/etape4/mesures/rapport_juge.py")
rjc = _module("rjc", RACINE / "docs/cerveau/lotC/mesures/rapport_juge_lotC.py")


def verdicts(dossier: Path, v: str) -> dict:
    return {(x["id"], x["turn"]): x for x in map(json.loads, open(dossier / "judge/verdicts.jsonl"))
            if x["version"] == v and x["banc"] == "vertical"}


def traces(dossier: Path, v: str) -> dict:
    return {(r["id"], r["turn"]): r for r in map(json.loads, open(dossier / f"{v}__vertical.jsonl"))}


def echecs(tr: dict) -> set:
    return {k for k, r in tr.items() if r.get("error") or (r.get("trace") or {}).get("secours") == "vide"}


def moyenne(vd: dict, tours: list, c: str) -> float:
    j = [vd[t][c] for t in tours if t in vd]
    return round(sum(j) / len(j), 3)


banc = json.loads(rj4.BANCS["vertical"].read_text())
tous = [(it["id"], i) for it in banc["items"] for i in range(len(it["turns"]))]
hors = [t for t in tous if t not in rj4.recouvrement()]
assert (len(tous), len(hors)) == (79, 59)
out = {}
sub = {}
for v in ("v2t", "v2s"):
    v1, v3 = verdicts(ICI, v), verdicts(R3, v)
    t1, t3 = traces(ICI, v), traces(R3, v)
    assert len(v3) == len(t3) == 25, (v, len(v3), len(t3))
    remplaces = sorted(set(v3))
    vd = {**v1, **v3}
    ech = (echecs(t1) - set(remplaces)) | echecs(t3)
    sub[v] = (vd, ech, v3, echecs(t3))
    out[v] = {"remplaces": len(remplaces), "echecs_hors_juge": sorted(f"{a}.{b}" for a, b in ech),
              "hors_59": rjc.bloc_prudent(vd, hors, ech), "vertical_79": rjc.bloc_prudent(vd, tous, ech),
              "par_critere_79": rjc.par_critere(vd, tous),
              "erreurs_de_fait": {f"{a}.{b}": vd[(a, b)]["erreur_detail"] for (a, b) in sorted(vd)
                                  if (a, b) in set(tous) and vd[(a, b)]["erreur_factuelle"]}}
d_ref = round(moyenne(sub["v2t"][0], tous, "references") - moyenne(sub["v2s"][0], tous, "references"), 3)
out["D1a"] = {"v2t": out["v2t"]["hors_59"]["prudent_echecs"], "v2s": out["v2s"]["hors_59"]["prudent_echecs"],
              "tenu": out["v2t"]["hors_59"]["prudent_echecs"] <= out["v2s"]["hors_59"]["prudent_echecs"]}
out["D1b"] = {"references_v2t_moins_v2s": d_ref,
              "verdict": "tenu" if d_ref >= 0 else ("non concluant" if d_ref >= -0.14 else "échec")}
r3 = sorted(sub["v2t"][2])
out["seuls_25_de_R3"] = {"references_v2t_moins_v2s": round(moyenne(sub["v2t"][2], r3, "references")
                                                            - moyenne(sub["v2s"][2], r3, "references"), 3),
                         "secours_vides": {v: sorted(f"{a}.{b}" for a, b in sub[v][3]) for v in sub}}
v2s_p1 = verdicts(ICI, "v2s")
out["stabilite_v2s_sur_les_25"] = {"note_premier_passage": moyenne(v2s_p1, r3, "references"),
                                   "note_second_passage": moyenne(sub["v2s"][2], r3, "references"),
                                   "note_v2t_premier_passage": moyenne(verdicts(ICI, "v2t"), r3, "references"),
                                   "note_v2t_second_passage": moyenne(sub["v2t"][2], r3, "references")}
(ICI / "rapport_d1_v2t_r3.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps({k: out[k] for k in ("D1a", "D1b", "seuls_25_de_R3", "stabilite_v2s_sur_les_25")}, ensure_ascii=False, indent=1))
print("notes 79 :", out["v2t"]["vertical_79"]["note"], "v2t ;", out["v2s"]["vertical_79"]["note"], "v2s")
print("échecs hors juge :", out["v2t"]["echecs_hors_juge"], out["v2s"]["echecs_hors_juge"])
print("erreurs v2t :", json.dumps(out["v2t"]["erreurs_de_fait"], ensure_ascii=False, indent=1))
print("erreurs v2s :", list(out["v2s"]["erreurs_de_fait"]))
