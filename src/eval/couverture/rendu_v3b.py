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
           (r"(?i)\bpasserelle\b", "Passerelle"), (r"(?i)\bacc[eè]s\b", "ACCÈS"), (r"\bEGC\b", "EGC")]
MOITIE = "La source ne suit pas plus de la moitié des diplômés : ces chiffres disent peu de leur emploi réel."
EPREUVES = "Claire ne connaît ni les épreuves ni les dates"
TOUTE_ECOLE = "Places valables pour toute l'école (campus non précisé)."
TOUTE_ECOLE_AUTRES = "Autres places valables pour toute l'école (campus non précisé)."
NON_ADDITIONNE = "le document ne dit pas si elles s'ajoutent à la voie principale"


def _sab() -> str | None:
    return os.environ.get("ORIENTIA_SABOTAGE_V2")


def euros(n) -> str:
    return f"{int(round(n)):,}".replace(",", " ")


def _lib(p: dict) -> str:
    return re.sub(r"\s+", " ", p.get("libelle") or "").replace("Bac+ ", "Bac+").strip(" :")


# Admission sur titres (décision de Jarvis du 18/11, retour de Matteo 15742, point 3). CE QUE LE DOCUMENT ÉCRIT
# (places_concours_2026.pdf, sha 0a542fe190aa, lu le 18/11) : titre « Nombre de places offertes au titre de la session de
# concours 2026 » ; en-tête des annexes 3 à 5 (pages 7, 40, 49) « ADMISSIONS SUR TITRES (CONCOURS PROPRE) », « Nb de
# places en 2ème année » ; annexe 2 (page 2) « CONCOURS ET ADMISSIONS SUR TITRES 1ÈRE / 2ÈME ANNÉE » avec la banque.
# CE QUI EST LE SENS COURANT, PAS LE DOCUMENT : « avec un diplôme déjà obtenu » (définition d'« admission sur titres »,
# que le document ne donne pas ; il ne dit le diplôme demandé que quand l'école l'écrit, Kedge, IPAG, ESSCA). D'où :
# « (entrée en cours de cursus par un concours de l'école) » pour les annexes 3 à 5 seulement ; à l'annexe 2 la voie est
# celle de la banque nommée dans la case.
EXPLICATION_TITRES = ("admission sur titres : entrée en cours de cursus avec un diplôme déjà obtenu ; le document ne dit "
                      "pas lequel, sauf quand l'école le précise")


def porte(p: dict) -> str:
    lib, col, n = _lib(p), p.get("colonne"), p["nombre"]
    if col in ANNEE:
        voie = f"admission sur titres en {ANNEE[col]} année"
        if p.get("annexe") != 2:
            voie += " (entrée en cours de cursus par un concours de l'école)"
        return f"{lib}, {voie} : {n} places" if lib else f"{voie} : {n} places"
    if col == "prepa":
        return f"après une prépa, {lib or 'voie principale'} : {n} places"
    if col == "ast":
        return f"{lib}, admission sur titres (année d'entrée non précisée) : {n} places"
    return f"{lib or 'voie principale'} : {n} places"


def titres(parts: list[dict]) -> list[str]:
    """Admissions sur titres : la phrase une seule fois par groupe, puis les nombres par année (revue, Jarvis, 18/11 :
    messages sous 4 000 caractères). Annexes 3 à 5 : « (entrée en cours de cursus par un concours de l'école) » ;
    annexe 2 : la case nomme la banque, la phrase ne dit pas « de l'école »."""
    out = []
    for groupe, tete in ((lambda p: p.get("annexe") != 2,
                          "admission sur titres (entrée en cours de cursus par un concours de l'école) : "),
                         (lambda p: p.get("annexe") == 2, "admission sur titres : ")):
        cp = [p for p in parts if p.get("colonne") in ANNEE and groupe(p)]
        if cp and tete.startswith("admission sur titres (entrée"):
            # Le nombre d'abord, la précision de l'école entre parenthèses : « Internationaux, 75, 50 » se lisait comme
            # si « Internationaux » valait pour toute la suite (revue 3).
            out.append(tete + ", ".join(f"{p['nombre']}{' places' if k == 0 else ''} en {ANNEE[p['colonne']]} année"
                                        + (f" ({_lib(p)})" if _lib(p) else "") for k, p in enumerate(cp)))
        elif cp:
            out.append(tete + " ; ".join(f"{_lib(p) or 'sans nom'} : {p['nombre']} places en {ANNEE[p['colonne']]} année"
                                         for p in cp))
    return out + [porte(p) for p in parts if p.get("colonne") not in ANNEE]


def _bloc_total(tot: dict, parts: list[dict], ecrit: bool) -> str:
    campus = [p for p in parts if p.get("campus")]
    if not ecrit and campus:
        # ISC Paris (ligne 162, décidée) : places du concours pour les campus, dont celles de ce campus (Jarvis, 18/11).
        return (f"{_lib(tot) or 'voie principale'} : {tot['nombre']} places pour les deux campus, dont "
                + ", ".join(f"{p['nombre']} à {p['campus']}" for p in campus))
    if ecrit:
        return (f"{tot['nombre']} places en tout, toutes voies confondues ({_lib(tot)}), dont " +
                " ; ".join(titres(parts)))
    if _sab() == "egalite_additionnee":
        return "; ".join([porte(tot)] + [porte(p) for p in parts])
    return (f"{porte(tot)} ; " + " ; ".join(titres(parts))
            + f" ({NON_ADDITIONNE} ; leur somme fait aussi {tot['nombre']})")


def ligne_places(places: list[dict], max_voies: int | None = None) -> str | None:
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
    if max_voies is not None and len(autres) > max_voies:
        # Revue (Jarvis, 18/11) : les plus grosses voies, la liste complète reste dans la fiche.
        reste = len(autres) - max_voies
        garde = sorted(autres, key=lambda p: -p["nombre"])[:max_voies]
        autres = [p for p in autres if p in garde]
        principales = [p for p in autres if p.get("colonne") not in ANNEE]
        morceaux += [porte(p) for p in principales] + titres([p for p in autres if p not in principales])
        morceaux.append(f"et {reste} autre{'s' if reste > 1 else ''} voie{'s' if reste > 1 else ''}")
    else:
        principales = [p for p in autres if p.get("colonne") not in ANNEE]
        morceaux += [porte(p) for p in principales] + titres([p for p in autres if p not in principales])
    nc = [ANNEE.get(p["colonne"], "") for p in places if p.get("non_communique")]
    if nc:
        morceaux.append("l'école ne communique pas les places en " + " et ".join(f"{x} année" for x in nc if x))
    texte = "Places offertes en 2026 (ministère) : " + " ; ".join(morceaux) + "."
    if any(p.get("toute_ecole") for p in places) and _sab() != "places_portee_tue_rendu":
        texte += " " + (TOUTE_ECOLE_AUTRES if any(p.get("campus") for p in places) else TOUTE_ECOLE)
    communs = sorted({nom for p in places for motif, nom in COMMUNS if re.search(motif, _lib(p))})
    if _sab() != "places_sans_epreuves":
        par = f" ou le concours commun {', '.join(communs)}" if communs else ""
        texte += f" {EPREUVES} (voir l'école{par})."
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
    t += (f" Salaire net mensuel médian des salariés en France : {euros(sal['valeur'])} euros (promotion {sal['promo']}, "
          f"la plus récente publiée)." if sal else " Salaire : non publié pour ce diplôme.")
    return t


def fiche_concours(x: dict, max_ecoles: int = 8) -> str:
    """Fiche d'un concours commun (décision 14 de Matteo, option B) : ce qu'il est, qui recrute par lui, ses places 2026,
    ce que la règle n'a pas compté, et la phrase de renvoi de l'annexe 1 pour les épreuves et les dates."""
    ec = sorted(x["ecoles"], key=lambda e: -e["places"])
    lignes = [f"{x['nom']} : concours commun à plusieurs écoles (document du ministère des places 2026, annexe 1 "
              "« Banques et concours communs »).",
              f"Écoles et programmes du document qui recrutent par lui : {len(ec)}, pour {euros(x['places'])} places "
              "offertes à la session 2026 : " + " ; ".join(f"{e['ecole_programme']} : {e['places']}" for e in ec[:max_ecoles])
              + (f" ; et {len(ec) - max_ecoles} autres" if len(ec) > max_ecoles else "") + "."]
    if x.get("non_comptees"):
        lignes.append("Le document cite aussi, sans les compter ici : " + " ; ".join(
            f"« {n['libelle']} » ({n['nombre']} places, {n['raison']})" for n in x["non_comptees"]) + ".")
    lignes.append(f"{EPREUVES}. Le document dit : « {x['phrase']} »")
    return "\n".join(lignes)
