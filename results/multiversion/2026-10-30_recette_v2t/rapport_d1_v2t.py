"""[v2t, 30/10] Copie de `../2026-10-29_recette_v2s/rapport_d1_v2s.py`, versions décalées (v2t jugée, v2s référence). Texte d'origine : D1 de la recette v2s (REGLE, section 4, texte de P1, la v2r tenant la place de la v2p), depuis les verdicts bruts du
juge (`judge/verdicts.jsonl`, une passe Sonnet 5.5 medium : v2t, v2s et chatgpt_web jugées ensemble). Mêmes fonctions de
recouvrement et de bloc prudent que la recette P1 (`../2026-10-28_recette_v2s/rapport_recette_v2s.py`), importées.
(a) erreurs de fait sur les 59 tours hors recouvrement, lecture prudente : v2t au plus v2s ; chaque erreur v2t à classer
à la main ; (b) note « références » sur les 79 : v2t moins v2s, 0 ou plus tenu, baisse de 0,14 ou moins non concluant.
Dérive : v2s rejugée à plus de 0,20 de sa note de la recette P1 (`rapport_recette_v2s.json`). Aucun appel d'API.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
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
# [v2t] Dérive : la v2s rejugée contre sa note de la recette P2 (`../2026-10-29_recette_v2s/rapport_d1_v2s.json`, 4,12).
REF_P1 = json.loads((ICI.parent / "2026-10-29_recette_v2s/rapport_d1_v2s.json").read_text(encoding="utf-8"))
NOTE_V2R_P1 = REF_P1["v2s"]["vertical_79"]["note"]


def verdicts(v):
    return {(x["id"], x["turn"]): x for x in map(json.loads, open(ICI / "judge/verdicts.jsonl"))
            if x["version"] == v and x["banc"] == "vertical"}


def traces(v):
    return {(r["id"], r["turn"]): r for r in map(json.loads, open(ICI / f"{v}__vertical.jsonl"))}


def echecs(tr):
    return {k for k, r in tr.items() if r.get("error") or (r.get("trace") or {}).get("secours") == "vide"}


def moyenne(vd, tours, c):
    j = [vd[t][c] for t in tours if t in vd]
    return round(sum(j) / len(j), 3)


banc = json.loads(rj4.BANCS["vertical"].read_text())
tous = [(it["id"], i) for it in banc["items"] for i in range(len(it["turns"]))]
commun = rj4.recouvrement()
hors = [t for t in tous if t not in commun]
assert (len(tous), len(hors)) == (79, 59)
vs, vr, vw = verdicts("v2t"), verdicts("v2s"), verdicts("chatgpt_web")
hs, hr = echecs(traces("v2t")), echecs(traces("v2s"))
out = {"verdicts": {"v2t": len(vs), "v2s": len(vr), "chatgpt_web": len(vw)},
       "echecs_hors_juge": {"v2t": sorted(f"{a}.{b}" for a, b in hs), "v2s": sorted(f"{a}.{b}" for a, b in hr)},
       "v2t": {"hors_59": rjc.bloc_prudent(vs, hors, hs), "vertical_79": rjc.bloc_prudent(vs, tous, hs),
               "par_critere_79": rjc.par_critere(vs, tous)},
       "v2s": {"hors_59": rjc.bloc_prudent(vr, hors, hr), "vertical_79": rjc.bloc_prudent(vr, tous, hr),
               "par_critere_79": rjc.par_critere(vr, tous)}}
d_ref = round(moyenne(vs, tous, "references") - moyenne(vr, tous, "references"), 3)
out["D1a"] = {"v2t": out["v2t"]["hors_59"]["prudent_echecs"], "v2s": out["v2s"]["hors_59"]["prudent_echecs"]}
out["D1b"] = {"references_v2t_moins_v2s": d_ref, "verdict": "tenu" if d_ref >= 0 else ("non concluant" if d_ref >= -0.14 else "échec")}
out["derive"] = {"note_v2s_rejugee": out["v2s"]["vertical_79"]["note"], "note_v2s_p1": NOTE_V2R_P1,
                 "derive": abs(out["v2s"]["vertical_79"]["note"] - NOTE_V2R_P1) > 0.20}
out["erreurs_v2t"] = {f"{a}.{b}": vs[(a, b)]["erreur_detail"] for (a, b) in sorted(vs) if vs[(a, b)]["erreur_factuelle"]}
out["erreurs_v2s"] = {f"{a}.{b}": vr[(a, b)]["erreur_detail"] for (a, b) in sorted(vr) if vr[(a, b)]["erreur_factuelle"]}
(ICI / "rapport_d1_v2t.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: out[k] for k in ("verdicts", "echecs_hors_juge", "D1a", "D1b", "derive")}, ensure_ascii=False, indent=1))
print("notes 79 :", out["v2t"]["vertical_79"]["note"], "v2t ;", out["v2s"]["vertical_79"]["note"], "v2s")
print("erreurs v2t :", json.dumps(out["erreurs_v2t"], ensure_ascii=False, indent=1))
print("erreurs v2s :", list(out["erreurs_v2s"]))
