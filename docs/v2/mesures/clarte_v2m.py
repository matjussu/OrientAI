"""Faisabilité v2m (ordre 2026-10-14-0930) : contrôles de clarté calculables par le code, mesurés sur les réponses
archivées du banc de recette v2l (`results/multiversion/2026-10-13_recette_v2l/`). Lecture seule, aucun modèle.
Rejouable depuis la racine du dépôt :

    python3 docs/v2/mesures/clarte_v2m.py

Méthode, écrite avant la mesure :
- corpus : `answer` archivée (texte envoyé par le back, avant le front) ; v2l et v2i = 79 tours du vertical,
  chatgpt_web = 34 tours ; texte mesuré = `corps()` de l'audit de lisibilité du 13/10 (bloc final « Sources » retiré,
  liens réduits, balisage retiré), sauf pour les contrôles qui portent sur ce bloc ou sur le balisage ;
- chaque détecteur a un témoin positif et un témoin négatif joués avant la mesure ; un témoin faux arrête le script
  (une conclusion à zéro, comme « 0 tableau », n'a de valeur que si le détecteur sait voir un tableau) ;
- listes fermées (sigles, méta, choix, définition du taux d'accès) écrites ici, avant la mesure ; elles sont des
  approximations publiées, pas des vérités : la liste des cas trouvés est dans le JSON pour relecture ;
- questions de comparaison : motif lexical sur la question du tour (ci-dessous), liste publiée ; les tags du banc ne
  conviennent pas (« comparaison » sur 4 tours seulement) ;
- organismes cités entre parenthèses : noms extraits de `data/procedures/sources.json` (jamais tapés).
Sortie : `docs/v2/mesures/clarte_v2m.json`.
"""
from __future__ import annotations

import importlib.util
import json
import re
import statistics as st
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import designation as des  # noqa: E402
from src.v2 import verificateur as vf  # noqa: E402

BANC = RACINE / "results/multiversion/2026-10-13_recette_v2l"
_spec = importlib.util.spec_from_file_location("lisibilite", RACINE / "docs/forme/audits_2026-10-13/lisibilite.py")
lis = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lis)

ORGANISMES = sorted({x["organisme"] for x in json.loads((RACINE / "data/procedures/sources.json").read_text())
                     if isinstance(x, dict) and x.get("organisme")}, key=lambda o: (-len(o), o))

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


def premiere_phrase(corps: str) -> str:
    plat = re.sub(r"[*#_`>]", "", corps).strip()
    return re.split(r"(?<=[.!?])\s+|\n", plat, maxsplit=1)[0]


def sigles_non_expliques(corps: str) -> list[str]:
    """Sigle (2 capitales ou plus) jamais suivi de sa forme longue entre parenthèses, ni écrit « forme longue (SIGLE) »."""
    out = []
    for s in dict.fromkeys(SIGLE.findall(corps)):
        if s in ROMAIN:
            continue
        e = re.escape(s)
        if re.search(rf"\b{e}\s*\([a-zà-ÿ][^)]{{3,}}\)", corps) or re.search(rf"\([^)]*\b{e}\)", corps) \
                or re.search(rf"[a-zà-ÿ]{{3,}}[^()\n]{{0,80}}\(\s*{e}\s*\)", corps):
            continue
        out.append(s)
    return out


def citations_parentheses(texte: str) -> int:
    corps = texte.split("\n\nSources :")[0]
    alt = "|".join(re.escape(o) for o in ORGANISMES)
    return len(re.findall(rf"\((?:{alt})(?:,\s*(?:{alt}))*\)", corps))


def chiffres_par_phrase(corps: str) -> list[int]:
    plat = re.sub(r"[*#_`>]", " ", corps)
    phrases = [p for lg in plat.splitlines() for p in re.split(r"(?<=[.!?])\s+", lg) if re.search(r"[A-Za-zÀ-ÿ]", p)]
    return [len(vf.chiffres(p)) for p in phrases]


def mesurer(r: dict) -> dict:
    a = r["answer"]
    corps, _ = lis.corps(a)
    pp = premiere_phrase(corps)
    cpp = chiffres_par_phrase(corps)
    q = r["question"]
    return {
        "tour": f"{r['id']}.{r['turn']}",
        "mots": lis.mesurer(a)["mots"],
        "mots_question": len(q.split()),
        "premiere_phrase_mots": len(re.findall(r"[A-Za-zÀ-ÿ0-9]+", pp)),
        "premiere_phrase_gras": bool(re.search(r"\*\*", re.split(r"(?<=[.!?])\s+|\n", a.strip(), maxsplit=1)[0])),
        "chiffres_controles": len(vf.chiffres(corps)),
        "max_chiffres_phrase": max(cpp, default=0),
        "phrases_3_chiffres_ou_plus": sum(x >= 3 for x in cpp),
        "sigles_non_expliques": sigles_non_expliques(corps),
        "meta": re.findall(META, corps, re.I),
        "tirets_longs": len(re.findall(TIRET_LONG, a)),
        "tableau": len(des.tableaux(a)),
        "question_comparaison": bool(re.search(COMPARAISON, q, re.I)),
        "consignes_choix": re.findall(CHOIX, corps, re.I),
        "definitions_taux_acces": len(re.findall(DEF_TAUX, corps, re.I)),
        "citations_parentheses": citations_parentheses(a),
        "clairiere_citee": bool(re.search(r"\(Clairière\)|Clairière :", a)),
        "bloc_sources": "\n\nSources :" in a or bool(re.search(r"^\s*(?:\*\*)?Sources?\b", a, re.M | re.I)),
        "etapes": len((r.get("trace") or {}).get("etapes") or []),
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
]


def rang(x: list[float]) -> list[float]:
    ordre = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x)
    for j, i in enumerate(ordre):
        r[i] = float(j)
    return r


def resume(t: list[dict]) -> dict:
    n = len(t)
    comp = [x for x in t if x["question_comparaison"]]
    sig = [s for x in t for s in x["sigles_non_expliques"]]
    top = sorted({s: sig.count(s) for s in sig}.items(), key=lambda kv: -kv[1])[:15]
    out = {
        "n": n,
        "mots_mediane": st.median(x["mots"] for x in t),
        "premiere_phrase_mots_mediane": st.median(x["premiere_phrase_mots"] for x in t),
        "premiere_phrase_plus_de_25_mots": sum(x["premiere_phrase_mots"] > 25 for x in t),
        "premiere_phrase_avec_gras": sum(x["premiere_phrase_gras"] for x in t),
        "chiffres_controles_mediane": st.median(x["chiffres_controles"] for x in t),
        "reponses_avec_phrase_3_chiffres_ou_plus": sum(x["phrases_3_chiffres_ou_plus"] > 0 for x in t),
        "reponses_avec_sigle_non_explique": sum(bool(x["sigles_non_expliques"]) for x in t),
        "sigles_non_expliques_les_plus_frequents": top,
        "reponses_avec_meta": sum(bool(x["meta"]) for x in t),
        "occurrences_meta": sum(len(x["meta"]) for x in t),
        "reponses_avec_tiret_long": sum(x["tirets_longs"] > 0 for x in t),
        "reponses_avec_tableau": sum(x["tableau"] > 0 for x in t),
        "questions_comparaison": len(comp),
        "comparaisons_avec_tableau": sum(x["tableau"] > 0 for x in comp),
        "reponses_avec_consigne_de_choix": sum(bool(x["consignes_choix"]) for x in t),
        "reponses_avec_definition_taux_acces": sum(x["definitions_taux_acces"] > 0 for x in t),
        "reponses_avec_citation_parentheses": sum(x["citations_parentheses"] > 0 for x in t),
        "reponses_citant_clairiere": sum(x["clairiere_citee"] for x in t),
        "reponses_avec_bloc_sources": sum(x["bloc_sources"] for x in t),
    }
    if all(x["etapes"] for x in t[:1]) and n > 2:
        out["spearman_mots_etapes"] = round(st.correlation(rang([x["mots"] for x in t]), rang([x["etapes"] for x in t])), 2)
        out["spearman_mots_longueur_question"] = round(st.correlation(rang([x["mots"] for x in t]),
                                                                      rang([x["mots_question"] for x in t])), 2)
    return out


def main() -> int:
    for ok, nom in TEMOINS:
        if not ok():
            print(f"TÉMOIN FAUX : {nom}", file=sys.stderr)
            return 1
    sortie = {"temoins": len(TEMOINS), "organismes": ORGANISMES, "versions": {}}
    for v in ("v2l", "v2i", "chatgpt_web"):
        tours = [mesurer(json.loads(lg)) for lg in (BANC / f"{v}__vertical.jsonl").read_text().splitlines()
                 if lg.strip() and json.loads(lg).get("answer")]
        sortie["versions"][v] = {"resume": resume(tours), "tours": tours}
        print(v, json.dumps(sortie["versions"][v]["resume"], ensure_ascii=False))
    (Path(__file__).with_suffix(".json")).write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
