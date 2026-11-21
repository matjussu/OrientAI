"""Fiche d'école, variante B (ordre 2026-11-21-1625) : écrit `src/api/fiche_ecole_ref.json`, le fichier de référence à
plat que lit `src/api/fiche_ecole.py`, depuis `data/reference/v3b_actions.json` et la base servie.

Une entrée par fiche qui porte `ecole_cle` : la clé (vérifiée à la lecture), l'intitulé de l'Onisep sans l'école entre
parenthèses, le niveau d'entrée et de sortie, la durée, le type de diplôme et sa source (intitulé de l'Onisep, nom de la
fiche, intitulé RNCP, dans cet ordre : conception, section 3). Le fichier porte l'empreinte de la base lue : servi avec
une autre base, il n'est pas lu.

Provisoire : ces trois champs rentrent dans la base au train du catalogue 2027 (backlog), puis ce fichier disparaît.

Usage : python -m src.collect.fiche_ecole_ref <base.sqlite> [<actions.json>]
"""
from __future__ import annotations

import collections
import hashlib
import json
import re
import sqlite3
import sys
from pathlib import Path

from src.api import fiche_ecole, forme

ACTIONS = Path("data/reference/v3b_actions.json")


def construire(con: sqlite3.Connection, actions: dict[str, dict]) -> dict[str, dict]:
    out = {}
    for id_, cle in con.execute("SELECT id, valeur_texte FROM valeur WHERE champ = 'ecole_cle' ORDER BY id"):
        a = actions.get(cle)
        f = forme.fiche(con, id_)
        if a is None or f is None:
            raise SystemExit(f"{id_} : clé {cle} absente de la table des actions, ou fiche absente")
        intitule = re.sub(r"\s*\([^)]*\)\s*$", "", a["intitule_onisep"].strip())
        typ, src = fiche_ecole.type_lisible(("onisep", a["intitule_onisep"]), ("parcoursup", forme.nom_affiche(f)),
                                            ("rncp", a.get("rncp_intitule")))
        out[id_] = {"cle": cle, "intitule": intitule[:1].upper() + intitule[1:], "entree_bac_plus": int(a["entree_bac_plus"]),
                    "sortie_bac_plus": int(a["sortie_bac_plus"]), "duree_ans": int(a["duree_ans"]), "type": typ,
                    "type_source": src}
    return out


def main() -> None:
    base = Path(sys.argv[1])
    actions_p = Path(sys.argv[2]) if len(sys.argv) > 2 else ACTIONS
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    actions = {a["cle"]: a for a in json.loads(actions_p.read_text(encoding="utf-8"))["lignes"]}
    fiches = construire(con, actions)
    if not fiches:
        raise SystemExit("aucune fiche d'école dans la base : rien à écrire")
    doc = {"_origine": {"base_sha_fichier": hashlib.sha256(base.read_bytes()).hexdigest()[:12],
                        "actions_sha": hashlib.sha256(actions_p.read_bytes()).hexdigest()[:12],
                        "ecrit_par": "python -m src.collect.fiche_ecole_ref (ordre 2026-11-21-1625)"},
           "fiches": fiches}
    fiche_ecole.REF.write_text(json.dumps(doc, ensure_ascii=False, indent=0, sort_keys=True) + "\n", encoding="utf-8")
    c = collections.Counter(x["type"] or "repli" for x in fiches.values())
    print(json.dumps({"fiches": len(fiches), "types": c.most_common(), "base": doc["_origine"]["base_sha_fichier"]},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
