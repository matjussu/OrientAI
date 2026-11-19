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
`egalite_additionnee`, `titres_cours_de_cursus`, `places_parcoursup_confondues` ; les contrôles de `sorties_v3b.py` doivent rougir.
"""
from __future__ import annotations

import os
import re

ANNEE = {"ast_1re_annee": "1re", "ast_2e_annee": "2e", "ast_3e_annee": "3e", "ast_4e_annee": "4e"}
COMMUNS = [(r"\bBCE\b", "BCE"), (r"(?i)\becricome\b", "Ecricome"), (r"(?i)\bs[ée]same\b", "Sésame"),
           (r"(?i)\bpasserelle\b", "Passerelle"), (r"(?i)\bacc[eè]s\b", "ACCÈS"), (r"\bEGC\b", "EGC")]
MOITIE = "La source ne suit pas plus de la moitié des diplômés : ces chiffres disent peu de leur emploi réel."
EPREUVES = "Claire ne connaît ni les épreuves ni les dates"
# Relecture d'affichage du 18/11 (E-01, arbitrage de Jarvis) : « pour toute l'école » se lisait « toutes les places de
# l'école » sur la fiche d'UN diplôme (Rennes : 500 et 350, lignes 182 et 184 du document, deux programmes). Chaque ligne
# du document est un programme ; mesure du même jour, 70 lignes sur 197 posées sur des fiches de plusieurs communes, toutes
# d'une même école ou d'un même réseau nommé par la ligne (D5 tenu).
TOUTE_ECOLE = "Places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus)."
TOUTE_ECOLE_AUTRES = "Autres places de ce programme, tous campus de l'école confondus (le document ne précise pas le campus)."
# Fiche Parcoursup enrichie : sa ligne « Places » nationale est celle de la formation dans cette ville (E-01, S-25).
PAS_PARCOURSUP = ("Ce ne sont pas les places Parcoursup de cette formation dans cette ville, données plus haut sur la "
                  "fiche.")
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


def niveau(col: str, debut: int | None, sortie: int | None) -> str:
    """Relecture d'affichage du 18/11 (E-03, arbitrage de Jarvis). L'en-tête des annexes 2 à 5 du document dit « Nb de
    places en 1ère / 2ème / 3ème / 4ème année » sous « Admissions sur titres » : l'année DU PROGRAMME (relu le 18/11 dans
    `textes/annexes/places_2026.txt`, lignes 56 à 60, 216 à 223, 1271 à 1277, 1550 à 1556). Le niveau d'entrée de l'année
    k est début + k - 1 (`debut_programme`, `sortie_programme` posés à la construction, ecoles_v3b.programme) ; sans
    eux, ou si l'on entrerait à la sortie ou au-delà (3 cas le 18/11), la fiche dit que le document ne le précise pas.
    Levier `titres_cours_de_cursus` : la glose d'avant."""
    k = int(ANNEE[col][0])
    if debut is None or sortie is None or debut + k - 1 >= sortie:
        return f"{ANNEE[col]} année du programme (le document ne dit pas à quel niveau d'études elle correspond)"
    b = debut + k - 1
    return f"{ANNEE[col]} année du programme (entrée après {'le bac' if b == 0 else f'un bac+{b}'})"


def _titre_sab() -> bool:
    return _sab() == "titres_cours_de_cursus"


def porte(p: dict, entree: int | None = None, duree: int | None = None) -> str:
    lib, col, n = _lib(p), p.get("colonne"), p["nombre"]
    if col in ANNEE:
        if _titre_sab():
            voie = f"admission sur titres en {ANNEE[col]} année" + (
                " (entrée en cours de cursus par un concours de l'école)" if p.get("annexe") != 2 else "")
        else:
            voie = f"admission sur titres en {niveau(col, entree, duree)}"
        return f"{lib}, {voie} : {n} places" if lib else f"{voie} : {n} places"
    if col == "prepa":
        return f"après une prépa, {lib or 'voie principale'} : {n} places"
    if col == "ast":
        return f"{lib}, admission sur titres (année d'entrée non précisée) : {n} places"
    return f"{lib or 'voie principale'} : {n} places"


def titres(parts: list[dict], entree: int | None = None, duree: int | None = None) -> list[str]:
    """Admissions sur titres : la phrase une seule fois par groupe, puis les nombres par année (revue, Jarvis, 18/11 :
    messages sous 4 000 caractères). Annexes 3 à 5 : « (entrée en cours de cursus par un concours de l'école) » ;
    annexe 2 : la case nomme la banque, la phrase ne dit pas « de l'école »."""
    out = []
    an = (lambda c: f"{ANNEE[c]} année") if _titre_sab() else (lambda c: niveau(c, entree, duree))  # noqa: E731
    propre = ("admission sur titres (entrée en cours de cursus par un concours de l'école) : " if _titre_sab()
              else "admission sur titres (concours propre de l'école) : ")
    for groupe, tete in ((lambda p: p.get("annexe") != 2, propre),
                         (lambda p: p.get("annexe") == 2, "admission sur titres : ")):
        cp = [p for p in parts if p.get("colonne") in ANNEE and groupe(p)]
        if cp and tete == propre:
            # Le nombre d'abord, la précision de l'école entre parenthèses : « Internationaux, 75, 50 » se lisait comme
            # si « Internationaux » valait pour toute la suite (revue 3).
            out.append(tete + ", ".join(f"{p['nombre']}{' places' if k == 0 else ''} en {an(p['colonne'])}"
                                        + (f" ({_lib(p)})" if _lib(p) else "") for k, p in enumerate(cp)))
        elif cp:
            out.append(tete + " ; ".join(f"{_lib(p) or 'sans nom'} : {p['nombre']} places en {an(p['colonne'])}"
                                         for p in cp))
    return out + [porte(p, entree, duree) for p in parts if p.get("colonne") not in ANNEE]


def _bloc_total(tot: dict, parts: list[dict], ecrit: bool, entree=None, duree=None) -> str:
    campus = [p for p in parts if p.get("campus")]
    if not ecrit and campus:
        # ISC Paris (ligne 162, décidée) : places du concours pour les campus, dont celles de ce campus (Jarvis, 18/11).
        return (f"{_lib(tot) or 'voie principale'} : {tot['nombre']} places pour les deux campus, dont "
                + ", ".join(f"{p['nombre']} à {p['campus']}" for p in campus))
    if ecrit:
        return (f"{tot['nombre']} places en tout, toutes voies confondues ({_lib(tot)}), dont " +
                " ; ".join(titres(parts, entree, duree)))
    if _sab() == "egalite_additionnee":
        return "; ".join([porte(tot, entree, duree)] + [porte(p, entree, duree) for p in parts])
    # Une seule partie (S-21, Kedge : 530 et 530) : « leur somme » ne se dit pas d'un seul nombre.
    meme = "le même nombre" if len(parts) == 1 else f"leur somme fait aussi {tot['nombre']}"
    return (f"{porte(tot, entree, duree)} ; " + " ; ".join(titres(parts, entree, duree))
            + f" ({NON_ADDITIONNE} ; {meme})")


def ligne_places(places: list[dict], max_voies: int | None = None, entree: int | None = None,
                 duree: int | None = None, parcoursup: bool = False) -> str | None:
    """`entree`, `duree` : début et sortie du programme ; lus par défaut dans les entrées (`debut_programme`,
    `sortie_programme`). `parcoursup` : la fiche porte aussi des places Parcoursup (A)."""
    if entree is None and places:
        entree, duree = places[0].get("debut_programme"), places[0].get("sortie_programme")
    if not places:
        return None
    if any(p.get("incoherent") for p in places):
        return next(p["texte"] for p in places if p.get("incoherent"))
    morceaux = []
    tot = [p for p in places if p.get("role") in ("total", "egalite")]
    for t in tot:
        ecrit = t["role"] == "total"
        parts = [p for p in places if p.get("role") == ("partie" if ecrit else "egalite_partie")]
        morceaux.append(_bloc_total(t, parts, ecrit, entree, duree))
    autres = [p for p in places if not p.get("role") and not p.get("non_communique")]
    if max_voies is not None and len(autres) > max_voies:
        # Revue (Jarvis, 18/11) : les plus grosses voies, la liste complète reste dans la fiche.
        reste = len(autres) - max_voies
        garde = sorted(autres, key=lambda p: -p["nombre"])[:max_voies]
        autres = [p for p in autres if p in garde]
        principales = [p for p in autres if p.get("colonne") not in ANNEE]
        morceaux += [porte(p, entree, duree) for p in principales] + titres(
            [p for p in autres if p not in principales], entree, duree)
        morceaux.append(f"et {reste} autre{'s' if reste > 1 else ''} voie{'s' if reste > 1 else ''}")
    else:
        principales = [p for p in autres if p.get("colonne") not in ANNEE]
        morceaux += [porte(p, entree, duree) for p in principales] + titres(
            [p for p in autres if p not in principales], entree, duree)
    nc = [ANNEE.get(p["colonne"], "") for p in places if p.get("non_communique")]
    if nc:
        morceaux.append("l'école ne communique pas les places en " + " et ".join(f"{x} année" for x in nc if x))
    texte = "Places offertes en 2026 (ministère) : " + " ; ".join(morceaux) + "."
    if any(p.get("toute_ecole") for p in places) and _sab() != "places_portee_tue_rendu":
        texte += " " + (TOUTE_ECOLE_AUTRES if any(p.get("campus") for p in places) else TOUTE_ECOLE)
    if parcoursup and _sab() != "places_parcoursup_confondues":
        texte += " " + PAS_PARCOURSUP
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


def parts_devenir(dev: dict) -> tuple[int, list[int]]:
    """(diplômés suivis, trois parts entières qui font 100). Fusion du 19/11 avec la relecture d'affichage de Claudette 1
    (point 2, `phrase_trois_parts` de src/v2/outils.py) : même méthode du plus grand reste que les fiches publiques ; mesure
    du 19/11 sur la base candidate 79210ffe1ff4, l'arrondi de chaque part faisait 99 ou 101 sur 39 fiches d'école sur 186.
    Les parts relues sont au dixième (geler.py) : leur reste à 100 est la part « autre ». Levier `devenir_arrondi_par_part`
    : l'arrondi d'avant."""
    from src.v2.outils import trois_parts
    if _sab() == "devenir_arrondi_par_part":
        return int(dev["diplomes"]), [round(dev["part_emploi_sal_fr"]), round(dev["part_poursuite"]),
                                      round(dev["part_autre"])]
    return int(dev["diplomes"]), trois_parts(float(dev["part_emploi_sal_fr"]), float(dev["part_poursuite"]), 100.0)


def ligne_devenir(dev: dict | None) -> str | None:
    if not dev:
        return None          # aucune ligne relue, ou moins de 20 diplômés : rien n'est dit (conception, section 6)
    from src.v2.outils import phrase_trois_parts
    suivis, parts = parts_devenir(dev)
    promo = ", ".join(dev.get("promo") or [])
    # Mêmes mots que les fiches publiques (phrase_trois_parts), la portée de l'école entre parenthèses.
    t = phrase_trois_parts(suivis, parts, f" (InserSup, promotion {promo}"
                           + (f" ; {dev['mention']}" if dev.get("mention") else "") + ")")
    if _sab() == "emploi_sans_moitie":
        t = t.replace(". " + MOITIE[:-1], "")
    t += "."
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
