"""Lot prépas (ordre 2026-10-09-1335 ; décisions de Matteo 11993, 11998, 12001 ; D12 de Jarvis) : la chaîne d'une
prépa, servie par `suites` et par le refus de `metiers` sur une prépa, produite ici par UNE seule fonction (`chaine`).

Chaîne : voie de 1re année -> 2e année (arrêté de 1995 ; page du ministère pour la TB), étoilée ou non et sur place ou
non (MESR) -> 3e année possible (ministère) -> banques de concours de la 2e année, leurs écoles et leurs places (SCEI,
statistiques du millésime de `prepas_scei_<millésime>.json`) -> distribution observée des intégrés (SCEI : dispersion
d'abord, trois bornes). Lot A après prépa (ordre 2026-11-21-1235) : les 8 voies scientifiques de 1re année, et les voies
de commerce ECG et ECT câblées aux places 2026 de la couche 1 (`_chaine_commerce`). Une prépa ne mène jamais à un métier ici, et aucune
école n'est dite « destination » : « la MP prépare aux concours de [banque], qui recrutent pour [écoles] ».

Les données viennent de `src/v2/prepas_chaine.json`, `prepas_scei_2025.json` et `cs_acces.json`, construites par
`python -m src.collect.prepas src/v2`. Elles sont posées à plat dans `src/v2` : `src_v2_sha` ne hache que ce niveau
(un sous-dossier lui échapperait), et l'image les copie avec `src/`. SCEI vit seul dans `prepas_scei_2025.json` : sans ce fichier,
la chaîne s'arrête aux banques de la filière du ministère et ne porte aucune donnée SCEI (retrait d'un seul geste si
SCEI refuse sa réutilisation, K-outil-4).
"""
from __future__ import annotations

import json
from collections import Counter
import re
import unicodedata
from pathlib import Path

from src.v2.metiers import ident


def sabotage() -> str | None:
    from src.v2.verificateur import _sabotage as sabotage_v2   # registre unique des leviers de la v2
    return sabotage_v2()

DOSSIER = Path(__file__).parent
CHAINE = json.loads((DOSSIER / "prepas_chaine.json").read_text(encoding="utf-8"))
_SCEI_FICHIER = DOSSIER / "prepas_scei_2026.json"   # lot A : un seul millésime pour les 9 2e années (arbitrage 1 de Jarvis)


def charger_scei(chemin: Path) -> dict | None:
    """Les données SCEI, ou None si le fichier est absent (retrait de SCEI : un seul geste, K-outil-4)."""
    return json.loads(chemin.read_text(encoding="utf-8")) if chemin.exists() else None


SCEI = charger_scei(_SCEI_FICHIER)
MILLESIME = (SCEI or {}).get("source", {}).get("millesime")
CS_ACCES = json.loads((DOSSIER / "cs_acces.json").read_text(encoding="utf-8"))

PHRASE_PREPA = ("Une classe préparatoire ne délivre pas de diplôme et ne mène pas directement à un métier : elle "
                "conduit en 2e année, puis aux concours des écoles.")
# Lot A : le millésime de SCEI est lu dans le fichier servi, jamais tapé (arbitrage 1 de Jarvis, 21/11 : « l'an passé
# (2025) » serait faux aux vœux du 18/01/2027).
LIBELLE_A_REPRENDRE = (f"Libellé à reprendre : « la [2e année] prépare aux concours du regroupement [nom] de SCEI, qui recrutent pour "
                       f"[écoles] (SCEI, statistiques {MILLESIME}) » ; pour des places : « [n] places offertes à la session "
                       f"{MILLESIME} aux candidats de [2e année] (SCEI) » ; pour des places « partagées » : « [n] places "
                       "communes à plusieurs 2e années, dont SCEI ne donne pas la part de [2e année] ». Jamais « mène à » "
                       "une école, jamais une chance, jamais un taux d'intégration, jamais des places additionnées d'un "
                       "regroupement à l'autre, jamais un regroupement de SCEI pris pour une école, jamais une école "
                       "rattachée à un regroupement dont le détail n'a pas été lu (suites avec « concours »).")
BORNES = (f"à la session {MILLESIME}, au niveau national, tous lycées confondus, parmi ceux qui ont intégré via SCEI")
HORS_LOT = ("La chaîne de cette voie n'est pas encore relue dans ma base (sont relues : MPSI et MP2I, et les CUPGE "
            "par leur fiche).")
# M10d (relecture de la prod) : la phrase d'avant était du jargon de relecture (« relue dans ma base ») ; celle-ci est
# écrite pour l'élève. Les voies bio et techno (BCPST, TB, TPC : 68 fiches) n'ont aucune 2e année MP, MPI ou PSI : les
# classes étoilées « (MP*, MPI*, PSI*…) » ne leur sont plus servies (mesure du 17/11, relecture-prod/M10.md). Levier
# `prepa_generique_partout` : la phrase et les classes étoilées d'avant.
VOIES_CHAINE = tuple(CHAINE["arrete"]["voies"])        # lot A : les voies scientifiques dont la chaîne est servie
VOIES_COMMERCE = ("ECG", "ECT")


def couvertes(commerce: bool = True) -> str:
    """Les voies dont la chaîne est servie, tirées des données (B6xx du lot A : la phrase disait « MPSI et MP2I » en dur et
    serait devenue fausse le jour du merge). Levier `prepa_hors_lot_liste_figee` : la liste d'avant."""
    if sabotage() == "prepa_hors_lot_liste_figee":
        return "MPSI et MP2I"
    v = list(VOIES_CHAINE) + (list(VOIES_COMMERCE) if commerce else [])
    return ", ".join(v[:-1]) + " et " + v[-1]


def hors_lot_eleve(commerce: bool = True) -> str:
    return ("Je n'ai pas encore le détail de la suite de cette voie (2e année et concours qui lui sont propres) ; je l'ai "
            f"pour {couvertes(commerce)}, et pour les CUPGE par leur fiche.")


HORS_LOT_ELEVE = hors_lot_eleve()
# Lot A : une voie n'a pas de classes étoilées si aucune de ses 2e années n'est étoilée dans un lycée du MESR (mesure du
# 21/11 sur prepas_chaine.json : PSI* 123, MP* 73, PC* 59, MPI* 55, PT* 19, aucune TSI*, TPC*, BCPST*, TB*). Avant, la
# liste était tapée (BCPST, TB, TPC) et la TSI recevait les classes étoilées.
_ETOILEES = {c.rstrip("*") for x in CHAINE["lycees"]["fiches"].values() for c in (x["sur_place"] or []) if c.endswith("*")}
VOIES_SANS_ETOILE = frozenset(v for v, x in CHAINE["arrete"]["voies"].items()
                              if not set(x["deuxiemes_annees"]) & _ETOILEES)
# Un CUPGE est un parcours de licence d'université : la phrase des CPGE (« ne délivre pas de diplôme ») n'y est pas établie.
PHRASE_CUPGE = ("Un CUPGE est un parcours d'université qui prépare aux grandes écoles ; ce qu'il prépare dépend de "
                "l'université, et aucun métier n'est relié à ce parcours dans ma base.")
ECOLES_MAX = 150   # lot A (R4 C3) : la plus grande banque a 115 lignes ; au-delà, la liste dit où lire la suite


def _norme(texte: str) -> str:
    # lot A : l'apostrophe typographique compte comme la droite (« Ingeni’Up » de SCEI demandé « Ingeni'Up »)
    s = unicodedata.normalize("NFKD", (texte or "").replace("’", "'").lower()).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9*]+", " ", s)).strip()


_VOIES = {"MP2I": re.compile(r"\bmp2i\b|mathematiques physique ingenierie (et )?informatique"),
          "MPSI": re.compile(r"\bmpsi\b|mathematiques? physique (et )?sciences de l ingenieur"),
          # lot A : sigles et noms de l'arrêté de 1995 (copie du corpus, l. 59, 61, 165, 181, 213)
          "PCSI": re.compile(r"\bpcsi\b|physique chimie (et )?sciences de l ingenieur"),
          "PTSI": re.compile(r"\bptsi\b|physique technologie (et )?sciences de l ingenieur"),
          "TSI": re.compile(r"\btsi\b|technologie (et )?sciences industrielles"),
          "BCPST": re.compile(r"\bbcpst\b|biologie chimie physique (et )?sciences de la terre"),
          "TPC": re.compile(r"\btpc\b|technologie physique (et )?chimie"),
          "TB": re.compile(r"\btb\b|technologie (et )?biologie")}
# « TB » est aussi la mention très bien (« mention TB », « bac TB ») : son sigle ne se lit qu'à côté d'un mot de prépa,
# ou demandé seul (même règle que D1 et D2, cf. `_CONTEXTE_D`). Son nom complet suffit.
_NOM_SEUL = {"TB": re.compile(r"technologie (et )?biologie")}
_CUPGE = re.compile(r"\bcupge\b|cycle universitaire (de )?prepara|classe preparatoire universitaire|prepa (a la fac|"
                    r"universitaire|integree)")
# Lot 1 éco-gestion (ordre 2026-10-22-1450, B118) : les voies de la classe préparatoire économique et commerciale, telles
# que Parcoursup les écrit (filières « ECG - ... », « ECT - ... », « ENS Rennes D1 », « ENS Cachan D2 », mesure du 22/10
# sur parcoursup_2025.csv). Mesure du test d'accès du 22/10 (base de prod) : « prépa ECG » était lu comme toutes les
# prépas et rendait 508 prépas scientifiques ; une fiche ECG recevait la chaîne des voies scientifiques (classes étoilées,
# banques X-ENS, Mines-Ponts...). D1 et D2 ne se lisent qu'à côté d'un mot de prépa ou de l'ENS : seuls, ce sont deux
# lettres sans contexte, sauf demandées seules (« D2 », la mention entière).
_VOIES_ECO = {"ECG": re.compile(r"\becg\b|economique et commerciale (voie )?generale"),
              "ECT": re.compile(r"\bect\b|economique et commerciale (voie )?technologique"),
              "D1": re.compile(r"\bd1\b"), "D2": re.compile(r"\bd2\b")}
_CONTEXTE_D = re.compile(r"\b(ens|cpge|prepas?|classes? preparatoires?)\b")
# Une prépa éco nommée sans sa voie : « prépa éco », « prépa école de commerce », « prépa HEC ».
_PREPA_ECO = re.compile(r"\b(prepas?|cpge|classes? preparatoires?)\b.*\b(eco|economiques?|commerce|commerciales?|hec|"
                        r"ecoles? de commerce|business)\b")
VOIES_ECO = ("ECG", "ECT", "D1", "D2", "ECO")
# B212 (train P1) : une voie littéraire nommée sans fiche. Mesure du test d'accès L3 (27/10, base L3) : « prépa B/L »
# était lu comme une prépa sans voie et recevait les classes étoilées et les banques scientifiques ; « hypokhâgne »
# était refusé. Noms des voies : filières Parcoursup de la base L3 (Lettres, B/L - Lettres et sciences sociales, Option
# lettres et sciences humaines (St Cyr), Ecole nationale des Chartes) et leurs noms d'usage ; « A/L » et « B/L » (deux
# lettres une fois normalisés) ne se lisent qu'à côté d'un mot de prépa, comme D1 et D2.
_VOIES_LITT = re.compile(r"\b(hypo ?)?khagnes?\b|\bprepas? (litteraires?|lettres)\b|classes? preparatoires? litteraires?")
_LITT_EN_CONTEXTE = re.compile(r"\b[ab] l\b|\bchartes\b|lettres et sciences (sociales|humaines)")
HORS_LOT_ECO = ("La suite de cette voie (2e année, concours des écoles de commerce, banques BCE et Ecricome, écoles) "
                "n'est pas encore relue dans ma base : sont relues les voies MPSI et MP2I, et les CUPGE par leur fiche.")
# R7 et R9 (contre-relecture de la PR A, 18/11) : la phrase éco était servie aux prépas ENS Rennes D1 et ENS Cachan D2,
# qui ne préparent pas d'abord les concours des écoles de commerce (G8 N2, psup:4289), et disait « ma base ». ECG, ECT et
# une voie éco non précisée gardent la parenthèse des écoles de commerce ; D1 et D2 n'en reçoivent aucune. Levier
# `prepa_eco_phrase_avant` : la phrase d'avant pour toutes.
# Lot A : la phrase éco des voies ECG, ECT et éco non précisée n'est plus servie qu'en l'absence de la couche 1
# (`_chaine_eco`) ; elle et celle de D1, D2 nomment les voies couvertes par `couvertes()`, jamais une liste tapée.


# B212 (train P1, ordre 2026-10-27-1915) : la chaîne générique d'une fiche (classes étoilées, banques de la filière
# scientifique) ne vaut que pour une prépa entrée par une règle scientifique de la table A. Mesure du 27/10 sur la base L3
# (d85f7f1d4d0c, `SELECT filiere, domaine_regle FROM formation WHERE type = 'cpge'`) : M01 porte PCSI, MPSI, PTSI, BCPST,
# TSI, TB et TPC, I10 porte MP2I ; L01 à L03 les CPGE littéraires (Lettres, B/L, Saint-Cyr lettres, Chartes), E05 les
# voies éco. Test d'accès L3 (docs/couverture/l3/mesures/ACCES-l3.md) : psup:10024 (Lettres) et psup:11017 (B/L)
# recevaient MP*, PSI* et les banques X-ENS, Mines-Ponts. Une voie hors de ces règles et hors éco n'est pas relue.
REGLES_SCIENTIFIQUES = ("M01", "I10")


def voie_non_scientifique(fiche: dict | None) -> bool:
    """Une fiche de CPGE qui n'est ni d'une voie scientifique (règle M01 ou I10) ni d'une voie éco."""
    return (bool(fiche) and fiche.get("type") == "cpge" and fiche.get("domaine_regle") not in REGLES_SCIENTIFIQUES
            and not voie_eco_fiche(fiche))


def voie_eco_fiche(fiche: dict | None) -> str | None:
    """La voie éco d'une fiche de prépa, lue dans sa filière Parcoursup, ou None."""
    fil = (fiche or {}).get("filiere") or ""
    for voie, debut in (("ECG", "ECG"), ("ECT", "ECT"), ("D1", "ENS Rennes D1"), ("D2", "ENS Cachan D2")):
        if fil.startswith(debut):
            return voie
    return None
_CPGE = re.compile(r"\bcpge\b|\bclasses? prepa(ratoire)?s?\b|\bprepas?\b")
_DEUXIEME = re.compile(r"(?:^| )(mpi|mp|psi|pc|pt)( ?\*| etoile)?(?= |$)")   # lot A : PC et PT
_NIVEAUX = re.compile(r"\b(licence|master|bts|but|doctorat|deust|dut)\b")


def voie_demandee(texte: str | None) -> str | None:
    """« MPSI », « MP2I », « CUPGE », « CPGE » (une prépa sans voie dite), « 2e:MP » (une 2e année nommée), ou None.
    Une demande qui nomme un autre niveau (licence, master, BTS…) n'est pas une prépa."""
    n = _norme(texte)
    if not n or _NIVEAUX.search(n):
        return None
    for voie, motif in _VOIES.items():
        if voie not in ("MP2I", "MPSI") and sabotage() == "prepa_voies_lot_a_ignorees":
            continue
        if motif.search(n):
            nom = _NOM_SEUL.get(voie)
            if nom and not nom.search(n) and not (_CONTEXTE_D.search(n) or n == voie.lower()):
                continue
            return voie
    if _CUPGE.search(n):
        return "CUPGE"
    if sabotage() != "prepa_eco_ignoree":
        for voie, motif in _VOIES_ECO.items():
            if motif.search(n) and (voie not in ("D1", "D2") or _CONTEXTE_D.search(n) or n == voie.lower()):
                return voie
        if _PREPA_ECO.search(n):
            return "ECO"
    # Lot A (B552) : « B/L » ou « A/L » demandé seul est la voie littéraire (mesure du 18/11 : `suites` le lisait comme
    # une mention de licence et rendait une erreur) ; la règle du contexte reste pour ces lettres dans une phrase.
    if sabotage() != "prepa_litteraire_ignoree" and (
            _VOIES_LITT.search(n) or n in ("a l", "b l") or (_LITT_EN_CONTEXTE.search(n) and _CONTEXTE_D.search(n))):
        return "LITT"
    m = _DEUXIEME.search(n)
    if m and (len(n.split()) <= 3 or _CPGE.search(n)):
        return f"2e:{m.group(1).upper()}"
    if _CPGE.search(n):
        return "CPGE"
    return None


def est_prepa(fiche: dict | None) -> bool:
    return bool(fiche) and (fiche.get("type") in ("cpge", "cupge") or (fiche.get("intitule") or "").startswith("CUPGE - "))


def _source(cle) -> dict:
    """`cle` : une clé de `CHAINE["sources"]`, « scei » (la source du fichier SCEI servi), ou une source déjà formée
    (dict : la source des places 2026, lue dans la base par `_chaine_commerce`)."""
    s = cle if isinstance(cle, dict) else (SCEI or {}).get("source") if cle == "scei" else CHAINE["sources"][cle]
    return {"id": s["id"], "organisme": s["organisme"], "url": s["url"], "licence": s["licence"],
            "libelle": f"{s['organisme']} : « {s['libelle']} », {s['url']} (relevé le {s['releve']})"}


def _enr(cle: str, relation: str, source, texte: str, titre: str | None = None) -> dict:
    s = _source(source)
    return {"id": ident("p", cle), "relation": relation, "source": s, "url": s["url"], "titre": titre,
            "date_releve": None, "diplome": None, "diplomes": [], "metier": None, "niveau": None, "texte": texte,
            "liste_limitee": False, "voie_reliee": [], "valeurs": []}


def _banques(fil: str) -> list[dict]:
    return (SCEI or {}).get("filieres", {}).get(fil, {}).get("banques", [])


def _banques_demandees(concours: str, fil: str) -> list[dict]:
    """Les banques de la 2e année qui partagent le plus de mots avec le concours demandé, TOUTES celles à égalité (lot A :
    « Agro-Véto » en BCPST touche « CPGE BCPST AGRO » et « CPGE BCPST VÉTO » ; l'ancienne règle n'en gardait qu'une)."""
    def norme(t: str) -> str:   # même normalisation des deux côtés (avant, « ccinp » n'était réécrit que dans la demande)
        return _norme(t).replace("ccinp", "commun inp").replace("x ens", "polytechnique")
    n = norme(concours)
    exactes = [b for b in _banques(fil) if norme(b["banque"]) == n]
    if exactes:                 # un nom de banque exact l'emporte seul
        return exactes
    mots = set(n.split()) - {"concours", "banque", "commun", "de", "des", "la", "le"}
    scores = [(len(mots & set(norme(b["banque"]).split())), b) for b in _banques(fil)]
    meilleur = max((x for x, _ in scores), default=0)
    return [b for x, b in scores if x and x == meilleur]


def _places_ecole(x: dict, fil: str) -> str:
    """Les places d'une ligne d'école de SCEI, dites de ce qu'elles comptent ; rien si la ligne n'en a pas (jamais
    « 0 place », demande b de Jarvis du 21/11). Une ligne interfilière dit « places partagées » (constat R4 B2 : ses
    places ne sont pas offertes aux seuls candidats de la 2e année) ; levier `prepa_places_partagees_attribuees` : ses
    places dites comme celles de la 2e année."""
    if x.get("places"):
        return f" ({_places(x['places'])})"
    if x.get("places_communes"):
        if sabotage() == "prepa_places_partagees_attribuees":
            return f" ({_places(x['places_communes'])})"
        n = x["places_communes"]
        return f" ({_places(n)} partagée" + ("s" if n > 1 else "") + ")"
    return ""


def _places(n: int) -> str:
    return f"{_n(n)} place" + ("s" if n > 1 else "")


def _valeur_places(n: int, eid: str, cle: str, libelle: str, source_id: str) -> dict:
    return {"valeur": float(n), "unite": "places", "id": eid, "cle": cle, "source_id": source_id, "libelle": libelle}


def _def_places(fils: list[str], propres: bool, partagees: bool) -> str:
    """Ce que comptent les places, une fois par chaîne (mesure du 21/11 : répété par 2e année, cela allongeait une fiche
    MPSI de plusieurs milliers de caractères) ; chaque phrase n'est imprimée que si la chaîne montre de telles places
    (constat R4 N4 : la phrase des places propres au-dessus d'une liste toute partagée était fausse pour elle)."""
    qui = fils[0] if len(fils) == 1 else "la 2e année de chaque bloc (" + ", ".join(fils) + ")"
    t = []
    if propres:
        t.append(f"Places : offertes à la session {MILLESIME} aux candidats de {qui}, école par école (SCEI) ; jamais "
                 "additionnées d'un regroupement à l'autre, une école qui recrute par plusieurs concours y figure "
                 "plusieurs fois.")
    if partagees:
        t.append("Places « partagées » : communes à plusieurs 2e années, que SCEI ne répartit pas ; elles ne sont pas "
                 f"réservées aux candidats de {qui}, et SCEI n'en donne pas la part.")
    return " ".join(t)


def _hors_filiere(x: dict, fil: str) -> str:
    """R2 C2 et R4 N3 (21/11) : une ligne dont le libellé, ou le nom de son concours, énumère des 2e années sans celle de
    la page. On ne tranche pas à la place de la page : on le dit, avec ce que l'élève peut faire."""
    return (f" [libellé de SCEI sans la {fil} : ouverture à la {fil} non établie par la page, à vérifier auprès du "
            "concours]") if x.get("hors_filiere_libelle") else ""


def _groupes(b: dict) -> list[tuple[str | None, list[dict]]]:
    """Les lignes d'un regroupement de SCEI, rangées comme la page les porte : celles sans total de concours d'abord
    (concours None), puis celles sous chaque total, dans l'ordre de la page (constat R4 B3 et R2 C4/C5, 21/11)."""
    ordre: dict = {}
    for x in b["ecoles"]:
        ordre.setdefault(x.get("concours"), []).append(x)
    return sorted(ordre.items(), key=lambda kv: kv[0] is not None)


# Libellés de SCEI qui désignent une voie pour candidats étrangers (« étr. », « Etr. », « Etranger ») : mesure du 21/11,
# 2 regroupements dont le total compte de telles lignes (X-interENS en MP : 1 place ; en PC : 2).
_ETRANGER = re.compile(r"\b(?:étr|etr|étranger|etranger)\b", re.IGNORECASE)


def _mixte(b: dict) -> bool:
    """Un regroupement dont les lignes ne sont pas toutes sous un même total : son nom ne couvre qu'une partie de ses
    lignes, un total sous ce nom tromperait (« ENS », 99 places dont 70 aux ENS, constat R4 B3 du 21/11)."""
    conc = b.get("concours") or []
    return len(conc) >= 2 or (bool(conc) and b.get("ecoles_concours_propre", 0) > 0)


def _total_de(b: dict, nom: str, fil: str) -> str:
    c = next((x for x in b.get("concours") or [] if x["nom"] == nom), None)
    if not c:
        return ""
    if c.get("places"):
        return f" ({_places(c['places'])} pour la {fil})"
    if c.get("places_communes"):
        return f" ({_places(c['places_communes'])}, partagées)"
    return ""


def _bloc_scei(fil: str, enrs: dict, valeurs: list, concours: str | None, deja: dict | None = None) -> list[str]:
    """Un bloc par 2e année. `deja` (vue d'un regroupement) : les listes déjà rendues pour une 2e année précédente de la
    même chaîne ; une liste identique (mêmes lignes, mêmes places, même rangement) renvoie à la liste de la même réponse,
    au-dessus, au lieu d'être réimprimée (mesure du 21/11 : « MPSI, Concours POLYTECH », la liste interfilière de la PSI
    est celle de la MP). Levier `prepa_listes_repetees` : chaque liste réimprimée."""
    if SCEI is None:
        return []
    f = SCEI["filieres"][fil]
    m = MILLESIME
    sid = SCEI["source"]["id"]
    lignes = []
    banques = f["banques"]
    a_plat = sabotage() == "prepa_banque_sans_concours"
    if concours:
        demandees = _banques_demandees(concours, fil)
        if not demandees:
            return [f"- En {fil} : aucun regroupement de SCEI ne correspond à « {concours} » ; regroupements de cette 2e "
                    "année : " + ", ".join(x["banque"] for x in banques) + "."]
        marques = set()
        for b in demandees:
            e = _enr(f"scei{m}|{fil}|{b['banque']}", "ecoles_d_une_banque", "scei",
                     f"{fil}, {b['banque']} : " + " ; ".join(x["ecole"] + _places_ecole(x, fil) for x in b["ecoles"]))
            enrs[e["id"]] = e
            choix = b["ecoles"][:ECOLES_MAX]
            reste = len(b["ecoles"]) - len(choix)
            if any(x.get("places") for x in choix):
                marques.add("__PROPRES__")
            if any(x.get("places_communes") for x in choix):
                marques.add("__PARTAGEES__")
            groupes = [(None, choix)] if a_plat else _groupes({"ecoles": choix})

            def liste(xs):
                vus = Counter(x["ecole"] for x in xs)
                return " ; ".join(x["ecole"] + _places_ecole(x, fil) + _hors_filiere(x, fil)
                                  + (" [deux lignes de ce nom sur la page, que SCEI ne distingue pas]"
                                     if vus[x["ecole"]] > 1 else "") for x in xs) + "."
            if len(groupes) == 1:
                corps = liste(groupes[0][1])
            else:
                corps = " ".join(("Sans total de concours sur la page : " if c is None
                                  else f"Sous le total « {c} »{_total_de(b, c, fil)} : ") + liste(xs) for c, xs in groupes)
            cle_liste = (b["banque"], corps)
            if deja is not None and cle_liste in deja and sabotage() != "prepa_listes_repetees":
                lignes.append(f"- En {fil}, regroupement « {b['banque']} » : les mêmes {len(b['ecoles'])} voies "
                              f"d'école, avec les mêmes places, que la liste de la {deja[cle_liste]} ci-dessus [[{e['id']}]].")
                continue
            if deja is not None:
                deja[cle_liste] = fil
            lignes.append(f"- En {fil}, regroupement « {b['banque']} » de la page SCEI (titre d'un bloc de la page) : "
                          f"{len(b['ecoles'])} voies d'école (intitulés de SCEI, pas un classement ; "
                          + ("lignes sans total d'abord, puis chaque total, dans l'ordre de la page à l'intérieur de "
                             "chacun" if len(groupes) > 1 else "ordre de la page") + f") [[{e['id']}]] : " + corps
                          + (f" Et {reste} autres, non listées ici (page SCEI de la {fil}, "
                             f"https://www.scei-concours.fr/stat{m}/{fil.lower()}.html)." if reste else ""))
            valeurs += [_valeur_places(x["places"], e["id"], f"scei{m}.{fil}.places.{b['banque']}.{x['ecole']}",
                                       f"Places de {x['ecole']} en {fil}, {b['banque']} (SCEI {m})", sid)
                        for x in choix if x.get("places")]
            valeurs += [_valeur_places(x["places_communes"], e["id"],
                                       f"scei{m}.{fil}.places_communes.{b['banque']}.{x['ecole']}",
                                       f"Places partagées de {x['ecole']}, {b['banque']} (SCEI {m})", sid)
                        for x in choix if x.get("places_communes")]
            valeurs += [_valeur_places(c["places"], e["id"], f"scei{m}.{fil}.places_concours.{b['banque']}.{c['nom']}",
                                       f"Places du total {c['nom']} en {fil} (SCEI {m})", sid)
                        for c in b.get("concours") or [] if c.get("places")]
            if b.get("site"):
                lignes.append(f"  Site officiel du concours : {b['site']}")
        lignes += sorted(marques)
        return lignes

    def _resume(x):
        """Contrôle de Jarvis du 21/11 (R4 R1) : simple et régulier. Le nombre de voies d'école ; puis le total
        des places quand il couvre toutes les lignes, sinon une phrase d'élève qui dit que les places se donnent concours
        par concours et comment les obtenir ; la mention des places partagées partout où il y en a."""
        n_ec = len(x["ecoles"])
        # M1, C10 (ordre 2026-12-03-1124, écart 5 arbitré par Jarvis le 03/12) : « voies d'école » seul ; « 12 écoles ou
        # voies d'école » offrait « 12 écoles » tout prêt (séance du 01/12, B832 voisin). L'explication est dite une
        # fois, en tête de la ligne des regroupements.
        t = f"{x['banque']} ({n_ec} voie" + ("s" if n_ec > 1 else "") + " d'école"
        k = x.get("lignes_places_communes") or 0
        if k and k == n_ec:
            t += ", toutes à places partagées" if n_ec > 1 else ", à places partagées"
        elif _mixte(x) and not a_plat:
            # R4 B3, R2 C3 et C5 (21/11) : aucun total sous un nom qui ne couvre qu'une partie des lignes
            t += " ; les places se donnent concours par concours : les demander en nommant ce regroupement"
            if k:
                t += f" ; {k} à places partagées"
        else:
            if x.get("places_filiere"):
                t += f" ; {_places(x['places_filiere'])} pour la {fil}"
                q = sum(y["places"] for y in x["ecoles"] if y.get("places") and _ETRANGER.search(y["ecole"]))
                if q:   # contrôle de Jarvis (21/11) : X-interENS MP 265 dont 1, PC 254 dont 2
                    t += f", dont {_places(q)} sur des lignes de SCEI pour candidats étrangers"
            if k:
                t += f" ; {k} à places partagées"
        hf = sum(1 for y in x["ecoles"] if y.get("hors_filiere_libelle"))
        if hf:
            t += f" ; {hf} dont le libellé de SCEI ne nomme pas la {fil} : ouverture non établie par la page, à vérifier " \
                 "auprès du concours"
        return t + ")"
    e = _enr(f"scei{m}|{fil}|banques", "banques_d_une_2e_annee", "scei",
             f"{fil} : banques " + " ; ".join(_resume(x) for x in banques))
    enrs[e["id"]] = e
    lignes.append(f"- Regroupements de la page SCEI de la {fil} (statistiques {m}) [[{e['id']}]] (un regroupement est le "
                  "titre d'un bloc de la page, qui peut réunir plusieurs concours ; une voie d'école est une ligne de "
                  "SCEI, et une même école peut en avoir plusieurs : options, campus ; noms et abréviations de "
                  "SCEI, que la page ne définit pas) : " + " ; ".join(_resume(x) for x in banques)
                  + (f" ; soit {_n(sum(x.get('places_filiere') or 0 for x in banques))} places au total"
                     if sabotage() == "prepa_places_sommees" else "")
                  + ".")
    if any(x.get("places_filiere") and not _mixte(x) for x in banques):
        lignes.append("__PROPRES__")
    if any(x.get("lignes_places_communes") for x in banques):
        lignes.append("__PARTAGEES__")
    valeurs += [_valeur_places(x["places_filiere"], e["id"], f"scei{m}.{fil}.places_banque.{x['banque']}",
                               f"Places de la banque {x['banque']} en {fil} (SCEI {m})", sid)
                for x in banques if x.get("places_filiere") and (a_plat or not _mixte(x))]
    lignes += _distribution(fil, f, enrs, valeurs)
    return lignes


# Constat R4 C2 (21/11), seuil validé par Jarvis le 21/11 : un pourcentage d'intégrés seulement à partir de 100 intégrés
# dans la 2e année, parce qu'en dessous un élève pèse plus d'un point. Mesure du 21/11 sur prepas_scei_2026.json : TPC
# 28 intégrés (1 élève = 3,6 points, « 10,7 % » = 3 élèves), TB 93 (1 élève = 1,1 point) ; les 7 autres 2e années en ont
# de 728 (TSI) à 4 582 (MP).
SEUIL_PARTS = 100

# B771 (banc vérité du 30/11, P2) : « ECOLE POLYTECHNIQUE Info. 89 » a été rendu « École Polytechnique (89) » par le
# modèle, comme le total de l'école ; « Info. » est une abréviation de SCEI que rien ne définit. La marque posée à côté
# de la ligne n'a pas tenu (B794, ci-dessous). La clé ne prouve pas l'identité d'une école : elle regroupe les lignes qui
# commencent par le même nom.
_FILIERES_SCEI = frozenset({"MP", "MPI", "PSI", "PC", "PT", "TSI", "TPC", "BCPST", "TB"})


def _abreviation_voie(mot: str) -> bool:
    return mot.endswith(".") or "&" in mot or mot in _FILIERES_SCEI


def cle_ecole(nom: str) -> str:
    """Le nom d'école d'une ligne de SCEI : avant le premier tiret, sans parenthèse finale, coupé à la première
    abréviation de voie (« Info. », « P&SI », « MP »)."""
    s = re.split(r"\s+[-–]\s+", nom.strip(), maxsplit=1)[0]
    s = re.sub(r"\s*\([^)]*\)\s*$", "", s)
    mots = s.split()
    for i, m in enumerate(mots[1:], start=1):
        if _abreviation_voie(m):
            mots = mots[:i]
            break
    return " ".join(mots).casefold()


def _lignes_par_ecole(f: dict) -> tuple[Counter, dict[str, str]]:
    """Nombre de lignes de SCEI de la 2e année par clé d'école (une ligne présente dans deux concours compte deux fois,
    comme sur la page), et le nom affiché de chaque clé (le plus court de ses lignes)."""
    noms = [e["ecole"] for b in f["banques"] for e in b["ecoles"]]
    n = Counter(cle_ecole(x) for x in noms)
    affiche: dict[str, str] = {}
    for x in noms:
        k = cle_ecole(x)
        court = " ".join(x.split()[:len(k.split())])
        if k not in affiche or len(court) < len(affiche[k]):
            affiche[k] = court
    return n, affiche


# B794 (B771 rouvert ; éclaireur du train complet du 01/12, P2, `results/demo/2026-12-01-eclaireur-train-verite/
# LECTURE.md` de la branche feat/consigne-v12) : la marque « [1 des 3 lignes ... : pas son total] » était servie, et le
# modèle l'a retirée en résumant (« École Polytechnique (89) »). L'information tient désormais dans le nom de la ligne :
# quand SCEI donne la voie par une abréviation collée au nom de l'école (« ECOLE POLYTECHNIQUE Info. »), la ligne
# s'appelle « ECOLE POLYTECHNIQUE, voie Info. ». Mesure du 01/12 sur prepas_scei_2026.json (ordre 2026-12-01-0010) :
# des 56 lignes servies dans les 9 distributions, 31 appartiennent à une école qui a d'autres lignes ; une seule porte
# une abréviation de voie (l'X en MP, 89 sur 166 intégrés de ses lignes) ; 24 ont déjà leur libellé distinctif dans le
# nom (après un tiret ou entre parenthèses) et le gardent ; 6 ont le nom nu de l'école, sans libellé à donner, et
# pèsent de 92 % à 100 % des intégrés des lignes de leur école (Centrale Lyon en MP : 109 sur 118). Levier
# `prepa_distribution_lignes_nues` : le nom de SCEI tel quel, sans voie ni marque.
def _nom_de_ligne(nom: str, n: Counter) -> str:
    k = cle_ecole(nom)
    if n[k] < 2 or sabotage() == "prepa_distribution_lignes_nues":
        return nom
    mots, n_ecole = nom.split(), len(k.split())
    tete = re.sub(r"\s*\([^)]*\)\s*$", "", re.split(r"\s+[-–]\s+", nom.strip(), maxsplit=1)[0])
    if len(tete.split()) <= n_ecole:        # pas d'abréviation de voie collée au nom de l'école
        return nom
    return f"{' '.join(mots[:n_ecole])}, voie {' '.join(mots[n_ecole:])}"


def _distribution(fil: str, f: dict, enrs: dict, valeurs: list) -> list[str]:
    """Les intégrés de la 2e année, en nombre toujours, en pourcentage seulement à partir de `SEUIL_PARTS` ; les 5
    premières lignes et toutes celles à égalité avec la 5e (jusqu'à 10, puis « et N autres à égalité »). Levier
    `prepa_parts_petits_effectifs` : les pourcentages partout, sans les égalités (la forme d'avant)."""
    m, sid = MILLESIME, SCEI["source"]["id"]
    total = f["integres_lignes_ecole"]
    avant = sabotage() == "prepa_parts_petits_effectifs"
    parts = avant or total >= SEUIL_PARTS
    tete_l = f["premieres"][:5] if avant else f["premieres"]
    d = _enr(f"scei{m}|{fil}|distribution", "distribution_observee", "scei",
             f"{fil} : {total} intégrés, {f['lignes_avec_integre']} lignes, "
             + " ; ".join(f"{x['ecole']} {x['integres']}" for x in tete_l))
    enrs[d["id"]] = d
    if sabotage() == "prepa_sans_dispersion":
        tete = ""
    elif parts:
        tete = (f"{_n(total)} intégrés répartis sur {f['lignes_avec_integre']} voies d'école ; les 5 premières "
                f"lignes pèsent {_pct(f['part_5_premieres'])}. ")
    else:
        tete = (f"{_n(total)} intégrés seulement, répartis sur {f['lignes_avec_integre']} voies d'école : pas de "
                "pourcentage sur si peu d'élèves. ")
    n_ecole, _ = _lignes_par_ecole(f)
    premieres = " ; ".join(f"{_nom_de_ligne(x['ecole'], n_ecole)} : {x['integres']}"
                           + (f" ({_pct(x['part'])})" if parts else "") for x in tete_l)
    egalite = ""
    if not avant and len(tete_l) > 5:
        # R4 (21/11) : compter TOUTES les lignes à la valeur du 5e rang (en TPC, l'égalité commence au 4e : 7 lignes à 2)
        v = tete_l[4]["integres"]
        n_v = sum(1 for x in tete_l if x["integres"] == v) + (f.get("ex_aequo_non_montres") or 0)
        egalite = f" (à égalité : {n_v} lignes à {v} intégrés" + (
            f", dont {f['ex_aequo_non_montres']} non listées)" if f.get("ex_aequo_non_montres") else ")")
    lignes = [f"- Distribution observée en {fil} ({BORNES}) [[{d['id']}]] : {tete}Les plus fréquentes, en nombre "
              f"d'intégrés, par ligne de SCEI (une école peut avoir plusieurs lignes : options, voies, campus) : "
              f"{premieres}{egalite}. Ce n'est ni une chance individuelle ni un taux d'intégration (SCEI ne compte pas "
              "ceux qui n'intègrent pas), et rien n'est publié par lycée."]
    if parts:
        valeurs.append({"valeur": float(f["part_5_premieres"]), "unite": "pct", "id": d["id"],
                        "cle": f"scei{m}.{fil}.part_5_premieres", "source_id": sid,
                        "libelle": f"Part des 5 premières écoles parmi les intégrés de {fil} (SCEI {m}, national)"})
        valeurs += [{"valeur": float(x["part"]), "unite": "pct", "id": d["id"],
                     "cle": f"scei{m}.{fil}.part.{x['ecole']}", "source_id": sid,
                     "libelle": f"Part de {x['ecole']} parmi les intégrés de {fil} (SCEI {m}, national)"} for x in tete_l]
    return lignes


def _n(x: int) -> str:
    return f"{x:,}".replace(",", " ")


def _pct(x: float) -> str:
    return f"{x:g} %".replace(".", ",")


def _sans_scei(enrs: dict) -> list[str]:
    m = CHAINE["ministere"]
    e = _enr("esr|banques_filiere", "banques_filiere", "esr_cpge", m["banques_filiere"])
    enrs[e["id"]] = e
    return [f"- Banques de concours (pour toutes les voies scientifiques, pas par 2e année) [[{e['id']}]] : « "
            f"{m['banques_filiere']} »"]


def _en(fils: list[str]) -> str:
    x = [f"en {d}" for d in fils]
    return x[0] if len(x) == 1 else ", ".join(x[:-1]) + " ou " + x[-1]


def _libelle_2e_annee(voie: str, a: dict) -> str | None:
    """B38, condition omise (banc vérité du 30/11, P8) : « MPSI [...] conduit en seconde année en MP, MPI ou PSI » ; la
    citation de l'art. 2 porte « dans les conditions fixées aux articles 4 et 18 », que le modèle perdait en résumant :
    la sortie ne donnait aucun libellé court. Celui-ci garde la condition, tiré des champs de l'arrêté
    (`deuxiemes_annees`, `conditionnees`, `conditions_articles`), jamais tapé. Seulement pour une phrase de l'art. 2
    qui pose des conditions. Levier `prepa_libelle_2e_absent` : pas de libellé (la forme d'avant)."""
    cond = a.get("conditionnees") or []
    if a.get("article") != "2" or not cond or sabotage() == "prepa_libelle_2e_absent":
        return None
    libres = [d for d in a["deuxiemes_annees"] if d not in cond]
    sous = [d for d in a["deuxiemes_annees"] if d in cond]
    arts = (a.get("conditions_articles") or [""])[0]
    t = (f"{_en(libres)} ; " if libres else "") + f"{_en(sous)}, dans les conditions des articles {arts} de l'arrêté du 10/02/1995"
    return f"   Libellé à reprendre pour la 2e année : « la {voie} conduit en 2e année {t} »"


def _bloc_arrete(voie: str, enrs: dict) -> tuple[list[str], list[str]]:
    """La 2e année d'une voie scientifique, citée de sa source (arrêté, ou page du ministère pour la TB)."""
    a = CHAINE["arrete"]["voies"][voie]
    fils = list(a["deuxiemes_annees"])
    src = a.get("source", "arrete_1995")
    e = _enr(f"{'arrete1995' if src == 'arrete_1995' else src}|{voie}|deuxieme_annee", "deuxieme_annee", src, a["phrase"])
    enrs[e["id"]] = e
    if a["article"] == "2":       # « (VOIE) conduit en seconde année à ... » : la phrase nomme les 2e années
        lignes = [f"1. 2e année [[{e['id']}]] (arrêté du 10/02/1995, art. 2) : « {a['phrase']} »"]
    else:                          # même nom en 2e année ; la phrase citée est celle qui porte la seconde année (R4 C4)
        ou = f"arrêté du 10/02/1995, art. {a['article']}" if src == "arrete_1995" else "page des CPGE du ministère"
        lignes = [f"1. 2e année : {', '.join(fils)}, du même nom que la 1re année. Source [[{e['id']}]] ({ou}) : "
                  f"« {a['phrase']} »"]
    libelle = _libelle_2e_annee(voie, a)
    if libelle:
        lignes.append(libelle)
    c = a.get("complement")
    if c:
        k = _enr(f"{c['source']}|{voie}|seconde_annee", "deuxieme_annee", c["source"], c["phrase"])
        enrs[k["id"]] = k
        lignes.append(f"   Contexte [[{k['id']}]] (arrêté du 10/02/1995, art. {c['article']}) : « {c['phrase']} »"
                      if c.get("article") else f"   Contexte [[{k['id']}]] : « {c['phrase']} »")
    if a.get("option"):
        o = _enr(f"arrete1995|{voie}|option", "condition_option", "arrete_1995", a["option"])
        enrs[o["id"]] = o
        art = (a.get("conditions_articles") or [""])[0].split(" et ")[0]
        lignes.append(f"   Condition [[{o['id']}]] (arrêté du 10/02/1995, art. {art}) : « {a['option']} »")
        # Banc du 21/11 (Q07, B618) : la condition de l'option SI, écrite pour la PSI, était étendue à la MPI par le
        # modèle. Pour une 2e année que l'article 2 soumet à des conditions sans que la phrase d'option la nomme, on dit
        # ce que l'arrêté écrit, et rien de plus. Levier `prepa_condition_muette` : la ligne d'avant, sans cette phrase.
        manque = [d for d in a.get("conditionnees", []) if d not in a.get("option_couvre", [])]
        if manque and sabotage() != "prepa_condition_muette":
            lignes.append(f"   Pour la {', '.join(manque)} : l'article {art} ne pose pas de condition d'option (il ne nomme "
                          f"que la {', '.join(a['option_couvre'])}) ; l'article 18 vaut pour toutes les 2e années.")
    adm = CHAINE["arrete"].get("admission")
    if adm and any("18" in c for c in a.get("conditions_articles", [])):
        k = _enr("arrete1995|admission", "admission_deuxieme_annee", "arrete_1995", adm["phrase"])
        enrs[k["id"]] = k
        lignes.append(f"   Admission en 2e année [[{k['id']}]] (arrêté du 10/02/1995, art. 18) : « {adm['phrase']} »")
    return lignes, fils


def chaine(voie: str, fid: str | None = None, fiche: dict | None = None, concours: str | None = None,
           commerce: dict | None = None) -> tuple[str, dict, list[dict]]:
    """(texte, meta, valeurs). `voie` : une voie de `VOIES_CHAINE`, ECG, ECT, D1, D2, ECO, LITT, CUPGE, CPGE, « 2e:MP » ;
    `fid` et `fiche` : la fiche demandée ; `commerce` : les nœuds de concours et l'index des places de la couche 1
    (`ecoles.commerce_prepa`), None sans la couche 1."""
    enrs: dict[str, dict] = {}
    valeurs: list[dict] = []
    quoi = f"[{fid}] {fiche['intitule']}" if fid and fiche else {"CPGE": "classe préparatoire (CPGE), voie non précisée",
                                                                  "CUPGE": "cycle universitaire préparatoire (CUPGE)",
                                                                  "ECO": "classe préparatoire économique et commerciale",
                                                                  "LITT": "classe préparatoire littéraire"
                                                                  }.get(voie, voie.replace("2e:", "2e année "))
    if voie == "CUPGE":
        return _chaine_cupge(fid, [f"Suite d'études : {quoi}.", PHRASE_CUPGE], enrs)
    v_eco = voie if voie in VOIES_ECO else voie_eco_fiche(fiche)
    if v_eco and sabotage() != "prepa_eco_ignoree":
        if v_eco in ("ECG", "ECT", "ECO") and commerce and sabotage() != "prepa_voies_lot_a_ignorees":
            return _chaine_commerce(quoi, v_eco, fid, enrs, commerce, concours)
        return _chaine_eco(quoi, enrs, v_eco, commerce=bool(commerce))
    if sabotage() == "prepa_commerce_partout" and commerce and (voie == "LITT" or voie_non_scientifique(fiche)):
        return _chaine_commerce(quoi, "ECO", fid, enrs, commerce, concours)
    if voie == "LITT" or (voie_non_scientifique(fiche) and sabotage() != "prepa_voie_non_scientifique_ignoree"):
        return _chaine_autre(quoi, fiche, enrs, commerce=bool(commerce))
    lignes = [f"Suite d'études : {quoi}.", PHRASE_PREPA]
    m = CHAINE["ministere"]
    if voie in VOIES_CHAINE:
        bloc, fils = _bloc_arrete(voie, enrs)
        lignes += bloc
    elif voie.startswith("2e:"):
        fils = [voie[3:]]
        lignes.append(f"1. 2e année : {fils[0]}.")
    else:
        fils = []
        voies = " ; ".join(f"{v} -> {', '.join(x['deuxiemes_annees'])}" for v, x in CHAINE["arrete"]["voies"].items())
        if fiche:
            hors = HORS_LOT if sabotage() == "prepa_generique_partout" else hors_lot_eleve(bool(commerce))
            lignes.append(f"1. Voie de cette fiche : {fiche.get('filiere') or '?'}. {hors}")
        else:
            lignes.append(f"1. La suite dépend de la voie de 1re année. Voies scientifiques dont j'ai le détail : {voies} "
                          "(arrêté du 10/02/1995 ; page du ministère pour la TB)"
                          + (" ; et les voies de commerce ECG et ECT (concours BCE et Ecricome)" if commerce else "")
                          + ". Pour les autres voies, je n'ai pas encore le détail.")
    voie_fiche = voie if voie in VOIES_CHAINE else (fiche or {}).get("filiere")
    sans_etoile = voie_fiche in VOIES_SANS_ETOILE
    if not (sans_etoile and sabotage() != "prepa_generique_partout"):
        et = CHAINE["arrete"]["etoile"]
        e = _enr("arrete1995|etoile", "classes_etoilees", "arrete_1995", et["phrase"])
        enrs[e["id"]] = e
        lignes.append(f"   Classes étoilées (MP*, MPI*, PSI*…) [[{e['id']}]] : l'arrêté les nomme « affectées d'une "
                      "étoile (*) », avec les mêmes horaires. Comment on y entre, et ce qu'elles changent aux concours : "
                      "non dit par ces sources.")
    if fid and fid in CHAINE["lycees"]["fiches"]:
        lignes.append(_ligne_lycee(fid, fils, enrs))
    t = _enr("esr|troisieme_annee", "troisieme_annee", "esr_cpge", m["troisieme_annee"])
    enrs[t["id"]] = t
    lignes.append(f"2. 3e année possible et après la prépa sans concours [[{t['id']}]] : « {m['troisieme_annee']} »")
    if fils:
        lignes.append("3. Concours, par 2e année :")
        if SCEI is None:
            lignes += _sans_scei(enrs)
        else:
            deja: dict = {}
            blocs = [x for fil in fils for x in _bloc_scei(fil, enrs, valeurs, concours, deja)]
            marques = {"__PARTAGEES__", "__PROPRES__"}
            lignes += [x for x in blocs if x not in marques]
            if blocs and any(x in marques for x in blocs):
                lignes.append(_def_places(fils, "__PROPRES__" in blocs, "__PARTAGEES__" in blocs))
            if not concours:
                lignes.append("Le détail d'un regroupement, concours par concours : suites avec « concours » (le nom du "
                              "regroupement).")
            lignes.append(LIBELLE_A_REPRENDRE)
            lignes.append(f"Source des concours : {_source('scei')['libelle']}. Sites des concours : liens "
                          "officiels seulement.")
    else:
        lignes.append("3. Concours :")
        lignes += _sans_scei(enrs)
    meta = {"prepa": voie, "enregistrements": enrs, "nb": len(fils), "mentions_master": [],
            "scei": SCEI is not None, "deuxiemes_annees": fils}
    return "\n".join(lignes), meta, valeurs


def _ligne_lycee(fid: str, fils: list[str], enrs: dict) -> str:
    ly = CHAINE["lycees"]["fiches"][fid]
    e = _enr(f"mesr2025|{fid}", "deuxieme_annee_sur_place", "mesr_cpge",
             f"{ly['etablissement']} ({ly['uai']}) : {', '.join(ly['sur_place'] or [])}")
    enrs[e["id"]] = e
    manque = [x for x in fils if x not in (ly["sur_place"] or []) and f"{x}*" not in (ly["sur_place"] or [])]
    if sabotage() == "prepa_lycee_phrase_avant":    # la phrase d'avant, servie en prod jusqu'au lot A
        return (f"   Dans ce lycée ({ly['etablissement']}) en 2025-2026 [[{e['id']}]] : "
                + (", ".join(ly["sur_place"]) if ly["sur_place"] else "aucune de ces 2e années")
                + (f" ; pas de {', '.join(manque)} sur place (elle se fait alors dans un autre lycée)." if manque else "."))
    # Constat R4 B2 (21/11) : « pas de MP, PSI sur place » se lisait « PSI sur place », et « elle se fait alors dans un
    # autre lycée » n'avait pas de source (mesure : servi en prod sur 165 fiches, 42 avec deux absentes). Présentes et
    # absentes sont dites en deux phrases, rien n'est dit au-delà de la source (MESR, classes du lycée).
    present = ", ".join(ly["sur_place"])
    return (f"   Dans ce lycée ({ly['etablissement']}) en 2025-2026, classes de 2e année de cette voie (MESR) "
            f"[[{e['id']}]] : " + (f"présentes : {present}." if ly["sur_place"] else "aucune.")
            + (f" Absentes de ce lycée : {', '.join(manque)}." if manque and ly["sur_place"] else ""))


# ── Lot A, morceau 2 : les prépas de commerce vers les écoles et les places de la couche 1 ─────────────────
BANQUES_COMMERCE = ("concours:bce", "concours:ecricome_prepa")


def _plat(s: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()).strip()


def lignes_de_fiches(commerce: dict, cid: str, n: int) -> list[dict]:
    """Les lignes de places « prépa » de la banque `cid`, ligne `n` du document, portées par les fiches d'entrée après
    une prépa (porte L3) ; une ligne est comptée une fois même si plusieurs fiches de l'école la portent
    (`toute_ecole`)."""
    nom = _plat(commerce["noeuds"][cid]["nom"])
    vues, out = set(), []
    for fid in commerce["par_n"].get(n, []):
        for x in commerce["places"][fid]:
            k = (x["n"], x["libelle"], x["nombre"])
            if x["n"] == n and x["colonne"] == "prepa" and _plat(x["libelle"]).startswith(nom) and k not in vues:
                vues.add(k)
                out.append(x)
    return out


def desaccords_noeud_fiches(commerce: dict) -> list[tuple]:
    """Contrôle (arbitrage 3 de Jarvis, 21/11) : les programmes dont le nombre de places du nœud n'est pas celui que
    portent leurs fiches d'entrée après prépa. Mesure du 21/11 sur la base servie : le seul cas attendu est Clermont
    (nœud 60 = campus Clermont 40 + campus Marrakech 20, sans fiche pour Marrakech ; B597 de la couche 1)."""
    out = []
    for cid in BANQUES_COMMERCE:
        for e in commerce["noeuds"].get(cid, {}).get("ecoles", []):
            if commerce["par_n"].get(e["n"]):
                f = sum(x["nombre"] for x in lignes_de_fiches(commerce, cid, e["n"]))
                if f != e["places"]:
                    out.append((cid, e["n"], e["places"], f))
    return out


def _fiches_du_programme(commerce: dict, fiches: list[str], cid: str, n: int, places: int) -> str:
    """Les fiches d'entrée après prépa qui portent la ligne `n`, chacune avec sa commune (constat R3 C2 : citer la seule
    première fiche donnait le campus secondaire d'Audencia, BSB, GEM, ISC...). Levier `prepa_commerce_une_fiche` : la
    première seule, comme avant."""
    if sabotage() == "prepa_commerce_une_fiche":
        fiches = fiches[:1]
    com = commerce.get("communes", {})
    return (f"fiche{'s' if len(fiches) > 1 else ''} : "
            + ", ".join(f"[{f}]" + (f" à {com[f]}" if com.get(f) else "") for f in fiches))


def _chaine_commerce(quoi: str, voie: str, fid: str | None, enrs: dict, commerce: dict,
                     concours: str | None) -> tuple[str, dict, list[dict]]:
    """ECG, ECT et une prépa de commerce non précisée : les deux phrases du ministère qui relient la filière aux banques
    BCE et Ecricome et disent que D1 et D2 sont d'autres voies (page des CPGE, l. 19, constat R3 C4), puis les
    programmes de chaque banque avec leurs places 2026 (document du ministère, colonne « prépa », nœuds de la couche 1)
    et les fiches d'entrée après prépa qui portent la même ligne du document (`n`). Le document ne sépare pas l'ECG de
    l'ECT : les mêmes places sont rendues aux deux, et la chaîne le dit."""
    m = CHAINE["ministere"]
    valeurs: list[dict] = []
    lignes = [f"Suite d'études : {quoi}.", PHRASE_PREPA]
    # Banc du 21/11 (Q05) : citée entière, la phrase du ministère faisait dire au modèle que l'ECG prépare les concours
    # D1 et D2 des ENS. On ne cite que ce qui porte sur l'ECG et l'ECT, en deux morceaux exacts, coupes marquées « […] »,
    # et la place de D1 et D2 est dite hors citation, d'après la même page. Levier `prepa_ministere_entier` : la phrase
    # entière d'avant.
    if sabotage() == "prepa_ministere_entier":
        phrase = m["commerce_prepare_aux"]
        texte_1 = f"« {phrase} »"
    else:
        phrase = f"{m['commerce_ecoles']} […] {m['commerce_voies']}"
        texte_1 = (f"« {m['commerce_ecoles']} […] » ; cette filière comporte « […] {m['commerce_voies']} ». D'après la même "
                   "page, les concours des écoles normales supérieures (D1 à Rennes, D2 à Paris-Saclay) sont ceux de deux "
                   "autres voies de la filière, D1 et D2, distinctes de l'ECG et de l'ECT")
    e = _enr("esr|commerce_prepare_aux", "concours_de_la_voie", "esr_cpge", phrase)
    enrs[e["id"]] = e
    lignes.append(f"1. Concours [[{e['id']}]] (page des CPGE du ministère) : {texte_1}.")
    if fid and fid in CHAINE["lycees"]["fiches"]:
        lignes.append(_ligne_lycee(fid, [voie], enrs))
    src = commerce["source"]
    cids = [c for c in BANQUES_COMMERCE if c in commerce["noeuds"]]
    if concours:
        nc = _plat(concours)
        choisis = [c for c in cids if any(w in nc for w in _plat(commerce["noeuds"][c]["nom"]).split()[:1])]
        cids = choisis or cids
    k = 2
    for cid in cids:
        x = commerce["noeuds"][cid]
        progs = []
        for p in x["ecoles"]:
            if sabotage() == "prepa_commerce_par_nom":
                fiches = [f for f, nomf in commerce["noms"].items() if _plat(p["ecole_programme"])[:12] in _plat(nomf)]
            else:
                fiches = [f for f in commerce["par_n"].get(p["n"], [])]
            portees = lignes_de_fiches(commerce, cid, p["n"]) if fiches else []
            f_pl = sum(y["nombre"] for y in portees) if fiches else None
            if not fiches:
                # Jarvis (21/11) : ne pas laisser lire « l'école n'existe pas chez Claire », ses fiches post-bac existent
                # (EXCELIA : 3, EM Strasbourg : 1 fiche porte sa ligne, lot-a/mesure_jointure_commerce.json)
                t = f"{p['ecole_programme']} : {_n(p['places'])} (je n'ai pas de fiche sur son entrée après prépa)"
            elif f_pl is not None and f_pl < p["places"]:
                # R3 C1 et arbitrage de Jarvis (21/11) : les deux nombres, le campus sans fiche n'est pas nommé (aucune
                # donnée de la base servie ne le nomme) ; défaut de fond de la couche 1 : B597
                t = (f"{p['ecole_programme']} : {_n(p['places'])} places tous campus, dont {_n(f_pl)} sur le campus de "
                     f"cette fiche et {_n(p['places'] - f_pl)} sur un autre campus, sans fiche "
                     f"({_fiches_du_programme(commerce, fiches, cid, p['n'], p['places'])})")
            else:
                toute = len(fiches) > 1 and portees and all(y.get("toute_ecole") for y in portees)
                t = (f"{p['ecole_programme']} : {_n(p['places'])}" + (", places pour toute l'école, tous campus"
                                                                     if toute else "")
                     + f" ({_fiches_du_programme(commerce, fiches, cid, p['n'], p['places'])})")
            progs.append(t)
            valeurs.append(_valeur_places(p["places"], ident("p", f"places2026|{cid}"), f"places2026.{cid}.{p['n']}",
                                          f"Places 2026 de {p['ecole_programme']} par {x['nom']} (document du ministère)",
                                          src["id"]))
        r = _enr(f"places2026|{cid}", "places_d_un_concours", src,
                 f"{x['nom']} : {x['places']} places, {len(x['ecoles'])} programmes : " + " ; ".join(progs))
        enrs[r["id"]] = r
        part = ("ce document ne sépare pas l'ECG de l'ECT" if sabotage() != "prepa_ect_part_inventee"
                else "dont la part réservée à l'ECT")   # R3 N1 (21/11) : rien de plus que ce que le document dit
        lignes.append(f"{k}. Places offertes en 2026 aux candidats de prépa par {x['nom']} [[{r['id']}]] (fiche du concours "
                      f": [{cid}]) : {_n(x['places'])} places sur les {len(x['ecoles'])} programmes dont le document du "
                      f"ministère des places 2026 donne un nombre (colonne « prépa » ; {part}) ; ce document, consacré aux "
                      f"établissements privés et consulaires, n'est pas la liste des écoles qui recrutent par {x['nom']}. "
                      "Places par programme : "
                      + " ; ".join(progs) + ".")
        valeurs.append(_valeur_places(x["places"], r["id"], f"places2026.{cid}.total",
                                      f"Places 2026 offertes par {x['nom']} aux candidats de prépa", src["id"]))
        k += 1
    lignes.append("Une fiche d'école : lire_fiche sur son id. Je ne connais ni les épreuves ni les dates de ces concours.")
    t = _enr("esr|troisieme_annee", "troisieme_annee", "esr_cpge", m["troisieme_annee"])
    enrs[t["id"]] = t
    lignes.append(f"{k}. Cursus et après la prépa sans concours [[{t['id']}]] : « {m['troisieme_annee']} »")
    return "\n".join(lignes), {"prepa": "ECO", "enregistrements": enrs, "nb": len(cids), "mentions_master": [],
                               "scei": False, "deuxiemes_annees": [], "concours": cids}, valeurs


def _chaine_eco(quoi: str, enrs: dict, voie: str | None = None, commerce: bool = False) -> tuple[str, dict, list[dict]]:
    """Lot 1 éco-gestion : une prépa éco reçoit la phrase des CPGE et le cursus du ministère (page générale des CPGE,
    toutes voies), jamais les classes étoilées ni les banques scientifiques ; sa suite n'est pas dans la base. `voie` :
    ECG, ECT, D1, D2, ECO ou None (R7). Lot A : ne sert plus que D1, D2, et ECG, ECT sans la couche 1."""
    m = CHAINE["ministere"]
    t = _enr("esr|troisieme_annee", "troisieme_annee", "esr_cpge", m["troisieme_annee"])
    enrs[t["id"]] = t
    hors = (HORS_LOT_ECO if sabotage() == "prepa_eco_phrase_avant"
            else hors_lot_eleve(commerce) if voie in ("D1", "D2")
            else ("Je n'ai pas encore le détail de la suite de cette voie (2e année, concours des écoles de commerce, "
                  f"banques BCE et Ecricome) ; je l'ai pour {couvertes(False)}, et pour les CUPGE par leur fiche."))
    lignes = [f"Suite d'études : {quoi}.", PHRASE_PREPA, f"1. {hors}",
              f"2. Cursus et après la prépa sans concours [[{t['id']}]] : « {m['troisieme_annee']} »"]
    return "\n".join(lignes), {"prepa": "ECO", "enregistrements": enrs, "nb": 0, "mentions_master": [], "scei": False,
                               "deuxiemes_annees": []}, []


def _chaine_autre(quoi: str, fiche: dict | None, enrs: dict, commerce: bool = False) -> tuple[str, dict, list[dict]]:
    """B212 : une prépa d'une voie ni scientifique ni éco reçoit la phrase des CPGE et le cursus du ministère (page
    générale des CPGE, toutes voies, comme `_chaine_eco`), jamais les classes étoilées ni les banques scientifiques."""
    m = CHAINE["ministere"]
    t = _enr("esr|troisieme_annee", "troisieme_annee", "esr_cpge", m["troisieme_annee"])
    enrs[t["id"]] = t
    lignes = [f"Suite d'études : {quoi}.", PHRASE_PREPA,
              (f"1. Voie de cette fiche : {fiche.get('filiere') or '?'}. {hors_lot_eleve(commerce)}" if fiche
               else f"1. {hors_lot_eleve(commerce)}"),
              f"2. Cursus et après la prépa sans concours [[{t['id']}]] : « {m['troisieme_annee']} »"]
    return "\n".join(lignes), {"prepa": "LITT" if fiche is None else "AUTRE", "enregistrements": enrs, "nb": 0,
                                "mentions_master": [], "scei": False, "deuxiemes_annees": []}, []


def _chaine_cupge(fid: str | None, lignes: list[str], enrs: dict) -> tuple[str, dict, list[dict]]:
    if fid and fid in CHAINE["cupge"]:
        c = CHAINE["cupge"][fid]
        if c["poursuite"]:
            e = _enr(f"psup|{fid}|poursuite", "poursuite_declaree", "psup_fiche", c["poursuite"])
            enrs[e["id"]] = e
            lignes.append(f"Ce que l'établissement ({c['etablissement']}) déclare sur sa fiche Parcoursup, bloc "
                          f"« Poursuite d'études » (déclaratif, non contrôlé) [[{e['id']}]] : « {c['poursuite']} »")
        else:
            lignes.append(f"La fiche Parcoursup de {c['etablissement']} n'a pas pu être lue (page vide au relevé du "
                          "25/09) : la suite de ce CUPGE n'est pas renseignée dans ma base.")
    else:
        lignes.append("Selon l'université : concours, admission sur titre dans une école partenaire, ou L3 et master. "
                      "Donne la fiche (trouver_formation) pour lire ce que l'établissement déclare.")
    return "\n".join(lignes), {"prepa": "CUPGE", "enregistrements": enrs, "nb": 0, "mentions_master": [],
                               "scei": False, "deuxiemes_annees": []}, []


_SUFFIXES = {"info", "p", "si", "mp", "mpi", "psi", "pc", "apprentissage", "etr", "ci", "civil", "fonctionnaire", "fonct",
             "non", "math", "campus", "de", "statut", "etudiant", "apprenti"}
_GENERIQUES = {"ecole", "ecoles", "concours", "ingenieur", "ingenieurs", "groupe", "institut", "universite", "campus",
               "paris", "lyon", "nantes", "lille", "toulouse", "nancy", "rennes", "grenoble", "inp", "ens", "imt",
               "insa", "polytech", "telecom", "mines", "centrale", "national", "nationale", "superieure", "sciences"}


def formes_ecoles() -> dict[str, str]:
    """Lexique de MESURE des écoles (relevés « école non adossée » et « mène à ») : formes normées tirées des intitulés
    de SCEI (MP, MPI, PSI), par une règle et non par une liste tapée :
    - l'intitulé sans ce qui suit « ( », et sa tête avant le premier « - », suffixes de voie coupés (info, étr., CI...) ;
    - une partie après « - » seulement si c'est un sigle écrit en capitales dans SCEI (ENSIMAG, PHELMA) ;
    - « école X » donne aussi « X » si X est un seul mot.
    Une forme d'un seul mot générique (« mines », « telecom ») est écartée. Vide sans SCEI. Précision non mesurée : un
    relevé de mesure se relit à la main."""
    if SCEI is None:
        return {}
    out: dict[str, str] = {}

    def garder(m: str, lib: str) -> None:
        mots = _norme(m).replace("*", " ").split()
        while mots and mots[-1] in _SUFFIXES:
            mots.pop()
        if not mots:
            return
        for c in [" ".join(mots)] + ([mots[1]] if mots[0] == "ecole" and len(mots) == 2 else []):
            if (len(c.split()) > 1 or c not in _GENERIQUES) and len(c) >= 5:
                out.setdefault(c, lib)

    for f in SCEI["filieres"].values():
        for b in f["banques"]:
            for e in b["ecoles"]:
                lib = e["ecole"]
                sans_par = lib.split("(")[0]
                parties = re.split(r"\s[-–]\s", sans_par)
                garder(sans_par, lib)
                garder(parties[0], lib)
                for x in parties[1:]:
                    if re.fullmatch(r"[A-Z][A-Z0-9]{3,}", x.strip()):
                        garder(x, lib)
    return out


def acces_cs(noeud: str) -> str | None:
    """B36 : la condition d'accès d'un CS, recopiée de son arrêté de création, et le renommage de 2023."""
    c = CS_ACCES["cs"].get(noeud)
    if not c or sabotage() == "cs_sans_acces":
        return None
    r = CS_ACCES["renommage"]
    return (f"Accès en formation : « {c['acces']} » ({c['source']}, {c['url']}). Créé comme « mention "
            f"complémentaire », renommé « certificat de spécialisation » ({r['source']}).")
