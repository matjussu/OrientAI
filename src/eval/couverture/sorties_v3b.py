"""V3b couche 1 : contrôles T-V3B sur les SORTIES d'outils (texte que lit le modèle), écrits avant le moteur (C3).

Pendant de `src/collect/controles_v3b.py` (base). Chaque fonction rend la liste des fautes (vide = vert). Le test
d'accès « après » (C5) et la relecture indépendante de l'affichage les appellent sur de vraies sorties ; d'ici là,
`tests/test_controles_v3b.py` les éprouve sur des sorties témoins, justes puis fautives.

- T-V3B-MOTS : jamais « reconnue par l'État », « école reconnue » ;
- T-V3B-ECHEANCE (D2) : la date de fin n'apparaît que dans la partie « à ne donner que si l'élève le demande » ;
- T-V3B-EMPLOI : la ligne « Que deviennent les diplômés » donne trois parts, jamais un taux d'emploi seul, et la mention
  « tous campus confondus » quand elle est attendue (B523) ;
- T-V3B-BLOC (D4) : la liste des licences (des masters) est la même avant et après ; le bloc des diplômes d'école est à
  part, ne contient que des grades du bon niveau, au master seulement des portes à bac+3 ou bac+4 ; chaque ligne porte
  un prix ou « à lire sur la fiche ».
"""
from __future__ import annotations

import re

from src.collect.controles_v3b import MARQUE_DEMANDE, MENTION_TOUS_CAMPUS, MOTS_INTERDITS, _formes_date

ID = re.compile(r"\[((?:psup|psup_app|mm|univ):[^\]]+)\]")
TETE_BLOC_LICENCE = "Formations d'écoles de même valeur qu'une licence"
TETE_BLOC_MASTER = "Formations d'écoles de même valeur qu'un master"
GRADE_LICENCE = {"Diplôme visé grade de licence", "Diplôme conférant le grade de Licence"}
GRADE_MASTER = {"Diplôme visé grade de master", "Diplôme conférant le grade de Master"}


def mots(texte: str) -> list[str]:
    return [f"mot interdit : « {m.group(0)} »" for m in MOTS_INTERDITS.finditer(texte)]


def echeance(texte: str, fins: list[str]) -> list[str]:
    """Chaque forme de chaque date de fin n'apparaît que sur une ligne qui porte la marque, et après elle."""
    out = []
    for ligne in texte.splitlines():
        for fin in fins:
            for forme in _formes_date(fin):
                i = ligne.find(forme)
                if i >= 0:
                    j = ligne.find(MARQUE_DEMANDE)
                    if j < 0 or j > i:
                        out.append(f"date « {forme} » hors de la partie « si l'élève le demande » : {ligne[:80]}")
    return out


def emploi(texte: str, mention_attendue: bool = False) -> list[str]:
    """Une ligne « Que deviennent les diplômés » : trois parts ; aucun « X % en emploi » isolé ; mention B523."""
    out = []
    lignes = [l for l in texte.splitlines() if "Que deviennent les diplômés" in l]
    for l in lignes:
        if not all(x in l for x in ("emploi salarié en France", "continuent leurs études", "autre situation")):
            out.append(f"emploi sans les trois parts : {l[:80]}")
        if mention_attendue and MENTION_TOUS_CAMPUS not in l:
            out.append(f"chiffres de l'école sans « {MENTION_TOUS_CAMPUS} » : {l[:80]}")
    for m in re.finditer(r"\d+ ?% (?:des diplômés )?(?:sont |ont )?(?:en emploi|trouvent un emploi|ont un emploi)\b",
                         texte):
        if not any(m.group(0) in l for l in lignes):
            out.append(f"taux d'emploi isolé : « {m.group(0)} »")
    return out


def _ids(lignes: list[str]) -> list[str]:
    return [m.group(1) for l in lignes for m in [ID.search(l)] if m]


def bloc(avant: str, apres: str, types: dict[str, str], portes: dict[str, str], niveau: str = "licence") -> list[str]:
    """D4. `avant` : la sortie de la recherche sans la couche 1 ; `apres` : avec. `types` : id -> type RNCP des fiches
    d'école ; `portes` : id -> porte d'entrée (`L1`, `L3`, `M1`, `M2`)."""
    tete = TETE_BLOC_LICENCE if niveau == "licence" else TETE_BLOC_MASTER
    grades = GRADE_LICENCE if niveau == "licence" else GRADE_MASTER
    out = []
    l_apres = apres.splitlines()
    k = next((i for i, l in enumerate(l_apres) if l.startswith(tete)), None)
    liste_apres = _ids(l_apres if k is None else l_apres[:k])
    if liste_apres != _ids(avant.splitlines()):
        out.append("la liste nationale a changé (bloc mêlé ou ordre modifié)")
    if any(i in types for i in liste_apres):
        out.append("un diplôme d'école est dans la liste nationale")
    if k is None:
        return out
    corps = []
    for l in l_apres[k + 1:]:
        if not l.startswith("- ["):
            break
        corps.append(l)
    if not corps:
        out.append("bloc annoncé sans ligne")
    for l in corps:
        i = _ids([l])[0]
        if types.get(i) not in grades:
            out.append(f"{i} dans le bloc sans le grade ({types.get(i)})")
        if niveau == "master" and portes.get(i) not in ("M1", "M2"):
            out.append(f"{i} dans le bloc master avec la porte {portes.get(i)}")
        if "prix :" not in l:
            out.append(f"{i} sans prix ni « à lire sur la fiche »")
    return out
