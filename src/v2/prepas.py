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
LIBELLE_A_REPRENDRE = (f"Libellé à reprendre : « la [2e année] prépare aux concours de [banque], qui recrutent pour "
                       f"[écoles] (SCEI, statistiques {MILLESIME}) » ; pour des places : « [n] places offertes à la session "
                       f"{MILLESIME} aux candidats de [2e année] (SCEI) ». Jamais « mène à » une école, jamais une chance, "
                       "jamais un taux d'intégration, jamais des places additionnées d'une banque à l'autre.")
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
ECOLES_MAX = 60


def _norme(texte: str) -> str:
    s = unicodedata.normalize("NFKD", (texte or "").lower()).encode("ascii", "ignore").decode("ascii")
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
    « 0 place », demande b de Jarvis du 21/11)."""
    if x.get("places"):
        return f" ({_places(x['places'])})"
    if x.get("places_communes"):
        return f" ({_places(x['places_communes'])}*)"   # l'étoile est définie une fois par bloc (`def_places`)
    return ""


def _places(n: int) -> str:
    return f"{_n(n)} place" + ("s" if n > 1 else "")


def _valeur_places(n: int, eid: str, cle: str, libelle: str, source_id: str) -> dict:
    return {"valeur": float(n), "unite": "places", "id": eid, "cle": cle, "source_id": source_id, "libelle": libelle}


def _bloc_scei(fil: str, enrs: dict, valeurs: list, concours: str | None) -> list[str]:
    if SCEI is None:
        return []
    f = SCEI["filieres"][fil]
    m = MILLESIME
    sid = SCEI["source"]["id"]
    lignes = []
    banques = f["banques"]
    def_places = (f"Places : offertes à la session {m} aux candidats de {fil}, école par école (SCEI) ; jamais "
                  "additionnées d'une banque à l'autre, une école qui recrute par plusieurs banques y figure plusieurs "
                  "fois ; « * » : places communes à plusieurs 2e années, que SCEI ne répartit pas.")
    if concours:
        demandees = _banques_demandees(concours, fil)
        if not demandees:
            return [f"- En {fil} : aucune banque de SCEI ne correspond à « {concours} » ; banques de cette 2e année : "
                    + ", ".join(x["banque"] for x in banques) + "."]
        for b in demandees:
            e = _enr(f"scei{m}|{fil}|{b['banque']}", "ecoles_d_une_banque", "scei",
                     f"{fil}, {b['banque']} : " + " ; ".join(x["ecole"] + _places_ecole(x, fil) for x in b["ecoles"]))
            enrs[e["id"]] = e
            choix = b["ecoles"][:ECOLES_MAX]
            reste = len(b["ecoles"]) - len(choix)
            noms = [x["ecole"] + _places_ecole(x, fil) for x in choix]
            lignes.append(f"- En {fil}, « {b['banque']} » recrute pour {len(b['ecoles'])} écoles ou voies d'école "
                          f"(intitulés de SCEI, ordre de SCEI, pas un classement) [[{e['id']}]] : " + " ; ".join(noms)
                          + (f" ; et {reste} autres" if reste else "") + ".")
            valeurs += [_valeur_places(x["places"], e["id"], f"scei{m}.{fil}.places.{b['banque']}.{x['ecole']}",
                                       f"Places de {x['ecole']} en {fil}, {b['banque']} (SCEI {m})", sid)
                        for x in choix if x.get("places")]
            valeurs += [_valeur_places(x["places_communes"], e["id"],
                                       f"scei{m}.{fil}.places_communes.{b['banque']}.{x['ecole']}",
                                       f"Places communes de {x['ecole']}, {b['banque']} (SCEI {m})", sid)
                        for x in choix if x.get("places_communes")]
            if b.get("site"):
                lignes.append(f"  Site officiel du concours : {b['site']}")
        lignes.append("  " + def_places)
        return lignes

    def _resume(x):
        t = f"{x['banque']} ({len(x['ecoles'])}"
        if x.get("places_filiere"):
            t += f" ; {_places(x['places_filiere'])}" + (" hors *" if x.get("lignes_places_communes") else "")
        return t + ")"
    e = _enr(f"scei{m}|{fil}|banques", "banques_d_une_2e_annee", "scei",
             f"{fil} : banques " + " ; ".join(_resume(x) for x in banques))
    enrs[e["id"]] = e
    lignes.append(f"- Banques de concours ouvertes à la {fil} (SCEI, statistiques {m}) [[{e['id']}]], avec le nombre "
                  "d'écoles ou de voies d'école qui y recrutent et leurs places : "
                  + " ; ".join(_resume(x) for x in banques)
                  + (f" ; soit {_n(sum(x.get('places_filiere') or 0 for x in banques))} places au total"
                     if sabotage() == "prepa_places_sommees" else "")
                  + ". Les écoles d'une banque : suites avec « concours ».")
    lignes.append("  " + def_places)
    valeurs += [_valeur_places(x["places_filiere"], e["id"], f"scei{m}.{fil}.places_banque.{x['banque']}",
                               f"Places de la banque {x['banque']} en {fil} (SCEI {m})", sid)
                for x in banques if x.get("places_filiere")]
    if sabotage() == "prepa_sans_dispersion":
        tete = ""
    else:
        tete = (f"{_n(f['integres_lignes_ecole'])} intégrés répartis sur {f['lignes_avec_integre']} écoles ou voies d'école "
                f"; les 5 premières pèsent {_pct(f['part_5_premieres'])}. ")
    d = _enr(f"scei{m}|{fil}|distribution", "distribution_observee", "scei",
             f"{fil} : {f['integres_lignes_ecole']} intégrés, {f['lignes_avec_integre']} écoles, 5 premières "
             f"{f['part_5_premieres']} %")
    enrs[d["id"]] = d
    premieres = " ; ".join(f"{x['ecole']} {_pct(x['part'])}" for x in f["premieres"])
    lignes.append(f"- Distribution observée en {fil} ({BORNES}) [[{d['id']}]] : {tete}Les plus fréquentes : "
                  f"{premieres}. Ce n'est ni une chance individuelle ni un taux d'intégration (SCEI ne compte pas ceux "
                  "qui n'intègrent pas), et rien n'est publié par lycée.")
    valeurs.append({"valeur": float(f["part_5_premieres"]), "unite": "pct", "id": d["id"],
                    "cle": f"scei{m}.{fil}.part_5_premieres", "source_id": sid,
                    "libelle": f"Part des 5 premières écoles parmi les intégrés de {fil} (SCEI {m}, national)"})
    valeurs += [{"valeur": float(x["part"]), "unite": "pct", "id": d["id"], "cle": f"scei{m}.{fil}.part.{x['ecole']}",
                 "source_id": sid, "libelle": f"Part de {x['ecole']} parmi les intégrés de {fil} (SCEI {m}, national)"}
                for x in f["premieres"]]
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


def _bloc_arrete(voie: str, enrs: dict) -> tuple[list[str], list[str]]:
    """La 2e année d'une voie scientifique, citée de sa source (arrêté, ou page du ministère pour la TB)."""
    a = CHAINE["arrete"]["voies"][voie]
    fils = list(a["deuxiemes_annees"])
    e = _enr(f"arrete1995|{voie}|deuxieme_annee", "deuxieme_annee", "arrete_1995", a["phrase"])
    enrs[e["id"]] = e
    if a["article"] == "2":       # « (VOIE) conduit en seconde année à ... » : la phrase nomme les 2e années
        lignes = [f"1. 2e année [[{e['id']}]] : « {a['phrase']} »"]
    else:                          # même nom en 2e année (art. 10 à 12 ; page du ministère pour la TB)
        lignes = [f"1. 2e année : {', '.join(fils)}, du même nom que la 1re année. Source [[{e['id']}]] : « {a['phrase']} »"]
    c = a.get("complement")
    if c:
        k = _enr(f"{c['source']}|{voie}|seconde_annee", "deuxieme_annee", c["source"], c["phrase"])
        enrs[k["id"]] = k
        lignes.append(f"   Et [[{k['id']}]] : « {c['phrase']} »")
    if a.get("option"):
        o = _enr(f"arrete1995|{voie}|option", "condition_option", "arrete_1995", a["option"])
        enrs[o["id"]] = o
        lignes.append(f"   Condition [[{o['id']}]] : « {a['option']} »")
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
            for fil in fils:
                lignes += _bloc_scei(fil, enrs, valeurs, concours)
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
    return (f"   Dans ce lycée ({ly['etablissement']}) en 2025-2026 [[{e['id']}]] : "
            + (", ".join(ly["sur_place"]) if ly["sur_place"] else "aucune de ces 2e années")
            + (f" ; pas de {', '.join(manque)} sur place (elle se fait alors dans un autre lycée)." if manque else "."))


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


def _chaine_commerce(quoi: str, voie: str, fid: str | None, enrs: dict, commerce: dict,
                     concours: str | None) -> tuple[str, dict, list[dict]]:
    """ECG, ECT et une prépa de commerce non précisée : la phrase du ministère qui relie la voie aux banques BCE et
    Ecricome (page des CPGE, l. 19), puis les programmes de chaque banque avec leurs places 2026 (document du ministère,
    colonne « prépa », nœuds de la couche 1) et la fiche d'entrée après prépa qui porte la même ligne du document (`n`).
    Le document ne sépare pas l'ECG de l'ECT : les mêmes places sont rendues aux deux, et la chaîne le dit."""
    m = CHAINE["ministere"]
    valeurs: list[dict] = []
    lignes = [f"Suite d'études : {quoi}.", PHRASE_PREPA]
    e = _enr("esr|commerce_prepare_aux", "concours_de_la_voie", "esr_cpge", m["commerce_prepare_aux"])
    enrs[e["id"]] = e
    lignes.append(f"1. Concours [[{e['id']}]] : « {m['commerce_prepare_aux']} »")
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
            f_pl = sum(y["nombre"] for y in lignes_de_fiches(commerce, cid, p["n"])) if fiches else None
            if not fiches:
                t = f"{p['ecole_programme']} : {_n(p['places'])} (pas de fiche d'entrée après prépa dans ma base)"
            elif f_pl is not None and f_pl < p["places"]:
                t = (f"[{fiches[0]}] {p['ecole_programme']} : {_n(p['places'])} places tous campus, dont {_n(f_pl)} sur "
                     "le campus de la fiche")
            else:
                t = f"[{fiches[0]}] {p['ecole_programme']} : {_n(p['places'])}"
            progs.append(t)
            valeurs.append(_valeur_places(p["places"], ident("p", f"places2026|{cid}"), f"places2026.{cid}.{p['n']}",
                                          f"Places 2026 de {p['ecole_programme']} par {x['nom']} (document du ministère)",
                                          src["id"]))
        r = _enr(f"places2026|{cid}", "places_d_un_concours", src,
                 f"{x['nom']} : {x['places']} places, {len(x['ecoles'])} programmes : " + " ; ".join(progs))
        enrs[r["id"]] = r
        part = ("le document ne sépare pas l'ECG de l'ECT" if sabotage() != "prepa_ect_part_inventee"
                else "dont la part réservée à l'ECT")
        lignes.append(f"{k}. Places offertes en 2026 aux candidats de prépa par {x['nom']} [[{r['id']}]] (fiche du concours "
                      f": [{cid}]) : "
                      f"{_n(x['places'])} places sur {len(x['ecoles'])} programmes (document du ministère des places "
                      f"2026, colonne « prépa » ; {part}). Places par programme : " + " ; ".join(progs) + ".")
        valeurs.append(_valeur_places(x["places"], r["id"], f"places2026.{cid}.total",
                                      f"Places 2026 offertes par {x['nom']} aux candidats de prépa", src["id"]))
        k += 1
    lignes.append("Une fiche d'école : lire_fiche sur son id. Épreuves et dates des concours : non connues de ma base.")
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
