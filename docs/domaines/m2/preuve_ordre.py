"""Preuve du correctif 11313 : entre deux dumps de la marche M2 (avant et après le correctif), la seule différence
admise est l'ORDRE des principaux du bloc `domaines` d'un double diplôme. Écrit la liste nommée des fiches dont
l'affichage change.

    python docs/domaines/m2/preuve_ordre.py <avant.jsonl> <apres.jsonl> --base <sqlite> --sortie <json>
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path


def ordre_neutre(x):
    """Copie où chaque liste `principaux` est triée : deux sorties égales ainsi ne diffèrent que par cet ordre."""
    if isinstance(x, dict):
        return {k: (sorted(v, key=lambda p: p["cle"]) if k == "principaux" else ordre_neutre(v)) for k, v in x.items()}
    if isinstance(x, list):
        return [ordre_neutre(v) for v in x]
    return x


def principaux(x, out: dict) -> dict:
    """{id: [clés des principaux]} pour chaque formation d'une sortie (fiche ou trame)."""
    if isinstance(x, dict):
        if "id" in x and isinstance(x.get("domaines"), dict):
            out[x["id"]] = [p["cle"] for p in x["domaines"]["principaux"]]
        for v in x.values():
            principaux(v, out)
    elif isinstance(x, list):
        for v in x:
            principaux(v, out)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("avant", type=Path)
    ap.add_argument("apres", type=Path)
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--sortie", type=Path, required=True)
    a = ap.parse_args(argv)
    lire = lambda p: {d["k"]: json.loads(d["v"]) for d in map(json.loads, p.open(encoding="utf-8"))}  # noqa: E731
    av, ap_ = lire(a.avant), lire(a.apres)
    con = sqlite3.connect(f"file:{a.base}?mode=ro", uri=True)
    doubles = {i for (i,) in con.execute("SELECT noeud_id FROM noeud WHERE json_extract(attributs_json, "
                                         "'$.double_diplome') = 1")}
    ecarts = [k for k in sorted(set(av) & set(ap_)) if av[k] != ap_[k]]
    hors_ordre = [k for k in ecarts if ordre_neutre(av[k]) != ordre_neutre(ap_[k])]
    avant_p, apres_p = {}, {}
    for k in ecarts:
        principaux(av[k], avant_p)
        principaux(ap_[k], apres_p)
    changees = sorted(i for i in apres_p if avant_p.get(i) != apres_p[i])
    intitules = dict(con.execute(f"SELECT id, intitule FROM formation WHERE id IN ({','.join('?' * len(changees))})",
                                 changees)) if changees else {}
    doc = {"sorties_comparees": len(set(av) & set(ap_)), "cles_differentes": sorted(set(av) ^ set(ap_)),
           "sorties_en_ecart": len(ecarts), "ecarts_hors_ordre_des_principaux": hors_ordre[:10],
           "fiches_dont_l_ordre_change": [{"id": i, "intitule": intitules.get(i), "avant": avant_p.get(i),
                                           "apres": apres_p[i]} for i in changees],
           "toutes_sont_des_doubles": set(changees) <= doubles, "doubles_dans_la_base": len(doubles)}
    a.sortie.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: doc[k] for k in ("sorties_comparees", "sorties_en_ecart", "toutes_sont_des_doubles",
                                          "doubles_dans_la_base")}, ensure_ascii=False),
          len(changees), "fiches dont l'ordre change ;", len(hors_ordre), "écarts hors ordre")
    return 0 if not hors_ordre and doc["toutes_sont_des_doubles"] and changees and not doc["cles_differentes"] else 1


if __name__ == "__main__":
    sys.exit(main())
