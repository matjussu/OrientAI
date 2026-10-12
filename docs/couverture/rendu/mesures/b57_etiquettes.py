"""Lot rendu propre, phase 1 : B57, étiquette d'étape « aucun ... dans ma base » quand l'outil a servi du contenu.

Chaque appel `metiers` et `suites` des archives v2i est rejoué, hors ligne, sur la base de prod (code de ce dépôt,
`ORIENTIA_BASE_C_PATH` ou `--base`), et l'étiquette de fin d'étape est recalculée par `pipeline.phrase_resultat`, la
fonction servie. Un appel est TOUCHÉ si l'étiquette dit zéro (« aucun métier relié dans ma base », « aucune suite connue
dans ma base ») alors que la sortie rendue porte au moins un enregistrement citable (`meta["enregistrements"]` non
vide) : l'élève lit « aucun » au-dessus d'une réponse qui en parle. Les étiquettes lues dans les flux de l'API
(`etape_fin`) sont comptées à part, telles que l'élève les a vues.

    PYTHONPATH=. python docs/couverture/rendu/mesures/b57_etiquettes.py --base <base 9b47dad5f5e5> \\
        --sortie docs/couverture/rendu/mesures/b57_etiquettes.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archives  # noqa: E402

ZEROS = ("aucun métier relié dans ma base", "aucune suite connue dans ma base")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--sortie", required=True)
    a = ap.parse_args()
    from src.v2.outils import Outils
    from src.v2.pipeline import EtatConversation, phrase_resultat, trouve

    o = Outils(chemin_base=a.base, conversation=True, fil=True)
    o.activer_metiers(v06=True)
    sha = hashlib.sha256(Path(a.base).read_bytes()).hexdigest()[:12]
    appels, vus, api = [], set(), Counter()
    for t in archives.tours():
        if t["version"] != "v2i":
            continue
        for f in t["etapes_fin"]:
            api[f] += 1
        for x in t["outils"]:
            if x["nom"] not in ("metiers", "suites") or not x["execute"]:
                continue
            cle = (x["nom"], json.dumps(x["arguments"], sort_keys=True, ensure_ascii=False))
            if cle in vus:
                continue
            vus.add(cle)
            try:
                res = o.executer(x["nom"], x["arguments"] if isinstance(x["arguments"], dict) else {}, EtatConversation())
            except Exception as e:  # noqa: BLE001 - compté et dit, jamais caché
                appels.append({"outil": x["nom"], "arguments": x["arguments"], "erreur": f"{type(e).__name__}: {e}"[:200]})
                continue
            etiquette = phrase_resultat(x["nom"], res, trouve(x["nom"], res))
            enrs = len((res.meta or {}).get("enregistrements") or {})
            appels.append({"outil": x["nom"], "arguments": x["arguments"], "etiquette": etiquette,
                           "enregistrements": enrs, "branche": sorted(k for k in ("sante", "prepa") if (res.meta or {}).get(k)),
                           "touche": etiquette in ZEROS and enrs > 0, "debut_sortie": (res.texte or "")[:160],
                           "fichier": t["fichier"], "conversation": t["conversation"]})
    touches = [x for x in appels if x.get("touche")]
    sortie = {"base_sha_fichier": sha, "appels_distincts": len(appels),
              "erreurs": sum(1 for x in appels if "erreur" in x),
              "touches": len(touches), "par_outil_et_branche": dict(Counter(f"{x['outil']}:{'+'.join(x['branche']) or '-'}"
                                                                           for x in touches)),
              "etiquettes_zero_sans_contenu": sum(1 for x in appels if x.get("etiquette") in ZEROS
                                                  and not x.get("enregistrements")),
              "api_etapes_fin_zero": {k: v for k, v in api.items() if k in ZEROS},
              "appels": appels}
    Path(a.sortie).write_text(json.dumps(sortie, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in sortie.items() if k != "appels"}, ensure_ascii=False, indent=1))
    for x in touches:
        print("TOUCHE", x["outil"], x["arguments"], "|", x["etiquette"], "|", x["enregistrements"], "|", x["debut_sortie"][:90])
    return 0


if __name__ == "__main__":
    sys.exit(main())
