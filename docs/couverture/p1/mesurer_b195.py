"""B195, B205, B218 (train P1, ordre 2026-10-27-1915) : latence des recherches avant et après la table des rangements lue
à l'ouverture, et égalité des sorties. « Avant » = levier `rangements_par_requete` (la requête par fiche sur la vue
rangement_lu, code de la v2p) ; « après » = la table. Mêmes appels que les mesures de L2 et L3
(`docs/couverture/l2/mesures/recherches_base_p1.json`), plus des recherches qui passent par `_las_secondaires` et
`_prepas_secondaires`. Médiane de 5, hors ligne, lecture seule.

    unshare -rn python docs/couverture/p1/mesurer_b195.py <base.sqlite> <sortie.json>
"""
import json
import os
import statistics
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.eval.couverture.acces import outils_servis  # noqa: E402
from src.v2.pipeline import EtatConversation  # noqa: E402

APPELS = [(x["outil"], x["arguments"]) for x in
          json.loads((RACINE / "docs/couverture/l2/mesures/recherches_base_p1.json").read_text(encoding="utf-8"))]
APPELS += [
    ("chercher_formations", {"domaines": ["maths"], "communes": ["Poitiers"]}),
    ("chercher_formations", {"domaines": ["vie"], "types": ["licence"], "regions": ["Bretagne"]}),
    ("chercher_formations", {"domaines": ["droit"], "communes": ["Lyon"]}),
    ("chercher_formations", {"domaines": ["sciences_humaines"], "types": ["licence", "las"]}),
    ("chercher_formations", {"domaines": ["info"], "types": ["cpge"]}),
    ("chercher_formations", {"domaines": ["maths"], "types": ["cpge"], "regions": ["Île-de-France"]}),
    ("chercher_formations", {"domaines": ["physique_chimie"], "types": ["licence"]}),
    ("chercher_formations", {"domaines": ["tourisme_hotellerie"], "regions": ["Bretagne"]}),
    ("chercher_formations", {"domaines": ["enseignement"]}),
]


def jouer(o, outil, args):
    durees, texte = [], ""
    for _ in range(5):
        t0 = time.perf_counter()
        texte = o.executer(outil, json.dumps(args, ensure_ascii=False), EtatConversation()).texte
        durees.append((time.perf_counter() - t0) * 1000)
    return round(statistics.median(durees), 1), texte


def main(base: str, sortie: str) -> int:
    t0 = time.perf_counter()
    o = outils_servis(base, True)
    ouverture = round(time.perf_counter() - t0, 2)
    out, differents = [], 0
    for outil, args in APPELS:
        os.environ["ORIENTIA_SABOTAGE_V2"] = "rangements_par_requete"
        avant, texte_avant = jouer(o, outil, args)
        del os.environ["ORIENTIA_SABOTAGE_V2"]
        apres, texte_apres = jouer(o, outil, args)
        egal = texte_avant == texte_apres
        differents += not egal
        out.append({"outil": outil, "arguments": args, "avant_ms": avant, "apres_ms": apres, "sortie_identique": egal,
                    "longueur": len(texte_apres), "secondaires": "SECONDAIRE" in texte_apres})
        print(outil, json.dumps(args, ensure_ascii=False), avant, apres, "identique" if egal else "DIFFERENT")
    Path(sortie).write_text(json.dumps({"base": base, "ouverture_s": ouverture, "appels": out,
                                        "sorties_differentes": differents}, ensure_ascii=False, indent=1),
                            encoding="utf-8")
    print("ouverture", ouverture, "s ; sorties différentes :", differents)
    return 1 if differents else 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:3]))
