"""Lot prépas (ordre 2026-10-09-1335 ; décisions de Matteo 11993, 11998, 12001 ; D12 de Jarvis) : la chaîne d'une
prépa, servie par `suites` et par le refus de `metiers` sur une prépa, produite ici par UNE seule fonction (`chaine`).

Chaîne : voie de 1re année -> 2e année (arrêté de 1995, art. 2), étoilée ou non et sur place ou non (MESR) -> 3e année
possible (ministère) -> banques de concours de la 2e année et leurs écoles (SCEI, statistiques 2025) -> distribution
observée des intégrés (SCEI : dispersion d'abord, trois bornes). Une prépa ne mène jamais à un métier ici, et aucune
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
_SCEI_FICHIER = DOSSIER / "prepas_scei_2025.json"


def charger_scei(chemin: Path) -> dict | None:
    """Les données SCEI, ou None si le fichier est absent (retrait de SCEI : un seul geste, K-outil-4)."""
    return json.loads(chemin.read_text(encoding="utf-8")) if chemin.exists() else None


SCEI = charger_scei(_SCEI_FICHIER)
CS_ACCES = json.loads((DOSSIER / "cs_acces.json").read_text(encoding="utf-8"))

PHRASE_PREPA = ("Une classe préparatoire ne délivre pas de diplôme et ne mène pas directement à un métier : elle "
                "conduit en 2e année, puis aux concours des écoles.")
LIBELLE_A_REPRENDRE = ("Libellé à reprendre : « la [2e année] prépare aux concours de [banque], qui recrutent pour "
                       "[écoles] (SCEI, statistiques 2025) ». Jamais « mène à » une école, jamais une chance, jamais un "
                       "taux d'intégration.")
BORNES = "l'an passé (2025), au niveau national, tous lycées confondus, parmi ceux qui ont intégré via SCEI"
HORS_LOT = ("La chaîne de cette voie n'est pas encore relue dans ma base (sont relues : MPSI et MP2I, et les CUPGE "
            "par leur fiche).")
# M10d (relecture de la prod) : la phrase d'avant était du jargon de relecture (« relue dans ma base ») ; celle-ci est
# écrite pour l'élève. Les voies bio et techno (BCPST, TB, TPC : 68 fiches) n'ont aucune 2e année MP, MPI ou PSI : les
# classes étoilées « (MP*, MPI*, PSI*…) » ne leur sont plus servies (mesure du 17/11, relecture-prod/M10.md). Levier
# `prepa_generique_partout` : la phrase et les classes étoilées d'avant.
HORS_LOT_ELEVE = ("Je n'ai pas encore le détail de la suite de cette voie (2e année et concours qui lui sont propres) ; "
                  "je l'ai pour MPSI et MP2I, et pour les CUPGE par leur fiche.")
VOIES_SANS_ETOILE = frozenset({"BCPST", "TB", "TPC"})
# Un CUPGE est un parcours de licence d'université : la phrase des CPGE (« ne délivre pas de diplôme ») n'y est pas établie.
PHRASE_CUPGE = ("Un CUPGE est un parcours d'université qui prépare aux grandes écoles ; ce qu'il prépare dépend de "
                "l'université, et aucun métier n'est relié à ce parcours dans ma base.")
ECOLES_MAX = 60


def _norme(texte: str) -> str:
    s = unicodedata.normalize("NFKD", (texte or "").lower()).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9*]+", " ", s)).strip()


_VOIES = {"MP2I": re.compile(r"\bmp2i\b|mathematiques physique ingenierie (et )?informatique"),
          "MPSI": re.compile(r"\bmpsi\b|mathematiques? physique (et )?sciences de l ingenieur")}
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
HORS_LOT_ECO_ELEVE = ("Je n'ai pas encore le détail de la suite de cette voie (2e année, concours des écoles de commerce, "
                      "banques BCE et Ecricome) ; je l'ai pour MPSI et MP2I, et pour les CUPGE par leur fiche.")
HORS_LOT_D = ("Je n'ai pas encore le détail de la suite de cette voie (2e année et concours qui lui sont propres) ; je "
              "l'ai pour MPSI et MP2I, et pour les CUPGE par leur fiche.")


# B212 (train P1, ordre 2026-10-27-1915) : la chaîne générique d'une fiche (classes étoilées, banques de la filière
# scientifique) ne vaut que pour une prépa entrée par une règle scientifique de la table A. Mesure du 27/10 sur la base L3
# (d85f7f1d4d0c, `SELECT filiere, domaine_regle FROM formation WHERE type = 'cpge'`) : M01 porte PCSI, MPSI, PTSI, BCPST,
# TSI, TB et TPC, I10 porte MP2I ; L01 à L03 les CPGE littéraires (Lettres, B/L, Saint-Cyr lettres, Chartes), E05 les
# voies éco. Test d'accès L3 (docs/couverture/l3/mesures/ACCES-l3.md) : psup:10024 (Lettres) et psup:11017 (B/L)
# recevaient MP*, PSI* et les banques X-ENS, Mines-Ponts. Une voie hors de ces règles et hors éco n'est pas relue.
REGLES_SCIENTIFIQUES = ("M01", "I10")
HORS_LOT_AUTRE = ("La suite de cette voie (2e année, concours, écoles) n'est pas encore relue dans ma base : sont relues "
                  "les voies MPSI et MP2I, et les CUPGE par leur fiche.")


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
_DEUXIEME = re.compile(r"(?:^| )(mpi|mp|psi)( ?\*| etoile)?(?= |$)")
_NIVEAUX = re.compile(r"\b(licence|master|bts|but|doctorat|deust|dut)\b")


def voie_demandee(texte: str | None) -> str | None:
    """« MPSI », « MP2I », « CUPGE », « CPGE » (une prépa sans voie dite), « 2e:MP » (une 2e année nommée), ou None.
    Une demande qui nomme un autre niveau (licence, master, BTS…) n'est pas une prépa."""
    n = _norme(texte)
    if not n or _NIVEAUX.search(n):
        return None
    for voie, motif in _VOIES.items():
        if motif.search(n):
            return voie
    if _CUPGE.search(n):
        return "CUPGE"
    if sabotage() != "prepa_eco_ignoree":
        for voie, motif in _VOIES_ECO.items():
            if motif.search(n) and (voie not in ("D1", "D2") or _CONTEXTE_D.search(n) or n == voie.lower()):
                return voie
        if _PREPA_ECO.search(n):
            return "ECO"
    if sabotage() != "prepa_litteraire_ignoree" and (
            _VOIES_LITT.search(n) or (_LITT_EN_CONTEXTE.search(n) and _CONTEXTE_D.search(n))):
        return "LITT"
    m = _DEUXIEME.search(n)
    if m and (len(n.split()) <= 3 or _CPGE.search(n)):
        return f"2e:{m.group(1).upper()}"
    if _CPGE.search(n):
        return "CPGE"
    return None


def est_prepa(fiche: dict | None) -> bool:
    return bool(fiche) and (fiche.get("type") in ("cpge", "cupge") or (fiche.get("intitule") or "").startswith("CUPGE - "))


def _source(cle: str) -> dict:
    s = (SCEI or {}).get("source") if cle == "scei_2025" else CHAINE["sources"][cle]
    return {"id": s["id"], "organisme": s["organisme"], "url": s["url"], "licence": s["licence"],
            "libelle": f"{s['organisme']} : « {s['libelle']} », {s['url']} (relevé le {s['releve']})"}


def _enr(cle: str, relation: str, source: str, texte: str, titre: str | None = None) -> dict:
    s = _source(source)
    return {"id": ident("p", cle), "relation": relation, "source": s, "url": s["url"], "titre": titre,
            "date_releve": None, "diplome": None, "diplomes": [], "metier": None, "niveau": None, "texte": texte,
            "liste_limitee": False, "voie_reliee": [], "valeurs": []}


def _banques(fil: str) -> list[dict]:
    return (SCEI or {}).get("filieres", {}).get(fil, {}).get("banques", [])


def _banque_demandee(concours: str, fil: str) -> dict | None:
    n = _norme(concours).replace("ccinp", "commun inp").replace("x ens", "polytechnique")
    mots = set(n.split()) - {"concours", "banque", "commun", "de", "des", "la", "le"}
    meilleures = []
    for b in _banques(fil):
        nb = set(_norme(b["banque"]).split())
        score = len(mots & nb)
        if score:
            meilleures.append((score, b))
    meilleures.sort(key=lambda x: -x[0])
    return meilleures[0][1] if meilleures else None


def _bloc_scei(fil: str, enrs: dict, valeurs: list, concours: str | None) -> list[str]:
    if SCEI is None:
        return []
    f = SCEI["filieres"][fil]
    lignes = []
    banques = f["banques"]
    if concours:
        b = _banque_demandee(concours, fil)
        if not b:
            return [f"- En {fil} : aucune banque de SCEI ne correspond à « {concours} » ; banques de cette 2e année : "
                    + ", ".join(x["banque"] for x in banques) + "."]
        e = _enr(f"scei2025|{fil}|{b['banque']}", "ecoles_d_une_banque", "scei_2025",
                 f"{fil}, {b['banque']} : " + " ; ".join(x["ecole"] for x in b["ecoles"]))
        enrs[e["id"]] = e
        noms = [x["ecole"] for x in b["ecoles"]][:ECOLES_MAX]
        reste = len(b["ecoles"]) - len(noms)
        lignes.append(f"- En {fil}, « {b['banque']} » recrute pour {len(b['ecoles'])} écoles ou voies d'école "
                      f"(intitulés de SCEI, ordre de SCEI, pas un classement) [[{e['id']}]] : " + " ; ".join(noms)
                      + (f" ; et {reste} autres" if reste else "") + ".")
        if b.get("site"):
            lignes.append(f"  Site officiel du concours : {b['site']}")
        return lignes
    e = _enr(f"scei2025|{fil}|banques", "banques_d_une_2e_annee", "scei_2025",
             f"{fil} : banques " + " ; ".join(f"{x['banque']} ({len(x['ecoles'])})" for x in banques))
    enrs[e["id"]] = e
    lignes.append(f"- Banques de concours ouvertes à la {fil} (SCEI, statistiques 2025) [[{e['id']}]], avec le nombre "
                  "d'écoles ou de voies d'école qui y recrutent : "
                  + " ; ".join(f"{x['banque']} ({len(x['ecoles'])})" for x in banques)
                  + ". Les écoles d'une banque : suites avec « concours ».")
    if sabotage() == "prepa_sans_dispersion":
        tete = ""
    else:
        tete = (f"{_n(f['integres_lignes_ecole'])} intégrés répartis sur {f['lignes_avec_integre']} écoles ou voies d'école "
                f"; les 5 premières pèsent {_pct(f['part_5_premieres'])}. ")
    d = _enr(f"scei2025|{fil}|distribution", "distribution_observee", "scei_2025",
             f"{fil} : {f['integres_lignes_ecole']} intégrés, {f['lignes_avec_integre']} écoles, 5 premières "
             f"{f['part_5_premieres']} %")
    enrs[d["id"]] = d
    premieres = " ; ".join(f"{x['ecole']} {_pct(x['part'])}" for x in f["premieres"])
    lignes.append(f"- Distribution observée en {fil} ({BORNES}) [[{d['id']}]] : {tete}Les plus fréquentes : "
                  f"{premieres}. Ce n'est ni une chance individuelle ni un taux d'intégration (SCEI ne compte pas ceux "
                  "qui n'intègrent pas), et rien n'est publié par lycée.")
    valeurs.append({"valeur": float(f["part_5_premieres"]), "unite": "pct", "id": d["id"],
                    "cle": f"scei2025.{fil}.part_5_premieres", "source_id": SCEI["source"]["id"],
                    "libelle": f"Part des 5 premières écoles parmi les intégrés de {fil} (SCEI 2025, national)"})
    valeurs += [{"valeur": float(x["part"]), "unite": "pct", "id": d["id"], "cle": f"scei2025.{fil}.part.{x['ecole']}",
                 "source_id": SCEI["source"]["id"],
                 "libelle": f"Part de {x['ecole']} parmi les intégrés de {fil} (SCEI 2025, national)"}
                for x in f["premieres"]]
    return lignes


def _n(x: int) -> str:
    return f"{x:,}".replace(",", "\u202f")


def _pct(x: float) -> str:
    return f"{x:g} %".replace(".", ",")


def _sans_scei(enrs: dict) -> list[str]:
    m = CHAINE["ministere"]
    e = _enr("esr|banques_filiere", "banques_filiere", "esr_cpge", m["banques_filiere"])
    enrs[e["id"]] = e
    return [f"- Banques de concours (pour toutes les voies scientifiques, pas par 2e année) [[{e['id']}]] : « "
            f"{m['banques_filiere']} »"]


def chaine(voie: str, fid: str | None = None, fiche: dict | None = None,
           concours: str | None = None) -> tuple[str, dict, list[dict]]:
    """(texte, meta, valeurs). `voie` : MPSI, MP2I, CUPGE, CPGE, « 2e:MP » ; `fid` et `fiche` : la fiche demandée."""
    enrs: dict[str, dict] = {}
    valeurs: list[dict] = []
    quoi = f"[{fid}] {fiche['intitule']}" if fid and fiche else {"CPGE": "classe préparatoire (CPGE), voie non précisée",
                                                                  "CUPGE": "cycle universitaire préparatoire (CUPGE)",
                                                                  "ECO": "classe préparatoire économique et commerciale",
                                                                  "LITT": "classe préparatoire littéraire"
                                                                  }.get(voie, voie.replace("2e:", "2e année "))
    if voie == "CUPGE":
        return _chaine_cupge(fid, [f"Suite d'études : {quoi}.", PHRASE_CUPGE], enrs)
    if (voie in VOIES_ECO or voie_eco_fiche(fiche)) and sabotage() != "prepa_eco_ignoree":
        return _chaine_eco(quoi, enrs, voie if voie in VOIES_ECO else voie_eco_fiche(fiche))
    if voie == "LITT" or (voie_non_scientifique(fiche) and sabotage() != "prepa_voie_non_scientifique_ignoree"):
        return _chaine_autre(quoi, fiche, enrs)
    lignes = [f"Suite d'études : {quoi}.", PHRASE_PREPA]
    m = CHAINE["ministere"]
    if voie in ("MPSI", "MP2I"):
        a = CHAINE["arrete"]["voies"][voie]
        e = _enr(f"arrete1995|{voie}|deuxieme_annee", "deuxieme_annee", "arrete_1995", a["phrase"])
        enrs[e["id"]] = e
        lignes.append(f"1. 2e année [[{e['id']}]] : « {a['phrase']} »")
        o = _enr(f"arrete1995|{voie}|option", "condition_option", "arrete_1995", a["option"])
        enrs[o["id"]] = o
        lignes.append(f"   Condition [[{o['id']}]] : « {a['option']} »")
        fils = [x for x in a["deuxiemes_annees"]]
    elif voie.startswith("2e:"):
        fils = [voie[3:]]
        lignes.append(f"1. 2e année : {fils[0]}.")
    else:
        fils = []
        voies = " ; ".join(f"{v} -> {', '.join(x['deuxiemes_annees'])}" for v, x in CHAINE["arrete"]["voies"].items())
        if fiche:
            hors = HORS_LOT if sabotage() == "prepa_generique_partout" else HORS_LOT_ELEVE
            lignes.append(f"1. Voie de cette fiche : {fiche.get('filiere') or '?'}. {hors}")
        else:
            lignes.append(f"1. La suite dépend de la voie de 1re année. Voies relues ici : {voies} (arrêté du "
                          "10/02/1995, art. 2) ; les autres voies ne sont pas encore relues dans ma base.")
    if not (fiche and fiche.get("filiere") in VOIES_SANS_ETOILE and sabotage() != "prepa_generique_partout"):
        et = CHAINE["arrete"]["etoile"]
        e = _enr("arrete1995|etoile", "classes_etoilees", "arrete_1995", et["phrase"])
        enrs[e["id"]] = e
        lignes.append(f"   Classes étoilées (MP*, MPI*, PSI*…) [[{e['id']}]] : l'arrêté les nomme « affectées d'une "
                      "étoile (*) », avec les mêmes horaires. Comment on y entre, et ce qu'elles changent aux concours : "
                      "non dit par ces sources.")
    if fid and fid in CHAINE["lycees"]["fiches"]:
        ly = CHAINE["lycees"]["fiches"][fid]
        e = _enr(f"mesr2025|{fid}", "deuxieme_annee_sur_place", "mesr_cpge",
                 f"{ly['etablissement']} ({ly['uai']}) : {', '.join(ly['sur_place'] or [])}")
        enrs[e["id"]] = e
        manque = [x for x in fils if x not in (ly["sur_place"] or []) and f"{x}*" not in (ly["sur_place"] or [])]
        lignes.append(f"   Dans ce lycée ({ly['etablissement']}) en 2025-2026 [[{e['id']}]] : "
                      + (", ".join(ly["sur_place"]) if ly["sur_place"] else "aucune de ces 2e années")
                      + (f" ; pas de {', '.join(manque)} sur place (elle se fait alors dans un autre lycée)."
                         if manque else "."))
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
            lignes.append(f"Source des concours : {_source('scei_2025')['libelle']}. Sites des concours : liens "
                          "officiels seulement.")
    else:
        lignes.append("3. Concours :")
        lignes += _sans_scei(enrs)
    meta = {"prepa": voie, "enregistrements": enrs, "nb": len(fils), "mentions_master": [],
            "scei": SCEI is not None, "deuxiemes_annees": fils}
    return "\n".join(lignes), meta, valeurs


def _chaine_eco(quoi: str, enrs: dict, voie: str | None = None) -> tuple[str, dict, list[dict]]:
    """Lot 1 éco-gestion : une prépa éco reçoit la phrase des CPGE et le cursus du ministère (page générale des CPGE,
    toutes voies), jamais les classes étoilées ni les banques scientifiques ; sa suite n'est pas dans la base. `voie` :
    ECG, ECT, D1, D2, ECO ou None (R7)."""
    m = CHAINE["ministere"]
    t = _enr("esr|troisieme_annee", "troisieme_annee", "esr_cpge", m["troisieme_annee"])
    enrs[t["id"]] = t
    hors = (HORS_LOT_ECO if sabotage() == "prepa_eco_phrase_avant"
            else HORS_LOT_D if voie in ("D1", "D2") else HORS_LOT_ECO_ELEVE)
    lignes = [f"Suite d'études : {quoi}.", PHRASE_PREPA, f"1. {hors}",
              f"2. Cursus et après la prépa sans concours [[{t['id']}]] : « {m['troisieme_annee']} »"]
    return "\n".join(lignes), {"prepa": "ECO", "enregistrements": enrs, "nb": 0, "mentions_master": [], "scei": False,
                               "deuxiemes_annees": []}, []


def _chaine_autre(quoi: str, fiche: dict | None, enrs: dict) -> tuple[str, dict, list[dict]]:
    """B212 : une prépa d'une voie ni scientifique ni éco reçoit la phrase des CPGE et le cursus du ministère (page
    générale des CPGE, toutes voies, comme `_chaine_eco`), jamais les classes étoilées ni les banques scientifiques."""
    m = CHAINE["ministere"]
    t = _enr("esr|troisieme_annee", "troisieme_annee", "esr_cpge", m["troisieme_annee"])
    enrs[t["id"]] = t
    lignes = [f"Suite d'études : {quoi}.", PHRASE_PREPA,
              (f"1. Voie de cette fiche : {fiche.get('filiere') or '?'}. {HORS_LOT_AUTRE}" if fiche
               else f"1. {HORS_LOT_AUTRE}"),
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
