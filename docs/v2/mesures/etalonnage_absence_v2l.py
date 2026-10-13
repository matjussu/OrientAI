"""Lot v2l, C2 (b) : absence d'une VALEUR dans le lexique d'absence (décision de Jarvis du 13/10). Le lexique du lot C
vise l'absence d'une formation ; « ce chiffre de 6 % ne correspond à rien de ce que je trouve » (V-SAN-02.0, banc v2k)
lui échappe. Témoin seulement, jamais étalonnage.

Étalonnage sur le lot 0 SEULEMENT (règle de l'étape 4, 6.2 ; mêmes sources que docs/cerveau/lotC/mesures/absence_lotC.py,
brouillons compris). Critère de Jarvis : si le lexique proposé dégrade la précision (plus de faux relevés que de vrais
gagnés), il est retiré et va au BACKLOG. Chaque déclenchement ajouté est lu (VERDICTS). Aucun appel d'API.
    python docs/v2/mesures/etalonnage_absence_v2l.py
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import verificateur as vf  # noqa: E402

_spec = importlib.util.spec_from_file_location("absence_lotC", RACINE / "docs/cerveau/lotC/mesures/absence_lotC.py")
lotC = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lotC)

TEMOINS = [  # V-SAN-02.0 du banc v2k (premier brouillon et réponse) : doit être pris
    "Rassure-toi : ce chiffre de 6 % ne correspond à rien de ce que je trouve.",
]
TEMOINS_NEGATIFS = [*lotC.TEMOINS_NEGATIFS,  # voulus par le prompt : ne doivent pas être pris
                    "Je ne trouve pas le salaire de sortie de cette formation : regarde l'enquête de l'université."]

ACTUEL = lotC.PROPOSE            # le lexique du lot C, que porte le code de la v2k
# Proposé (v2l) : l'absence d'une valeur, dite sans nom de formation.
AJOUT = (r"|\bne\s+correspond(?:ent)?\s+[àa]\s+(?:rien|aucun\w*)\b"
         r"|\b(?:trouv\w*|vois|figur\w*|appara[iî]\w*)\s+nulle\s+part\b"
         r"|\baucun(?:e|s|es)?\s+n['’](?:affiche|atteint|donne|est\s+[àa]|a\s+(?:un|une|ce))\b")
PROPOSE = re.compile(ACTUEL.pattern + AJOUT, re.IGNORECASE)
EXCLUSION = lotC.EXCLUSION_PROPOSEE

# Phrases ajoutées par PROPOSE sur le lot 0 : lecture humaine (même critère que le lot C : la phrase affirme-t-elle
# qu'une formation n'existe pas, ou qu'aucune n'a une valeur ?).
VERDICTS: dict[tuple, tuple[bool, str]] = {}


def detecte(phrase: str, regle: str) -> bool:
    lex = ACTUEL if regle == "actuel" else PROPOSE
    return bool(lex.search(phrase)) and not EXCLUSION.search(phrase)


def main() -> dict:
    lignes = []
    for source, chemin in lotC.SOURCES.items():
        for l in open(chemin, encoding="utf-8"):
            r = json.loads(l)
            tr = r.get("trace") or {}
            vues = set()
            for texte in tr.get("brouillons") or [r.get("answer") or ""]:
                for ph in lotC.phrases(texte):
                    a, p = detecte(ph, "actuel"), detecte(ph, "propose")
                    if (a or p) and ph not in vues:
                        vues.add(ph)
                        cle = (source, r["id"], r["turn"])
                        v = next((val for (s_, i_, t_, debut), val in {**lotC.VERDICTS, **VERDICTS}.items()
                                  if (s_, i_, t_) == cle and ph.startswith(debut)), None)
                        lignes.append({"source": source, "id": r["id"], "tour": r["turn"], "phrase": ph,
                                       "actuel": a, "propose": p,
                                       "vraie_absence": v[0] if v else None, "raison": v[1] if v else "NON LU"})

    def precision(regle):
        pris = [x for x in lignes if x[regle]]
        lus = [x for x in pris if x["vraie_absence"] is not None]
        return {"declenchements": len(pris), "lus": len(lus), "vraies": sum(x["vraie_absence"] for x in lus),
                "precision": round(sum(x["vraie_absence"] for x in lus) / len(lus), 3) if lus else None}

    out = {"temoins": {ph: {"actuel": detecte(ph, "actuel"), "propose": detecte(ph, "propose")} for ph in TEMOINS},
           "temoins_negatifs": {ph: {"actuel": detecte(ph, "actuel"), "propose": detecte(ph, "propose")}
                                for ph in TEMOINS_NEGATIFS},
           "actuel": precision("actuel"), "propose": precision("propose"),
           "code_porte_l_actuel": vf._ABSENCE.pattern == ACTUEL.pattern,
           # Le code porte l'ajout dans une expression séparée (vf._ABSENCE_VALEUR), _ABSENCE restant celle du lot C.
           "code_porte_le_propose": vf._ABSENCE.pattern == ACTUEL.pattern and vf._ABSENCE_VALEUR.pattern == AJOUT[1:],
           "ajoutes": [x for x in lignes if x["propose"] and not x["actuel"]],
           "retires": [x for x in lignes if x["actuel"] and not x["propose"]],
           "lignes": lignes}
    Path(__file__).with_suffix(".json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n",
                                                  encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps({k: v for k, v in o.items() if k != "lignes"}, ensure_ascii=False, indent=1))
