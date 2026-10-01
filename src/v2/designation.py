"""Désignation des formations par le modèle (docs/forme/CONTRAT-forme-lotB.md, sections 1 et 2.3).

Le modèle écrit `[[psup:2495]]` juste après le nom d'une formation qu'il présente (prompt v4, ligne 58). Le code :
1. lit les marqueurs du texte FINAL (après réécriture, retrait de phrases ou secours) ;
2. ne garde que les identifiants rendus par un outil dans la conversation (`etat.ids_rendus`) ;
3. retire chaque groupe de marqueurs, avec l'espace qui le précède, et rien d'autre (même règle que
   `verificateur.rendre_citations`, leçon du palier 0 de l'étape 6) ;
4. repère les tableaux GFM dont une ligne porte un marqueur valide : le bloc du code les remplace (R7, choix L5).

Le vérificateur lit le texte avec ses marqueurs : aucun nombre n'y est lu (sonde sur les 3 945 identifiants,
`docs/forme/mesures/designation.py`), garantie structurelle G7.

Leviers de falsification (règle 9), ORIENTIA_SABOTAGE_V2 :
- `marqueur_garde` : les marqueurs restent dans le texte rendu (G1) ;
- `designation_sans_controle` : un identifiant jamais rendu par un outil est désigné (G2) ;
- `designation_du_brouillon` : la désignation est lue sur le premier brouillon, pas sur le texte final (G8 ; levier
  lu par le pipeline).
"""
from __future__ import annotations

import os
import re

SABOTAGES = ("marqueur_garde", "designation_sans_controle", "designation_du_brouillon")
_ID = r"(?:psup|psup_app|mm):[A-Za-z0-9_.-]+"
MARQUEUR = re.compile(rf"\[\[({_ID})\]\]")
# Un groupe de marqueurs collés ou séparés par des blancs, avec les blancs qui le précèdent sur la ligne.
GROUPE = re.compile(rf"[ \t]*(?:\[\[{_ID}\]\][ \t]*)*\[\[{_ID}\]\]")
_SEPARATEUR = re.compile(r"^\s*\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)*\|?\s*$")


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_V2") or None
    return s if s in SABOTAGES else None


def ecrits(texte: str) -> list[str]:
    """Identifiants marqués, dans l'ordre de première apparition, sans doublon."""
    return list(dict.fromkeys(MARQUEUR.findall(texte or "")))


def designer(texte: str, rendus, connus=None) -> dict:
    """`rendus` : identifiants rendus par un outil dans la conversation ; `connus` : identifiants de la base (pour
    distinguer « inconnu » de « non rendu » dans la trace ; None si l'appelant ne les a pas)."""
    rendus = set(rendus or [])
    sans_controle = _sabotage() == "designation_sans_controle"
    valides, invalides = [], []
    for i in ecrits(texte):
        if i in rendus or sans_controle:
            valides.append(i)
        else:
            invalides.append({"id": i, "motif": "inconnu" if connus is not None and i not in connus else "non_rendu"})
    return {"ecrits": ecrits(texte), "valides": valides, "invalides": invalides}


def retirer(texte: str) -> str:
    if _sabotage() == "marqueur_garde":
        return texte
    return GROUPE.sub("", texte or "")


def tableaux(texte: str) -> list[list[str]]:
    """Tableaux GFM du texte, hors blocs de code : lignes d'en-tête, de séparation et de corps, chacune commençant
    par « | ». Un tableau sans « | » en tête de ligne n'est pas vu (limite publiée, contrat 2.3)."""
    out, bloc, code = [], [], False
    for lg in (texte or "").split("\n"):
        if lg.lstrip().startswith("```"):
            code = not code
        if not code and lg.strip().startswith("|"):
            bloc.append(lg)
            continue
        if len(bloc) >= 2 and _SEPARATEUR.match(bloc[1]):
            out.append(bloc)
        bloc = []
    if len(bloc) >= 2 and _SEPARATEUR.match(bloc[1]):
        out.append(bloc)
    return out


def tableaux_designes(texte: str, valides) -> list[int]:
    """Rangs (à partir de 0) des tableaux dont une ligne porte un marqueur valide (R7)."""
    valides = set(valides)
    return [k for k, t in enumerate(tableaux(texte)) if any(i in valides for lg in t for i in MARQUEUR.findall(lg))]
