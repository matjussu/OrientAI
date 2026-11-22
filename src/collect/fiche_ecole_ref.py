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
from src.collect.controles_v3b import couverture

# Parcours, option, track ou cursus d'une fiche Parcoursup, lu dans son nom : le segment (après « - ») qui porte le mot, et
# ce qui le suit (« Parcours Sport-Etudes (Football) », « European track », « cursus francophone »). Relecture E1 B4, puis
# contre-relecture R3 du 21/11 (« track » et « cursus » y échappaient).
_PRECISION = re.compile(r"\b(?:parcours|option|track|cursus)\b", re.I)


def precision(nom: str) -> str | None:
    segs = [x.strip() for x in re.split(r"\s+[-–]\s+", nom) if x.strip()]
    for k, s in enumerate(segs[1:], start=1):
        if _PRECISION.search(s):
            return " ".join(segs[k:])
    return None


def prix(a: dict) -> dict:
    """Structure du prix de l'Onisep (`v3b_actions.prix`) : statut, total, années couvertes, par an (total ÷ années
    couvertes, arrondi à la centaine : relecture E2, C11), fourchette, première année. Couverture partielle :
    `controles_v3b.couverture`, la règle de la base. La gratuité en apprentissage n'est pas lue ici : la route la lit
    dans la base (`cout.gratuit_*`, 20 fiches), comme la phrase de Claire, et non dans le texte de l'Onisep (169 mentions
    non relues, mesure du 21/11)."""
    p = a.get("prix") or {}
    st, duree = p.get("statut"), a.get("duree_ans")
    out = {"statut": st or "non_publie", "annee_tarif": p.get("annee_tarif"), "total": None, "annees": None, "par_an": None,
           "min": None, "max": None, "premiere_annee": None, "suite": None}
    if st == "total" and p.get("total"):
        part = couverture(p, duree)
        if part:
            out.update(statut="partiel", total=int(p["total"]), annees=part[0], par_an=int(part[1]))
        else:
            out.update(total=int(p["total"]), annees=int(duree), par_an=int(p["total"] / duree / 100 + 0.5) * 100)
    elif st == "fourchette":
        out.update(min=int(p["min"]), max=int(p["max"]))
    elif st == "premiere_annee":
        out.update(premiere_annee=int(p["premiere_annee"]), suite=p.get("suite") or None)
    return out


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
                    "type_source": src, "precision": precision(forme.nom_affiche(f)) if id_.startswith("psup") else None,
                    "prix": prix(a)}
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
    print(json.dumps({"fiches": len(fiches), "types": c.most_common(), "base": doc["_origine"]["base_sha_fichier"],
                      "prix": collections.Counter(x["prix"]["statut"] for x in fiches.values()).most_common(),
                      "precision": sum(1 for x in fiches.values() if x["precision"])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
