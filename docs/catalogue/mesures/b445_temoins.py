"""B445 : témoins sur 2025 des deux règles de classement neuves (lecture seule, bruts verrouillés).

Usage : b445_temoins.py   (écrit b445_lecteurs_du_groupe.json et b445_temoin_table.json à côté de ce script)

1. Licences à code ambigu, mention commune (`Classeur.classer`, motif « mention commune ») : jouée sur les formations
   de 2025 dont on connaît le vrai triplet. Compte les triplets faux, les filières ou mentions fausses, et rejoue chaque
   lecteur du triplet dans la chaîne (règles de domaine de l'étape A, cascade vers un domaine d'inclusion directe,
   `type_l4`) avec le vrai triplet et avec le triplet choisi.
2. Lignes par préfixe de `data/reference/catalogue/classement_neuves.csv` : chacune jouée sur les formations de 2025 de
   son espace dont le nom commence par le préfixe ; justes, fausses et exemples de fausses.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
from src.collect import session_catalogue as sc  # noqa: E402
from src.collect.domaines import charger_table, classer  # noqa: E402
from src.collect.parcoursup import domaine_cascade  # noqa: E402
from src.collect.sources_officielles import chemin_verifie  # noqa: E402
from src.collect.specifiques import type_l4  # noqa: E402

INCLUSION_DIRECTE = {"informatique", "cyber", "data_ia", "sante"}   # inclusion.csv, P01 à P04


def formations_2025() -> list[tuple[dict, dict, str]]:
    cat25 = {li["gta"]: li for li in sc.lire(chemin_verifie(f"cartographie_parcoursup_{sc.SESSION_SOURCE}"))[1]
             if li.get("gta")}
    return [(cat25[li["cod_aff_form"]], li, e) for e, b in sc.BRUTS.items() for li in sc.lire(chemin_verifie(b))[1]
            if li["cod_aff_form"] in cat25]


def lecteurs(regles, li: dict, cat: dict, g: tuple) -> tuple:
    intitule = " ".join(x for x in (li.get("lib_for_voe_ins"), cat["nm"], li.get("detail_forma")) if x)
    ligne = {**li, "fili": g[0], "form_lib_voe_acc": g[1], "fil_lib_voe_acc": g[2]}
    return (classer(regles, g[0], g[1], intitule, g[2]), domaine_cascade(ligne) in INCLUSION_DIRECTE, type_l4(g[1]))


def temoin_mention_commune(f25) -> dict:
    regles = charger_table()
    cl = sc.Classeur([(c, li) for c, li, _ in f25])
    r, exemples = Counter(), []
    for c, li, _ in f25:
        groupe, motif = cl.classer(c)
        if not motif.startswith("code ambigu, mention commune"):
            continue
        vrai = tuple(li[k] for k in sc.GROUPE)
        r["formations"] += 1
        r["triplet juste"] += groupe == vrai
        r["groupe faux"] += groupe != vrai
        r["filiere ou mention fausse"] += (groupe[0], groupe[2]) != (vrai[0], vrai[2])
        meme = lecteurs(regles, li, c, groupe) == lecteurs(regles, li, c, vrai)
        r["lecture identique"] += meme
        if not meme and len(exemples) < 10:
            exemples.append({"gta": c["gta"], "nm": c["nm"], "vrai": vrai, "choisi": groupe})
    return {"comptes": dict(r), "exemples_lecture_differente": exemples}


def temoin_table(f25) -> dict:
    lignes = [t for t in sc.charger_table() if t.critere == "prefixe_nom"]
    sortie = {}
    for t in lignes:
        r, exemples = Counter(), []
        for c, li, e in f25:
            if t.espace not in (e, "*") or not c["nm"].startswith(t.valeur):
                continue
            reste = c["nm"][len(t.valeur):].strip()
            groupe = (t.groupe[0], t.groupe[1], t.groupe[2].replace(sc.RESTE, reste))
            vrai = tuple(li[k] for k in sc.GROUPE)
            r["formations"] += 1
            r["justes"] += groupe == vrai
            r["fausses"] += groupe != vrai
            r["filiere et groupe justes"] += groupe[:2] == vrai[:2]
            r["justes aux espaces pres"] += [" ".join(x.split()) for x in groupe] == [" ".join(x.split()) for x in vrai]
            if groupe != vrai and len(exemples) < 5:
                exemples.append({"nm": c["nm"], "vrai": vrai, "regle": groupe})
        sortie[t.id] = {"comptes": dict(r), "exemples_fausses": exemples}
    return sortie


if __name__ == "__main__":
    f25 = formations_2025()
    a = temoin_mention_commune(f25)
    (ICI / "b445_lecteurs_du_groupe.json").write_text(json.dumps(a, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    b = temoin_table(f25)
    (ICI / "b445_temoin_table.json").write_text(json.dumps(b, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(a["comptes"], ensure_ascii=False))
    for k, v in b.items():
        print(k, v["comptes"])
