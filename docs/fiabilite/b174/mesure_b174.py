"""Mesure de la garde de rendu B174 sur des réponses servies par les bancs (hors ligne, 0 appel).

    .venv/bin/python -m docs.fiabilite.b174.mesure_b174 BASE.sqlite SORTIE.json FICHIER.jsonl [...]

Pour chaque réponse (champ `answer`) : le motif de `src/api/garde_rendu.motif`. Pour chaque réponse arrêtée : le
secours que la garde servirait à sa place, construit sur la trace du banc (fiches lues, chiffres revérifiés), avec
les noms des formations lus dans la base C (lecture seule), comme `par_id` en prod.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from collections import Counter

from src.api import forme, garde_rendu


class _ParId(dict):
    def __init__(self, con: sqlite3.Connection):
        super().__init__()
        self.con = con

    def get(self, id_, defaut=None):
        if id_ not in self:
            self[id_] = forme.fiche(self.con, id_)
        return super().get(id_) or defaut


def mesurer(fichiers: list[str], par_id: dict | None = None) -> dict:
    total, motifs, arretees = 0, Counter(), []
    for f in fichiers:
        for ligne in open(f, encoding="utf-8"):
            try:
                d = json.loads(ligne)
            except json.JSONDecodeError:
                continue
            if not isinstance(d, dict) or not isinstance(d.get("answer"), str):
                continue
            total += 1
            m = garde_rendu.motif(d["answer"])
            motifs[m or "aucun"] += 1
            if m is None:
                continue
            trace = json.loads(json.dumps(d.get("trace") or {}))
            servi = garde_rendu.appliquer(d["answer"], trace, par_id)
            arretees.append({"fichier": f, "id": d.get("id"), "tour": d.get("turn"), "motif": m,
                             "secours_avant": trace["garde_rendu"]["secours_avant"],
                             "caracteres_retires": trace["garde_rendu"]["caracteres_retires"],
                             "secours_servi": trace["secours"], "formations": trace["designees"],
                             "chiffres_adosses": len(trace["verification_finale"]["adosses"]),
                             "chiffres_non_adosses": len(trace["verification_finale"]["non_adosses"]),
                             "raisonnement_dans_le_servi": garde_rendu.motif(servi) is not None,
                             "texte_servi": servi})
    return {"reponses": total, "motifs": dict(motifs), "arretees": arretees}


if __name__ == "__main__":
    base, sortie, *fichiers = sys.argv[1:]
    out = mesurer(fichiers, _ParId(sqlite3.connect(f"file:{base}?mode=ro", uri=True)))
    with open(sortie, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "arretees"}, ensure_ascii=False))
    for a in out["arretees"]:
        print(a["fichier"].split("/")[-2], a["id"], a["tour"], a["motif"], a["secours_avant"], "->",
              a["secours_servi"], a["formations"], a["chiffres_adosses"], a["chiffres_non_adosses"])
