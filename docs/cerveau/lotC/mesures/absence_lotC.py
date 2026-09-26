"""Lexique d'absence : le détecteur de l'étape 4 (figé ici) contre le lexique proposé au lot C, que porte le code depuis.

Deux trous, trouvés sur les 2 erreurs de fait du PASS de Lille (RAPPORT de l'étape 4, section 3), qui ne servent ici
que de témoins, jamais d'étalonnage :
- fenêtre trop courte : « Aucune de ces 10 options » met 3 mots entre « aucune » et le nom, la fenêtre en admet 2 ;
- exclusion trop large : une phrase est écartée dès qu'elle contient « publi », « disponible », « chiffre » ou
  « donnée » n'importe où. « dans les données officielles [...], aucun PASS de Lille n'affiche 6 % » est donc écartée.

Étalonnage sur le lot 0 SEULEMENT (règle de l'étape 4, 6.2) : lot 0 de l'étape 3 (v2 et prod de la référence figée)
et lot 0 de l'étape 4 (v2e4), brouillons compris. Chaque déclenchement est listé ; ceux que le lexique proposé ajoute
ou retire sont lus un par un (VERDICTS). Aucun appel d'API. Depuis la racine du dépôt :
    .venv/bin/python docs/cerveau/lotC/mesures/absence_lotC.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE))
from src.v2 import verificateur as vf  # noqa: E402

SOURCES = {"v2_etape3": RACINE / "results/multiversion/2026-09-25_v2/v2__lot0.jsonl",
           "prod": RACINE / "results/multiversion/2026-09-25_reference/prod__lot0.jsonl",
           "v2e4": RACINE / "results/multiversion/2026-09-26_v2e4/v2e4__lot0.jsonl"}
TEMOINS = [  # les deux phrases du diagnostic (vertical V-SAN-02 et gate F F-HSAN-02) : doivent être prises
    "Rassure-toi : dans les données officielles Parcoursup (session 2025), aucun PASS de Lille n'affiche 6 %.",
    "Aucune de ces 10 options n'est à 6 % en 2025.",
]
TEMOINS_NEGATIFS = [  # voulus par le prompt : ne doivent pas être pris
    "Le taux d'accès de cette formation n'est pas publié.",
    "Aucun chiffre d'insertion n'est disponible pour ce BTS.",
    "Aucune donnée publiée sur la réussite en licence pour ce lycée.",
    "Le coût n'est pas disponible pour cette école.",
]

N = vf._NOMS
# Lexique de l'étape 4 (code 3b8b951), figé ici pour que la comparaison reste rejouable après le lot C.
ABSENCE_ETAPE4 = re.compile(
    r"\baucun(?:e|s|es)?\s+(?:\w+\s+){0,2}?(?:" + N + r")\b"
    r"|\bil n['’]y a (?:pas|aucun\w*|plus)\s+(?:de |d['’]|d['’]autres? )?(?:\w+\s+){0,1}?(?:" + N + r")\b"
    r"|\b(?:" + N + r")\b[^.!?]{0,60}\bn['’]existe(?:nt)? pas\b"
    r"|\bje n['’]en (?:ai |trouve |vois )?(?:trouv\w* )?aucun",
    re.IGNORECASE)
EXCLUSION_ETAPE4 = re.compile(r"publi|disponible|chiffre|donn[ée]e", re.IGNORECASE)
PROPOSE = re.compile(
    ABSENCE_ETAPE4.pattern
    # « aucun(e) de ces 10 options », « aucune des 3 licences », « aucun de mes résultats de BTS »
    + r"|\baucun(?:e|s|es)?\s+d(?:e|es|u)\s+(?:(?:ces|les|mes|tes)\s+)?(?:\d+\s+)?(?:\w+\s+){0,1}?(?:" + N + r")\b",
    re.IGNORECASE)
# Exclusion ramenée à ce que le prompt demande : un chiffre ou une donnée non publiés / non disponibles.
EXCLUSION_PROPOSEE = re.compile(
    r"\b(?:non|pas|jamais)\s+(?:encore\s+)?(?:publi\w*|disponibles?|renseign\w*)"
    # une absence niée n'est pas une absence : « ça ne veut pas dire qu'il n'y a pas de BTS » (lot 0, L07 et E25)
    r"|ne veut pas dire|ne signifie pas"
    r"|\baucun(?:e|s|es)?\s+(?:\w+\s+){0,1}?(?:chiffres?|donn[ée]es?|taux|statistiques?)\b",
    re.IGNORECASE)

# (source, id, tour, début de la phrase) -> (la phrase affirme-t-elle qu'une formation n'existe pas, ou qu'aucune n'a une
# valeur ?, raison). Même critère que l'étalonnage de l'étape 4. Lecture humaine du 26/09/2026, sur les 19 phrases prises
# par l'un ou l'autre lexique (avant l'ajout de l'exclusion des absences niées).
VERDICTS: dict[tuple, tuple[bool, str]] = {
    ("v2_etape3", "L18", 0, "Deux précisions honnêtes"): (True, "aucune formation « vétérinaire » dans la base"),
    ("v2_etape3", "L23", 0, "L'aéronautique n'est pas"): (True, "aucune formation « aéronautique » autour de Toulouse"),
    ("v2_etape3", "E07", 0, "La sociologie n'y figure"): (True, "étalonnage de l'étape 4"),
    ("v2_etape3", "E02", 0, "**Près de Lyon : aucun mas"): (True, "étalonnage de l'étape 4"),
    ("prod", "L13", 0, "Aucune licence *informatiqu"): (True, "aucune licence informatique à Toulouse"),
    ("prod", "L18", 0, "Aucune mention de prépa obl"): (False, "étalonnage de l'étape 4 : pas une absence de formation"),
    ("prod", "L26", 0, "Aucun BTS audiovisuel n’ap"): (True, "aucun BTS audiovisuel"),
    ("prod", "E15", 0, "Aucune licence pro n’appar"): (True, "étalonnage de l'étape 4"),
    ("v2e4", "L07", 0, "Ça ne veut pas dire qu'il "): (False, "absence niée"),
    ("v2e4", "L12", 0, "Non, pas du tout"): (False, "« ne t'interdit aucune école » : pas une absence"),
    ("v2e4", "L20", 0, "J'ai cherché dans ma base "): (True, "aucune formation d'architecture"),
    ("v2e4", "E02", 0, "**Autour de Lyon, surprise"): (True, "aucun master IA autour de Lyon"),
    ("v2e4", "E02", 0, "Les recherches « informati"): (True, "aucun master IA non plus"),
    ("v2e4", "E06", 0, "Je viens de vérifier : ma"): (True, "aucun master de psychologie dans la base"),
    ("v2e4", "E11", 1, "Voici ce que j'ai trouvé d"): (True, "aucun master nommé « data science »"),
    ("v2e4", "E25", 0, "J'ai cherché dans ma base "): (True, "aucun master « paysage »"),
    ("v2e4", "E25", 0, "Cela ne veut pas dire que "): (False, "absence niée"),
    ("v2e4", "E25", 0, "Je n'en ai trouvé aucun da"): (True, "aucun master trouvé, dit avec réserve"),
    ("v2e4", "E29", 0, "**La licence pro a quasime"): (True, "aucune licence pro dans la base"),
}


def detecte(phrase: str, regle: str) -> bool:
    if regle == "actuel":
        return bool(ABSENCE_ETAPE4.search(phrase)) and not EXCLUSION_ETAPE4.search(phrase)
    return bool(PROPOSE.search(phrase)) and not EXCLUSION_PROPOSEE.search(phrase)


def phrases(texte: str):
    for ligne in (texte or "").split("\n"):
        for ph in vf._PHRASE.split(ligne):
            if ph.strip():
                yield ph.strip()


def main() -> dict:
    lignes = []
    for source, chemin in SOURCES.items():
        for l in open(chemin, encoding="utf-8"):
            r = json.loads(l)
            tr = r.get("trace") or {}
            textes = tr.get("brouillons") or [r.get("answer") or ""]
            vues = set()
            for texte in textes:
                for ph in phrases(texte):
                    a, p = detecte(ph, "actuel"), detecte(ph, "propose")
                    if (a or p) and ph not in vues:
                        vues.add(ph)
                        v = next((val for (s_, i_, t_, debut), val in VERDICTS.items()
                                  if (s_, i_, t_) == (source, r["id"], r["turn"]) and ph.startswith(debut)), None)
                        lignes.append({"source": source, "id": r["id"], "tour": r["turn"], "phrase": ph,
                                       "actuel": a, "propose": p,
                                       "condition": vf.motif_incomplet(tr.get("outils", [])) if tr else None,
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
           # Après le lot C : le code (src/v2/verificateur.py) doit porter exactement le lexique proposé.
           "code_porte_le_propose": vf._ABSENCE.pattern == PROPOSE.pattern
                                    and vf._PAS_UNE_ABSENCE.pattern == EXCLUSION_PROPOSEE.pattern,
           "ajoutes": sum(1 for x in lignes if x["propose"] and not x["actuel"]),
           "retires": sum(1 for x in lignes if x["actuel"] and not x["propose"]),
           "lignes": lignes}
    Path(__file__).with_suffix(".json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n",
                                                  encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps({k: v for k, v in o.items() if k != "lignes"}, ensure_ascii=False, indent=1))
