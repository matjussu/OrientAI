"""D1 au sens strict de la REGLE (§3) lu sur la passe du juge du 14/10 15h31-15h39, qui a noté les 192 tâches sur la
grille STANDARD (`RUBRIC`) et non sur RUBRIC_V2M : `texte_lot` écrivait `RUBRIC` en dur dans le .txt lu par le juge
(corrigé, garde `controler_lot_texte` dans `juger preparer`). Le champ `erreur_factuelle` existe dans les deux grilles,
même libellé aux accents près (RUBRIC est écrite sans accents). Demande de Jarvis du 14/10 : cette passe pourrait servir
à D1 plutôt que de reconsommer le quota ; la décision est à Jarvis et à Matteo.

Classement P2 : `../classement_p2.json`. Comme au banc v2l, seule « carte_perimee » sort du compte ; le compte avec
« juge_en_tort » sorti aussi est publié à côté.

Usage (racine du worktree) :
    ~/projets/OrientIA/.venv/bin/python -I results/multiversion/2026-10-14_recette_v2m2/judge_grille_standard/d1_grille_standard.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
TAG = ICI.parent
RACINE = ICI.parents[3]
sys.path.insert(0, str(RACINE))
spec = importlib.util.spec_from_file_location("rj4", RACINE / "docs/cerveau/etape4/mesures/rapport_juge.py")
rj4 = importlib.util.module_from_spec(spec)
sys.modules["rj4"] = rj4
spec.loader.exec_module(rj4)


def main() -> dict:
    mapping = json.loads((ICI / "label_mapping.json").read_text())
    v = {}
    for oid, m in mapping.items():
        v[(m["version"], m["id"], m["turn"])] = json.loads((ICI / "verdicts" / f"{oid}.json").read_text())
    assert len(v) == 192
    banc = json.loads(rj4.BANCS["vertical"].read_text())
    tous = [(it["id"], i) for it in banc["items"] for i in range(len(it["turns"]))]
    commun = rj4.recouvrement()
    hors = [t for t in tous if t not in commun]
    ech = set(json.loads((RACINE / "results/multiversion/echantillon_vertical_25.json").read_text())["ids"])
    assert (len(tous), len(hors)) == (79, 59)
    pannes, secours = {}, {}
    for ver in ("v2m", "v2l"):
        recs = [json.loads(x) for x in (TAG / f"{ver}__vertical.jsonl").read_text().splitlines() if x.strip()]
        # Lecture prudente du banc v2l (`echecs_hors_juge`) : tour en erreur ou secours vide, sur les 59 seulement.
        pannes[ver] = sorted(f"{r['id']}.{r['turn']}" for r in recs if (r["id"], r["turn"]) not in commun
                             and (r.get("error") or (r.get("trace") or {}).get("secours") == "vide"))
        secours[ver] = {f"{r['id']}.{r['turn']}": r["trace"]["secours"] for r in recs
                        if (r.get("trace") or {}).get("secours") is not None}
    cl = json.loads((TAG / "classement_p2.json").read_text())

    def err(ver, tours):
        return [f"{a}.{b}" for a, b in tours if (ver, a, b) in v and v[(ver, a, b)]["erreur_factuelle"]]

    out = {"grille": "standard (RUBRIC), pas RUBRIC_V2M", "pannes_hors_59": pannes, "secours_79": secours,
           "brut": {ver: {"hors_59": err(ver, hors), "vertical_79": err(ver, tous),
                          "echantillon_34": err(ver, [t for t in tous if t[0] in ech])}
                    for ver in ("v2m", "v2l", "chatgpt_web")},
           "classement_p2": {k: c["classe"] for k, c in cl.items()}}
    m59 = out["brut"]["v2m"]["hors_59"]
    sans_perimees = [t for t in m59 if cl.get(t, {}).get("classe") != "carte_perimee"]
    sans_juge = [t for t in sans_perimees if cl.get(t, {}).get("classe") != "juge_en_tort"]
    l59 = len(out["brut"]["v2l"]["hors_59"]) + len(pannes["v2l"])
    out["D1"] = {"brut": f"v2m {len(m59) + len(pannes['v2m'])} contre v2l {l59}",
                 "regle_v2l_carte_perimee_sortie": f"v2m {len(sans_perimees) + len(pannes['v2m'])} contre v2l {l59}",
                 "tenu_regle_v2l": len(sans_perimees) + len(pannes["v2m"]) <= l59,
                 "juge_en_tort_sorti_aussi": f"v2m {len(sans_juge) + len(pannes['v2m'])} contre v2l {l59}"}
    (ICI / "d1_grille_standard.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=False, indent=1))
