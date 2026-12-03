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
    # « Que deviennent les diplômés » (avant la fusion du 19/11) ou « Que deviennent les 194 diplômés suivis » (mots de
    # phrase_trois_parts) : une ligne qui ne serait plus reconnue ne serait plus contrôlée.
    lignes = [l for l in texte.splitlines() if re.search(r"Que deviennent les (?:[\d\u202f\u00a0 ]+ )?diplômés", l)]
    for l in lignes:
        if not all(x in l for x in ("emploi salarié en France", "continuent leurs études", "autre situation")):
            out.append(f"emploi sans les trois parts : {l[:80]}")
        if mention_attendue and MENTION_TOUS_CAMPUS not in l:
            out.append(f"chiffres de l'école sans « {MENTION_TOUS_CAMPUS} » : {l[:80]}")
    # M1 (ordre 2026-12-03-1124) : la phrase d'un établissement dit le taux ET la poursuite dans la même phrase
    # (« 75 % des diplômés sont en emploi ; aucun ne poursuit ses études ») ; ce n'est pas un taux isolé.
    m1 = [l for l in texte.splitlines() if re.search(r"sont en emploi ; (?:aucun ne poursuit|\d+ sur \d+ poursui)", l)]
    for m in re.finditer(r"\d+ ?% (?:des diplômés )?(?:sont |ont )?(?:en emploi|trouvent un emploi|ont un emploi)\b",
                         texte):
        if not any(m.group(0) in l for l in lignes + m1):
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
        if not re.search(r"\bprix\b[^:|;]*:", l):
            out.append(f"{i} sans prix ni « à lire sur la fiche »")
    return out


# ── Rendu de la fiche type (revue des 20 fiches, Jarvis, 18/11 ; `rendu_v3b.py`) ──

def moitie(texte: str) -> list[str]:
    """À 50 % ou plus d'« autre situation », la ligne du devenir dit que la source ne suit pas la moitié des diplômés."""
    from src.v2.rendu_v3b import MOITIE
    out = []
    for l in texte.splitlines():
        m = re.search(r"(\d+) % sont dans une autre situation", l)
        if m and int(m.group(1)) >= 50 and MOITIE not in l:
            out.append(f"autre situation à {m.group(1)} % sans la phrase des 50 % : {l[:80]}")
    return out


def epreuves(texte: str) -> list[str]:
    """Toute ligne de places chiffrées dit que Claire ne connaît ni les épreuves ni les dates (décision 4)."""
    from src.v2.rendu_v3b import EPREUVES
    return [f"places sans « {EPREUVES} » : {l[:80]}" for l in texte.splitlines()
            if l.startswith("Places offertes en 2026") and EPREUVES not in l]


def portee(texte: str, toute_ecole: bool) -> list[str]:
    """Des places données à plusieurs lieux de l'école disent qu'elles sont celles du programme, tous campus confondus
    (relecture d'affichage du 18/11, E-01 : « pour toute l'école » se lisait « toutes les places de l'école »)."""
    return [f"places du programme sans « tous campus » : {l[:80]}" for l in texte.splitlines()
            if toute_ecole and l.startswith("Places offertes en 2026") and "tous campus de l'école confondus" not in l]


def prix_unite(texte: str) -> list[str]:
    """E-09 : dans une liste, un prix dit son unité avant le nombre (par an, du cursus, de la 1re année)."""
    return [f"prix sans son unité d'abord : {l[:80]}" for l in texte.splitlines()
            if re.search(r"prix : (environ|entre|\d)", l)]


def titres_annee(texte: str) -> list[str]:
    """E-03 : une admission sur titres dit l'année du programme, jamais « en cours de cursus »."""
    return [f"admission sur titres glosée « en cours de cursus » : {l[:80]}" for l in texte.splitlines()
            if "en cours de cursus" in l]


def parcoursup_distinct(texte: str) -> list[str]:
    """E-01 (S-25) : sur une fiche Parcoursup, les places du programme se distinguent des places Parcoursup."""
    from src.v2.rendu_v3b import PAS_PARCOURSUP
    return [f"places du programme sans la distinction Parcoursup : {l[:80]}" for l in texte.splitlines()
            if l.startswith("Places offertes en 2026") and PAS_PARCOURSUP not in l]


def egalite(texte: str, avec_egalite: bool) -> list[str]:
    """Une égalité sans « dont » se dit non additionnée, jamais en portes à ajouter ni en total."""
    from src.v2.rendu_v3b import NON_ADDITIONNE
    return [f"égalité rendue en portes à additionner : {l[:80]}" for l in texte.splitlines()
            if avec_egalite and l.startswith("Places offertes en 2026") and NON_ADDITIONNE not in l
            and "pour les deux campus" not in l]


def entree(texte: str) -> list[str]:
    """Une fiche d'école dit l'entrée et la durée (ou leur absence) AVANT la valeur du diplôme (retour de Matteo, 15742)."""
    l = texte.splitlines()
    i = next((k for k, x in enumerate(l) if x.startswith("On y entre") or x.startswith("Durée et niveau d'entrée")), None)
    j = next((k for k, x in enumerate(l) if "contrôlé par l'État" in x), None)
    if j is not None and (i is None or i > j):
        return ["valeur du diplôme sans l'entrée et la durée avant elle"]
    return []


# Prix en double (R1, R2 de Jarvis, 18/11) : libellés des champs `cout.*` de la base tels que `lire_fiche` les rend
# (data/reference/champs_etape_c.csv, colonne libellé).
COUT_LIBELLES = ("Frais de scolarité", "Texte publié par la source", "Droits d'inscription", "Gratuit pour l'apprenti",
                 "Gratuit en apprentissage (selon l'école)")


def prix(texte: str, espace: str, gratuit_apprenti: bool) -> list[str]:
    """Une fiche d'école rend une ligne « Prix » et aucune ligne ni aucun nom de coût de la base ; sur une fiche
    d'apprentissage gratuite pour l'apprenti, la ligne le dit."""
    lignes = texte.split("\n")
    p = [l for l in lignes if l.startswith("- Prix")]
    fautes = [] if len(p) == 1 else [f"{len(p)} lignes Prix"]
    fautes += [f"coût de la base rendu : {l[:80]}" for l in lignes
               if any(l.startswith("- " + c) for c in COUT_LIBELLES)
               or ("autres chiffres" in l and any(c in l for c in COUT_LIBELLES))]
    if espace == "psup_app" and gratuit_apprenti and p and "gratuit pour l'apprenti" not in p[0]:
        fautes.append(f"apprentissage gratuit, prix seul : {p[0][:80]}")
    return fautes


def niveaux_sous_porte(texte: str, porte: str | None) -> list[str]:
    """Contre-relecture du 19/11 (N-07, N-08, décision de Jarvis) : sur la ligne des places d'une fiche, aucun niveau
    d'entrée affiché n'est inférieur à la porte de la fiche (`ecole_porte`) ; « après une prépa » vaut une entrée à
    bac+2. Rend les fautes."""
    from src.v2.rendu_v3b import PORTE_BAC
    if porte not in PORTE_BAC:
        return []
    e, out = PORTE_BAC[porte], []
    for l in texte.splitlines():
        if "Places offertes en 2026" not in l:
            continue
        l = re.split(r"Ce programme a aussi d'autres entrées, plus tôt|L'école a aussi un autre programme", l)[0]
        niveaux = [0 for _ in re.finditer(r"entrée après le bac\b", l)]
        niveaux += [int(m.group(1)) for m in re.finditer(r"entrée après un bac\+(\d)", l)]
        niveaux += [2 for _ in re.finditer(r"après une prépa, ", l)]
        out += [f"niveau d'entrée bac+{n} sous la porte de la fiche (bac+{e}) : {l[:80]}" for n in niveaux if n < e]
    return out
