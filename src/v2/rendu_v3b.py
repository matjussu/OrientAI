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
# Contre-relecture du 19/11 (26 sorties) : la ligne « Places » de Parcoursup est toujours PLUS BAS sur la fiche, et
# « non disponible » dans 6 ; la phrase ne dit plus où elle est et ne sort que si cette ligne porte un nombre
# (`parcoursup` de ligne_places, posé par ecoles.lignes_ecole).
PAS_PARCOURSUP = ("Ce ne sont pas les places Parcoursup de cette formation dans cette ville (ligne « Places » de la "
                  "fiche).")
NON_ADDITIONNE = "le document ne dit pas si elles s'ajoutent à la voie principale"


def _sab() -> str | None:
    return os.environ.get("ORIENTIA_SABOTAGE_V2")


GABARIT_VIDE = re.compile(r"^Formation (d'ingénieur )?Bac \+ ?\d$")


def intitule_lisible(form: dict) -> str:
    """B572 (ordre 2026-11-24-0720) : l'intitulé Parcoursup « Formation Bac + 3 » ou « Formation d'ingénieur Bac + 5 »
    ne dit ni le type ni l'école ; le titre de `lire_fiche` prend alors le libellé du type, qui porte la même durée
    (« Bachelor d'une école d'ingénieurs, recrutement post-bac (bac + 3) »). Contre-relecture du 19/11, N-04 (ISEN
    Toulon, psup:30821). Mesure du 24/11 sur la base servie : 52 fiches au gabarit vide (27 bachelors, 25 cycles
    d'ingénieur), toutes avec un libellé de type à la même durée ; un intitulé plus précis n'est jamais remplacé.
    Contre-relecture du banc ciblé (24/11, FJ-04) : la même règle vaut pour le nom de carte (`designation.nom_carte`, qui
    remplace les [[id]] de la réponse) et pour le nom affiché du site (`src/api/forme.nom_affiche`) ; sans elle, la
    réponse écrivait « Formation Bac + 3 et Formation Bac + 3 ». Levier `intitule_gabarit_vide`."""
    intitule = form.get("intitule") or ""
    lib = form.get("type_libelle")
    if lib and GABARIT_VIDE.match(intitule) and _sab() != "intitule_gabarit_vide":
        # Relecture R2 du 24/11 : « recrutement post-bac (bac + 3) » se lisait « on entre à bac+3 ». Le titre seul est
        # reformulé ; le libellé du type reste tel quel ailleurs (base, trame du site, 976 fiches), à reprendre au train.
        return re.sub(r"recrutement post-bac \(bac \+ (\d)\)", r"entrée après le bac, diplôme de niveau bac + \1", lib)
    return intitule


# B571 (ordre 2026-11-24-0720, contrat de la fiche d'école version 3) : la phrase que la collecte écrit pour un verdict
# relu `autre_ecole` (`src/collect/ecoles_v3b.py`, gabarit unique) ; 8 fiches sur la base 6c6761484548, toutes de cette
# forme (tests/test_fiches_justes.py, test sur la base). Lue ici pour le titre de Claire et pour le bloc du site.
DELIVRE = re.compile(r"^Le diplôme est délivré par (.+?) ; la formation a lieu à (.+)\.$")


def article_minuscule(nom: str) -> str:
    """« L'École de design » devient « l'École de design » au milieu d'une phrase."""
    return re.sub(r"^(L'|Le |La |Les )", lambda m: m.group(1).lower(), nom.strip())


def delivreur(texte: str | None) -> tuple[str, str] | None:
    """(école qui délivre le diplôme, lieu de la formation), ou None si la phrase n'est pas celle du gabarit."""
    m = DELIVRE.match(texte or "")
    return (article_minuscule(m.group(1)), m.group(2).strip()) if m else None


def euros(n) -> str:
    return f"{int(round(n)):,}".replace(",", " ")


# A2 de la vérification bornée du 19/11, relu sur l'image du document (page 6, Montpellier Business School) : la case
# « sur titres en 1re année » empile trois voies pour un seul nombre (45). Mesure du même jour : c'est la seule case de la
# base à empiler des voies ; une découpe par motif coupait à tort « Bac+1 International ». Clé : le libellé lu.
LIBELLES_RELUS = {
    "Ecricome Tremplin Bac+2 Profils scientifiques Concours MBS Bac+2":
        "Ecricome Tremplin Bac+2, Profils scientifiques et Concours MBS Bac+2 (une seule case du document pour ces "
        "trois voies)",
}


def _lib(p: dict) -> str:
    lu = re.sub(r"\s+", " ", p.get("libelle") or "").replace("Bac+ ", "Bac+").strip(" :")
    return LIBELLES_RELUS.get(lu, lu)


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
    # Chaque case porte le début et la sortie de SON programme (une fiche peut porter plusieurs lignes du document :
    # 22 fiches sur 346, dont 7 à programmes de débuts différents, mesure du 19/11) ; `entree`, `duree` en repli.
    entree, duree = p.get("debut_programme", entree), p.get("sortie_programme", duree)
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


def est_banque(p: dict) -> bool:
    """La case nomme un concours commun de l'annexe 1 (motifs de COMMUNS)."""
    return any(re.search(motif, _lib(p)) for motif, _ in COMMUNS)


def titres(parts: list[dict], entree: int | None = None, duree: int | None = None) -> list[str]:
    """Admissions sur titres : la phrase une seule fois par groupe, puis les nombres par année (revue, Jarvis, 18/11 :
    messages sous 4 000 caractères). Annexes 3 à 5 : « (entrée en cours de cursus par un concours de l'école) » ;
    annexe 2 : la case nomme la banque, la phrase ne dit pas « de l'école »."""
    out = []
    an = ((lambda p: f"{ANNEE[p['colonne']]} année") if _titre_sab() else       # noqa: E731
          (lambda p: niveau(p["colonne"], p.get("debut_programme", entree), p.get("sortie_programme", duree))))
    # Contre-relecture du 19/11 (F-15, décision de Jarvis) : une case des colonnes « sur titres » qui nomme un concours
    # commun de l'annexe 1 (Sésame, ACCÈS, Passerelle, Ecricome Tremplin...) se rend par son nom seul, jamais sous
    # « admission sur titres » ni « concours propre de l'école » : la glose de la colonne ne contredit pas la case.
    # Mesure du 19/11 sur bf5d8e0da77a : 41 cases sur 22 fiches, plus la case « Concours SESAME » d'emlyon (psup:26203).
    # Levier `titres_banque_propre` : la forme d'avant.
    banques = [p for p in parts if p.get("colonne") in ANNEE and est_banque(p) and _sab() != "titres_banque_propre"]
    out += [f"{_lib(p)} : {p['nombre']} places en {an(p)}" for p in banques]
    parts = [p for p in parts if p not in banques]
    propre = ("admission sur titres (entrée en cours de cursus par un concours de l'école) : " if _titre_sab()
              else "admission sur titres (concours propre de l'école) : ")
    for groupe, tete in ((lambda p: p.get("annexe") != 2, propre),
                         (lambda p: p.get("annexe") == 2, "admission sur titres : ")):
        cp = [p for p in parts if p.get("colonne") in ANNEE and groupe(p)]
        if cp and tete == propre:
            # Le nombre d'abord, la précision de l'école entre parenthèses : « Internationaux, 75, 50 » se lisait comme
            # si « Internationaux » valait pour toute la suite (revue 3).
            out.append(tete + ", ".join(f"{p['nombre']}{' places' if k == 0 else ''} en {an(p)}"
                                        + (f" ({_lib(p)})" if _lib(p) else "") for k, p in enumerate(cp)))
        elif cp:
            out.append(tete + " ; ".join(f"{_lib(p) or 'sans nom'} : {p['nombre']} places en {an(p)}"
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
    # Contre-relecture du 19/11 (S-21, F-21) : « le même nombre » seul ne se comprenait pas ; on dit quelles cases.
    meme = (f"les deux cases du document portent le même nombre, {tot['nombre']}" if len(parts) == 1
            else f"leur somme fait aussi {tot['nombre']}")
    return (f"{porte(tot, entree, duree)} ; " + " ; ".join(titres(parts, entree, duree))
            + f" ({NON_ADDITIONNE} ; {meme})")


PORTE_BAC = {"L1": 0, "L2": 1, "L3": 2, "M1": 3, "M2": 4}
# Phrase d'entrée de la fiche type (ecoles_v3b.ENTREE) : la porte d'une fiche Parcoursup enrichie, qui n'a pas de champ
# `ecole_porte` (mesure du 19/11 : 154 fiches le portent sur 379 fiches d'école).
_PORTE_ENTREE = (("après une prépa ou un bac+2", "L3"), ("après un bac+1", "L2"), ("après un bac+3", "M1"),
                 ("après un bac+4", "M2"), ("après le bac", "L1"))


def porte_de_la_fiche(porte: str | None, entree: str | None) -> str | None:
    """`ecole_porte` si la fiche le porte, sinon la porte lue dans sa phrase d'entrée (« On y entre après … »)."""
    if porte in PORTE_BAC:
        return porte
    debut = (entree or "").split(" pour ")[0]
    return next((p for motif, p in _PORTE_ENTREE if motif in debut), None)
# A1 de la vérification bornée du 19/11 : « ces places ne sont pas pour cette entrée » se lisait comme les places qu'on
# venait d'afficher ; les autres entrées se disent par leur niveau (décision de Jarvis).
AVANT_PORTE = "Ce programme a aussi d'autres entrées, plus tôt ({quoi}) : leurs places ne sont pas comptées ici."
AUTRE_PROGRAMME = ("L'école a aussi un autre programme, qui commence à un autre niveau ({quoi}) : ses places ne sont "
                   "pas comptées ici.")
AUCUNE_PORTE = ("Le document des places ne donne aucune place pour cette entrée ({niveau}) ; ses places sont celles "
                "d'autres entrées du même programme.")


def _niveau_place(p: dict, debut: int) -> int | None:
    """Niveau d'entrée (bac+N) d'une case : début du programme pour la voie principale et la prépa, début + k - 1 pour
    la k-ième année ; None pour une admission sur titres sans année."""
    col = p.get("colonne")
    if col in ANNEE:
        return debut + int(ANNEE[col][0]) - 1
    return None if col == "ast" else debut


def _quoi(p: dict, debut: int = 0) -> str:
    """Le niveau d'entrée d'une case, en mots (A1) : « après une prépa », « après le bac », « après un bac+2 »."""
    if p.get("colonne") == "prepa":
        return "après une prépa"
    n = _niveau_place(p, p.get("debut_programme", debut))
    return "niveau non précisé" if n is None else "après le bac" if n == 0 else f"après un bac+{n}"


def places_de_la_porte(places: list[dict], porte: str | None) -> tuple[list[dict], str | None]:
    """Contre-relecture du 19/11 (N-07, N-08 ; décision de Jarvis) : une ligne du document porte le programme ENTIER
    (`debut_programme`), une fiche V3b est UNE porte (`ecole_porte`). Quand les deux ne commencent pas au même niveau, la
    fiche ne garde que les places de sa porte et des années suivantes, et le dit ; sans case à son niveau, elle dit que
    le document n'en donne aucune. Mesure du 19/11 sur 4e7f5b8c6378, chaque case lue avec le début de SON programme : 21
    fiches sur 346 à places ; 6 gardent la ligne de leur programme et écartent celle d'un autre, 1 n'a aucune case à
    son niveau (Léonard de Vinci, entrée à bac+4). Un premier calcul, sur le début de la première case seulement, en
    comptait 7 sans case : les 6 fiches Parcoursup post-bac portent aussi la ligne d'un programme post-bac. Levier `places_toutes_portes` : toutes les cases, comme avant. Rend (cases gardées, phrase)."""
    if not places or porte not in PORTE_BAC or _sab() == "places_toutes_portes":
        return places, None
    e = PORTE_BAC[porte]
    debuts = {p.get("debut_programme") for p in places} - {None}
    if not debuts or debuts == {e}:
        return places, None
    niv = lambda p: _niveau_place(p, p.get("debut_programme", min(debuts)))       # noqa: E731
    if e in debuts:
        # Une ligne du document commence à la porte de la fiche (6 fiches Parcoursup post-bac et EM Normandie portent
        # aussi la ligne d'un programme commencé à bac+2, mesure du 19/11) : c'est le programme de la fiche, gardé
        # entier ; les lignes des autres programmes sont écartées et dites.
        gardees = [p for p in places if p.get("debut_programme") == e]
        autres = [p for p in places if p.get("debut_programme") != e and p.get("role") not in ("total", "egalite")]
        quoi = sorted({_quoi(p, min(debuts)) for p in autres}, key=lambda q: (q != "après une prépa", q))
        return gardees, (AUTRE_PROGRAMME.format(quoi=" ; ".join(quoi)) if quoi else None)
    a_sa_porte = [p for p in places if p.get("role") not in ("total", "egalite") and niv(p) == e]
    if not a_sa_porte:
        return [], AUCUNE_PORTE.format(niveau="après le bac" if e == 0 else f"après un bac+{e}")
    gardees = [p for p in places if p.get("role") not in ("total", "egalite") and (niv(p) or -1) >= e]
    for p in gardees:                                   # sans tête de total ou d'égalité, une partie se lit seule
        if p.get("role") in ("partie", "egalite_partie"):
            p.pop("role")
    avant = sorted({_quoi(p, min(debuts)) for p in places if p.get("role") not in ("total", "egalite") and p not in gardees},
                   key=lambda q: (q != "après une prépa", q))
    return gardees, (AVANT_PORTE.format(quoi=" ; ".join(avant)) if avant else None)


def ligne_places(places: list[dict], max_voies: int | None = None, entree: int | None = None,
                 duree: int | None = None, parcoursup: bool = False, porte_fiche: str | None = None) -> str | None:
    """`entree`, `duree` : début et sortie du programme ; lus par défaut dans les entrées (`debut_programme`,
    `sortie_programme`). `parcoursup` : la fiche porte aussi des places Parcoursup (A). `porte_fiche` : la porte de la fiche
    (`ecole_porte`), voir places_de_la_porte."""
    if entree is None and places:
        entree, duree = places[0].get("debut_programme"), places[0].get("sortie_programme")
    places = [dict(p) for p in places]                  # places_de_la_porte retire des rôles : jamais sur l'entrée
    places, phrase_porte = places_de_la_porte(places, porte_fiche)
    if not places:
        return ("Places offertes en 2026 (ministère) : " + phrase_porte) if phrase_porte else None
    if any(p.get("incoherent") for p in places):
        return next(p["texte"] for p in places if p.get("incoherent"))
    if _sab() == "ligne_par_page":                     # B765 : l'ancien compte, une ligne par (page, n)
        lignes_doc = [(n, [pg]) for pg, n in sorted({(p.get("page") or 0, p["n"]) for p in places})]
    else:
        # B765 (ordre 2026-11-30-2035) : une ligne du document est un `n`, qu'elle tienne sur une page ou deux. Compter par
        # (page, n) faisait de la ligne 7 de Clermont School of Business (pages 3 et 4, base 9956b97769a3) « 2 lignes »,
        # chacune rendue avec toutes les places : les mêmes places dites deux fois. Mesure du 30/11 sur la base : 1 fiche
        # sur 346 à places 2026 a un `n` sur deux pages (univ:ef185526a77). Levier `ligne_par_page`.
        pages: dict = {}
        for p in places:
            pages.setdefault(p["n"], set()).add(p.get("page") or 0)
        lignes_doc = sorted(((n, sorted(pg)) for n, pg in pages.items()), key=lambda x: (x[1][0], x[0]))
    if len(lignes_doc) > 1 and _sab() != "lignes_confondues":
        # A3 de la vérification bornée du 19/11 (T-07, T-09), relu sur l'image : le document donne le même programme sur
        # deux lignes (SKEMA et Centrale Lille ITEEM, pages 38 et 51 : 65 et 64 ; EGC Nouvelle-Calédonie, pages 13 et 18 :
        # « entrée décalée » 40 et 25) ; rendues ensemble, « Concours propre : 65 places ; Concours propre : 64 places »
        # ne disait rien de ce qui les distingue. Chaque ligne est dite par sa page. Levier `lignes_confondues`.
        def _ou(pg: list) -> str:
            return f"de la page {pg[0]}" if len(pg) == 1 else (
                "des pages " + ", ".join(str(x) for x in pg[:-1]) + f" et {pg[-1]}")
        corps = " ".join(f"Ligne {_ou(pg)} : " + " ; ".join(_morceaux([p for p in places if p["n"] == n], max_voies,
                                                                      entree, duree)) + "."
                         for n, pg in lignes_doc)
        texte = (f"Places offertes en 2026 (ministère), le document donnant ce programme sur {len(lignes_doc)} lignes "
                 f"sans dire en quoi elles diffèrent : " + corps)
    else:
        texte = "Places offertes en 2026 (ministère) : " + " ; ".join(_morceaux(places, max_voies, entree, duree)) + "."
    return _fin_places(texte, places, phrase_porte, parcoursup)


def _morceaux(places: list[dict], max_voies, entree, duree) -> list[str]:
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
    return morceaux


def _fin_places(texte: str, places: list[dict], phrase_porte: str | None, parcoursup: bool) -> str:
    if phrase_porte:
        texte += " " + phrase_porte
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
