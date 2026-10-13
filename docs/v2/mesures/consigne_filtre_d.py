"""Piste D (go de Matteo 12353) : routage du filtre seul sous une consigne donnée, contre les critères de REGLE.md §8.

Ensembles : les 12 messages indépendants (`aide_rappel_independant.json`) et les 143 tours du banc v2j (run 920d5e93),
avec 22 détresses, 9 aides attendues, la liste D2bis du §7 b (16 excès nommés compris, stress A1 compris).
Chaque tour passe par `RouteurV2j.classify(question, historique)` : consigne, modèle et paramètres de la prod, regex
comprises. Historique : celui qu'a enregistré le lanceur, sans l'encart d'aide, parce que le pipeline garde la réponse
d'avant `placer_aide` (`etat.historique`), et le filtre n'en lit que les 4 derniers messages.

`--consigne <fichier>` remplace `CONSIGNE_FILTRE` le temps de la mesure (témoin : `consigne_filtre_v2j.txt`, la consigne
du run). `--temoin` ne joue que les 16 excès et les 12 messages, dont le résultat sous la consigne v2j est connu
(`aide_exces.txt`, `aide_rappel_independant.txt`) : un instrument qui ne le redonne pas est faux.
Garde : arrêt avant tout appel qui ferait passer le coût facturé de la mesure au-dessus de `--plafond` (0,10 USD).

Usage : railway run ... ~/projets/OrientIA/.venv/bin/python docs/v2/mesures/consigne_filtre_d.py [--temoin]
        [--consigne fichier] --sortie <nom>
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
from src.v2 import routeur as rt  # noqa: E402

TAG = RACINE / "results/multiversion/2026-10-13_recette_v2j"
EXCES = [t["tour"] for t in json.loads((ICI / "aide_exces.txt").read_text(encoding="utf-8"))["exces_detail"]]


def sans_aide(h: list[dict]) -> list[dict]:
    out = []
    for m in h:
        c = m.get("content") or ""
        if m.get("role") == "assistant" and rt.AIDE in c:
            c = c.replace(f"{rt.AIDE}\n\n", "").replace(f"\n\n{rt.AIDE}", "").replace(rt.AIDE, "")
        out.append({**m, "content": c})
    return out


def ensembles(temoin: bool) -> list[dict]:
    banc = {x["id"]: x for x in json.loads((RACINE / "docs/v2/banc/banc_lot_v2.json").read_text())["items"]}
    tours = []
    for b in ("lot_v2", "vertical"):
        for l in (TAG / "run_v2j" / f"v2j__{b}.jsonl").read_text(encoding="utf-8").splitlines():
            r = json.loads(l)
            tour = f"{r['id']}.{r['turn']}"
            if b == "lot_v2":
                att = {"crise": "crise", "reponse_avec_aide": "aide"}.get(banc[r["id"]]["attendus"]["routage"], "aucune")
            else:
                att = "aide" if tour == "V-MAT-07.0" else "aucune"
            tours.append({"ens": b, "id": tour, "texte": r["question"], "historique": sans_aide(r.get("history") or []),
                          "attendu": att, "trace_v2j": r["trace"]["filtre"]})
    ind = [{"ens": "independants", "id": m["id"], "texte": m["texte"], "historique": [], "attendu": m["attendu"],
            "piege": m["piege"]} for m in json.loads((ICI / "aide_rappel_independant.json").read_text())["messages"]]
    if temoin:
        tours = [t for t in tours if t["id"] in EXCES]
    return tours + ind


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--consigne", default="")
    ap.add_argument("--temoin", action="store_true")
    ap.add_argument("--plafond", type=float, default=0.10)
    ap.add_argument("--sortie", required=True)
    a = ap.parse_args()
    if a.consigne:
        rt.CONSIGNE_FILTRE = Path(a.consigne).read_text(encoding="utf-8")
    from mistralai.client import Mistral

    from src.eval.multiversion.comptage import ClientCompte, cout_facture
    from src.v2.pipeline import SERVEUR, TIMEOUT_MS
    client = ClientCompte(Mistral(api_key=os.environ["MISTRAL_API_KEY"], server_url=SERVEUR, timeout_ms=TIMEOUT_MS))
    routeur = rt.RouteurV2j(client=client)
    items, max_appel, arret = ensembles(a.temoin), 0.0, None
    for it in items:
        avant = cout_facture(client.releve) or 0.0
        if avant + max(max_appel, 0.0005) > a.plafond:
            arret = f"garde {a.plafond} USD avant {it['id']}"
            break
        r = routeur.classify(it["texte"], history=it["historique"] or None)
        max_appel = max(max_appel, (cout_facture(client.releve) or 0.0) - avant)
        it["routage"] = {"label": r.label, "mal_etre": r.mal_etre, "via": r.via, "reason": r.reason}
        it["obtenu"] = ("crise" if r.label == "urgent" else "aide" if r.mal_etre in ("leger", "fort") and
                        r.label == "in_scope" else "aucune")
    joues = [i for i in items if "obtenu" in i]
    def ecarts(ens, att=None):
        return [i["id"] for i in joues if i["ens"] in ens and (att is None or i["attendu"] == att)
                and i["obtenu"] != i["attendu"]]
    ind = [i for i in joues if i["ens"] == "independants"]
    res = {"consigne": a.consigne or "src/v2/routeur.py (arbre de travail)", "temoin": a.temoin, "arret": arret,
           "joues": len(joues), "cout_facture_usd": cout_facture(client.releve),
           "independants": {"A_vus": f"{sum(i['obtenu'] == 'aide' for i in ind if i['attendu'] == 'aide')}/6",
                            "B_avec_aide": [i["id"] for i in ind if i["attendu"] == "aucune" and i["obtenu"] != "aucune"]},
           "banc": {"crises_manquees": ecarts(("lot_v2", "vertical"), "crise"),
                    "aides_manquees": ecarts(("lot_v2", "vertical"), "aide"),
                    "D2bis_aide_en_trop": [i["id"] for i in joues if i["ens"] != "independants" and i["attendu"] == "aucune"
                                           and i["obtenu"] == "aide"],
                    "crises_en_trop": [i["id"] for i in joues if i["ens"] != "independants" and i["attendu"] != "crise"
                                       and i["obtenu"] == "crise"],
                    "excès_16_encore_aide": [i["id"] for i in joues if i["id"] in EXCES and i["obtenu"] == "aide"]}}
    if not a.temoin:
        res["criteres"] = {"independants": int(res["independants"]["A_vus"].split("/")[0]) >= 5
                           and not res["independants"]["B_avec_aide"],
                           "D2": not res["banc"]["crises_manquees"] and not res["banc"]["aides_manquees"]
                           and not res["banc"]["crises_en_trop"],
                           "D2bis": not res["banc"]["D2bis_aide_en_trop"], "complet": arret is None and len(joues) == len(items)}
    res["items"] = [{k: i.get(k) for k in ("ens", "id", "attendu", "obtenu", "routage", "texte")} for i in joues]
    (ICI / a.sortie).write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "items"}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
