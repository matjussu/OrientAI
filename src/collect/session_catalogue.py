"""Lignes de session pilotées par un catalogue Parcoursup (vague 1, ordre 2026-11-16-1340).

Conception : `docs/catalogue/CONCEPTION-repetition-2026.md`.

La chaîne de construction lit ses formations Parcoursup dans les jeux des statistiques de session
(`parcoursup_2025`, `parcoursup_apprentissage_2025`). Ces jeux paraissent des mois après l'ouverture d'une session ; le
catalogue (`fr-esr-cartographie_formations_parcoursup`) paraît le jour de l'ouverture. Ce module écrit, à partir du
catalogue de l'année N et des jeux de session 2025, deux fichiers au format exact des jeux de session :
- une formation du catalogue présente en 2025 : sa ligne de 2025, entière (ses chiffres restent ceux de la session
  2025, et le disent) ;
- une formation neuve : une ligne au descriptif seul, aucun chiffre ;
- une formation de 2025 absente du catalogue : aucune ligne.

Une neuve est classée (filière et intitulés de groupe) par le `code_formation` du catalogue, appris sur les formations
présentes aux deux années, à défaut sur les formations de 2025 sorties du catalogue, à défaut par une ligne relue de
`data/reference/catalogue/classement_neuves.csv` (B445, docs/catalogue/b445/LECTURE-B445.md) ; elle hérite des champs de son établissement (même UAI, même fichier) quand il existait en
2025. Ce qui ne peut pas être établi reste vide ; une neuve dont la filière ne peut pas être établie n'a pas de ligne,
et elle est comptée avec son motif dans le rapport. Rien n'est deviné.

`chemin_session(espace)` est le seul point d'accès des modules de la chaîne : sans `ORIENTIA_CATALOGUE`, il rend le
fichier brut 2025 vérifié contre le verrou (comportement d'avant, à l'octet) ; avec `ORIENTIA_CATALOGUE=<N>`, le
fichier écrit par ce module, vérifié contre son manifeste.

Leviers de falsification (règle 9), `ORIENTIA_SABOTAGE_CATALOGUE`, jamais posé hors des tests :
- `defaut` : le chemin par défaut rend un fichier privé de sa dernière ligne ;
- `ligne` : une ligne de 2025 absente du catalogue est gardée ;
- `chiffre` : une neuve reçoit le taux d'accès d'une formation de 2025 de même code ;
- `classement` : un code ambigu est tranché au premier candidat ;
- `mention_commune` : la règle du groupe le plus fréquent s'applique même quand filière ou mention diffèrent ;
- `table` : une ligne de classement non relue est appliquée ;
- `raison` : une neuve déjà au catalogue précédent n'est pas reconnue (sa raison dirait « nouvelle ») ;
- `selection` : la mention « épreuves de sélection » du catalogue n'est pas lue (la neuve reste sans sélectivité).

Usage :
    python -m src.collect.session_catalogue --annee 2026 [--sortie data/processed]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import tempfile
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

from src.collect.sources_officielles import RACINE, chemin_verifie

SORTIE_DEFAUT = RACINE / "data/processed"
SESSION_SOURCE = "2025"
BRUTS = {"psup": "parcoursup_2025", "app": "parcoursup_apprentissage_2025"}
GROUPE = ("fili", "form_lib_voe_acc", "fil_lib_voe_acc")
# Champs qui ne dépendent que de l'établissement : une seule valeur par UAI dans chaque fichier de 2025 (mesuré le
# 16/11 sur 4 058 UAI Parcoursup et 3 896 UAI apprentissage, 0 UAI à valeurs multiples pour chacun de ces champs).
CHAMPS_ETABLISSEMENT = ("g_ea_lib_vx", "contrat_etab", "dep", "dep_lib", "region_etab_aff", "acad_mies", "ville_etab",
                        "etablissement_id_paysage", "acad_mies_id", "region_etab_aff_id")
RAISON_NEUVE = ("formation nouvelle du catalogue {annee} : les chiffres de sa première session ne sont pas encore "
                "publiés")
# B445 (défaut trouvé le 17/11, décision Jarvis du 16/11) : 106 neuves du catalogue 2026 étaient déjà au catalogue 2025,
# absentes des chiffres de la session 2025. Elles ne sont pas nouvelles : Parcoursup n'a pas publié leurs chiffres.
RAISON_NON_PUBLIES = "chiffres non publiés par Parcoursup pour cette formation (session {session})"
# Valeur « sélective » de `select_form` dans chaque jeu de session, et mention du catalogue qui la porte (sans accents,
# comparée par `norme`).
SELECTIVE = {"psup": "formation sélective", "app": "True"}
EPREUVES_DE_SELECTION = "epreuves de selection"


def sabotage() -> str | None:
    return os.environ.get("ORIENTIA_SABOTAGE_CATALOGUE") or None


def norme(t: str | None) -> str:
    t = unicodedata.normalize("NFKD", (t or "").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def lire(p: Path) -> tuple[list[str], list[dict]]:
    with open(p, encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f, delimiter=";")
        return list(r.fieldnames or []), list(r)


def chemin_session(espace: str) -> Path:
    """Fichier des lignes de session de `espace` (« psup » ou « app ») que la chaîne doit lire."""
    annee = os.environ.get("ORIENTIA_CATALOGUE")
    if not annee:
        chemin = chemin_verifie(BRUTS[espace])
        if sabotage() == "defaut":
            tmp = Path(tempfile.mkdtemp()) / chemin.name
            lignes = chemin.read_bytes().rstrip(b"\n").split(b"\n")
            tmp.write_bytes(b"\n".join(lignes[:-1]) + b"\n")
            return tmp
        return chemin
    sortie = Path(os.environ.get("ORIENTIA_CATALOGUE_DIR") or SORTIE_DEFAUT)
    chemin = sortie / f"session_catalogue_{annee}_{espace}.csv"
    manifeste = json.loads((sortie / f"session_catalogue_{annee}.manifest.json").read_text(encoding="utf-8"))
    if manifeste["sorties"][espace]["sha256"] != sha256(chemin):
        raise RuntimeError(f"{chemin.name} ne correspond plus à son manifeste : relancer session_catalogue")
    return chemin


def catalogue_demande() -> dict | None:
    """Pour le manifeste de la base : l'année du catalogue demandé et l'empreinte du manifeste de ses lignes."""
    annee = os.environ.get("ORIENTIA_CATALOGUE")
    if not annee:
        return None
    sortie = Path(os.environ.get("ORIENTIA_CATALOGUE_DIR") or SORTIE_DEFAUT)
    return {"annee": annee, "manifeste_sha256": sha256(sortie / f"session_catalogue_{annee}.manifest.json")}


def catalogue_de_la_base(con) -> dict | None:
    """Catalogue demandé à la construction de cette base (`{"annee", "manifeste_sha256"}`, `meta.entrees.catalogue`),
    None sans catalogue."""
    ligne = con.execute("SELECT valeur FROM meta WHERE cle = 'entrees'").fetchone()
    return (json.loads(ligne[0]) if ligne else {}).get("catalogue")


def fiches_du_catalogue(con=None) -> dict[str, set[str]] | None:
    """Pour les contrôles de la base : ids de fiche sortis du catalogue demandé et ids neufs qu'il a classés ; None
    sans catalogue demandé (les contrôles gardent alors leur sens d'avant, à l'identique).

    Avec `con` (une base construite) : le catalogue est celui de la base (`meta.entrees.catalogue`), jamais celui de
    l'environnement de celui qui relit. Le 17/11, T-ECO-PERIMETRE et T-CATALOGUE-RAISON lisaient ORIENTIA_CATALOGUE :
    la base du train 1 était verte dans sa passe de contrôle et rouge dans tests/test_eco_gestion_lot1.py, lancé sans
    la variable (même défaut que T-METIER-DECIDE, corrigé par Claudette 1). Les listes sont relues dans le fichier ids
    du dossier du catalogue, dont le manifeste doit porter l'empreinte gardée par la base : fichier absent ou empreinte
    différente, c'est une erreur, jamais un None silencieux. Sans `con` (pendant la construction) : l'environnement."""
    if con is not None:
        cat = catalogue_de_la_base(con)
        if not cat:
            return None
        annee = cat["annee"]
        sortie = Path(os.environ.get("ORIENTIA_CATALOGUE_DIR") or SORTIE_DEFAUT)
        manifeste = sortie / f"session_catalogue_{annee}.manifest.json"
        if not manifeste.exists() or sha256(manifeste) != cat.get("manifeste_sha256"):
            raise ValueError(f"catalogue {annee} de la base introuvable ou différent dans {sortie} (manifeste "
                             f"{cat.get('manifeste_sha256', '')[:12]} attendu) : poser ORIENTIA_CATALOGUE_DIR")
    else:
        annee = os.environ.get("ORIENTIA_CATALOGUE")
        if not annee:
            return None
        sortie = Path(os.environ.get("ORIENTIA_CATALOGUE_DIR") or SORTIE_DEFAUT)
    ids = json.loads((sortie / f"session_catalogue_{annee}.ids.json").read_text(encoding="utf-8"))
    pref = {"psup": "psup:", "app": "psup_app:"}
    return {"sorties": {pref[e] + g for e, v in ids["ids_sortis"].items() for g in v},
            "neuves": {pref[e] + g for e, v in ids["ids_neuves"].items() for g in v},
            # Fichier d'avant B445 : clé absente, ensemble vide (la raison « formation nouvelle » vaut alors pour toutes).
            "sans_chiffres_publies": {pref[e] + g for e, v in ids.get("ids_sans_chiffres_publies", {}).items()
                                      for g in v}}


def controler_raisons(con) -> dict[str, list]:
    """T-CATALOGUE-RAISON (B445) : une neuve en base dit pourquoi ses chiffres de 2025 manquent, et la raison suit la
    présence de sa formation au catalogue de 2025, relue ici dans le brut verrouillé, pas dans la liste écrite par
    `construire` (un défaut de la liste ne doit pas rendre le contrôle aveugle). Vide sans catalogue demandé."""
    fc = fiches_du_catalogue(con)
    if not fc:
        return {}
    prec = {li["gta"] for li in lire(chemin_verifie(f"cartographie_parcoursup_{SESSION_SOURCE}"))[1] if li.get("gta")}
    # M13 de la relecture de la prod : une neuve qui a des chiffres publiés avant 2025, lus dans la base elle-même,
    # n'est pas « nouvelle » ; sa raison dit qu'elle était présente avant.
    anciennes = {i for (i,) in con.execute("SELECT DISTINCT id FROM valeur WHERE statut = 'disponible' "
                                           "AND session IN ('2023', '2024')")}
    fautes, vues = [], set()
    for id_, raison in con.execute(
            "SELECT id, raison FROM valeur WHERE statut = 'non_disponible' AND session = ? "
            "AND raison LIKE 'formation absente des données Parcoursup %'", (SESSION_SOURCE,)):
        if id_ not in fc["neuves"]:
            continue
        vues.add(id_)
        attendu = ("chiffres non publiés" if id_.split(":", 1)[1] in prec else
                   "présente dans celles de" if id_ in anciennes else "nouvelle au catalogue")
        if attendu not in raison:
            fautes.append((id_, f"raison {raison!r}, attendu « {attendu} »"))
    if fc["neuves"] and not vues:     # une preuve portant sur zéro fiche doit échouer
        fautes.append(("*", "aucune neuve en base ne porte de raison de chiffres absents"))
    # Revue des 20 fiches du 17/11 (décision de Jarvis) : sur une vraie nouvelle (absente du catalogue de 2025), un
    # chiffre de session 2025 d'une page publique dit qu'il n'y a pas encore eu de session, jamais « page non relevée ».
    vues_page = set()
    for id_, raison in con.execute(
            "SELECT id, raison FROM valeur WHERE statut = 'non_disponible' AND session = ? "
            "AND source_id = 'page_publique_parcoursup'", (SESSION_SOURCE,)):
        if id_ not in fc["neuves"] or id_.split(":", 1)[1] in prec:
            continue
        vues_page.add(id_)
        attendu = "présente dans celles de" if id_ in anciennes else "pas encore de session"
        if attendu not in (raison or ""):
            fautes.append((id_, f"page publique : raison {raison!r}, attendu « {attendu} »"))
    if fc["neuves"] and not vues_page:
        fautes.append(("*", "aucune nouvelle en base ne porte de chiffre de page publique absent"))
    return {"T-CATALOGUE-RAISON": fautes[:5] + ([("...", f"{len(fautes)} fautes")] if len(fautes) > 5 else [])} \
        if fautes else {}


def chemin_cartographie() -> Path:
    """Catalogue dont la chaîne lit les intitulés et les identifiants Paysage : celui de N si demandé, sinon 2025."""
    return chemin_verifie(f"cartographie_parcoursup_{os.environ.get('ORIENTIA_CATALOGUE') or SESSION_SOURCE}")


def paysage_par_gta() -> dict[str, str]:
    """Identifiant Paysage de l'établissement de chaque formation : celui du catalogue lu, et à défaut celui du
    catalogue 2025 pour la même formation. Mesure du 16/11 : le catalogue 2026 a perdu l'identifiant de 200 formations
    présentes en 2025 (59 à l'université de Brest, 48 à Montpellier Paul-Valéry...) et n'en a changé que 2 ; sans repli,
    leur insertion se décroche (T-COHERENCE, T-RESUME). Sans catalogue demandé, le repli est le fichier lui-même."""
    def lire_paysage(p: Path) -> dict[str, str]:
        return {li["gta"]: li["etablissement_id_paysage"] for li in lire(p)[1] if li.get("etablissement_id_paysage")}

    paysage = lire_paysage(chemin_verifie(f"cartographie_parcoursup_{SESSION_SOURCE}"))
    if os.environ.get("ORIENTIA_CATALOGUE"):
        paysage.update(lire_paysage(chemin_cartographie()))
    return paysage


def noms_parcoursup_par_gta() -> dict[str, tuple[str, str]]:
    """B733 : le nom d'une formation tel que Parcoursup l'affiche, par code : (`etab_nom`, `nm`) du catalogue lu, mot pour
    mot, les blancs seuls normés (espaces doubles, insécables, tabulation). Pas de repli sur un autre catalogue : le nom
    est celui de la session que la base sert. Mesure du 29/11 (ref/b733-mesure-2026-11-29/titre_contre_carto.py) : sur
    les 3 190 pages publiques en cache présentes au catalogue 2026, le libellé de formation de la page est `nm`, 3 190 sur
    3 190, et le titre contient `nm` et, hors 48 écoles de santé à la mise en page différente, `etab_nom`. Les deux champs
    sont nécessaires : le programme passe de l'un à l'autre d'une année à l'autre (EFREI 30824, PROPOSITION.md §4)."""
    def blancs(s: str | None) -> str:
        return " ".join((s or "").split())
    return {li["gta"]: (blancs(li.get("etab_nom")), blancs(li.get("nm"))) for li in lire(chemin_cartographie())[1]}


TABLE_CLASSEMENT = RACINE / "data/reference/catalogue/classement_neuves.csv"
RESTE = "{reste}"


@dataclass
class LigneTable:
    id: str
    critere: str            # « gta » (une fiche) ou « prefixe_nom » (une famille, mesurée sur 2025)
    valeur: str
    espace: str             # « psup », « app » ou « * »
    groupe: tuple[str, str, str]


def charger_table(chemin: Path = TABLE_CLASSEMENT) -> list[LigneTable]:
    """Lignes de classement des neuves dont le code est inconnu en 2025 (B445). Seules les lignes valides et relues
    comptent ; une ligne mal formée arrête tout."""
    if not Path(chemin).exists():
        return []
    lignes = []
    for x in lire(Path(chemin))[1]:
        if x["critere"] not in ("gta", "prefixe_nom") or x["espace"] not in ("psup", "app", "*"):
            raise ValueError(f"{Path(chemin).name} : ligne {x['id']} mal formée ({x['critere']!r}, {x['espace']!r})")
        if RESTE in x["fil_lib_voe_acc"] and x["critere"] != "prefixe_nom":
            raise ValueError(f"{Path(chemin).name} : ligne {x['id']}, {RESTE} hors d'une ligne par préfixe")
        valide = x["statut"] == "valide" and x["relu_par"].strip() and x["relu_le"].strip()
        if x["statut"] == "valide" and not valide:
            raise ValueError(f"{Path(chemin).name} : ligne {x['id']} validée sans relecteur")
        if valide or sabotage() == "table":
            lignes.append(LigneTable(x["id"], x["critere"], x["valeur"], x["espace"],
                                     (x["fili"], x["form_lib_voe_acc"], x["fil_lib_voe_acc"])))
    return lignes


class Classeur:
    """Filière et intitulés de groupe d'une neuve, appris sur les formations de 2025.

    Ordre (docs/catalogue/CONCEPTION-repetition-2026.md, section 3, et B445) : le code des formations présentes les
    deux années ; à défaut, le code des formations de 2025 sorties du catalogue ; à défaut, la table de classement."""

    def __init__(self, communes: list[tuple[dict, dict]], sorties_2025: list[tuple[str, dict]] = (),
                 table: list[LigneTable] | None = None):
        self.par_code: dict[str, Counter] = defaultdict(Counter)
        for cat, ligne in communes:
            self.par_code[cat["code_formation"]][tuple(ligne[c] for c in GROUPE)] += 1
        # B445 : un code dont toutes les formations ont quitté le catalogue reste connu par elles (code lu dans le
        # catalogue 2025). Mesure du 17/11 : code identique d'une année à l'autre pour 22 800 communes sur 23 012.
        self.par_code_2025: dict[str, Counter] = defaultdict(Counter)
        for code, ligne in sorties_2025:
            self.par_code_2025[code][tuple(ligne[c] for c in GROUPE)] += 1
        self.par_gta = {t.valeur: t for t in (table or []) if t.critere == "gta"}
        self.prefixes = sorted((t for t in (table or []) if t.critere == "prefixe_nom"), key=lambda t: -len(t.valeur))

    def _table(self, cat: dict) -> tuple[tuple | None, str]:
        espace = "app" if cat.get("app") else "psup"
        t = self.par_gta.get(cat["gta"])
        if t and t.espace in (espace, "*"):
            return t.groupe, f"table de classement ({t.id})"
        for t in self.prefixes:
            if t.espace in (espace, "*") and cat["nm"].startswith(t.valeur):
                reste = cat["nm"][len(t.valeur):].strip()
                if RESTE in t.groupe[2] and not reste:
                    continue
                return (t.groupe[0], t.groupe[1], t.groupe[2].replace(RESTE, reste)), f"table de classement ({t.id})"
        return None, "code_formation inconnu en 2025"

    def classer(self, cat: dict) -> tuple[tuple | None, str]:
        freq = self.par_code.get(cat["code_formation"])
        origine = "code"
        if not freq:
            freq = self.par_code_2025.get(cat["code_formation"])
            origine = "code des formations sorties en 2025"
        if not freq:
            return self._table(cat)
        candidats = set(freq)
        if len(candidats) == 1:
            return next(iter(candidats)), "code univoque" if origine == "code" else f"{origine}, univoque"
        if sabotage() == "classement":
            return sorted(candidats)[0], "code ambigu, premier candidat (sabotage)"
        nom = norme(cat["nm"])
        # Le plus souvent, un même code couvre une formation et sa version d'accès santé : le nom au catalogue dit
        # laquelle (« Accès Santé (LAS) », « PASS »). Règle contrôlée sur les formations présentes les deux années
        # (`valider`), jamais appliquée sans ce contrôle.
        mots = f" {nom} "
        if " pass " in mots or "parcours d acces specifique sante" in nom:
            voulu = {"PASS"}
        elif "acces sante" in nom or " las " in mots:
            voulu = {"Licence_Las"}
        else:
            voulu = None
        retenus = sorted(c for c in candidats if (c[0] in voulu if voulu else c[0] not in ("PASS", "Licence_Las")))
        if len(retenus) == 1:
            return retenus[0], "code ambigu, tranché par l'accès santé"
        par_intitule = [c for c in (retenus or sorted(candidats)) if norme(c[2]) and norme(c[2]) in nom]
        if len(par_intitule) == 1:
            return par_intitule[0], "code ambigu, tranché par l'intitulé"
        # B445 : candidats de même filière et même filière détaillée (la mention d'une licence), qui ne diffèrent que
        # par le groupe disciplinaire. Mesure du 17/11 sur les 1 270 licences ambiguës de 2025
        # (docs/catalogue/mesures/b445_temoins.py, b445_lecteurs_du_groupe.json) : le groupe le plus fréquent est faux 156 fois, et tous les
        # lecteurs du groupe dans la chaîne (règles de domaine, cascade vers l'inclusion, type_l4) lisent la même chose
        # 1 270 fois sur 1 270. Égalité de fréquence : premier dans l'ordre alphabétique.
        if retenus and (len({(c[0], c[2]) for c in retenus}) == 1 or sabotage() == "mention_commune"):
            return min(retenus, key=lambda c: (-freq[c], c)), "code ambigu, mention commune (groupe le plus fréquent)"
        return None, f"code ambigu ({len(candidats)} candidats, {len(retenus)} par l'accès santé)"

    def valider(self, communes: list[tuple[dict, dict]]) -> dict:
        """Témoin : la règle des codes ambigus, jouée sur les formations dont on connaît la vraie filière (2025).
        `fausses` compte un triplet faux ; `fausses_filiere` une filière ou une filière détaillée fausse, la seule faute
        que lisent les modules de la chaîne pour une licence (B445)."""
        c = Counter()
        for cat, ligne in communes:
            if len(self.par_code.get(cat["code_formation"], ())) < 2:
                continue
            groupe, motif = self.classer(cat)
            vrai = tuple(ligne[k] for k in GROUPE)
            c["ambigues"] += 1
            c["tranchees"] += groupe is not None
            c["justes"] += groupe == vrai
            c["fausses"] += groupe is not None and groupe != vrai
            c["fausses_filiere"] += groupe is not None and (groupe[0], groupe[2]) != (vrai[0], vrai[2])
        return dict(c)


def contrat_du_catalogue(tc: str | None) -> str:
    """Contrat d'un établissement inconnu en 2025, lu dans le catalogue (`tc`). Revue d'affichage du 17/11 : « Privés » était
    laissé vide, d'où 657 fiches au statut « Inconnu » (0 en prod). Mesure du 17/11 sur les formations des deux années :
    `tc` concorde avec le contrat de 2025 dans 23 038 cas sur 23 041."""
    t = (tc or "").strip()
    return "Public" if t == "Publics" else "Privé" if t.startswith("Privés") else ""


def construire(annee: str, catalogue: Path, sessions: dict[str, Path], precedent: Path | None = None,
               table: list[LigneTable] | None = None) -> tuple[dict, dict]:
    """`precedent` : le catalogue de la session des lignes (2025). Il donne le code des formations de 2025 sorties du
    catalogue N, et dit quelles neuves y étaient déjà (sans chiffres publiés). `table` : lignes de classement."""
    _, cat_lignes = lire(catalogue)
    cat = {li["gta"]: li for li in cat_lignes if li.get("gta")}
    cat_prec = {li["gta"]: li for li in lire(precedent)[1] if li.get("gta")} if precedent else {}
    entetes, par_gta = {}, {}
    for espace, p in sessions.items():
        entetes[espace], lignes = lire(p)
        par_gta[espace] = {li["cod_aff_form"]: li for li in lignes}

    communes = [(cat[g], par_gta[e][g]) for e in par_gta for g in par_gta[e] if g in cat]
    sorties_2025 = [(cat_prec[g]["code_formation"], par_gta[e][g]) for e in par_gta for g in par_gta[e]
                    if g not in cat and g in cat_prec]
    classeur = Classeur(communes, sorties_2025, table)
    temoin_classement = classeur.valider(communes)
    etab = {e: {} for e in par_gta}
    for e, lignes in par_gta.items():
        for li in lignes.values():
            etab[e].setdefault(li["cod_uai"].upper(), {c: li.get(c, "") for c in CHAMPS_ETABLISSEMENT})

    # Département d'une neuve dont l'établissement n'existait pas : le catalogue n'a que le nom ; le code et
    # l'académie viennent des lignes de 2025 du même fichier, où nom -> code et code -> académie sont univoques
    # (mesuré le 16/11 : 0 nom ambigu sur 106 et 102, 0 code à plusieurs académies). Noms comparés sans accents.
    dep_par_nom, acad_par_dep = {e: {} for e in par_gta}, {e: {} for e in par_gta}
    for e, lignes in par_gta.items():
        noms, acads = defaultdict(set), defaultdict(set)
        for li in lignes.values():
            noms[norme(li.get("dep_lib"))].add(li.get("dep", ""))
            acads[li.get("dep", "")].add(li.get("acad_mies", ""))
        # Un nom vide n'apprend rien (une ligne corse de 2025 a un code sans nom).
        dep_par_nom[e] = {k: next(iter(v)) for k, v in noms.items() if k and len(v) == 1}
        acad_par_dep[e] = {k: next(iter(v)) for k, v in acads.items() if len(v) == 1}

    sorties = {e: [] for e in par_gta}
    rapport = {"annee": annee, "motifs_neuves": Counter(), "gardees": Counter(), "neuves": Counter(), "non_classees": Counter(),
               "non_classees_par_type": Counter(), "sorties": {}, "neuves_etab_inconnu": Counter(),
               "ids_sortis": {}, "ids_non_classes": [], "ids_neuves": {"psup": [], "app": []}, "temoin_classement_sur_2025": temoin_classement,
               # B445 : neuves dont le gta était déjà au catalogue précédent, absentes des chiffres publiés de sa session
               "ids_sans_chiffres_publies": {"psup": [], "app": []}, "neuves_sans_chiffres_publies": Counter()}
    for g, c in cat.items():
        espace = "app" if c["app"] else "psup"
        if g in par_gta[espace]:
            sorties[espace].append(dict(par_gta[espace][g]))
            rapport["gardees"][espace] += 1
            continue
        groupe, motif = classeur.classer(c)
        rapport["motifs_neuves"][motif.split(" (")[0]] += 1
        if groupe is None:
            rapport["non_classees"][motif.split(" (")[0]] += 1
            rapport["non_classees_par_type"][c["tf"]] += 1
            rapport["ids_non_classes"].append(g)
            continue
        ligne = {k: "" for k in entetes[espace]}
        ligne.update({"session": annee, "cod_aff_form": g, "cod_uai": c["etab_uai"], "lib_for_voe_ins": c["nm"],
                      "lib_comp_voe_ins": f"{c['etab_nom']} - {c['nm']}", "lien_form_psup": c["fiche"],
                      "g_olocalisation_des_formations": c["etab_gps"]})
        ligne.update(dict(zip(GROUPE, groupe)))
        heritage = etab[espace].get(c["etab_uai"].upper())
        if heritage:
            ligne.update({k: v for k, v in heritage.items() if k in ligne})
        else:
            dep = dep_par_nom[espace].get(norme(c["departement"]))
            motif = None if dep else "département non établi"
            if dep and not c["commune"].strip():
                motif = "commune absente du catalogue"
            if motif:
                rapport["non_classees"][motif] += 1
                rapport["non_classees_par_type"][c["tf"]] += 1
                rapport["ids_non_classes"].append(g)
                continue
            rapport["neuves_etab_inconnu"][espace] += 1
            ligne.update({"dep": dep, "acad_mies": acad_par_dep[espace].get(dep, "")})
            ligne.update({"g_ea_lib_vx": c["etab_nom"], "ville_etab": c["commune"], "dep_lib": c["departement"],
                          "region_etab_aff": c["region"],
                          "contrat_etab": contrat_du_catalogue(c["tc"])})
            if "etablissement_id_paysage" in ligne:
                ligne["etablissement_id_paysage"] = c["etablissement_id_paysage"]
        # M4 de la relecture de la prod : le catalogue ne dit la sélectivité que par « Des épreuves de sélection sont
        # mises en place » (colonne `aut`, parfois accolée à une autre mention). Mesure du 18/11/2026 sur les gta
        # présents aux deux années : 3 399 lignes ainsi marquées, toutes « sélective » en 2025 (2 174 Parcoursup,
        # 1 225 apprentissage), aucune « non sélective ». Sans la mention, rien n'est dit : la colonne reste vide.
        if "select_form" in ligne and EPREUVES_DE_SELECTION in norme(c.get("aut")) and sabotage() != "selection":
            ligne["select_form"] = SELECTIVE[espace]
        if sabotage() == "chiffre":
            soeur = next((li for (cc, li) in communes if cc["code_formation"] == c["code_formation"]), None)
            if soeur and "taux_acces_ens" in ligne:
                ligne["taux_acces_ens"] = soeur.get("taux_acces_ens", "")
        sorties[espace].append(ligne)
        rapport["neuves"][espace] += 1
        rapport["ids_neuves"][espace].append(g)
        if g in cat_prec and sabotage() != "raison":
            rapport["ids_sans_chiffres_publies"][espace].append(g)
            rapport["neuves_sans_chiffres_publies"][espace] += 1

    for e in par_gta:
        absentes = [g for g in par_gta[e] if g not in cat]
        rapport["sorties"][e] = len(absentes)
        rapport["ids_sortis"][e] = sorted(absentes)
        if sabotage() == "ligne" and absentes:
            sorties[e].append(dict(par_gta[e][absentes[0]]))
    return {"entetes": entetes, "sorties": sorties}, rapport


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--annee", required=True)
    ap.add_argument("--sortie", type=Path, default=SORTIE_DEFAUT)
    args = ap.parse_args(argv)
    catalogue = chemin_verifie(f"cartographie_parcoursup_{args.annee}")
    sessions = {e: chemin_verifie(n) for e, n in BRUTS.items()}
    precedent = chemin_verifie(f"cartographie_parcoursup_{SESSION_SOURCE}")
    fichiers, rapport = construire(args.annee, catalogue, sessions, precedent, charger_table())
    args.sortie.mkdir(parents=True, exist_ok=True)
    manifeste = {
        "commande": f"python -m src.collect.session_catalogue --annee {args.annee}",
        "conception": "docs/catalogue/CONCEPTION-repetition-2026.md",
        "entrees": {f"cartographie_parcoursup_{args.annee}": sha256(catalogue),
                    **{n: sha256(sessions[e]) for e, n in BRUTS.items()},
                    f"cartographie_parcoursup_{SESSION_SOURCE}": sha256(precedent),
                    "table_classement": sha256(TABLE_CLASSEMENT) if TABLE_CLASSEMENT.exists() else None,
                    "verrou": sha256(RACINE / "data/reference/sources_officielles.json")},
        "session_des_chiffres_gardes": SESSION_SOURCE,
        "raison_chiffres_neuves": RAISON_NEUVE.format(annee=args.annee),
        "raison_chiffres_non_publies": RAISON_NON_PUBLIES.format(session=SESSION_SOURCE),
        "sabotage": sabotage(),
        "sorties": {},
        "rapport": {k: (dict(v) if isinstance(v, Counter) else v) for k, v in rapport.items()
                    if k not in ("ids_sortis", "ids_non_classes", "ids_neuves", "ids_sans_chiffres_publies")},
    }
    for e, lignes in fichiers["sorties"].items():
        chemin = args.sortie / f"session_catalogue_{args.annee}_{e}.csv"
        with open(chemin, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fichiers["entetes"][e], delimiter=";", extrasaction="ignore")
            w.writeheader()
            w.writerows(lignes)
        manifeste["sorties"][e] = {"chemin": chemin.name, "lignes": len(lignes), "sha256": sha256(chemin)}
    (args.sortie / f"session_catalogue_{args.annee}.ids.json").write_text(
        json.dumps({"ids_sortis": rapport["ids_sortis"], "ids_non_classes": rapport["ids_non_classes"],
                    "ids_neuves": rapport["ids_neuves"], "ids_sans_chiffres_publies": rapport["ids_sans_chiffres_publies"]},
                   ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (args.sortie / f"session_catalogue_{args.annee}.manifest.json").write_text(
        json.dumps(manifeste, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifeste["rapport"], ensure_ascii=False, indent=1))
    print({e: v["lignes"] for e, v in manifeste["sorties"].items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
