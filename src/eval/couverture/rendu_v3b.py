"""V3b couche 1 : rendu des champs `ecole_*` en phrases de la fiche type (CONCEPTION-couche-1.md, section 5), écrit
AVANT le moteur et hors de `src/v2` (C3 l'appellera depuis `outils._lire_une`). Fonctions pures sur les valeurs de la
base ; la revue des 20 fiches (`docs/catalogue/v3b/revue/revue_matteo.py`) les utilise déjà, pour que Matteo lise ce que
la fiche dira.

Règles, chacune avec sa source :
- places (document du ministère du 20/02/2026, en-têtes des annexes 2 à 5 lus le 18/11) : la porte principale par son
  nom (« Concours propre : 50 ») ; une admission sur titres dit l'année (« admission directe en 2e année : 10 ») ; un
  total écrit se dit « en tout, toutes voies confondues » ; une égalité sans « dont » ne s'additionne pas et ne se donne
  pas pour un total ; des places sans campus données à plusieurs lieux de l'école se disent « pour toute l'école » ;
  « NC » se dit « l'école ne communique pas » ; une ligne incohérente ne donne aucun nombre ;
- après toute ligne de places : « Claire ne connaît ni les épreuves ni les dates » (décision 4 de Matteo, fiche type ;
  annexe 1 du document : « se reporter aux communications des banques d'épreuves ou des écoles ») ;
- les voies communes (BCE, Ecricome, Sésame, Passerelle, ACCÈS, concours EGC) sont nommées « concours communs à
  plusieurs écoles » (annexe 1, « Banques et concours communs ») ; AST = « admission sur titres » (en-têtes) ;
- devenir (InserSup, section 6 de la conception) : trois parts entières ; « autre situation que la source ne détaille
  pas » ; à 50 % ou plus d'autre situation, « La source ne suit pas plus de la moitié des diplômés : ces chiffres disent
  peu de leur emploi réel » ; salaire avec sa promotion, sinon « non publié pour ce diplôme ».
Leviers (règle 9), `ORIENTIA_SABOTAGE_V2` : `emploi_sans_moitie`, `places_sans_epreuves`, `places_portee_tue_rendu`,
`egalite_additionnee` ; les contrôles de `sorties_v3b.py` doivent rougir.
"""
from __future__ import annotations

import os
import re

ANNEE = {"ast_1re_annee": "1re", "ast_2e_annee": "2e", "ast_3e_annee": "3e", "ast_4e_annee": "4e"}
COMMUNS = [(r"\bBCE\b", "BCE"), (r"(?i)\becricome\b", "Ecricome"), (r"(?i)\bs[ée]same\b", "Sésame"),
           (r"(?i)\bpasserelle\b", "Passerelle"), (r"(?i)\bacc[eè]s\b", "ACCÈS"), (r"\bEGC\b", "concours EGC")]
MOITIE = "La source ne suit pas plus de la moitié des diplômés : ces chiffres disent peu de leur emploi réel."
EPREUVES = "Claire ne connaît ni les épreuves ni les dates"
TOUTE_ECOLE = "Ces places sont celles du programme pour toute l'école : le document ne précise pas le campus."
TOUTE_ECOLE_AUTRES = ("Les autres places sont celles du programme pour toute l'école : le document ne précise pas leur "
                      "campus.")
NON_ADDITIONNE = "le document ne dit pas si ces admissions s'ajoutent aux places de la voie principale"


def _sab() -> str | None:
    return os.environ.get("ORIENTIA_SABOTAGE_V2")


def euros(n) -> str:
    return f"{int(round(n)):,}".replace(",", " ")


def _lib(p: dict) -> str:
    return re.sub(r"\s+", " ", p.get("libelle") or "").replace("Bac+ ", "Bac+").strip(" :")


def porte(p: dict) -> str:
    lib, col = _lib(p), p.get("colonne")
    if col in ANNEE:
        voie = f"admission directe en {ANNEE[col]} année"
        return f"{lib}, {voie} : {p['nombre']}" if lib else f"{voie} : {p['nombre']}"
    if col == "prepa":
        return f"après une prépa, {lib or 'voie principale'} : {p['nombre']}"
    if col == "ast":
        return f"{lib} (année d'entrée non précisée) : {p['nombre']}"
    return f"{lib or 'voie principale'} : {p['nombre']}"


def _bloc_total(tot: dict, parts: list[dict], ecrit: bool) -> str:
    campus = [p for p in parts if p.get("campus")]
    if not ecrit and campus:
        # ISC Paris (ligne 162, décidée) : places du concours pour les campus, dont celles de ce campus (Jarvis, 18/11).
        return (f"{_lib(tot) or 'voie principale'} : {tot['nombre']} places pour les deux campus, dont "
                + ", ".join(f"{p['nombre']} à {p['campus']}" for p in campus))
    if ecrit:
        return (f"{tot['nombre']} places en tout, toutes voies confondues ({_lib(tot)}), dont " +
                " ; ".join(porte(p) for p in parts))
    if _sab() == "egalite_additionnee":
        return "; ".join([porte(tot)] + [porte(p) for p in parts])
    return (f"{porte(tot)} ; " + " ; ".join(porte(p) for p in parts)
            + f" ({NON_ADDITIONNE} : leur somme fait aussi {tot['nombre']})")


def ligne_places(places: list[dict]) -> str | None:
    if not places:
        return None
    if any(p.get("incoherent") for p in places):
        return next(p["texte"] for p in places if p.get("incoherent"))
    morceaux = []
    tot = [p for p in places if p.get("role") in ("total", "egalite")]
    for t in tot:
        ecrit = t["role"] == "total"
        parts = [p for p in places if p.get("role") == ("partie" if ecrit else "egalite_partie")]
        morceaux.append(_bloc_total(t, parts, ecrit))
    autres = [p for p in places if not p.get("role") and not p.get("non_communique")]
    morceaux += [porte(p) for p in autres]
    nc = [ANNEE.get(p["colonne"], "") for p in places if p.get("non_communique")]
    if nc:
        morceaux.append("l'école ne communique pas les places en " + " et ".join(f"{x} année" for x in nc if x))
    texte = "Places de la session 2026 (document du ministère du 20/02/2026) : " + " ; ".join(morceaux) + "."
    if any(p.get("toute_ecole") for p in places) and _sab() != "places_portee_tue_rendu":
        texte += " " + (TOUTE_ECOLE_AUTRES if any(p.get("campus") for p in places) else TOUTE_ECOLE)
    communs = sorted({nom for p in places for motif, nom in COMMUNS if re.search(motif, _lib(p))})
    if _sab() != "places_sans_epreuves":
        par = f" ou par le concours commun à plusieurs écoles ({', '.join(communs)})" if communs else ""
        texte += f" {EPREUVES} : elles sont publiées par l'école{par}."
    return texte


def ligne_entree(texte: str | None) -> str:
    """Retour de Matteo (15742) : avant la valeur du diplôme, après quoi on y entre et pour combien d'années ; l'absence
    se dit. Levier `entree_omise`."""
    if _sab() == "entree_omise":
        return ""
    return texte or "Durée et niveau d'entrée : non publiés par l'Onisep pour ce lieu."


def ligne_devenir(dev: dict | None) -> str | None:
    if not dev:
        return None          # aucune ligne relue, ou moins de 20 diplômés : rien n'est dit (conception, section 6)
    e, p, a = round(dev["part_emploi_sal_fr"]), round(dev["part_poursuite"]), round(dev["part_autre"])
    promo = ", ".join(dev.get("promo") or [])
    t = (f"Que deviennent les diplômés, 12 mois après (InserSup, promotion {promo}, {dev['diplomes']} diplômés"
         + (f" ; {dev['mention']}" if dev.get("mention") else "") + f") : {e} % ont un emploi salarié en France ; "
         f"{p} % continuent leurs études en France ; {a} % sont dans une autre situation que la source ne détaille pas.")
    if dev["part_autre"] >= 50 and _sab() != "emploi_sans_moitie":
        t += " " + MOITIE
    sal = dev.get("salaire_median_12")
    t += (f" Salaire net mensuel médian de ceux qui ont un emploi salarié en France : {euros(sal['valeur'])} euros "
          f"(promotion {sal['promo']}, la plus récente publiée)." if sal else " Salaire : non publié pour ce diplôme.")
    return t
