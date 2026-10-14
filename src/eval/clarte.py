"""Contrôles de clarté calculés par le code, pour le banc v2m (ordre 2026-10-14-1040). Aucun modèle.

Repris de `docs/v2/mesures/clarte_v2m.py` (faisabilité #273, mesures sur le banc v2l) ; la parité avec ses valeurs est
gardée par `tests/test_clarte_v2m.py`. Deux familles, séparées parce qu'elles ne se lisent pas pareil :

- ROBUSTES : structure du texte, sans interprétation (longueur, 1re phrase, gras, chiffres par phrase, puces, méta,
  tirets longs, tableau, citations, Clairière, bloc Sources). Ils peuvent porter un critère dur.
- APPROXIMATIFS : listes fermées, à relire cas par cas avant de durcir (sigles non expliqués, consignes de choix,
  définition répétée du taux d'accès, question de comparaison). La liste des cas trouvés est rendue avec le compte.

`temoins()` joue un témoin positif et un témoin négatif par détecteur ; un banc l'appelle avant de mesurer (un compte à
zéro ne vaut que si le détecteur sait voir ce qu'il cherche).
"""
from __future__ import annotations

import json
import re
import statistics as st
from pathlib import Path

from src.v2 import designation as des
from src.v2 import verificateur as vf

RACINE = Path(__file__).resolve().parents[2]

META = r"\bmes sources\b|\bmes fiches\b|\bma base\b|\bsa fiche\b|\bses fiches\b|\bdans mes données\b|j'en ai trouvé \d+"
CHOIX = (r"\b(?:vise|mets|choisis|privilégie|opte|prends|fonce|mise sur|place|classe)\b[^.\n]{0,60}"
         r"\b(?:en (?:tête|premier|1er|vœu)|vœu principal|en priorité|d'abord)\b"
         r"|\bje te (?:conseille|recommande)\b|\bmon conseil\b|\bje mettrais\b|\bà ta place\b")
DEF_TAUX = (r"taux d'accès[^.\n]{0,80}(?:n'est pas|ne dit pas|ne mesure pas|pas une chance|pas tes chances|"
            r"part des candidats)|(?:n'est pas|pas) (?:une|tes) chances?")
COMPARAISON = (r"\bcompar|\bdifférence|\bplutôt\b|\bmieux\b|\blequel\b|\blaquelle\b|\blesquel|\bvs\b|\bversus\b|"
               r"\bentre (?:le|la|les|l'|un|une)\b.{1,60}\bet\b|\bou (?:le|la|les|l'|un|une|en|à|au|faire|aller)\b")
SIGLE = re.compile(r"\b[A-Z][A-Z0-9]{1,}(?:-[A-Z0-9]+)?\b")
ROMAIN = {"II", "III", "IV", "VI", "VII", "VIII", "IX", "XI", "XII"}
TIRET_LONG = r"[—–]"
PUCE = re.compile(r"^\s*(?:[-*•]|\d+[.)])\s+")


def _organismes() -> list[str]:
    sources = json.loads((RACINE / "data/procedures/sources.json").read_text(encoding="utf-8"))
    return sorted({x["organisme"] for x in sources if isinstance(x, dict) and x.get("organisme")},
                  key=lambda o: (-len(o), o))


ORGANISMES = _organismes()


def corps(texte: str) -> str:
    """Le texte lisible : bloc final « Sources » retiré, liens réduits à leur libellé, liens-domaines et URL retirés,
    apostrophe typographique ramenée à l'apostrophe droite. Même règle que l'audit de lisibilité du 13/10
    (`docs/forme/audits_2026-10-13/lisibilite.py`, `corps`), recopiée ici pour que `src/` n'importe pas `docs/`."""
    lignes = texte.splitlines()
    for k in range(len(lignes) - 1, -1, -1):
        if re.match(r"^\s*(?:\*\*|#+\s*)?sources?\b", lignes[k], re.I):
            lignes = lignes[:k]
            break
    t = "\n".join(lignes).replace("’", "'")
    t = re.sub(r"\(?\s*\[[^\]\s]*\.[a-z]{2,}[^\]\s]*\]\([^)]*\)\s*\)?", "", t)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\(\s*\)", "", t)
    return re.sub(r"https?://\S+", "", t)


def mots(texte: str) -> int:
    plat = re.sub(r"[*#_`>|]", " ", corps(texte))
    return len(re.findall(r"[A-Za-zÀ-ÿ0-9]+(?:['’-][A-Za-zÀ-ÿ0-9]+)*", plat))


def premiere_phrase(c: str) -> str:
    plat = re.sub(r"[*#_`>]", "", c).strip()
    return re.split(r"(?<=[.!?])\s+|\n", plat, maxsplit=1)[0]


def chiffres_par_phrase(c: str) -> list[int]:
    plat = re.sub(r"[*#_`>]", " ", c)
    phrases = [p for lg in plat.splitlines() for p in re.split(r"(?<=[.!?])\s+", lg) if re.search(r"[A-Za-zÀ-ÿ]", p)]
    return [len(vf.chiffres(p)) for p in phrases]


def sigles_non_expliques(c: str) -> list[str]:
    """Sigle (2 capitales ou plus) jamais suivi de sa forme longue entre parenthèses, ni écrit « forme longue (SIGLE) »."""
    out = []
    for s in dict.fromkeys(SIGLE.findall(c)):
        if s in ROMAIN:
            continue
        e = re.escape(s)
        if re.search(rf"\b{e}\s*\([a-zà-ÿ][^)]{{3,}}\)", c) or re.search(rf"\([^)]*\b{e}\)", c) \
                or re.search(rf"[a-zà-ÿ]{{3,}}[^()\n]{{0,80}}\(\s*{e}\s*\)", c):
            continue
        out.append(s)
    return out


def citations_parentheses(texte: str) -> int:
    c = texte.split("\n\nSources :")[0]
    alt = "|".join(re.escape(o) for o in ORGANISMES)
    return len(re.findall(rf"\((?:{alt})(?:,\s*(?:{alt}))*\)", c))


def puces(c: str) -> int:
    return sum(bool(PUCE.match(lg)) for lg in c.splitlines() if lg.strip())


def mesurer(answer: str, question: str) -> dict:
    """Les contrôles d'une réponse, rangés en robustes et approximatifs."""
    c = corps(answer)
    cpp = chiffres_par_phrase(c)
    pp = premiere_phrase(c)
    return {
        "robustes": {
            "mots": mots(answer),
            "premiere_phrase_mots": len(re.findall(r"[A-Za-zÀ-ÿ0-9]+", pp)),
            "premiere_phrase_gras": bool(re.search(r"\*\*", re.split(r"(?<=[.!?])\s+|\n", answer.strip(), maxsplit=1)[0])),
            "chiffres_controles": len(vf.chiffres(c)),
            "max_chiffres_phrase": max(cpp, default=0),
            "phrases_3_chiffres_ou_plus": sum(x >= 3 for x in cpp),
            "puces": puces(c),
            "meta": re.findall(META, c, re.I),
            "tirets_longs": len(re.findall(TIRET_LONG, answer)),
            "tableaux": len(des.tableaux(answer)),
            "citations_parentheses": citations_parentheses(answer),
            "clairiere_citee": bool(re.search(r"\(Clairière\)|Clairière :", answer)),
            "bloc_sources": "\n\nSources :" in answer or bool(re.search(r"^\s*(?:\*\*)?Sources?\b", answer, re.M | re.I)),
        },
        "approximatifs": {
            "sigles_non_expliques": sigles_non_expliques(c),
            "consignes_choix": re.findall(CHOIX, c, re.I),
            "definitions_taux_acces": len(re.findall(DEF_TAUX, c, re.I)),
            "question_comparaison": bool(re.search(COMPARAISON, question, re.I)),
        },
    }


def resumer(mesures: list[dict]) -> dict:
    """Comptes et médianes d'un lot de réponses (sortie de `mesurer`)."""
    r = [m["robustes"] for m in mesures]
    a = [m["approximatifs"] for m in mesures]
    comp = [i for i, x in enumerate(a) if x["question_comparaison"]]
    sig = [s for x in a for s in x["sigles_non_expliques"]]
    return {
        "n": len(mesures),
        "robustes": {
            "mots_mediane": st.median(x["mots"] for x in r),
            "premiere_phrase_mots_mediane": st.median(x["premiere_phrase_mots"] for x in r),
            "premiere_phrase_plus_de_25_mots": sum(x["premiere_phrase_mots"] > 25 for x in r),
            "premiere_phrase_avec_gras": sum(x["premiere_phrase_gras"] for x in r),
            "chiffres_controles_mediane": st.median(x["chiffres_controles"] for x in r),
            "reponses_avec_phrase_3_chiffres_ou_plus": sum(x["phrases_3_chiffres_ou_plus"] > 0 for x in r),
            "reponses_avec_puces": sum(x["puces"] > 0 for x in r),
            "puces_mediane": st.median(x["puces"] for x in r),
            "reponses_avec_meta": sum(bool(x["meta"]) for x in r),
            "occurrences_meta": sum(len(x["meta"]) for x in r),
            "reponses_avec_tiret_long": sum(x["tirets_longs"] > 0 for x in r),
            "reponses_avec_tableau": sum(x["tableaux"] > 0 for x in r),
            "reponses_avec_citation_parentheses": sum(x["citations_parentheses"] > 0 for x in r),
            "reponses_citant_clairiere": sum(x["clairiere_citee"] for x in r),
            "reponses_avec_bloc_sources": sum(x["bloc_sources"] for x in r),
        },
        "approximatifs": {
            "reponses_avec_sigle_non_explique": sum(bool(x["sigles_non_expliques"]) for x in a),
            "sigles_non_expliques_les_plus_frequents": sorted({s: sig.count(s) for s in sig}.items(),
                                                              key=lambda kv: -kv[1])[:15],
            "reponses_avec_consigne_de_choix": sum(bool(x["consignes_choix"]) for x in a),
            "reponses_avec_definition_taux_acces": sum(x["definitions_taux_acces"] > 0 for x in a),
            "questions_comparaison": len(comp),
            "comparaisons_avec_tableau": sum(r[i]["tableaux"] > 0 for i in comp),
        },
    }


TEMOINS = [
    (lambda: len(des.tableaux("Voici :\n| a | b |\n|---|---|\n| 1 | 2 |\n")) == 1, "tableau vu"),
    (lambda: len(des.tableaux("a | b, sans tableau")) == 0, "pas de tableau"),
    (lambda: sigles_non_expliques("Le BUT et la CPGE.") == ["BUT", "CPGE"], "sigles nus vus"),
    (lambda: sigles_non_expliques("La CPGE (classe préparatoire) et le bachelor universitaire de technologie (BUT).")
     == [], "sigles expliqués non comptés"),
    (lambda: len(re.findall(META, "Dans mes sources, d'après sa fiche, j'en ai trouvé 24.", re.I)) == 3, "méta vue"),
    (lambda: re.findall(META, "Parcoursup indique 24 formations.", re.I) == [], "pas de méta"),
    (lambda: bool(re.search(CHOIX, "Vise la double licence en vœu principal.", re.I)), "choix vu"),
    (lambda: not re.search(CHOIX, "Si tu préfères la pratique, le BUT correspond.", re.I), "situation non comptée"),
    (lambda: len(re.findall(DEF_TAUX, "Le taux d'accès n'est pas une chance d'être admis.", re.I)) >= 1, "définition vue"),
    (lambda: citations_parentheses("Les droits sont fixés (Service-public.fr).\n\nSources :\n- x") == 1, "citation vue"),
    (lambda: citations_parentheses("Les droits sont fixés (178 €).") == 0, "pas de citation"),
    (lambda: bool(re.search(COMPARAISON, "BUT info ou licence, c'est quoi le mieux ?", re.I)), "comparaison vue"),
    (lambda: not re.search(COMPARAISON, "je veux faire médecine, comment ça marche ?", re.I), "pas de comparaison"),
    (lambda: len(re.findall(TIRET_LONG, "a — b – c - d")) == 2, "tirets longs vus"),
    (lambda: chiffres_par_phrase("65 places, 31 % et 178 €. Rien ici.") == [3, 0], "chiffres par phrase"),
    (lambda: puces("Intro.\n- un\n- deux\n1. trois\nFin - pas une puce.") == 3, "puces vues"),
    (lambda: puces("Une phrase - avec un tiret. 2 ans.") == 0, "pas de puce"),
]


def temoins() -> None:
    """Lève si un détecteur ne voit pas son témoin positif ou voit son témoin négatif."""
    faux = [nom for ok, nom in TEMOINS if not ok()]
    if faux:
        raise AssertionError(f"témoins faux : {faux}")
