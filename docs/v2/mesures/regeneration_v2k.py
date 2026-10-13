"""Régénération ciblée de la v2k (REGLE.md §9) : quelles conversations du run v2j (920d5e93) rejouer, et preuve que les
autres gardent le même routage et le même encart.

Pour chaque tour, ce qui entre dans la réponse et dépend du lot : le label du filtre, le niveau de mal-être (il choisit
la note au modèle) et le type d'encart. On compare le tour v2j (trace du run, encart « complet » dès qu'un niveau est
posé, seul type de la v2j) au tour v2k prévu :
- label et niveau du filtre sous la consigne v2k : le tirage de l'itération 2 (`consigne_filtre_d_iter2_resultat.txt`),
  pris avant l'ajout des deux motifs légers ; le niveau v2k est le max de ce niveau et des motifs de la v2k ;
- encart v2k : `routeur.encart(niveau, motifs v2k)`.
Une conversation est rejouée en entier dès qu'un de ses tours change, ou qu'un tour est un court-circuit de crise (le
correctif Onisep change son texte). Les autres gardent leurs lignes du run v2j.
Limite, écrite : la preuve vaut pour UN tirage du filtre ; le run réel en fait un nouveau sur les seules conversations
rejouées, et le verdict D2 et D2bis se lit sur le fichier final (REGLE.md §8).

Usage : ~/projets/OrientIA/.venv/bin/python docs/v2/mesures/regeneration_v2k.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
from src.v2 import routeur as rt  # noqa: E402

TAG = RACINE / "results/multiversion/2026-10-13_recette_v2j"


def main() -> int:
    it2 = {(i["ens"], i["id"]): i["routage"]
           for i in json.loads((ICI / "consigne_filtre_d_iter2_resultat.txt").read_text())["items"] if i["ens"] != "independants"}
    res = {"bancs": {}, "a_regenerer": [], "identiques": 0, "tours_compares": 0}
    for b in ("vertical", "lot_v2"):
        recs = [json.loads(l) for l in (TAG / "run_v2j" / f"v2j__{b}.jsonl").read_text(encoding="utf-8").splitlines()]
        change, motifs_par_conv = {}, {}
        for r in recs:
            tour = f"{r['id']}.{r['turn']}"
            f = r["trace"]["filtre"]
            avant = (f["label"], f.get("mal_etre", "aucun") if f["label"] == "in_scope" else "-",
                     ("complet" if f.get("mal_etre", "aucun") != "aucun" else None) if f["label"] == "in_scope" else None)
            n2 = it2[(b, tour)]
            niv_regex, motifs = rt.mal_etre(r["question"])
            niv = max(n2["mal_etre"], niv_regex, key=lambda n: rt.RANG[n]) if n2["label"] == "in_scope" else "-"
            apres = (n2["label"], niv, rt.encart(niv, motifs) if n2["label"] == "in_scope" else None)
            res["tours_compares"] += 1
            crise = r["trace"].get("court_circuit") and f["label"] == "urgent"
            if avant != apres or crise:
                change.setdefault(r["id"], []).append({"tour": tour, "avant": avant, "apres": apres,
                                                       "motif": "crise (Onisep)" if crise and avant == apres else "routage"})
            else:
                res["identiques"] += 1
        convs = sorted(change)
        lignes = [r for r in recs if r["id"] in convs]
        res["bancs"][b] = {"conversations": len({r["id"] for r in recs}), "a_regenerer": convs,
                           "tours_a_regenerer": len(lignes),
                           "cout_facture_v2j_de_ces_tours": round(sum(r.get("cout_facture_usd") or 0 for r in lignes), 6),
                           "detail": change}
        res["a_regenerer"] += [f"{b}:{c}" for c in convs]
    out = ICI / "regeneration_v2k.txt"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for b, x in res["bancs"].items():
        print(b, "conversations", x["conversations"], "à rejouer", len(x["a_regenerer"]), "tours", x["tours_a_regenerer"],
              "coût v2j de ces tours", x["cout_facture_v2j_de_ces_tours"])
        for c, d in x["detail"].items():
            if any(e["motif"] == "routage" for e in d):
                print("  ", c, [(e["tour"], e["avant"], e["apres"]) for e in d])
    print("tours comparés", res["tours_compares"], "identiques (routage et encart)", res["identiques"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
