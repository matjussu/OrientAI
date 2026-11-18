"""Train P2 (B220, ordre 2026-10-28-0840) : chaînes de procédure du lot L4 (travail social, écoles d'art, IEP, droit),
servies par `suites` et par `metiers` sur une fiche de ces types, produites ici par UNE seule fonction (`chaine`).

Les données sont celles du lot L4 (`docs/couverture/l4/chaines/construire_chaines.py`, relevé du 27/10/2026 : chaque
citation extraite de son texte officiel entre un début et une fin, brut vérifié par son sha256), posées à plat dans
`src/v2` (`src_v2_sha` ne hache que ce niveau). Une règle = une phrase et sa citation verbatim, rendue comme un
enregistrement citable [[id]] (contrat Métiers v0.6), jamais une phrase du modèle.

Une chaîne ne dit ni métier ni chance : ce que la règle officielle fixe (grade, durée, voie d'accès, condition d'exercice).
Fiches concernées, par leur type stocké (lot L4) : efts -> travail social ; dn_made, dna, ecole_art -> écoles d'art ;
iep -> IEP ; une licence de mention Droit -> droit (ajoutée à ses suites).

Levier de falsification (registre des outils, `src/v2/outils.py`) : `chaines_l4_ignorees` (aucune chaîne, la sortie d'avant P2).
"""
from __future__ import annotations

import json
from pathlib import Path

from src.v2.metiers import ident

DOSSIER = Path(__file__).parent
CHAINES = {c: json.loads((DOSSIER / f"{c}_chaine.json").read_text(encoding="utf-8"))
           for c in ("travail_social", "ecoles_art", "iep", "droit")}
PAR_TYPE = {"efts": "travail_social", "dn_made": "ecoles_art", "dna": "ecoles_art", "iep": "iep"}
# M10a (relecture de la prod) : le type « ecole_art » (36 fiches, 18 établissements : 32 privées, 4 publiques à diplôme
# propre ; aucune école supérieure d'art du ministère de la Culture, mesure du 17/11, relecture-prod/M10.md) recevait
# « le DNA confère le grade de licence, le DNSEP le grade de master ». Aucune chaîne ne lui est servie : rien n'établit
# un grade pour ces écoles. Levier `chaines_hors_cible` : l'ancien rattachement, et les règles servies sans leur cible.
PAR_TYPE_AVANT = {**PAR_TYPE, "ecole_art": "ecoles_art"}
TITRES = {"travail_social": "Diplômes d'État du travail social", "ecoles_art": "Écoles d'art et de design (DN MADE, DNA, DNSEP)",
          "iep": "Instituts d'études politiques (IEP, Sciences Po)", "droit": "Après une licence de droit : avocat et magistrat"}
# B278 (décision de Matteo 13784, table relue par Jarvis le 29/10) : métier -> chaîne, tirée de la base par
# `docs/couverture/p2/b278_metiers_chaines.py` ; seules les lignes « valide » sont lues. Depuis un nom de métier, la chaîne
# est UNE des voies reliées (condition de rendu de Jarvis, 29/10), après les formations que l'outil rend déjà.
METIERS = {}
for _x in json.loads((DOSSIER / "metiers_chaines.json").read_text(encoding="utf-8"))["lignes"]:
    if _x["statut"] == "valide":
        METIERS.setdefault(_x["metier"], []).append(_x["chaine"])
TETE_METIER = ("Une des voies reliées à ce métier dans les sources de Clairière, à côté des formations ci-dessus et pas "
               "la seule : {titre}.")
PHRASE = ("Ce que fixent les textes officiels pour cette voie (chaque règle avec sa source) ; ce n'est ni une chance "
          "d'admission ni un relevé de ce que font les diplômés.")


def sabotage() -> str | None:
    from src.v2.outils import sabotage as sabotage_outils     # levier déclaré dans le registre des outils
    return sabotage_outils()


def cle_de_fiche(fiche: dict | None) -> str | None:
    """Chaîne d'une fiche : par son type du lot L4, ou « droit » pour une licence de mention Droit ; None sinon."""
    if not fiche or sabotage() == "chaines_l4_ignorees":
        return None
    par_type = PAR_TYPE_AVANT if sabotage() == "chaines_hors_cible" else PAR_TYPE
    if fiche.get("type") in par_type:
        return par_type[fiche["type"]]
    if fiche.get("type") in ("licence", "las") and (fiche.get("filiere") or "").strip().lower() == "droit":
        return "droit"
    return None


def _source(chaine: str, cle: str) -> dict:
    s = CHAINES[chaine]["sources"][cle]
    return {"id": f"{chaine}:{cle}", "organisme": s["organisme"], "url": s["url"], "licence": s["licence"],
            "libelle": f"{s['organisme']} : « {s['libelle']} », {s['url']} (relevé le {s['releve']})"}


def chaines_du_metier(noeud: str) -> list[str]:
    """B278 : les chaînes d'un métier (noeud `met:...`), lues dans la table relue ; levier `chaines_l4_ignorees`."""
    if sabotage() == "chaines_l4_ignorees":
        return []
    return list(METIERS.get(noeud, []))


def _pour_la_fiche(r: dict, fiche: dict | None) -> bool:
    """M10f : une règle qui porte `cibles` (intitulés normalisés) n'est servie qu'aux fiches de ce diplôme ; sans fiche
    (voie nommée, métier), toutes les règles."""
    from src.v2.outils import normaliser
    if not r.get("cibles") or fiche is None or sabotage() == "chaines_hors_cible":
        return True
    intitule = normaliser(fiche.get("intitule") or "")
    return any(c in intitule for c in r["cibles"])


def chaine(cle: str, quoi: str | None = None, *, tete: str | None = None,
           fiche: dict | None = None) -> tuple[str, dict, list[dict]]:
    """(texte, meta, valeurs) de la chaîne `cle` pour `quoi` (fiche ou voie nommée), ou sous l'en-tête `tete` (B278).
    `fiche` : les règles ciblées sur un autre diplôme sont retirées (M10f)."""
    c = CHAINES[cle]
    enrs: dict[str, dict] = {}
    lignes = [tete or f"{TITRES[cle]} : {quoi}.", PHRASE]
    regles = [r for r in c["regles"] if _pour_la_fiche(r, fiche)]
    for i, r in enumerate(regles, 1):
        s = _source(cle, r["source"])
        e = {"id": ident("l", f"{cle}|{r['cle']}"), "relation": f"regle_{cle}", "source": s, "url": s["url"],
             "titre": r.get("article"), "date_releve": None, "diplome": None, "diplomes": [], "metier": None,
             "niveau": None, "texte": r["citation"], "liste_limitee": False, "voie_reliee": [], "valeurs": []}
        enrs[e["id"]] = e
        article = f" (article {r['article']})" if r.get("article") else ""
        lignes.append(f"{i}. {r['phrase']} [[{e['id']}]]{article}.")
    if c.get("note"):
        lignes.append(f"Note de lecture : {c['note']}.")
    return "\n".join(lignes), {"chaine_l4": cle, "enregistrements": enrs, "nb": len(regles), "mentions_master": []}, []
