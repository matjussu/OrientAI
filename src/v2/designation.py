"""Désignation des formations par le modèle (docs/forme/CONTRAT-forme-lotB.md, sections 1 et 2.3).

Le modèle écrit `[[psup:2495]]` juste après le nom d'une formation qu'il présente (prompt v4, ligne 58). Le code :
1. lit les marqueurs du texte FINAL (après réécriture, retrait de phrases ou secours) ;
2. ne garde que les identifiants rendus par un outil dans la conversation (`etat.ids_rendus`) ;
3. retire chaque groupe de marqueurs, avec l'espace qui le précède, et rien d'autre (même règle que
   `verificateur.rendre_citations`, leçon du palier 0 de l'étape 6) ; sauf un groupe EN POSITION DE NOM, que le code
   remplace par le nom de sa fiche (lot rendu propre, R1, ci-dessous) ;
4. repère les tableaux GFM dont une ligne porte un marqueur valide : le bloc du code les remplace (R7, choix L5).

Le vérificateur lit le texte avec ses marqueurs : aucun nombre n'y est lu (sonde sur les 3 945 identifiants,
`docs/forme/mesures/designation.py`), garantie structurelle G7.

Leviers de falsification (règle 9), ORIENTIA_SABOTAGE_V2 :
- `marqueur_garde` : les marqueurs restent dans le texte rendu (G1) ;
- `designation_sans_controle` : un identifiant jamais rendu par un outil est désigné (G2) ;
- `designation_du_brouillon` : la désignation est lue sur le premier brouillon, pas sur le texte final (G8 ; levier
  lu par le pipeline) ;
- `nom_efface` : un groupe en position de nom est retiré sans nom (R1) ;
- `separateurs_laisses` : des marqueurs séparés par « , » ou « ; » ne forment plus un groupe (R2).

Lot rendu propre (ordre 2026-10-12-1535, `docs/couverture/rendu/CONCEPTION-lot-rendu.md`, décisions D1 b et D2 de
Matteo, 12154). Mesure du 12/10 sur 1 925 tours archivés : 16 tours où le modèle écrit le marqueur À LA PLACE du nom
(« Cannes ([[psup:36480]] et [[psup_app:48660]]) », « c'est [[psup:8182]]. ») ; le retrait laissait « Cannes ( et) »,
« c'est. ». Le brouillon désigne la fiche : R1 écrit son nom au lieu de l'effacer. Et des marqueurs séparés par une
virgule (« pas [[a]], [[b]]. ») laissaient « pas,. » (R2, B52).
"""
from __future__ import annotations

import os
import re

SABOTAGES = ("marqueur_garde", "designation_sans_controle", "designation_du_brouillon", "nom_efface",
             "separateurs_laisses", "marqueur_mal_ferme_garde")
_ID = r"(?:psup|psup_app|mm):[A-Za-z0-9_.-]+"
# Chiffres désignés (ordre 2026-10-28-0840, `src/v2/chiffres.py`) : un jeton `[[psup:2495|Places]]` ou
# `[[psup:2495#Places]]` désigne aussi sa formation (lecture d'office, M5, sur le brouillon). Un texte sans « | » ni
# « # » dans ses marqueurs se lit exactement comme avant.
MARQUEUR = re.compile(rf"\[\[({_ID})(?:[|#][^\[\]\n]*)?\]\]")
# Un groupe de marqueurs collés ou séparés par des blancs, « , » ou « ; » (R2), avec les blancs qui le précèdent sur
# la ligne.
GROUPE = re.compile(rf"[ \t]*(?:\[\[{_ID}\]\][ \t]*(?:[,;][ \t]*)?)*\[\[{_ID}\]\]")
_GROUPE_BLANCS = re.compile(rf"[ \t]*(?:\[\[{_ID}\]\][ \t]*)*\[\[{_ID}\]\]")
# R1. Position de nom : règle de la mesure du 12/10 (`docs/couverture/rendu/mesures/mesure_rendu.py`, recopiée ici à
# l'identique ; le rejeu vérifie que les tours changés sont exactement ceux qu'elle compte). Relecture des 32 groupes
# visés : 30 vrais trous, 1 cas limite, 1 nom redondant, 0 nom faux.
_MOTS_OUTILS = {"et", "ou", "c'est", "est", "sont", "de", "du", "des", "à", "au", "aux", "en", "la", "le", "les", "l'",
                "d'", "ici", "voici", "dont", "par", "pour", "sur", "dans", "entre", "avec", "chez", "c’est", "l’", "d’",
                "exemple", "comme", "notamment", "soit"}
_PUCE = re.compile(r"^\s*(?:[-*•]|\d+[.)]|#+|>|\|)?\s*(?:\*\*)?\s*$")
_COORD = re.compile(r"^(?:\s*\([^()\n]*\))?\s*(?:,|;|\bet\b|\bou\b)\s*$")
_QUALIFIANT = re.compile(r"^(?:sp[ée]cialit[ée]|option|voie|parcours|mention)\s+", re.I)
_SEPARATEUR = re.compile(r"^\s*\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)*\|?\s*$")


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_V2") or None
    return s if s in SABOTAGES else None


# B243 : marqueur mal formé, crochets simples ou un seul crochet fermant (« [psup:48327] », « [[mm:1406214EXJZQ] ») :
# aucun motif ne le lisait, il partait brut chez l'élève. Mesure du 28/10 (`docs/chiffres/mesures/
# b243_marqueurs_mal_fermes.txt`) : 22 dans 2 444 réponses d'octobre, 19 en crochets simples, 3 à un seul crochet
# fermant. Ramené au marqueur `[[id]]`, il est ensuite désigné ou retiré comme les autres. Levier
# `marqueur_mal_ferme_garde`.
MAL_FORME = re.compile(rf"(?<!\[)\[\[?({_ID})\]\]?(?!\])")


def normaliser_marqueurs(texte: str) -> str:
    if _sabotage() == "marqueur_mal_ferme_garde":
        return texte
    return MAL_FORME.sub(lambda m: f"[[{m.group(1)}]]", texte or "")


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


def _groupe() -> re.Pattern:
    return _GROUPE_BLANCS if _sabotage() == "separateurs_laisses" else GROUPE


def position_de_nom(ligne: str, m: re.Match) -> bool:
    """Le groupe `m` tient la place d'un nom : à sa gauche, début de ligne ou puce, ponctuation ouvrante ou de liste, ou
    mot-outil ; à sa droite, pas de nom (majuscule, `**` puis majuscule, guillemet)."""
    gauche = ligne[:m.start()].rstrip()
    if gauche.endswith(("**", "»", "\"", ")")) and not _PUCE.match(gauche):
        return False
    if re.match(r"(?:\*\*)?\s*[«\"A-ZÀ-Ý]", ligne[m.end():].lstrip()):
        return False
    return bool(_PUCE.match(gauche) or gauche[-1:] in "(:,;—–[" or gauche.lower().split()[-1] in _MOTS_OUTILS)


def en_position_de_nom(ligne: str) -> list[re.Match]:
    """Groupes de la ligne en position de nom, plus ceux qui leur sont coordonnés (« Versailles [[a]] et [[b]] »)."""
    ms = list(_groupe().finditer(ligne))
    pris = [position_de_nom(ligne, m) for m in ms]
    for k in range(len(ms) - 1, 0, -1):
        if pris[k] and not pris[k - 1] and _COORD.match(ligne[ms[k - 1].end():ms[k].start()]):
            pris[k - 1] = True
    return [m for m, p in zip(ms, pris) if p]


def nom_carte(f: dict) -> str:
    """Le nom de la carte du front (`src/api/forme.nom_affiche` : intitulé officiel, MonMaster en casse de phrase), et
    l'option ou la spécialité quand l'intitulé ne la porte pas déjà (D1 b : « PASS (option Droit) », mais pas la
    spécialité d'un BTS CIEL recopiée en entier après un intitulé qui la contient)."""
    t = re.sub(r"\s*-\s*$", "", (f.get("intitule") or "").strip())
    if f.get("espace") == "mm" and t.isupper():
        t = t[:1] + t[1:].lower()
    spec = (f.get("specialite") or "").strip()
    mots = set(re.findall(r"\w+", _sans_accents(t)))
    if spec and not set(re.findall(r"\w+", _sans_accents(_QUALIFIANT.sub("", spec)))) <= mots:
        t += f" ({spec})"
    return t


def _sans_accents(s: str) -> str:
    import unicodedata
    return unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode("ascii")


def _joindre(noms: list[str]) -> str:
    return noms[0] if len(noms) == 1 else ", ".join(noms[:-1]) + " et " + noms[-1]


def retirer(texte: str, noms: dict | None = None) -> str:
    """Retire les groupes de marqueurs. `noms` : identifiant -> nom de carte, pour les seuls identifiants désignés
    (valides) ; un groupe en position de nom est remplacé par leurs noms (R1), un groupe sans identifiant valide est
    retiré comme les autres."""
    if _sabotage() == "marqueur_garde":
        return texte
    rx = _groupe()
    if not noms or _sabotage() == "nom_efface":
        return rx.sub("", texte or "")
    sortie = []
    for ligne in (texte or "").split("\n"):
        pris = {(m.start(), m.end()) for m in en_position_de_nom(ligne)}

        def un(m, ligne=ligne, pris=pris):
            if (m.start(), m.end()) not in pris:
                return ""
            liste = [noms[i] for i in dict.fromkeys(MARQUEUR.findall(m.group(0))) if noms.get(i)]
            if not liste:
                return ""
            gauche = ligne[:m.start()].rstrip()
            return (" " if gauche and not gauche.endswith(("(", "[")) else "") + _joindre(liste)
        sortie.append(rx.sub(un, ligne))
    return "\n".join(sortie)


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
