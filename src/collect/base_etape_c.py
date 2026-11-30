"""Étape C : base structurée SQLite, dérivée du corpus B-2 (contrat results/donnee_etape_c/CONTRACT.md).

Une commande, déterministe, jamais éditée à la main :
- chiffres post-bac lus dans le corpus B-2 (décision Q6 = B de Matteo, 23/09/2026) ;
- coordonnées lues dans les bruts Parcoursup verrouillés (le corpus n'en porte pas) ;
- masters lus dans le brut MonMaster 2025 verrouillé (décision Q1) ;
- centres des communes lus dans le brut geo.api.gouv.fr verrouillé.

Sorties (hors git) : `data/processed/base_etape_c.sqlite`, son manifeste, l'export de
l'explorateur et le CSV pour tableur. Copie du manifeste dans `results/donnee_etape_c/`.

Levier de sabotage (audit, jamais en usage normal) : `ORIENTIA_SABOTAGE_C=<nom>`, voir
`SABOTAGES`. Un sabotage suffixe les sorties par `.sabote-<nom>` et n'écrase rien.

Usage :
    python -m src.collect.base_etape_c [--corpus data/processed/formations_etape_b2.json] [--sortie DIR]

En deux processus (chacun sous les 10 min d'une commande, ordre 2026-11-16-1340) :
    python -m src.collect.base_etape_c --corpus ... --sortie DIR --sans-controles   # écrit DIR/base_etape_c.sqlite.a_controler
    python -m src.collect.base_etape_c --sortie DIR --controler-seulement           # contrôle, puis promeut ou refuse
Les deux commandes doivent voir les mêmes variables `ORIENTIA_SABOTAGE_*` : le contrôleur refuse sinon. Les
contrôles et la promotion sont la même fonction (`controler_et_promouvoir`) que dans la commande en un seul processus.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import re
import sqlite3
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from zoneinfo import ZoneInfo

from src.base_c import (
    ALIAS_REGIONS, CLES, CLES_GRAPHE, REGIONS, SANS_SESSION, SCHEMA, SCHEMA_GRAPHE, haversine_km, normaliser_departement,
)
from src.collect import (controles_eco, graphe_annees_ouvertes, graphe_debouches, graphe_domaines, graphe_fiches_sise,
                         graphe_poursuites_onisep,
                         graphe_fil_maths,
                         graphe_insertion_nationale,
                         graphe_metiers, controles_domaine, sites_universite)
from src.collect import controles_v3b, ecoles_v3b
from src.collect.communes import ReferentielCommunes, cle_nom
from src.collect import jargon, session_catalogue
from src.collect.session_catalogue import catalogue_demande, chemin_session, noms_parcoursup_par_gta, paysage_par_gta
from src.collect.sources_officielles import RACINE, SOURCES, charger_verrou, chemin_verifie
from src.collect.inclusion import TABLE as TABLE_INCLUSION, Inclusion
from src.collect.mentions_decidees import MentionsDecidees
from src.collect.valeur_sourcee import SOURCES_LUES

CORPUS_DEFAUT = RACINE / "data/processed/formations_etape_b2.json"
SORTIE_DEFAUT = RACINE / "data/processed"
RESULTATS = RACINE / "results/donnee_etape_c"
TABLE_DOMAINES = RACINE / "data/reference/domaines_parcoursup.csv"
TABLE_TYPES = RACINE / "data/reference/types_etape_c.csv"
TABLE_CHAMPS = RACINE / "data/reference/champs_etape_c.csv"
# Lot L4 (ordre 2026-10-27-1555) : types neufs de la table des types (T15 à T25), posés sur les seules fiches entrées par le
# lot (domaine_regle « SPEC: »).
TYPES_L4 = frozenset({"efts", "deust", "dn_made", "dna", "ecole_art", "bpjeps", "dejeps", "fcil", "iep", "dsp"})
# Train P2 (B263, Matteo 13739) : raison d'inclusion d'une formation spécifique sans domaine sûr (ligne « aucun » de
# specifiques_nsf.csv). Étiquette INTERNE : la fiche entre sans rangement, se trouve par son nom, son type et son lieu,
# jamais par un filtre de domaine, et rien ne la dit à l'élève (src/v2/perimetre.py, src/api/fiches.py).
DOMAINE_NON_PRECISE = "non_precise"

# ── Périmètre : table `data/reference/domaines/inclusion.csv` (lot L0 de la couverture totale, ordre 2026-10-27-0900).
# Elle reprend ligne pour ligne les anciennes constantes (DOMAINES_DIRECTS, REGLES_MATHS, REGLES_ECO, EXCLUSIONS,
# SECTEURS_MASTERS, MENTIONS_MASTERS_EXCLUES), avec la décision qui fonde chacune ; ajouter un domaine = des lignes.
SUFFIXE_APPRENTISSAGE = " - en apprentissage"

# ── Pages publiques (concordance, contrat results/concordance/CONTRAT.md) ───────────────────
# Un champ dont le nom officiel commence par « page: » est lu dans le relevé des pages publiques, pas dans l'open data.
PREFIXE_PAGE = "page:"
CACHE_PAGES = RACINE / "data/raw/pages_publiques"
MANIFESTE_PAGES = RACINE / "results/concordance/manifeste_releve.json"
SOURCES_PAGES = {
    "page_publique_parcoursup": ("Fiches publiques Parcoursup (dossierappel.parcoursup.fr), relevé OrientAI",
                                 "https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation"),
    "page_publique_monmaster": ("Fiches publiques MonMaster (API publique de la fiche), relevé OrientAI",
                                "https://monmaster.gouv.fr/api/candidat/mm1/formations"),
}

# ── Leviers de sabotage de l'audit (contrat §11.6) ─────────────────────────────────────────
SABOTAGES = {
    "valeur": "deux taux d'accès 2025 modifiés (+1) : psup:7596 (témoin) et psup:11236 (gate C05)",
    "source": "la source d'une valeur disponible effacée de la table source",
    "portee": "un taux national de santé présenté comme propre à l'université",
    "geo": "une coordonnée décalée d'un degré de latitude (environ 111 km)",
    "perimetre": "périmètre remplacé par le classement par mots-clés de l'explorateur",
    "absent": "une ligne non disponible supprimée",
    "insee": "normalisation « 0NN » des départements d'apprentissage retirée",
    "departement_vide": "M20 : le nom du département d'un lieu n'est pas rempli depuis son code",
    "ancienne_dite_nouvelle": "M13 : une neuve à chiffres 2023 ou 2024 dite « nouvelle au catalogue »",
    "alternance_catalogue_datee_2025": "M13 : un « oui » d'alternance tiré du catalogue daté de la session 2025",
    "part_sur_zero": "M8 : une part sur un dénominateur nul gardée à 0 %",
    "jargon_affiche": "M19 : une raison d'absence remise à « page publique non relevée » avant les contrôles",
    "cause_affirmee": "point 1 (relecture V3b) : une raison d'absence remise à « effectif trop faible ou lycée hors dispositif »",
    "jeu_dans_source": "point 6 (relecture V3b) : les libellés de source gardent « jeu fr-esr-... »",
    "jumelles_gardees": "M15b : les lignes d'insertion vides jumelles d'une ligne pleine sont gardées",
    "raison_page_chiffre_partout": "M19 : la raison « chiffre publié... » aussi sur un champ texte",
    "lieu_incoherent_ignore": "M16 : un lieu dont le point est à plus de 30 km de sa commune n'est pas marqué",
    "repli_open_data_ignore": "M2 : page publique non relevée, l'open data 2025 n'est pas reprise",
    "null_muet": "une valeur NULL sans raison insérée (doit être refusée par les contraintes)",
    "insertion": "un taux d'emploi InserSup à 6 mois modifié (+1) : psup:7596, ligne 1",
    "indicateur_inconnu": "un indicateur d'insertion sans colonne ajouté (doit être refusé à la construction)",
    "alternance": "un lien d'alternance supprimé",
    "alternance_neuve_dite_non": "C4 : une formation absente de la session 2025 dite « pas en alternance »",
    "double_une_mention": "C5 : une double licence relue ne dit que sa première mention",
    "page_neuve_non_relevee": "une nouvelle du catalogue 2026 dite « page publique non relevée » sur sa session 2025",
    "table_orpheline": "une table que l'audit ne connaît pas ajoutée à la base",
    "concordance_valeur": "un chiffre de page publique modifié (+1) : candidats ayant postulé de psup:7596",
    "b31_prefixe_partout": "B31 : les règles de type sur l'intitulé passent en tête (798 PASS et LAS deviennent licence)",
    "sante_bloc_h4_seul": "lot PASS/LAS : bloc « Accès santé » lu sur le titre h4 seul (64 pages perdues au 10/10)",
    # Lot 1 éco-gestion (ordre 2026-10-22-1450) : src.collect.controles_eco.
    **controles_eco.SABOTAGES,
    # Lot L1 (ordre 2026-10-27-1200) : src.collect.controles_domaine (contrôle par fiche des BTS).
    **controles_domaine.SABOTAGES,
    # V3b couche 1 (ordre 2026-11-16-1340) : src.collect.ecoles_v3b.
    **ecoles_v3b.SABOTAGES,
    **controles_v3b.SABOTAGES_CONTROLE,
}

# Noms officiels des enveloppes d'insertion du corpus (contrat B v1.2) : InserJeunes (lycée pro, BTS) et
# InserSup (supérieur) ne partagent pas leurs définitions, chaque indicateur garde sa colonne.
# Inventaire mesuré le 23/09 sur formations_etape_b2.json : 3 102 lignes InserJeunes, 2 097 InserSup.
INDICATEURS_INSERTION = {
    "taux_emploi_6m", "taux_emploi_12m", "taux_poursuite_etudes",  # InserJeunes
    "taux_emploi_salarie_fr_6m", "taux_emploi_salarie_fr_12m", "taux_emploi_salarie_fr_18m",  # InserSup
    "taux_emploi_stable_12m", "salaire_median_net_12m_eur",  # InserSup
}
CLES_LIGNE_INSERTION = {"perimetre", "effectif_sortants", "effectif_poursuivants", "indicateurs", "non_diffuse"}


def _maintenant() -> str:
    return dt.datetime.now(ZoneInfo("Europe/Paris")).isoformat(timespec="seconds")


def sha256_fichier(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def lire_csv(p: Path, delim: str = ";") -> list[dict]:
    with p.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=delim))


def coord(texte: str | None) -> tuple[float, float] | None:
    try:
        la, lo = (float(x) for x in (texte or "").split(","))
    except ValueError:
        return None
    return la, lo


def chemin(obj, chemin_pointe: str):
    """Valeur à un chemin pointé (« a.b.c », « a.0 » pour un élément de liste) ; None si un maillon manque."""
    for morceau in chemin_pointe.split("."):
        if isinstance(obj, list) and morceau.isdigit() and int(morceau) < len(obj):
            obj = obj[int(morceau)]  # « fourchette_eur.0 » : borne basse d'une fourchette publiée
        elif isinstance(obj, dict) and morceau in obj:
            obj = obj[morceau]
        else:
            return None
    return obj


def par_espace(texte: str) -> dict[str, str]:
    """« psup=a|psup_app=b » -> {"psup": "a", "psup_app": "b"} ; texte sans « = » -> {"*": texte}."""
    if not texte:
        return {}
    if "=" not in texte:
        return {"*": texte}
    return dict(part.split("=", 1) for part in texte.split("|"))


# ── Tables de référence ────────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class RegleType:
    regle: str
    fili: str
    motif_type: re.Pattern | None
    type: str
    motif_intitule: re.Pattern | None = None


def charger_types(p: Path = TABLE_TYPES, sabotage: str | None = None) -> list[RegleType]:
    """Règles dans l'ordre de la table. B31 (lot PASS/LAS) : une règle peut lire l'intitulé (colonne `intitule`) ; ces
    règles sont rangées juste avant T99 et ne typent donc que ce qui tomberait en « autre ». Levier de l'audit
    `b31_prefixe_partout` : elles passent en tête, et retypent 798 PASS et LAS en licence (mesure du 10/10)."""
    regles = []
    for r in lire_csv(p):
        motif = None if r["type_formation"] == "*" else re.compile(r["type_formation"])
        intitule = re.compile(r["intitule"]) if r.get("intitule") else None
        regles.append(RegleType(r["regle"], r["fili"], motif, r["type"], intitule))
    if sabotage == "b31_prefixe_partout":
        regles = [r for r in regles if r.motif_intitule] + [r for r in regles if not r.motif_intitule]
    return regles


def type_court(regles: list[RegleType], fili: str | None, type_formation: str | None, intitule: str | None = None) -> str:
    return regle_de_type(regles, fili, type_formation, intitule).type


def regle_de_type(regles: list[RegleType], fili: str | None, type_formation: str | None,
                  intitule: str | None = None) -> RegleType:
    for r in regles:
        if r.fili != "*" and r.fili != fili:
            continue
        if r.motif_type is not None and not r.motif_type.search(type_formation or ""):
            continue
        if r.motif_intitule is not None and not r.motif_intitule.search(intitule or ""):
            continue
        return r
    raise ValueError(f"aucune règle de type pour {fili!r} / {type_formation!r}")  # T99 attrape tout


def charger_champs(p: Path = TABLE_CHAMPS) -> dict[str, dict]:
    return {r["champ"]: r for r in lire_csv(p)}


def champ_s_applique(c: dict, espace: str, type_: str) -> bool:
    if espace not in c["espaces"].split(","):
        return False
    return not c["types"] or type_ in c["types"].split(",")


def sessions_du_champ(c: dict, espace: str) -> list[str]:
    s = c["sessions"]
    if s == SANS_SESSION:
        return [SANS_SESSION]
    return par_espace(s).get(espace, "").split(",")


# ── Accumulateur de lignes ─────────────────────────────────────────────────────────────────
@dataclass
class Lignes:
    formation: list[dict] = field(default_factory=list)
    lieu: list[dict] = field(default_factory=list)
    valeur: list[dict] = field(default_factory=list)
    insertion_ligne: list[dict] = field(default_factory=list)
    alternance_lien: list[dict] = field(default_factory=list)
    concept: list[dict] = field(default_factory=list)
    commune: list[dict] = field(default_factory=list)
    sources_citees: dict[str, dict] = field(default_factory=dict)
    comptes: dict = field(default_factory=dict)

    def compte(self, cle: str, n: int = 1) -> None:
        self.comptes[cle] = self.comptes.get(cle, 0) + n


def _v(id_, champ, session, *, num=None, texte=None, unite=None, statut="disponible", raison=None,
       source_id=None, millesime=None, identifiant=None, rattachement=None, portee="formation") -> dict:
    return {"id": id_, "champ": champ, "session": session, "valeur_num": num, "valeur_texte": texte,
            "unite": unite, "statut": statut, "raison": raison, "source_id": source_id,
            "millesime": millesime, "identifiant_source": identifiant, "rattachement": rattachement,
            "portee": portee}


def _num(x):
    """Nombre tel que publié : int garde int, float garde float ; bool -> 0/1 ; le reste -> None."""
    if isinstance(x, bool):
        return int(x)
    if isinstance(x, (int, float)):
        return x
    return None


# ── Construction ───────────────────────────────────────────────────────────────────────────
# C4 de la revue d'affichage du 17/11 : le jeu apprentissage de la session 2025 ne dit rien d'une formation qui n'y
# figure pas (neuve du catalogue, ou chiffres non publiés) ; « pas en alternance » serait affirmé sans source. Un « oui »
# reste : il cite une formation en apprentissage réelle de la session 2025.
RAISON_ALTERNANCE_NEUVE = ("formation absente de la session 2025 : les données d'apprentissage de cette session ne disent "
                           "pas si elle existe en alternance")


def alternance_non_fondee(neuve: bool, existe_en_apprentissage: bool) -> bool:
    return neuve and not existe_en_apprentissage


# M13 (G6-13) de la relecture de la prod : 44 fiches disaient « oui (session 2025) » par un lien vers une formation en
# apprentissage neuve du catalogue, absente de la session 2025 (psup:53190 -> psup_app:53773). Quand tous les liens sont
# des neuves, le « oui » vient du catalogue : il en porte la source et l'année. Levier
# ORIENTIA_SABOTAGE_C=alternance_catalogue_datee_2025.
def source_alternance_du_catalogue(liens: list[str], neuves: set[str], annee: str | None,
                                   sabotage: str | None = None) -> tuple[str, str] | None:
    """(source_id, millesime) du catalogue si chaque lien `psup_app:` est une neuve du catalogue, sinon None."""
    if not annee or not liens or sabotage == "alternance_catalogue_datee_2025":
        return None
    if all(i in neuves for i in liens):
        return f"cartographie_parcoursup_{annee}", f"catalogue Parcoursup {annee}"
    return None


# M8 de la relecture de la prod (17/11) : l'open data écrit 0 pour une part dont le dénominateur est nul (82 fiches à 0
# admis en 2025, 176 à 0 néo-bachelier avec des parts de mention toutes à 0, 58 dont les trois parts de terminale font 0 ;
# base 0cf2d76283bc, `docs/catalogue/revue/relecture-prod/mesures/M8_petits_effectifs.py`). Une part sur zéro n'est pas
# 0 % : non disponible, avec la raison. Décision de Matteo (15675, avec M2) : dénominateur nul = non disponible ;
# l'effectif à côté des petites parts est hors lot. Levier ORIENTIA_SABOTAGE_C=part_sur_zero.
PARTS_PARMI_ADMIS = ("part_admis_debut_pp", "part_femmes", "part_neobacheliers")
PARTS_PARMI_NEOBACHELIERS = ("part_bac_general_neobacheliers_bilan_final", "part_bac_techno_neobacheliers_bilan_final",
                             "part_bac_pro_neobacheliers_bilan_final", "part_mention_tbf", "part_mention_tb",
                             "part_mention_b", "part_mention_ab", "part_mention_sans_mention", "part_boursiers",
                             "part_meme_academie")
PARTS_TERMINALE = ("part_acces_general", "part_acces_techno", "part_acces_pro")
RAISON_SANS_ADMIS = "aucun admis en {s} : cette part n'a pas de dénominateur"
RAISON_SANS_NEOBACHELIER = "aucun admis néo-bachelier en {s} : cette part n'a pas de dénominateur"
RAISON_SANS_TERMINALE = ("les trois parts de terminale publiées valent 0 en {s} (elles font 100 quand il y a des "
                         "candidats) : aucun candidat de terminale en position de recevoir une proposition")


def parts_sans_denominateur(lignes: list[dict]) -> int:
    """Passe en non disponible, dans les lignes d'UNE fiche, chaque part d'une session dont le dénominateur est nul.
    Rend le nombre de lignes changées."""
    par_session: dict[str, dict[str, dict]] = {}
    for li in lignes:
        par_session.setdefault(li["session"], {})[li["champ"]] = li
    n = 0
    for s, champs in par_session.items():
        def nul(champ: str) -> bool:
            li = champs.get(champ)
            return li is not None and li["statut"] == "disponible" and li["valeur_num"] == 0
        sans_admis = nul("admis_bilan_final")
        terminale = [champs[c] for c in PARTS_TERMINALE if c in champs and champs[c]["statut"] == "disponible"]
        cibles = []
        if sans_admis:
            cibles += [(c, RAISON_SANS_ADMIS) for c in PARTS_PARMI_ADMIS + PARTS_PARMI_NEOBACHELIERS]
        elif nul("part_neobacheliers"):
            cibles += [(c, RAISON_SANS_NEOBACHELIER) for c in PARTS_PARMI_NEOBACHELIERS]
        if len(terminale) == len(PARTS_TERMINALE) and all(li["valeur_num"] == 0 for li in terminale):
            cibles += [(c, RAISON_SANS_TERMINALE) for c in PARTS_TERMINALE]
        for champ, raison in cibles:
            li = champs.get(champ)
            if li is not None and li["statut"] == "disponible":
                li.update(statut="non_disponible", valeur_num=None, raison=raison.format(s=s))
                n += 1
    return n


# M2 de la relecture de la prod, option A de Matteo (15675) : sans page publique relevée, deux notions dont la
# concordance avec l'open data 2025 est mesurée (contrat de concordance ; base 0cf2d76283bc, fiches à page relevée :
# ont postulé = candidats en phase principale 2 739 / 2 800, classés 1 803 / 1 838) prennent le chiffre de l'open data,
# présenté comme tel (source parcoursup_2025, « données ouvertes 2025 »). Jamais les admis au bilan final (588 / 2 788)
# ni la répartition par bac (définitions différentes). Levier ORIENTIA_SABOTAGE_C=repli_open_data_ignore.
REPLI_PAGE_PSUP = {"candidats_ont_postule": ("admission.volumes.voeux_phase_principale", "nb_voe_pp"),
                   "candidats_classes": ("admission.volumes.classes_phase_principale", "nb_cla_pp")}
MILLESIME_REPLI_PSUP = "session 2025, données ouvertes 2025"


# Revue des 20 fiches du 17/11 (décision de Jarvis) : un chiffre de session 2025 d'une page publique, sur une formation
# NOUVELLE au catalogue 2026, n'est pas « page non relevée » : il n'existe pas. Une formation « sans chiffres publiés »
# (déjà au catalogue 2025) garde la raison du relevé. Levier ORIENTIA_SABOTAGE_C=page_neuve_non_relevee.
RAISON_PAGE_NEUVE = "formation nouvelle au catalogue 2026 : pas encore de session, donc pas de chiffres de candidats"
# M19 de la relecture de la prod : « page publique non relevée » (29 826 fiches sur la base 0cf2d76283bc) disait l'état de
# notre collecte et se lisait « la formation n'a pas de page ». Le moteur reconnaît cette raison (`src/v2/sante.py`,
# filieres_absentes) : la changer, c'est changer aussi ce lecteur. Contrôle T-JARGON (`src/collect/jargon.py`).
RAISON_PAGE_NON_LUE = "chiffre publié sur la page officielle de la formation, pas encore repris ici"
# Relu par Jarvis le 18/11 sur la base de contrôle : la raison parlait d'un chiffre sur 3 champs texte
# (fiche_publique_annee_en_cours 29 826 fiches, sante.filieres_candidatables et sante.lien_places_mmopk 25 chacun). Un champ
# qui n'est pas un nombre reçoit la raison sans « chiffre » ; le moteur la reconnaît pareil (« pas encore repris »).
# Levier ORIENTIA_SABOTAGE_C=raison_page_chiffre_partout.
RAISON_PAGE_NON_LUE_TEXTE = "page officielle de la formation pas encore reprise ici"


def raison_page_pour_champ(raison: str | None, type_valeur: str | None, sabotage: str | None = None) -> str | None:
    if (raison and raison.startswith(RAISON_PAGE_NON_LUE) and type_valeur != "nombre"
            and sabotage != "raison_page_chiffre_partout"):
        return RAISON_PAGE_NON_LUE_TEXTE + raison[len(RAISON_PAGE_NON_LUE):]
    return raison


def raison_page(raison_absente: str | None, session: str, neuve: bool, non_publiee: bool,
                anterieures: list[str] | None = None) -> str | None:
    if raison_absente and session == "2025" and neuve and not non_publiee:
        return raison_absente_presente_avant(session, anterieures) if anterieures else RAISON_PAGE_NEUVE
    return raison_absente


# M13 de la relecture de la prod : 26 fiches dites « nouvelle au catalogue 2026 » portaient des chiffres 2023 ou 2024
# disponibles (base 0cf2d76283bc). Absente du catalogue et du jeu 2025, présente avant : elle n'est pas nouvelle, et sa
# session 2025 n'a pas de chiffres. Contrôle : T-CATALOGUE-RAISON (session_catalogue.controler_raisons). Levier
# ORIENTIA_SABOTAGE_C=ancienne_dite_nouvelle.
def raison_absente_presente_avant(session: str, anterieures: list[str]) -> str:
    return (f"formation absente des données Parcoursup {session}, présente dans celles de {' et '.join(anterieures)} : pas de "
            f"chiffres de la session {session}")


# C5 de la revue d'affichage du 17/11 (défaut aussi en prod : 243 doubles licences dont la fiche ne portait que la
# première mention) : une double licence relue (`doubles_licences.csv`, classe double_licence, ligne valide) dit ses deux
# mentions. Le rangement du graphe lit la table, pas ce texte ; une « licence + autre » garde sa spécialité, d'où le graphe
# tire la mention. Levier ORIENTIA_SABOTAGE_C=double_une_mention.
DOUBLES = RACINE / "data/reference/domaines/doubles_licences.csv"


# M16 de la relecture de la prod (arbitrage de Jarvis du 18/11) : la commune vient de la ville de l'établissement, le point
# de la géolocalisation de la formation, sans contrôle de cohérence ; « Paris (1,1 km) » pour un point à Valence. Mesure du
# 18/11 sur 0cf2d76283bc : 25 lieux hors outre-mer à plus de 30 km du centre de leur commune, tous au point « formation ».
# On ne sait pas lequel des deux est juste : le lieu est marqué, le moteur ne compose plus ville et distance, et la liste
# va en relecture. SEUIL_LIEU_KM est un seuil CHOISI (M16.md), pas mesuré. Outre-mer (97x, 98x) et étranger (99) exclus.
# Levier ORIENTIA_SABOTAGE_C=lieu_incoherent_ignore.
SEUIL_LIEU_KM = 30
PRECISION_A_VERIFIER = "a_verifier"


def lieu_a_verifier(lat, lon, centre: dict | None, dep: str | None) -> bool:
    if lat is None or not centre or not centre.get("centre") or (dep or "").startswith(("97", "98", "99")):
        return False
    clon, clat = centre["centre"]["coordinates"]
    return haversine_km(lat, lon, clat, clon) > SEUIL_LIEU_KM


# M15b de la relecture de la prod (arbitrage de Jarvis du 18/11, option 1) : InserJeunes publie parfois deux lignes au même
# établissement, diplôme et promotion, sous deux codes que la fiche ne rend pas. Mesure du 18/11 sur 0cf2d76283bc
# (`M15b_paires.csv`, 154 groupes sur 143 fiches) : 79 où une ligne est entièrement vide et sa jumelle pleine, 6 tous vides,
# 2 doublons exacts, 67 où les deux portent des chiffres différents. Les trois premiers cas ne gardent qu'une ligne ; les
# 67 ne sont pas touchés (B543 : ce qui distingue les codes n'est pas établi). Levier ORIENTIA_SABOTAGE_C=jumelles_gardees.
def _ligne_vide(lg: dict) -> bool:
    return (lg.get("effectif_sortants") is None and lg.get("effectif_poursuivants") is None
            and all(v is None for v in (lg.get("indicateurs") or {}).values()))


def _chiffres(lg: dict) -> tuple:
    return (lg.get("effectif_sortants"), lg.get("effectif_poursuivants"), tuple(sorted((lg.get("indicateurs") or {}).items())))


def lignes_jumelles_retirees(lignes: list[dict]) -> list[dict]:
    """Les lignes d'insertion d'une fiche, sans la ligne vide jumelle d'une ligne pleine, sans doublon exact, et une
    seule ligne d'un groupe tout vide ; un groupe de lignes pleines aux chiffres différents est gardé entier."""
    groupes: dict[tuple, list[int]] = defaultdict(list)
    for i, lg in enumerate(lignes):
        per = lg.get("perimetre") or {}
        groupes[(per.get("etablissement"), per.get("diplome"), per.get("granularite"))].append(i)
    retirees: set[int] = set()
    for idx in groupes.values():
        if len(idx) < 2:
            continue
        vides = [i for i in idx if _ligne_vide(lignes[i])]
        pleines = [i for i in idx if i not in vides]
        if pleines:
            retirees.update(vides)
            if len({_chiffres(lignes[i]) for i in pleines}) == 1:
                retirees.update(pleines[1:])
        else:
            retirees.update(vides[1:])
    return [lg for i, lg in enumerate(lignes) if i not in retirees]


def poser_noms_parcoursup(formations: list[dict], noms: dict[str, tuple[str, str]]) -> int:
    """B733 : chaque fiche Parcoursup (`psup`, `psup_app`) reçoit le nom que le catalogue lui donne
    (`noms_parcoursup_par_gta`) dans `etablissement_parcoursup` et `intitule_parcoursup` ; une fiche absente du catalogue,
    un master ou une fiche d'université n'en a pas (vides). L'intitulé ne change pas : types, domaines, LAS et recherche
    le lisent (décision de Jarvis du 29/11). Rend le nombre de fiches nommées."""
    n = 0
    for f in formations:
        nom = noms.get(f["identifiant_source"]) if f["espace"] in ("psup", "psup_app") else None
        f["etablissement_parcoursup"], f["intitule_parcoursup"] = nom or (None, None)
        n += nom is not None
    return n


def charger_doubles(chemin: Path = DOUBLES) -> dict[str, dict]:
    return {x["id"]: x for x in lire_csv(chemin) if x["classe"] == "double_licence" and x["statut"] == "valide"}


def specialite_double(precision: str | None, ligne: dict | None) -> str | None:
    if not ligne:
        return precision
    return f"mentions {ligne['mention_1']} et {ligne['mention_2']} (double licence)"


def sources_montrees(lignes: list[dict]) -> list[dict]:
    """Toute ligne de la table `source`, d'où qu'elle vienne, passe par `jargon.libelle_source` (point 6 de la relecture
    V3b). Construction du 19/11 refusée par T-JARGON : `table_sources` le faisait, mais les lignes posées par les modules
    du graphe (graphe_fil_maths, graphe_annees_ouvertes, graphe_poursuites_onisep, graphe_metiers) gardaient « jeu
    fr-esr-... » (insersup_salaires_2022, sise_diplomes_2024_25). Levier `jeu_dans_source` : libelle_source rend le texte
    d'avant, T-JARGON refuse."""
    return [{**s, "libelle": jargon.libelle_source(s.get("libelle"))} for s in lignes]


class Constructeur:
    def __init__(self, corpus: list[dict], sabotage: str | None = None, avec_verrou: bool = True,
                 inclusion: Inclusion | None = None):
        self.corpus = corpus
        self.sabotage = sabotage
        self.inclusion = inclusion or Inclusion.charger()
        self.groupes_bts = None   # lot L1 : chargés à la première fiche entrée par sa filière
        self.specifiques = None   # lot L4 : table des formations spécifiques, chargée à la première fiche du lot
        self.doubles = charger_doubles()   # C5 (17/11) : doubles licences relues, leurs deux mentions
        self.sise_mentions = None  # lot L3 : secteurs SISE des mentions InserSup, chargés à la première licence ou au premier BUT
        # Lot L2 : (niveau SISE, code) -> clé d'affichage, toutes lignes SISE de affiche_comme.csv (quel que soit le statut).
        self.affichage_sise = {(r["niveau"], r["code"]): r["affichage"]
                               for r in lire_csv(RACINE / "data/reference/domaines/affiche_comme.csv")
                               if r["nomenclature"] == "sise"}
        self.types = charger_types(sabotage=sabotage)
        self.types_sans_intitule = [r for r in charger_types() if r.motif_intitule is None]
        self.champs = charger_champs()
        self.l = Lignes()
        self.fautes_lot: dict[str, list] = {"T-B31-PREFIXE": [], "T-SANTE-BLOC": []}   # lot PASS/LAS
        self.verrou = charger_verrou() if avec_verrou else {}
        self._charger_bruts()

    # Bruts verrouillés : un sha divergent lève avant toute écriture.
    def _charger_bruts(self) -> None:
        self.geo_psup = {r["cod_aff_form"]: coord(r["g_olocalisation_des_formations"])
                         for r in lire_csv(chemin_session("psup"))}
        self.geo_app = {r["cod_aff_form"]: coord(r["g_olocalisation_des_formations"])
                        for r in lire_csv(chemin_session("app"))}
        self.masters_bruts = json.loads(chemin_verifie("monmaster_2025").read_bytes())
        self.communes_geo = json.loads(chemin_verifie("geo_api_communes").read_bytes())
        self.ref_communes = ReferentielCommunes(chemin_verifie("insee_cog_communes_2025"),
                                                chemin_verifie("insee_cog_comer_2025"))
        self.centres = {c["code"]: c for c in self.communes_geo}
        self._charger_pages()
        self.par_cle = {}
        for c in self.communes_geo:
            self.par_cle.setdefault((c.get("codeDepartement"), cle_nom(c["nom"])), c)

    def _charger_pages(self) -> None:
        """Relevé des pages publiques, vérifié fichier par fichier contre le manifeste versionné (comme les bruts
        verrouillés : un sha divergent lève avant toute écriture)."""
        from src.collect.pages_publiques import lire_acces_sante, lire_mm, lire_psup, pourcentage_affiche, texte_page
        self.lire_mm, self.pourcentage = lire_mm, pourcentage_affiche
        m = json.loads(MANIFESTE_PAGES.read_text(encoding="utf-8"))
        self.releve_pages = m["bilan"]
        self.manifeste_pages = m["manifeste"]
        self.pages_psup, self.pages_mm, self.presentes, self.pages_sante = {}, {}, {}, {}
        for nom, e in self.manifeste_pages.items():
            if not e.get("sha256"):
                continue
            corps = (CACHE_PAGES / nom).read_bytes()
            if hashlib.sha256(corps).hexdigest() != e["sha256"]:
                raise ValueError(f"page publique {nom} : sha256 différent du manifeste {MANIFESTE_PAGES}")
            if nom.startswith("psup/"):
                h = corps.decode("utf-8", errors="replace")
                self.pages_psup[nom[5:-5]] = (lire_psup(h), e["releve_le"])
                # Lot PASS/LAS : bloc « Accès santé » (lu sur le HTML, titre h3 ou h4) et son témoin (la chaîne).
                self.pages_sante[nom[5:-5]] = (lire_acces_sante(h, h4_seul=self.sabotage == "sante_bloc_h4_seul"),
                                               "Accès santé" in h, e["releve_le"])
                self.presentes[nom[5:-5]] = bool(self._EN_TETE_SESSION.search(texte_page(h)))
            else:
                self.pages_mm[nom[3:-5]] = (json.loads(corps).get("content", []), e["releve_le"])

    def _raison_page_absente(self, nom: str) -> str:
        e = self.manifeste_pages.get(nom)
        return (RAISON_PAGE_NON_LUE if e is None else f"{RAISON_PAGE_NON_LUE} (page indisponible lors de sa lecture)")

    # ── valeurs des pages publiques
    PAGE_PSUP = {  # champ -> clé lue par pages_publiques.lire_psup
        "places_annee_en_cours": "places_annee_en_cours", "voeux_confirmes_annee_en_cours": "voeux_confirmes_annee_en_cours",
        "candidats_ont_postule": "candidats_ont_postule", "candidats_classes": "candidats_classes",
        "candidats_ont_pu_recevoir_une_proposition": "candidats_ont_pu_recevoir_une_proposition",
        "candidats_ont_choisi_d_integrer": "candidats_ont_choisi_d_integrer",
        "repartition_admis_bac_general": "repartition_admis_bac_general",
        "repartition_admis_bac_techno": "repartition_admis_bac_techno",
        "repartition_admis_bac_pro": "repartition_admis_bac_pro", "repartition_admis_autres": "repartition_admis_autres",
    }
    # Une page qui répond sans aucun contenu de formation (coquille de 468 caractères au 25/09) : formation absente de
    # la session en cours. Établi le 25/09 sur 10 pages : aucune dans la cartographie ESR 2026, 9 dans celle de 2025 ;
    # témoin : 5 pages pleines sur 5 dans la cartographie 2026 (results/concordance/pages_vides.json).
    _EN_TETE_SESSION = re.compile(r"\d+\s+places en 20\d\d")

    def page_postbac(self, id_: str, espace: str, cod: str, f: dict | None = None) -> None:
        lu, releve_le = self.pages_psup.get(cod, (None, None))
        raison_absente = None if lu is not None else self._raison_page_absente(f"psup/{cod}.html")
        if not hasattr(self, "_neuves_catalogue"):
            from src.collect.session_catalogue import fiches_du_catalogue
            fc = fiches_du_catalogue() or {}
            self._neuves_catalogue = fc.get("neuves", set())
            self._non_publiees_catalogue = fc.get("sans_chiffres_publies", set())
        neuve, non_publiee = id_ in self._neuves_catalogue, id_ in self._non_publiees_catalogue
        if self.sabotage == "page_neuve_non_relevee":
            neuve = False
        anterieures = self.sessions_anterieures(f) if f and neuve and not non_publiee else []
        for nom, c in self.champs.items():
            officiel = par_espace(c["nom_officiel"]).get(espace, "")
            if not officiel.startswith(PREFIXE_PAGE) or nom.startswith("sante."):   # santé : sante_page (lot PASS/LAS)
                continue
            if nom == "fiche_publique_annee_en_cours":
                if lu is None:
                    self.l.valeur.append(_v(id_, nom, "2026", statut="non_disponible",
                                            raison=raison_page_pour_champ(raison_absente, c["type_valeur"], self.sabotage),
                                            source_id="page_publique_parcoursup", identifiant=f"g_ta_cod={cod}"))
                else:
                    self.l.valeur.append(_v(id_, nom, "2026", texte="présente" if self.presentes.get(cod) else "absente",
                                            source_id="page_publique_parcoursup", millesime=f"relevé du {releve_le[:10]}",
                                            identifiant=f"g_ta_cod={cod}"))
                continue
            for s in sessions_du_champ(c, espace):
                cle = self.PAGE_PSUP[nom]
                v = (lu or {}).get(cle)
                base = dict(unite=c["unite"], source_id="page_publique_parcoursup",
                            millesime=f"session {s}, page relevée le {releve_le[:10]}" if releve_le else f"session {s}",
                            identifiant=f"g_ta_cod={cod};libelle={c['libelle_page']}")
                if v is None:
                    raison = raison_page(raison_absente, s, neuve, non_publiee, anterieures) or \
                        "la page publique n'affiche pas ce chiffre pour cette formation"
                    repli = (_num(chemin(f, REPLI_PAGE_PSUP[nom][0])) if lu is None and f and s == "2025"
                             and nom in REPLI_PAGE_PSUP and raison == raison_absente
                             and self.sabotage != "repli_open_data_ignore" else None)
                    if repli is not None:
                        self.l.valeur.append(_v(id_, nom, s, num=repli, unite=c["unite"], source_id="parcoursup_2025",
                                                millesime=MILLESIME_REPLI_PSUP,
                                                identifiant=f"cod_aff_form={cod};champ={REPLI_PAGE_PSUP[nom][1]}"))
                        self.l.compte(f"repli_open_data_page_non_relevee:{nom}")
                        continue
                    self.l.valeur.append(_v(id_, nom, s, statut="non_disponible", raison=raison, **base))
                    continue
                if v.get("annee") is not None and str(v["annee"]) != s:
                    self.l.valeur.append(_v(id_, nom, s, statut="non_disponible",
                                            raison=f"la page publique affiche l'année {v['annee']}, pas {s}", **base))
                    continue
                self.l.valeur.append(_v(id_, nom, s, num=v["valeur"], **base))
        # Places 2025 : la valeur de la page quand elle l'affiche (contrat §2 et ajout A).
        p = (lu or {}).get("places_offertes")
        if espace == "psup" and p is not None and p.get("annee") == 2025:
            for v in self.l.valeur:
                if v["id"] == id_ and v["champ"] == "places" and v["session"] == "2025":
                    v.update(valeur_num=p["valeur"], statut="disponible", raison=None, source_id="page_publique_parcoursup",
                             millesime=f"session 2025, page relevée le {releve_le[:10]}",
                             identifiant=f"g_ta_cod={cod};libelle=N places offertes par la formation en 2025")
                    break
        if self.sabotage == "concordance_valeur" and id_ == "psup:7596":
            for v in self.l.valeur:
                if v["id"] == id_ and v["champ"] == "candidats_ont_postule":
                    v["valeur_num"] += 1

    PAGE_MM_DEPUIS_OPEN_DATA = "master absent de MonMaster 2026 : campagne 2025 (open data), calculé avec la règle de la page"

    def page_master(self, id_: str, m: dict) -> None:
        cle = f"{m['eta_uai']}_{m['ifc'][:8]}"
        contenu, releve_le = self.pages_mm.get(cle, (None, None))
        lu = self.lire_mm(contenu, m["ifc"]) if contenu is not None else None
        present = lu is not None
        ident = f"ifc={m['ifc']}"
        if contenu is None:
            raison = self._raison_page_absente(f"mm/{cle}.json")
            if self.sabotage == "repli_open_data_ignore":
                for nom, c in self.champs.items():
                    if par_espace(c["nom_officiel"]).get("mm", "").startswith(PREFIXE_PAGE):
                        self.l.valeur.append(_v(id_, nom, "2026" if nom in ("capacite_accueil", "fiche_publique_annee_en_cours") else "2025",
                                                statut="non_disponible",
                                                raison=raison_page_pour_champ(raison, c["type_valeur"], self.sabotage),
                                                source_id="page_publique_monmaster",
                                                identifiant=ident))
                return
            # M2, option A de Matteo (15675) : la règle du master absent (open data 2025, règle de la page), étendue au
            # master dont la page n'a pas été relevée (7 687 masters de la base 0cf2d76283bc). Capacité dite campagne
            # 2025, jamais 2026.
            for nom in ("fiche_publique_annee_en_cours", "capacite_accueil"):
                self.l.valeur.append(_v(id_, nom, "2026", statut="non_disponible",
                                        raison=raison_page_pour_champ(raison, self.champs[nom]["type_valeur"], self.sabotage),
                                        source_id="page_publique_monmaster", identifiant=ident))
            self.l.compte("repli_open_data_page_mm_non_relevee")
            self._master_depuis_open_data(id_, m, ident, self.MOTIF_MM_OPEN_DATA)
            return
        self.l.valeur.append(_v(id_, "fiche_publique_annee_en_cours", "2026", texte="présente" if present else "absente",
                                source_id="page_publique_monmaster", millesime=f"relevé du {releve_le[:10]}",
                                identifiant=f"{ident};uai={m['eta_uai']};inm={m['ifc'][:8]}"))
        if present:
            for nom in ("capacite_accueil", "candidatures_campagne_precedente", "rang_dernier_appele", "taux_acces",
                        "taux_candidatures_classees", "taux_propositions_parmi_classes"):
                c = self.champs[nom]
                s = "2026" if nom == "capacite_accueil" else "2025"
                base = dict(unite=c["unite"], source_id="page_publique_monmaster",
                            millesime=f"{'campagne en cours' if s == '2026' else 'campagne précédente'}, relevé du {releve_le[:10]}",
                            identifiant=f"{ident};libelle={c['libelle_page'] or c['libelle']}")
                v = lu.get(nom)
                if v is None:
                    self.l.valeur.append(_v(id_, nom, s, statut="non_disponible",
                                            raison="la fiche publique n'affiche pas ce chiffre pour ce master", **base))
                else:
                    self.l.valeur.append(_v(id_, nom, s, num=v["valeur"], **base))
            # Une seule capacité par master : celle de la campagne en cours quand la fiche existe.
            self.l.valeur.append(_v(id_, "capacite_accueil", "2025", statut="non_disponible", unite="places",
                                    raison="la fiche publique affiche la capacité de la campagne en cours (2026)",
                                    source_id="page_publique_monmaster", identifiant=ident))
            return
        self.l.valeur.append(_v(id_, "capacite_accueil", "2026", statut="non_disponible", unite="places",
                                raison="master absent de MonMaster 2026 : capacité de la campagne 2025 (open data) en 2025",
                                source_id="page_publique_monmaster", identifiant=ident))
        self._master_depuis_open_data(id_, m, ident, self.PAGE_MM_DEPUIS_OPEN_DATA)

    MOTIF_MM_OPEN_DATA = "données ouvertes 2025 (campagne 2025 de MonMaster), calculées avec la règle de la page"

    def _master_depuis_open_data(self, id_: str, m: dict, ident: str, motif: str) -> None:
        """Sans fiche 2026 lue : l'open data 2025, avec la règle de la page (contrat §4), présentée comme telle."""
        n = (m.get("n_can_pp") or 0) + (m.get("n_can_pc") or 0)
        rang = m.get("rang_dernier_appele_pc") if m.get("rang_dernier_appele_pc") is not None else m.get("rang_dernier_appele_pp")
        calc = {"capacite_accueil": m.get("col"), "candidatures_campagne_precedente": n or None, "rang_dernier_appele": rang,
                "taux_acces": self.pourcentage(rang / n) if rang is not None and n and m.get("alternance") != "1" else None}
        calc["taux_candidatures_classees"] = calc["taux_propositions_parmi_classes"] = None
        if m.get("alternance") == "1" and n:
            calc["taux_candidatures_classees"] = self.pourcentage(m["n_clas_total"] / n) if m.get("n_clas_total") is not None else None
            calc["taux_propositions_parmi_classes"] = (self.pourcentage(m["n_prop_total"] / m["n_clas_total"])
                                                       if m.get("n_clas_total") and m.get("n_prop_total") is not None else None)
        for nom, v in calc.items():
            c = self.champs[nom]
            base = dict(unite=c["unite"], source_id="monmaster_2025", millesime=f"session 2025 ; {motif}",
                        identifiant=ident)
            if v is None:
                hors_alt = nom.startswith(("taux_candidatures", "taux_propositions")) and m.get("alternance") != "1"
                acces_alt = nom == "taux_acces" and m.get("alternance") == "1"
                raison = ("taux propre aux masters en alternance" if hors_alt else
                          "taux d'accès non affiché pour un master en alternance (règle de la page)" if acces_alt else
                          "master absent de MonMaster 2026 et open data 2025 incomplète"
                          if motif == self.PAGE_MM_DEPUIS_OPEN_DATA else
                          "données ouvertes 2025 incomplètes pour ce master")
                self.l.valeur.append(_v(id_, nom, "2025", statut="non_disponible", raison=raison, **base))
            else:
                self.l.valeur.append(_v(id_, nom, "2025", num=_num(v), **base))

    # ── périmètre
    def dans_perimetre(self, f: dict) -> bool:
        if f.get("source") not in ("parcoursup", "parcoursup_apprentissage"):
            return False
        return self.inclusion.postbac(f.get("domaine"), f.get("domaine_regle"), f.get("fili_code"))

    def domaine_par_filiere(self, f: dict) -> dict | None:
        """Lot L1 : fiche entrée par sa filière entière (ligne `fili` de la table d'inclusion) et non par son domaine :
        copie au domaine de son groupe NSF (clé d'affichage), ou None si la fiche n'a ni groupe ni clé (comptée)."""
        if self.inclusion.par_domaine_ou_regle(f.get("domaine"), f.get("domaine_regle")):
            return f
        mode = self.inclusion.filis_postbac.get(f.get("fili_code"))
        if mode == "mention":
            return self.domaine_par_mention(f)
        if mode == "specifique":
            return self.domaine_specifique(f)
        if mode != "nsf":
            raise ValueError(f"inclusion : mode {mode!r} inconnu pour la filière {f.get('fili_code')!r}")
        if self.groupes_bts is None:
            from src.collect.nsf_bts import GroupesBTS
            self.groupes_bts = GroupesBTS.charger(lire_csv(chemin_verifie("inserjeunes_bts")),
                                                  lire_csv(chemin_verifie("inserjeunes_cfa_bts")))
        grp, source, _ = self.groupes_bts.groupe(f.get("filiere_detaillee"))
        cle = self.groupes_bts.cle_affichage(grp) if grp else None
        if not cle:
            self.l.compte(f"exclues:{f.get('fili_code')}:{'sans_affichage' if grp else source}")
            return None
        self.l.compte(f"entrees_par_filiere:{f.get('fili_code')}:{source}")
        return {**f, "domaine": cle[0], "domaine_regle": f"NSF:{grp}"}

    def domaine_specifique(self, f: dict) -> dict | None:
        """Lot L4 (ordre 2026-10-27-1555) : formation spécifique entrée par sa filière, au domaine de la clé d'affichage du
        poste de sa ligne de `specifiques_nsf.csv` (type d'un bloc, sinon spécialité rapprochée du RNCP) ; None si la fiche
        n'a pas de ligne ou que le poste n'a pas de clé (comptée par type)."""
        if self.specifiques is None:
            from src.collect.nsf_bts import GroupesBTS
            from src.collect.specifiques import Specifiques
            self.specifiques = Specifiques.charger()
            self.affichage_nsf = GroupesBTS.charger([], [])     # affichage et parents de la nomenclature NSF seuls
        from src.collect.specifiques import type_l4
        t = type_l4(f.get("form_lib_voe_acc")) or "hors_lot"
        ligne = self.specifiques.ligne(f.get("form_lib_voe_acc"), f.get("filiere_detaillee"))
        if ligne is None:
            self.l.compte(f"exclues:{f.get('fili_code')}:specifique:{t}:sans_ligne")
            return None
        n, niv, code = ligne["nomenclature"], ligne["niveau"], ligne["code"]
        if n == "aucun":
            self.l.compte(f"entrees_par_filiere:{f.get('fili_code')}:specifique:{t}:domaine_non_precise")
            return {**f, "domaine": DOMAINE_NON_PRECISE, "domaine_regle": f"SPEC:{t}:aucun:-:-"}
        if n == "nsf":
            a = self.affichage_nsf.cle_affichage(code) if niv == "grp" else self.affichage_nsf.affichage.get(f"{niv}:{code}")
            cle = a[0] if a else None
        else:
            cle = self.affichage_sise.get((niv, code))
        if not cle:
            self.l.compte(f"exclues:{f.get('fili_code')}:specifique:{t}:sans_affichage")
            return None
        self.l.compte(f"entrees_par_filiere:{f.get('fili_code')}:specifique:{t}")
        return {**f, "domaine": cle, "domaine_regle": f"SPEC:{t}:{n}:{niv}:{code}"}

    def domaine_par_mention(self, f: dict) -> dict | None:
        """Lot L3 (ordre 2026-10-27-1345) : licence ou BUT entré par sa filière, au domaine de la clé d'affichage du secteur
        SISE de sa mention (libellé InserSup « Licence générale » ou « Bachelor universitaire de technologie », comme le
        rangement de graphe_domaines ; alias relu pour une licence) ; None si aucun secteur unique ou aucune clé (comptée)."""
        if self.sise_mentions is None:
            from collections import defaultdict
            from src.collect.insertion import norme_libelle
            self._norme = norme_libelle
            self.sise_mentions = {"Licence": defaultdict(set), "BUT": defaultdict(set)}
            self.sise_parent = {}
            types = {"Licence générale": "Licence", "Bachelor universitaire de technologie": "BUT"}
            for r in lire_csv(chemin_verifie("insersup")):
                if r["sectdis"] not in ("", "all"):
                    self.sise_parent[r["sectdis"]] = r["discipli"]
                    if r["type_diplome_long"] in types:
                        self.sise_mentions[types[r["type_diplome_long"]]][norme_libelle(r["libelle_diplome"])].add(r["sectdis"])
            self.alias_mention = {x["mention"]: x for x in lire_csv(RACINE / "data/reference/domaines/alias_mention.csv")}
            self.mention_decidee = MentionsDecidees.charger()
        fili = f.get("fili_code")
        mention = re.sub(r"\s*-\s*en apprentissage\s*$", "", f.get("filiere_detaillee") or "", flags=re.I)
        sect = self.sise_mentions[fili].get(self._norme(mention), set())
        if not sect and fili == "Licence" and mention in self.alias_mention:
            sect = self.sise_mentions["Licence"].get(self._norme(self.alias_mention[mention]["libelle_insersup"]), set())
        if len(sect) != 1:
            # Lot L4, relecture L3 (Matteo 13655) : une mention à secteur SISE absent ou multiple, tranchée par Matteo, entre
            # au poste écrit dans mention_decidee.csv (ligne validée seulement).
            d = self.mention_decidee.ligne(fili, mention)
            if d and d["statut"] == "valide" and d["niveau"] == "sect":
                sect = {d["code"]}
            elif d and d["statut"] == "valide" and d["nomenclature"] == "nsf" and d["niveau"] == "grp":
                # B445 (LPE, décision Jarvis du 16/11) : une mention neuve qu'aucun secteur SISE ne range entre au groupe
                # NSF écrit, affiché par la ligne de affiche_comme.csv de ce groupe (333 : enseignement, Matteo 13712).
                # Le graphe des domaines lit la même ligne (graphe_domaines._decidee).
                from src.collect.nsf_bts import GroupesBTS
                if getattr(self, "affichage_nsf", None) is None:
                    self.affichage_nsf = GroupesBTS.charger([], [])
                a = self.affichage_nsf.cle_affichage(d["code"])
                if not a:
                    self.l.compte(f"exclues:{fili}:mention_decidee_nsf_sans_affichage")
                    return None
                self.l.compte(f"entrees_par_filiere:{fili}:mention_decidee_nsf")
                return {**f, "domaine": a[0], "domaine_regle": f"MENTION:nsf:grp:{d['code']}"}
        cle = None
        if len(sect) == 1:
            code = next(iter(sect))
            cle = self.affichage_sise.get(("sect", code)) or self.affichage_sise.get(("disc", self.sise_parent.get(code)))
        if not cle:
            self.l.compte(f"exclues:{fili}:{'sans_affichage' if len(sect) == 1 else 'secteur_' + str(len(sect))}")
            return None
        self.l.compte(f"entrees_par_filiere:{fili}:mention")
        return {**f, "domaine": cle, "domaine_regle": f"MENTION:{next(iter(sect))}"}

    def exclusion(self, f: dict) -> dict | None:
        return self.inclusion.exclusion(f.get("domaine_regle"), f.get("filiere_detaillee"))

    def selection(self) -> list[dict]:
        if self.sabotage == "perimetre":
            return self._selection_explorateur()
        retenues = []
        for f in self.corpus:
            if not self.dans_perimetre(f):
                continue
            e = self.exclusion(f)
            if e:
                self.l.compte(f"exclues:{e['regle']}:{e['filiere_commence_par']}")
                continue
            f = self.domaine_par_filiere(f)
            if f is not None:
                retenues.append(f)
        return retenues

    def _selection_explorateur(self) -> list[dict]:
        """Sabotage « perimetre » : le classement par mots-clés de l'explorateur (export_data.py, 23/09)."""
        dom = {
            "informatique": (r"(?i:informatiq|cyber|science des données|\bdata\b|réseaux et télécom|MIASHS|intelligence artificielle|développeur|MP2I|MPII)", ()),
            "sante": (r"\bPASS\b|(?i:accès santé|infirmi|kiné|masso|orthophon|ergothér|psychomot|manipulateur|pédicur|orthopt|audioprothé|sage-femme|maïeut)", ("PASS", "Licence_Las", "IFSI")),
            "maths": (r"(?i:math|MPSI|MP2I|MPII|MIASHS)", ()),
        }
        exclu = {"informatique": r"information[- ]communication|information et communication|génie électrique et informatique industrielle",
                 "maths": r"avec (la|2) spécialit|\bECG\b"}
        out = []
        for f in self.corpus:
            if "fili_code" not in f:
                continue
            txt = " ".join(str(f.get(k) or "") for k in ("nom", "detail", "fili_code"))
            for nom, (pat, filis) in dom.items():
                champ = (f.get("nom") or "") if nom == "maths" else txt
                if (re.search(pat, champ) or f.get("fili_code") in filis) and not (nom in exclu and re.search(exclu[nom], txt, re.I)):
                    out.append(f)
                    break
        return out

    # ── une fiche post-bac
    def fiche_postbac(self, f: dict) -> None:
        espace = "psup" if f["source"] == "parcoursup" else "psup_app"
        cod = f["cod_aff_form"]
        id_ = f"{espace}:{cod}"
        regle = regle_de_type(self.types, f.get("fili_code"), f.get("type_formation"), f.get("nom"))
        if regle.type in TYPES_L4 and not (f.get("domaine_regle") or "").startswith("SPEC:"):
            # Lot L4 : une fiche entrée par un autre lot (FCIL de secrétariat médical, DEUST, DN MADE...) gardait son type
            # d'avant ; relecture L4, section 6 (Matteo 13712, relayé par Jarvis) : retypée dans la version P2. Son
            # rangement reste la règle validée pour « autre » (graphe_domaines._par_type), seul le type change.
            self.l.compte(f"types_l4_retypes_13712:{regle.type}")
        type_ = regle.type
        if regle.motif_intitule is not None:
            # B31 : une règle sur l'intitulé ne doit typer qu'une fiche que les autres règles rangent en « autre ».
            sans = type_court(self.types_sans_intitule, f.get("fili_code"), f.get("type_formation"))
            if sans != "autre":
                self.fautes_lot["T-B31-PREFIXE"].append((f"{f['source']}:{f.get('cod_aff_form')}", sans, type_))
        filiere = (f.get("filiere_detaillee") or "")
        apprentissage = 1 if espace == "psup_app" else 0
        if filiere.endswith(SUFFIXE_APPRENTISSAGE):
            filiere = filiere[: -len(SUFFIXE_APPRENTISSAGE)]
        self.l.formation.append({
            "id": id_, "espace": espace, "identifiant_source": cod, "intitule": f.get("nom") or "",
            "etablissement": f.get("etablissement"), "uai": f.get("cod_uai"), "statut": f.get("statut"),
            "statut_detaille": f.get("statut_detaille"), "type": type_, "type_libelle": f.get("type_formation"),
            "filiere": filiere or None,
            "specialite": f.get("precision_formation") if self.sabotage == "double_une_mention" else
            specialite_double(f.get("precision_formation"), self.doubles.get(id_)), "apprentissage": apprentissage,
            "selectivite": f.get("selectivite_code"), "domaine": f.get("domaine"),
            "domaine_regle": f.get("domaine_regle"), "region_academique": None,
            # Vague 1 : la session du catalogue qui porte la fiche (ses chiffres gardent chacun la leur, 2025).
            "lien_officiel": f.get("lien_form_psup"), "derniere_session": os.environ.get("ORIENTIA_CATALOGUE") or "2025",
        })
        self.lieu_postbac(f, id_, espace)
        self.admission(f, id_, espace, type_)
        self.page_postbac(id_, espace, cod, f)
        self.enveloppe("cout", f.get("cout"), id_, espace, type_)
        if espace == "psup":
            self.alternance(f, id_)
        self.insertion(f, id_)
        if type_ in ("pass", "las"):
            self.sante(f, id_)
            self.sante_page(id_, cod)

    def lieu_postbac(self, f: dict, id_: str, espace: str) -> None:
        dep = f.get("code_departement")
        dep_norm = dep if self.sabotage == "insee" else normaliser_departement(dep)
        code_insee, commune, arr = f.get("code_insee"), f.get("ville"), f.get("arrondissement")
        if code_insee:
            self.l.compte(f"insee_du_corpus:{espace}")
        else:
            res = self.ref_communes.resoudre(f.get("ville"), dep_norm)
            if res.code_insee:
                code_insee, commune, arr = res.code_insee, res.ville, res.arrondissement
                self.l.compte(f"insee_resolus_etape_c:{espace}")
            else:
                self.l.compte(f"insee_non_resolus:{espace}")
        centre = self.centres.get(code_insee) if code_insee else None
        region = REGIONS.get(centre.get("codeRegion")) if centre else None
        if region is None:
            region = ALIAS_REGIONS.get(f.get("region"), f.get("region"))
        gps = (self.geo_psup if espace == "psup" else self.geo_app).get(f["cod_aff_form"])
        if gps:
            lat, lon, precision = gps[0], gps[1], "formation"
            src = "parcoursup_2025" if espace == "psup" else "parcoursup_apprentissage_2025"
        elif centre and centre.get("centre"):
            lon, lat = centre["centre"]["coordinates"]
            precision, src = "commune", "geo_api_communes"
            self.l.compte("lieux_au_centre_de_commune")
        else:
            lat = lon = None
            precision, src = "non_disponible", None
            self.l.compte("lieux_sans_coordonnees")
        if self.sabotage == "geo" and id_ == "psup:7596" and lat is not None:
            lat += 1.0
        if precision == "formation" and lieu_a_verifier(lat, lon, centre, dep_norm) \
                and self.sabotage != "lieu_incoherent_ignore":
            precision = PRECISION_A_VERIFIER
            self.l.compte("lieux_point_loin_de_la_commune")
        self.l.lieu.append({
            "id": id_, "rang": 1, "libelle": f.get("etablissement"), "commune": commune, "code_insee": code_insee,
            "arrondissement": arr, "code_departement": dep_norm, "departement": f.get("departement"),
            "region": region, "academie": f.get("academie"), "lat": lat, "lon": lon,
            "precision_geo": precision, "source_id": src,
        })

    # Chiffres Parcoursup : 2025 lus dans les champs principaux, 2023-2024 dans l'historique.
    CHEMINS_2025 = {
        "taux_acces": "taux_acces_parcoursup_2025", "places": "nombre_places",
        "places_open_data": "nombre_places",
        "voeux_toutes_phases_bilan_final": "admission.volumes.voeux_totaux",
        "voeux_phase_principale": "admission.volumes.voeux_phase_principale",
        "classes_phase_principale": "admission.volumes.classes_phase_principale",
        "admis_bilan_final": "admission.volumes.admis_total", "propositions_envoyees_bilan_final": "propositions_totales",
        "part_admis_debut_pp": "pct_acceptes_debut_pp",
        "part_bac_general_neobacheliers_bilan_final": "profil_admis.bac_type_pct.general",
        "part_bac_techno_neobacheliers_bilan_final": "profil_admis.bac_type_pct.techno",
        "part_bac_pro_neobacheliers_bilan_final": "profil_admis.bac_type_pct.pro",
        "part_mention_tb": "profil_admis.mentions_pct.tb", "part_mention_b": "profil_admis.mentions_pct.b",
        "part_mention_ab": "profil_admis.mentions_pct.ab", "part_mention_sans_mention": "profil_admis.mentions_pct.sans",
        "part_mention_tbf": "profil_admis.mentions_pct.tbf", "part_boursiers": "profil_admis.boursiers_pct",
        "part_femmes": "profil_admis.femmes_pct", "part_neobacheliers": "profil_admis.neobacheliers_pct",
        "part_meme_academie": "profil_admis.origine_academique_idf_pct",
        "part_acces_general": "profil_admis.acces_pct.general", "part_acces_techno": "profil_admis.acces_pct.techno",
        "part_acces_pro": "profil_admis.acces_pct.pro",
    }
    CHEMINS_HISTORIQUE = {
        "taux_acces": "taux_acces", "places": "places", "voeux_toutes_phases_bilan_final": "voeux_totaux",
        "voeux_phase_principale": "voeux_phase_principale", "part_bac_general_neobacheliers_bilan_final": "pct_bg",
        "part_bac_techno_neobacheliers_bilan_final": "pct_bt", "part_bac_pro_neobacheliers_bilan_final": "pct_bp",
        "part_mention_tb": "pct_tb",
        "part_mention_b": "pct_b", "part_boursiers": "pct_bours", "part_femmes": "pct_f",
    }
    CHEMINS_APPRENTISSAGE = {
        "places": "apprentissage.capacite", "voeux_toutes_phases_bilan_final": "apprentissage.candidats",
        "propositions_envoyees_bilan_final": "apprentissage.propositions", "voeux_recherche_contrat": "apprentissage.voeux_recherche_contrat",
        "refus_apres_examen": "apprentissage.refus_apres_examen", "refus_faute_de_place": "apprentissage.refus_faute_de_place",
    }

    def admission(self, f: dict, id_: str, espace: str, type_: str) -> None:
        cod = f["cod_aff_form"]
        src = "parcoursup_2025" if espace == "psup" else "parcoursup_apprentissage_2025"
        # Vague 1 : une formation neuve du catalogue demandé n'était pas dans la session 2025 ; ses chiffres de 2025 sont
        # absents pour cette raison-là, pas parce que la source laisse le champ vide. Sans catalogue : ensemble vide.
        # B445 : une neuve déjà au catalogue de 2025 n'est pas nouvelle, Parcoursup n'a pas publié ses chiffres.
        if not hasattr(self, "_neuves_catalogue"):
            from src.collect.session_catalogue import fiches_du_catalogue
            fc = fiches_du_catalogue() or {}
            self._neuves_catalogue = fc.get("neuves", set())
            self._non_publiees_catalogue = fc.get("sans_chiffres_publies", set())
        neuve = id_ in self._neuves_catalogue
        non_publiee = id_ in self._non_publiees_catalogue
        hist = (f.get("admission") or {}).get("historique") or {}
        anterieures = self.sessions_anterieures(f) if neuve and not non_publiee else []
        debut = len(self.l.valeur)
        for nom, c in self.champs.items():
            if c["parent"] or c["type_valeur"] in ("groupe", "booleen") or not champ_s_applique(c, espace, type_):
                continue
            officiel = par_espace(c["nom_officiel"]).get(espace, "")
            if officiel.startswith(PREFIXE_PAGE):
                continue
            for s in sessions_du_champ(c, espace):
                source_s = src if s == "2025" else f"parcoursup_{s}"
                ident = f"cod_aff_form={cod};champ={officiel}"
                if espace == "psup_app":
                    v = chemin(f, self.CHEMINS_APPRENTISSAGE[nom])
                    present = not neuve
                elif s == "2025":
                    v = chemin(f, self.CHEMINS_2025[nom])
                    present = not neuve
                else:
                    present = s in hist
                    v = hist.get(s, {}).get(self.CHEMINS_HISTORIQUE[nom]) if present else None
                v = _num(v)
                if v is None:
                    # Formation absente du jeu de la session : aucune ligne source ne porte ce chiffre,
                    # donc pas d'identifiant (sinon il pointerait vers une ligne qui n'existe pas).
                    raison = (f"formation absente des données Parcoursup {s} : chiffres non publiés par Parcoursup pour "
                              "cette formation" if neuve and non_publiee and s == "2025" else
                              raison_absente_presente_avant(s, anterieures) if anterieures and s == "2025" else
                              f"formation absente des données Parcoursup {s} : nouvelle au catalogue "
                              f"{os.environ.get('ORIENTIA_CATALOGUE')}, les chiffres de sa première session ne sont pas "
                              "encore publiés" if neuve and s == "2025" else
                              f"formation absente des données Parcoursup {s}" if not present
                              else "la source ne publie pas cette valeur pour cette formation (champ vide)")
                    self.l.valeur.append(_v(id_, nom, s, unite=c["unite"], statut="non_disponible", raison=raison,
                                            source_id=source_s, millesime=f"session {s}",
                                            identifiant=ident if present else None))
                    continue
                # Deux cibles : le témoin de l'audit (psup:7596) et un chiffre vérifié par le gate (C05).
                if self.sabotage == "valeur" and id_ in ("psup:7596", "psup:11236") and nom == "taux_acces" and s == "2025":
                    v = v + 1
                self.l.valeur.append(_v(id_, nom, s, num=v, unite=c["unite"], source_id=source_s,
                                        millesime=f"session {s}", identifiant=ident))
        if espace == "psup" and self.sabotage != "part_sur_zero":
            parts_sans_denominateur(self.l.valeur[debut:])

    def sessions_anterieures(self, f: dict) -> list[str]:
        """Sessions avant 2025 où la formation a au moins un chiffre publié (historique du corpus). M13."""
        if self.sabotage == "ancienne_dite_nouvelle":
            return []
        hist = (f.get("admission") or {}).get("historique") or {}
        return sorted(s for s, h in hist.items() if s < "2025" and isinstance(h, dict)
                      and any(_num(h.get(k)) is not None for k in self.CHEMINS_HISTORIQUE.values()))

    def _source_enveloppe(self, env: dict) -> str | None:
        src = env.get("source")
        if not src:
            return None
        sid = src.get("id")
        self.l.sources_citees.setdefault(sid, src)
        return sid

    def enveloppe(self, groupe: str, env: dict | None, id_: str, espace: str, type_: str, portee: str = "formation") -> None:
        """Champ groupe de l'étape B (cout, insertion...) : une ligne groupe + une ligne par détail publié."""
        if env is None:
            self.l.valeur.append(_v(id_, groupe, SANS_SESSION, statut="non_disponible", portee=portee,
                                    raison="champ absent de la fiche du corpus (défaut de pipeline)"))
            self.l.compte(f"enveloppe_absente:{groupe}")
            return
        sid = self._source_enveloppe(env)
        commun = {"source_id": sid, "millesime": env.get("millesime"), "rattachement": env.get("rattachement"),
                  "portee": env.get("portee") or portee}
        if env.get("statut") != "disponible":
            self.l.valeur.append(_v(id_, groupe, SANS_SESSION, statut="non_disponible",
                                    raison=env.get("raison") or "non disponible", **commun))
            return
        valeur = env.get("valeur") or {}
        details = []
        for nom, c in self.champs.items():
            if c["parent"] != groupe or not champ_s_applique(c, espace, type_):
                continue
            chemin_detail = par_espace(c["chemin_corpus"]).get("*", "")
            sous = chemin_detail.split(".valeur.", 1)[1] if ".valeur." in chemin_detail else None
            brut = chemin(valeur, sous) if sous else None
            if brut is None:
                continue
            ligne = dict(commun)
            if nom == "cout.cvec_eur" and valeur.get("cvec_source"):
                ligne["source_id"] = valeur["cvec_source"]
                self.l.sources_citees.setdefault(valeur["cvec_source"], {"id": valeur["cvec_source"]})
            if c["type_valeur"] == "texte":
                details.append(_v(id_, nom, SANS_SESSION, texte=str(brut), unite=c["unite"] or None, identifiant=self._ident(groupe, valeur), **ligne))
            else:
                n = _num(brut)
                if n is None:
                    continue
                details.append(_v(id_, nom, SANS_SESSION, num=n, unite=c["unite"] or None, identifiant=self._ident(groupe, valeur), **ligne))
        self.l.valeur.append(_v(id_, groupe, SANS_SESSION, num=len(details), unite="détails",
                                identifiant=self._ident(groupe, valeur), **commun))
        self.l.valeur.extend(details)

    @staticmethod
    def _ident(groupe: str, valeur: dict) -> str | None:
        if groupe == "cout" and valeur.get("onisep_action"):
            return f"onisep_action={valeur['onisep_action']}"
        if groupe == "sante.capacites_universite":
            return f"universite={valeur.get('universite')};rentree={valeur.get('rentree')}"
        if groupe == "sante.passage_national":
            return f"voie={valeur.get('voie')};cohorte={valeur.get('cohorte')}"
        return None

    def alternance(self, f: dict, id_: str) -> None:
        env = f.get("alternance")
        if not env or env.get("statut") != "disponible":
            self.l.valeur.append(_v(id_, "alternance", SANS_SESSION, statut="non_disponible",
                                    raison=(env or {}).get("raison") or "champ absent de la fiche du corpus",
                                    source_id=self._source_enveloppe(env) if env else None,
                                    millesime=(env or {}).get("millesime")))
            return
        val = env["valeur"]
        sid = self._source_enveloppe(env)
        if not hasattr(self, "_neuves_catalogue"):
            from src.collect.session_catalogue import fiches_du_catalogue
            fc = fiches_du_catalogue() or {}
            self._neuves_catalogue = fc.get("neuves", set())
            self._non_publiees_catalogue = fc.get("sans_chiffres_publies", set())
        if alternance_non_fondee(id_ in self._neuves_catalogue, bool(val.get("existe_en_apprentissage"))) \
                and self.sabotage != "alternance_neuve_dite_non":
            self.l.valeur.append(_v(id_, "alternance", SANS_SESSION, statut="non_disponible", raison=RAISON_ALTERNANCE_NEUVE,
                                    source_id=sid, millesime=env.get("millesime")))
            return
        millesime = env.get("millesime")
        du_catalogue = source_alternance_du_catalogue(
            [f"psup_app:{x['cod_aff_form']}" for x in val.get("formations") or []], self._neuves_catalogue,
            os.environ.get("ORIENTIA_CATALOGUE"), self.sabotage)
        if du_catalogue:
            sid, millesime = du_catalogue
            s = SOURCES[sid]
            self.l.sources_citees.setdefault(sid, {"id": sid, "libelle": s.producteur, "url": s.url, "licence": s.licence})
            self.l.compte("alternance_oui_par_le_catalogue")
        self.l.valeur.append(_v(id_, "alternance", SANS_SESSION, num=1 if val.get("existe_en_apprentissage") else 0,
                                unite="0/1", source_id=sid, millesime=millesime,
                                rattachement=env.get("rattachement")))
        for form in val.get("formations") or []:
            self.l.alternance_lien.append({
                "id": id_, "id_apprentissage": f"psup_app:{form['cod_aff_form']}", "etablissement": form.get("etablissement"),
                "commune": form.get("ville"), "capacite": form.get("capacite"), "cfa_partenaire": form.get("cfa_partenaire"),
                "precision": form.get("precision"), "rattachee_par": form.get("rattachee_par"),
            })

    def insertion(self, f: dict, id_: str) -> None:
        env = f.get("insertion")
        if not env:
            self.l.valeur.append(_v(id_, "insertion", SANS_SESSION, statut="non_disponible",
                                    raison="champ absent de la fiche du corpus (défaut de pipeline)"))
            return
        sid = self._source_enveloppe(env)
        commun = {"source_id": sid, "millesime": env.get("millesime"), "rattachement": env.get("rattachement")}
        if env.get("statut") != "disponible":
            self.l.valeur.append(_v(id_, "insertion", SANS_SESSION, statut="non_disponible",
                                    raison=env.get("raison") or "non disponible", **commun))
            return
        val = env["valeur"]
        lignes = val.get("lignes") or []
        if self.sabotage != "jumelles_gardees":
            avant = len(lignes)
            lignes = lignes_jumelles_retirees(lignes)
            if len(lignes) < avant:
                self.l.compte("insertion_lignes_jumelles_retirees", avant - len(lignes))
        self.l.valeur.append(_v(id_, "insertion", SANS_SESSION, num=len(lignes), unite="lignes",
                                texte=val.get("dispositif"), **commun))
        for rang, lg in enumerate(lignes, 1):
            ind = dict(lg.get("indicateurs") or {})
            if self.sabotage == "indicateur_inconnu" and id_ == "psup:7596" and rang == 1:
                ind["taux_emploi_inconnu_6m"] = 50.0
            per = lg.get("perimetre") or {}
            # Une clé que la table ne sait pas porter arrête la construction : le 23/09, les 5 indicateurs
            # InserSup étaient lus sous les noms InserJeunes et perdus sans erreur sur 108 lignes.
            inconnues = sorted(set(lg) - CLES_LIGNE_INSERTION) + sorted(set(ind) - INDICATEURS_INSERTION)
            if inconnues:
                raise ValueError(f"{id_} insertion ligne {rang} : clés sans colonne {inconnues}")
            ligne = {
                "id": id_, "rang": rang, "dispositif": val.get("dispositif"), "promotion": val.get("promotion"),
                "regime": val.get("regime"), "granularite": per.get("granularite"), "etablissement": per.get("etablissement"),
                "diplome": per.get("diplome"), "effectif_sortants": _num(lg.get("effectif_sortants")),
                "effectif_poursuivants": _num(lg.get("effectif_poursuivants")),
                **{k: _num(ind.get(k)) for k in sorted(INDICATEURS_INSERTION)},
                "non_diffuse": json.dumps(lg.get("non_diffuse") or [], ensure_ascii=False),
                "perimetre_json": json.dumps(per, ensure_ascii=False, sort_keys=True), "source_id": sid,
            }
            if self.sabotage == "insertion" and id_ == "psup:7596" and rang == 1 and ligne["taux_emploi_salarie_fr_6m"] is not None:
                ligne["taux_emploi_salarie_fr_6m"] += 1
            self.l.insertion_ligne.append(ligne)

    def sante(self, f: dict, id_: str) -> None:
        s = f.get("sante") or {}
        for groupe, cle in (("sante.passage_national", "passage_national"), ("sante.capacites_universite", "capacites_universite"),
                            ("sante.passage_universite", "passage_universite")):
            env = s.get(cle)
            if self.sabotage == "portee" and groupe == "sante.passage_national" and id_ == "psup:27163" and env:
                env = {**env, "portee": "universite"}
            self.enveloppe(groupe, env, id_, "psup", "pass" if f.get("fili_code") == "PASS" else "las",
                           portee="nationale" if cle == "passage_national" else "universite")
        env = s.get("reforme_2027")
        if env and env.get("statut") == "disponible":
            self.l.valeur.append(_v(id_, "sante.reforme_2027", SANS_SESSION, texte=env["valeur"]["concept_id"],
                                    source_id=self._source_enveloppe(env), millesime=env.get("millesime"),
                                    rattachement=env.get("rattachement"), portee="nationale",
                                    identifiant=f"concept:{env['valeur']['concept_id']}"))
        else:
            self.l.valeur.append(_v(id_, "sante.reforme_2027", SANS_SESSION, statut="non_disponible",
                                    raison=(env or {}).get("raison") or "champ absent de la fiche du corpus", portee="nationale"))

    def sante_page(self, id_: str, cod: str) -> None:
        """Lot PASS/LAS (ordre 2026-10-10-0815, D5) : filières candidatables et lien de la page des places, lus dans le
        bloc « Accès santé » de la fiche Parcoursup de la session en cours. Contrôle T-SANTE-BLOC : une page qui contient
        la chaîne « Accès santé » sans bloc lu est une faute (le motif h4 seul en perdait 64, mesure du 10/10)."""
        bloc, chaine, releve_le = self.pages_sante.get(cod, (None, False, None))
        ident = f"g_ta_cod={cod};libelle=bloc Accès santé"
        if bloc is None:
            if chaine:
                self.fautes_lot["T-SANTE-BLOC"].append((id_, "chaîne « Accès santé » présente, bloc non lu"))
            raison = ("la fiche Parcoursup n'a pas de bloc « Accès santé »" if releve_le
                      else self._raison_page_absente(f"psup/{cod}.html"))
            for champ in ("sante.filieres_candidatables", "sante.lien_places_mmopk"):
                self.l.valeur.append(_v(id_, champ, "2026", statut="non_disponible",
                                        raison=raison_page_pour_champ(raison, self.champs[champ]["type_valeur"], self.sabotage),
                                        source_id="page_publique_parcoursup", identifiant=ident))
            return
        mill = f"relevé du {releve_le[:10]}"
        if bloc["filieres"]:
            self.l.valeur.append(_v(id_, "sante.filieres_candidatables", "2026", texte=" ; ".join(bloc["filieres"]),
                                    source_id="page_publique_parcoursup", millesime=mill, identifiant=ident))
        else:
            self.l.valeur.append(_v(id_, "sante.filieres_candidatables", "2026", statut="non_disponible",
                                    raison="le bloc « Accès santé » ne nomme aucune filière",
                                    source_id="page_publique_parcoursup", identifiant=ident))
        if bloc["lien_places"]:
            self.l.valeur.append(_v(id_, "sante.lien_places_mmopk", "2026", texte=bloc["lien_places"],
                                    source_id="page_publique_parcoursup", millesime=mill, identifiant=ident))
        else:
            self.l.valeur.append(_v(id_, "sante.lien_places_mmopk", "2026", statut="non_disponible",
                                    raison="le bloc « Accès santé » ne donne pas de lien vers les places",
                                    source_id="page_publique_parcoursup", identifiant=ident))

    # ── masters (brut MonMaster 2025 verrouillé)
    def masters(self) -> None:
        for m in self.masters_bruts:
            dom = self.inclusion.domaine_master(m.get("secteur_disci_lib"), m.get("mention"))
            if dom is None:
                continue
            if self.inclusion.master_exclu(m.get("secteur_disci_lib"), m.get("mention")):
                self.l.compte(f"masters_exclus:{m.get('mention')}")
                continue
            if dom == "sise":
                # Lot L2 (ordre 2026-10-27-1310) : clé d'affichage du secteur SISE, sinon de la discipline.
                cle = self.affichage_sise.get(("sect", m.get("secteur_disci"))) or \
                    self.affichage_sise.get(("disc", m.get("discipline")))
                if cle is None:
                    self.l.compte("masters_exclus:sans_affichage_sise")
                    continue
                dom = cle
                self.l.compte(f"masters_par_sise:{dom}")
            id_ = f"mm:{m['ifc']}"
            self.l.formation.append({
                "id": id_, "espace": "mm", "identifiant_source": m["ifc"],
                "intitule": " - ".join(x for x in (m.get("mention"), m.get("parcours")) if x),
                "etablissement": m.get("eta_nom"), "uai": m.get("eta_uai"), "statut": None, "statut_detaille": None,
                "type": "master", "type_libelle": "Master", "filiere": m.get("mention"), "specialite": m.get("parcours"),
                "apprentissage": 1 if m.get("alternance") == "1" else 0, "selectivite": None, "domaine": dom,
                "domaine_regle": f"MM:{m.get('secteur_disci_lib')}", "region_academique": m.get("acad_reg_lib"),
                "lien_officiel": None, "derniere_session": "2025",
            })
            self.lieux_master(m, id_)
            ident = f"ifc={m['ifc']}"
            for nom, c in self.champs.items():
                if "mm" not in c["espaces"].split(",") or c["parent"] or c["type_valeur"] == "groupe":
                    continue
                officiel = par_espace(c["nom_officiel"]).get("mm", "")
                if officiel.startswith(PREFIXE_PAGE):
                    continue
                brut = m.get(officiel)
                if isinstance(brut, str):
                    try:
                        brut = float(brut) if "." in brut else int(brut)
                    except ValueError:
                        brut = None
                if brut is None:
                    self.l.valeur.append(_v(id_, nom, "2025", unite=c["unite"], statut="non_disponible",
                                            raison="la source ne publie pas cette valeur pour ce master (champ vide)",
                                            source_id="monmaster_2025", millesime="session 2025", identifiant=f"{ident};champ={officiel}"))
                    continue
                self.l.valeur.append(_v(id_, nom, "2025", num=brut, unite=c["unite"], source_id="monmaster_2025",
                                        millesime="session 2025", identifiant=f"{ident};champ={officiel}"))
            self.page_master(id_, m)
            for groupe, raison in (("cout", "coût des masters non renseigné"),
                                   ("insertion", graphe_fil_maths.RAISON_MASTER_B1)):
                self.l.valeur.append(_v(id_, groupe, SANS_SESSION, statut="non_disponible", raison=raison))

    _LIEU_MASTER = re.compile(r"^(?P<lib>.*) - (?P<commune>[^()]+?) \((?P<dep>[0-9AB]{2,3})\)$")

    def lieux_master(self, m: dict, id_: str) -> None:
        vus = []
        for morceau in (m.get("lieux") or "").split("|"):
            r = self._LIEU_MASTER.match(morceau.strip())
            if not r:
                continue
            dep = normaliser_departement(r["dep"])
            cle = (dep, cle_nom(r["commune"]))
            if cle in vus:
                continue
            vus.append(cle)
            c = self.par_cle.get(cle) or self._commune_par_nom(r["commune"], dep)
            rang = len(vus)
            if c and c.get("centre"):
                lon, lat = c["centre"]["coordinates"]
                self.l.lieu.append({"id": id_, "rang": rang, "libelle": r["lib"], "commune": c["nom"], "code_insee": c["code"],
                                    "arrondissement": None, "code_departement": c.get("codeDepartement"), "departement": None,
                                    "region": REGIONS.get(c.get("codeRegion")), "academie": m.get("lieu_acad_lib"),
                                    "lat": lat, "lon": lon, "precision_geo": "commune", "source_id": "geo_api_communes"})
            else:
                self.l.compte("lieux_masters_non_resolus")
                self.l.lieu.append({"id": id_, "rang": rang, "libelle": r["lib"], "commune": r["commune"], "code_insee": None,
                                    "arrondissement": None, "code_departement": dep, "departement": None, "region": None,
                                    "academie": m.get("lieu_acad_lib"), "lat": None, "lon": None,
                                    "precision_geo": "non_disponible", "source_id": None})
        if not vus:
            self.l.compte("masters_sans_lieu")

    @staticmethod
    def remplir_departements(l: Lignes, sabotage: str | None) -> None:
        """M20 de la relecture de la prod : un lieu MonMaster ou né d'un site d'université a son code de département
        mais pas son nom (8 283 fiches de la base 0cf2d76283bc, en-tête « Paris (None) »). Le nom vient des lieux
        Parcoursup de la même base, par la règle de `src.api.fiches.noms_departements` (le plus fréquent par code, à
        égalité le premier dans l'ordre alphabétique). Appelée après toutes les étapes qui posent des lieux. Un code
        qu'aucun lieu ne nomme reste vide, compté."""
        freq: dict[str, Counter] = defaultdict(Counter)
        for li in l.lieu:
            if li.get("code_departement") and li.get("departement"):
                freq[li["code_departement"]][li["departement"]] += 1
        noms = {code: max(sorted(f), key=f.get) for code, f in freq.items()}
        for li in l.lieu:
            if li.get("departement") or not li.get("code_departement"):
                continue
            nom = noms.get(li["code_departement"]) if sabotage != "departement_vide" else None
            if nom:
                li["departement"] = nom
                l.compte("lieux_departement_nomme_par_son_code")
            else:
                l.compte("lieux_departement_sans_nom")

    def _commune_par_nom(self, nom: str, dep: str | None):
        """Lieu MonMaster qui ne tombe pas du premier coup sur une commune (mesure du 23/09/2026 : 29 lieux).

        Dans l'ordre : CEDEX retiré (MonMaster écrit aussi « CÉDEX »), numéro final retiré
        (« LYON 07 ») ; outre-mer écrit « 97 » essayé en 971 à 976 ; puis le résolveur de l'étape A,
        qui connaît les communes déléguées (Évry) et la Corse (« 20 »). Rien n'est deviné au-delà :
        un lieu qui ne se résout pas reste sans coordonnées, compté.
        """
        propre = re.sub(r"\s+C[EÉ]DEX(\s*\d+)?$", "", nom.strip(), flags=re.I)
        propre = re.sub(r"\s+\d{1,2}(ER|E)?$", "", propre, flags=re.I)
        deps = [f"97{i}" for i in range(1, 7)] if dep == "97" else [dep]
        for d in deps:
            c = self.par_cle.get((d, cle_nom(propre)))
            if c:
                return c
        for d in deps:
            res = self.ref_communes.resoudre(propre, d)
            if res.code_insee and res.code_insee in self.centres:
                return self.centres[res.code_insee]
        return None

    # ── tables annexes
    def communes(self) -> None:
        for c in self.communes_geo:
            ctr = (c.get("centre") or {}).get("coordinates") or [None, None]
            self.l.commune.append({"code_insee": c["code"], "nom": c["nom"], "cle": cle_nom(c["nom"]),
                                   "code_departement": c.get("codeDepartement"), "region": REGIONS.get(c.get("codeRegion")),
                                   "lat": ctr[1], "lon": ctr[0]})

    def concepts(self) -> None:
        for f in self.corpus:
            if f.get("source") != "concept":
                continue
            self.l.concept.append({
                "concept_id": f["id"], "titre": f.get("nom") or f.get("subject") or f["id"], "texte": f.get("text") or "",
                "statut_reglementaire": f.get("statut_reglementaire"), "verifie_le": f.get("verifie_le"),
                "sources_json": json.dumps({"annonce": f.get("annonce"), "recherches": f.get("recherches")},
                                           ensure_ascii=False, sort_keys=True),
            })

    def table_sources(self) -> list[dict]:
        ids = {v["source_id"] for v in self.l.valeur if v["source_id"]} | {x["source_id"] for x in self.l.lieu if x["source_id"]}
        lignes = []
        for sid in sorted(ids):
            if self.sabotage == "source" and sid == "parcoursup_2024":
                continue
            if sid in self.verrou:
                v = self.verrou[sid]
                lignes.append({"source_id": sid, "libelle": jargon.libelle_source(v["producteur"]), "url": v["url"], "licence": v["licence"],
                               "collecte": v["telecharge_le"], "sha256": v["sha256"], "lignes": v.get("lignes")})
            elif sid in SOURCES_PAGES:
                libelle, url = SOURCES_PAGES[sid]
                dates = sorted(e["releve_le"] for n, e in self.manifeste_pages.items()
                               if e.get("sha256") and n.startswith("psup/" if sid.endswith("parcoursup") else "mm/"))
                lignes.append({"source_id": sid, "libelle": jargon.libelle_source(libelle), "url": url, "licence": "etalab-2.0 (mention du site)",
                               "collecte": f"{dates[0]} / {dates[-1]}" if dates else None,
                               "sha256": self.releve_pages.get("empreinte_cache"), "lignes": len(dates)})
            elif sid in SOURCES_LUES:
                s = SOURCES_LUES[sid]
                lignes.append({"source_id": sid, "libelle": jargon.libelle_source(s.libelle), "url": s.url, "licence": s.licence,
                               "collecte": s.lue_le, "sha256": None, "lignes": None})
            else:
                s = self.l.sources_citees.get(sid) or {}
                lignes.append({"source_id": sid, "libelle": jargon.libelle_source(s.get("libelle") or sid), "url": s.get("url"),
                               "licence": s.get("licence"), "collecte": None, "sha256": None, "lignes": None})
        return lignes

    # ── tout
    def construire(self) -> Lignes:
        retenues = self.selection()
        for f in sorted(retenues, key=lambda x: (x["source"], x["cod_aff_form"])):
            self.fiche_postbac(f)
        self.l.compte("fiches_postbac", len(retenues))
        self.masters()
        self.communes()
        self.concepts()
        if self.sabotage == "absent":
            cible = next(i for i, v in enumerate(self.l.valeur) if v["statut"] == "non_disponible")
            del self.l.valeur[cible]
        if self.sabotage == "null_muet":
            self.l.valeur.append(_v(self.l.formation[0]["id"], "taux_acces", "1999", statut="non_disponible"))
        if self.sabotage == "alternance":
            del self.l.alternance_lien[0]
        return self.l


# ── Écriture ───────────────────────────────────────────────────────────────────────────────
TOUTES_CLES = {**CLES, **CLES_GRAPHE}


def ecrire_sqlite(l: Lignes, sources: list[dict], champs: dict[str, dict], meta: dict, cible: Path,
                  graphe: dict[str, list[dict]]) -> None:
    """Tables de l'étape C, tables du graphe des débouchés, puis vues de lecture. `insertion_ligne` n'est plus une
    table : ses lignes sont des faits du graphe, lus par la vue `insertion_lue` (socle débouchés, 02/10/2026)."""
    if cible.exists():
        cible.unlink()
    con = sqlite3.connect(cible)
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript(SCHEMA)
    con.executescript(SCHEMA_GRAPHE)
    tables = {
        "source": sources, "champ": list(champs.values()), "formation": l.formation, "lieu": l.lieu,
        "valeur": l.valeur, "alternance_lien": l.alternance_lien,
        "concept": l.concept, "commune": l.commune,
        "meta": [{"cle": k, "valeur": json.dumps(v, ensure_ascii=False, sort_keys=True)} for k, v in meta.items()],
        **graphe,
    }
    with con:
        for table in ("source", "champ", "formation", "lieu", "valeur", "alternance_lien", "concept", "commune",
                      "meta", "indicateur", "regle", "noeud", "identifiant", "fait", "lien", "compatibilite",
                      "compatibilite_domaine", "projection_lecture"):
            lignes = sorted(tables[table], key=lambda r: tuple(str(r[k]) for k in TOUTES_CLES[table]))
            if not lignes:
                continue
            cols = list(lignes[0].keys())
            con.executemany(f"INSERT INTO {table} ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
                            [tuple(r[c] for c in cols) for r in lignes])
    con.execute("PRAGMA foreign_key_check")
    fautes = con.execute("PRAGMA foreign_key_check").fetchall()
    graphe_debouches.ecrire_vues(con)
    con.close()
    if fautes:
        raise sqlite3.IntegrityError(f"{len(fautes)} clés étrangères orphelines, ex. {fautes[:3]}")


def empreinte_canonique(base: Path, sauf=("meta",)) -> tuple[str, dict]:
    """sha256 du contenu, table par table, lignes triées par clé ; indépendant de la disposition du fichier."""
    con = sqlite3.connect(base)
    h = hashlib.sha256()
    comptes = {}
    for table, cles in TOUTES_CLES.items():
        if table in sauf:
            continue
        cur = con.execute(f"SELECT * FROM {table} ORDER BY {', '.join(cles)}")
        cols = [d[0] for d in cur.description]
        n = 0
        h.update(table.encode())
        for row in cur:
            h.update(json.dumps(dict(zip(cols, row)), ensure_ascii=False, sort_keys=True).encode())
            n += 1
        comptes[table] = n
    con.close()
    return h.hexdigest(), comptes


# ── Exports ────────────────────────────────────────────────────────────────────────────────
CLE_IDENTIFIANT = {"psup": "cod_aff_form", "psup_app": "cod_aff_form", "mm": "ifc"}


def identifiant_deduit(id_: str, espace: str, nom_officiel: str) -> str | None:
    """Identifiant qu'un chiffre porte par défaut ; l'export v1.3 l'écrit null et l'écran le reconstruit. None pour un
    espace sans règle de déduction (« univ » : les chiffres SISE portent leur propre identifiant, gardé tel quel dans
    l'export ; défaut latent trouvé à la première promotion d'une base V2, le 17/11 : KeyError « univ »)."""
    cle = CLE_IDENTIFIANT.get(espace)
    if cle is None:
        return None
    return f"{cle}={id_.split(':', 1)[1]};champ={par_espace(nom_officiel).get(espace, '')}"


def exporter(base: Path, json_sortie: Path, csv_sortie: Path, meta: dict) -> dict:
    con = sqlite3.connect(base)
    con.row_factory = sqlite3.Row
    champs = {r["champ"]: {k: r[k] for k in ("libelle", "definition", "ne_dit_pas", "unite", "portee", "parent", "type_valeur",
                                              "nom_officiel", "sessions", "espaces", "types")}
              for r in con.execute("SELECT * FROM champ ORDER BY champ")}
    sources = {r["source_id"]: {k: r[k] for k in ("libelle", "url", "licence", "collecte")}
               for r in con.execute("SELECT * FROM source ORDER BY source_id")}
    lieux, valeurs, insertions, liens = {}, {}, {}, {}
    for r in con.execute("SELECT * FROM lieu ORDER BY id, rang"):
        lieux.setdefault(r["id"], []).append({k: r[k] for k in ("libelle", "commune", "code_insee", "code_departement", "region", "lat", "lon", "precision_geo")})
    # Contrat v1.3 §9 : chaînes répétées remplacées par un indice dans « dico » ; identifiant
    # laissé à null quand il vaut « <clé>=<identifiant de la formation>;champ=<nom officiel> ».
    dico = {"sources": [], "millesimes": [], "raisons": [], "portees": []}
    index = {k: {} for k in dico}

    def indice(bloc: str, texte: str | None) -> int | None:
        if texte is None:
            return None
        if texte not in index[bloc]:
            index[bloc][texte] = len(dico[bloc])
            dico[bloc].append(texte)
        return index[bloc][texte]

    espace_de = {r["id"]: r["espace"] for r in con.execute("SELECT id, espace FROM formation")}
    n_valeurs = 0
    for r in con.execute("SELECT * FROM valeur_lue ORDER BY id, champ, session"):
        cle = r["champ"] if r["session"] == SANS_SESSION else f"{r['champ']}@{r['session']}"
        val = r["valeur_num"] if r["valeur_num"] is not None else r["valeur_texte"]
        # v1.3.1 : null = identifiant déduit par la règle ; "" = aucune ligne source ne porte ce chiffre.
        ident = r["identifiant_source"]
        if ident is None:
            ident = ""
        elif ident == identifiant_deduit(r["id"], espace_de[r["id"]], champs[r["champ"]]["nom_officiel"]):
            ident = None
        valeurs.setdefault(r["id"], {})[cle] = [val, indice("sources", r["source_id"]), indice("millesimes", r["millesime"]),
                                                ident, indice("raisons", r["raison"]), indice("portees", r["portee"])]
        n_valeurs += 1
    for r in con.execute("SELECT * FROM insertion_lue ORDER BY id, rang"):
        insertions.setdefault(r["id"], []).append({k: r[k] for k in r.keys() if k not in ("id", "perimetre_json")})
    for r in con.execute("SELECT * FROM alternance_lien ORDER BY id, id_apprentissage"):
        liens.setdefault(r["id"], []).append({k: r[k] for k in r.keys() if k != "id"})
    formations = []
    for r in con.execute("SELECT * FROM formation ORDER BY id"):
        d = {k: r[k] for k in r.keys() if k not in ("identifiant_source",)}
        d["lieux"] = lieux.get(r["id"], [])
        d["v"] = valeurs.get(r["id"], {})
        if r["id"] in insertions:
            d["insertion"] = insertions[r["id"]]
        if r["id"] in liens:
            d["alternance_liens"] = liens[r["id"]]
        formations.append(d)
    concepts = [dict(r) for r in con.execute("SELECT * FROM concept ORDER BY concept_id")]
    communes = [[r["code_insee"], r["nom"], r["code_departement"], r["lat"], r["lon"]]
                for r in con.execute("SELECT * FROM commune ORDER BY code_insee")]
    con.close()
    # Témoin de complétude pour l'écran (demande de Jarvis, v1.3) : il recompte après décompression.
    meta = {**meta, "n_formations": len(formations), "n_valeurs": n_valeurs, "n_communes": len(communes),
            "format": "contrat v1.3.1 section 9"}
    doc = {"meta": meta, "dico": dico, "champs": champs, "sources": sources, "formations": formations,
           "concepts": concepts, "communes": {"cols": ["code_insee", "nom", "departement", "lat", "lon"], "rows": communes}}
    json_sortie.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":"), sort_keys=False), encoding="utf-8")
    ecrire_csv(formations, champs, dico, csv_sortie)
    return {"json_octets": json_sortie.stat().st_size, "json_sha256": sha256_fichier(json_sortie),
            "csv_octets": csv_sortie.stat().st_size, "csv_sha256": sha256_fichier(csv_sortie)}


COLONNES_CSV = (
    ("id", "Identifiant"), ("type", "Type"), ("filiere", "Filière"), ("intitule", "Intitulé"),
    ("etablissement", "Établissement"), ("statut", "Public / privé"), ("apprentissage", "Apprentissage (0/1)"),
    ("domaine", "Domaine"),
)
CHIFFRES_CSV = ("taux_acces@2025", "taux_acces@2024", "taux_acces@2023", "places@2025", "voeux_totaux@2025",
                "part_bac_general@2025", "part_bac_techno@2025", "part_bac_pro@2025", "part_boursiers@2025",
                "capacite@2025", "candidats_pp@2025", "alternance", "alternance@2025", "cout.droits_inscription_eur",
                "cout.scolarite_annuel_eur", "cout.fourchette_min_eur", "cout.fourchette_max_eur",
                "passage_mmopk_1_ou_2_ans_national", "capacites_mmopk_total")


def ecrire_csv(formations: list[dict], champs: dict, dico: dict, cible: Path) -> None:
    with cible.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        entetes = [lib for _, lib in COLONNES_CSV] + ["Commune", "Département", "Région", "Latitude", "Longitude"]
        for c in CHIFFRES_CSV:
            nom, _, s = c.partition("@")
            lib = champs.get(nom, {}).get("libelle", nom)
            entetes += [f"{lib}{' ' + s if s else ''}", f"{lib}{' ' + s if s else ''} : source"]
        entetes.append("Lien officiel")
        w.writerow(entetes)
        for f in formations:
            lieu = (f["lieux"] or [{}])[0]
            ligne = [f.get(k) for k, _ in COLONNES_CSV] + [lieu.get("commune"), lieu.get("code_departement"),
                                                           lieu.get("region"), lieu.get("lat"), lieu.get("lon")]
            for c in CHIFFRES_CSV:
                v = f["v"].get(c)
                if not v:
                    ligne += ["", ""]
                    continue
                raison = dico["raisons"][v[4]] if v[4] is not None else ""
                source = dico["sources"][v[1]] if v[1] is not None else ""
                ligne += [v[0] if v[0] is not None else f"non disponible : {raison}", source]
            ligne.append(f.get("lien_officiel"))
            w.writerow(ligne)


# ── Commande ───────────────────────────────────────────────────────────────────────────────
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--corpus", type=Path, default=CORPUS_DEFAUT)
    ap.add_argument("--sortie", type=Path, default=SORTIE_DEFAUT)
    ap.add_argument("--sans-copie-resultats", action="store_true", help="ne recopie pas le manifeste dans results/")
    ap.add_argument("--inclusion", type=Path, default=TABLE_INCLUSION,
                    help="table du périmètre (défaut : data/reference/domaines/inclusion.csv)")
    ap.add_argument("--ecrire-reference-derive", action="store_true",
                    help="geste nommé : fige les faits de cette construction comme référence du contrôle de dérive "
                         "(data/reference/debouches/derive_reference.csv)")
    deux_temps = ap.add_mutually_exclusive_group()
    deux_temps.add_argument("--sans-controles", action="store_true",
                            help="construit et écrit <sortie>/base_etape_c.sqlite.a_controler, sans contrôle")
    deux_temps.add_argument("--controler-seulement", action="store_true",
                            help="contrôle <sortie>/base_etape_c.sqlite.a_controler, puis le promeut ou le refuse")
    args = ap.parse_args(argv)
    if args.sans_controles and args.ecrire_reference_derive:
        print("--ecrire-reference-derive se passe à l'étape des contrôles (--controler-seulement)", file=sys.stderr)
        return 2

    sabotage = os.environ.get("ORIENTIA_SABOTAGE_C") or None
    if sabotage and sabotage not in SABOTAGES:
        print(f"ORIENTIA_SABOTAGE_C={sabotage!r} inconnu ; connus : {', '.join(SABOTAGES)}", file=sys.stderr)
        return 2
    sabotage_socle = graphe_debouches.sabotage()
    sabotage_site = sites_universite.sabotage()
    suffixe = f".sabote-{sabotage}" if sabotage else (f".sabote-socle-{sabotage_socle}" if sabotage_socle else
                                                      (f".sabote-site-{sabotage_site}" if sabotage_site else ""))
    args.sortie.mkdir(parents=True, exist_ok=True)
    base = args.sortie / f"base_etape_c{suffixe}.sqlite"
    manifeste = args.sortie / f"base_etape_c{suffixe}.manifest.json"
    a_controler = base.with_name(base.name + ".a_controler")
    if args.controler_seulement:
        if not a_controler.exists():
            print(f"rien à contrôler : {a_controler} absent (le construire par --sans-controles)", file=sys.stderr)
            return 2
        return controler_et_promouvoir(a_controler, base, manifeste, sabotage, args.sortie, suffixe,
                                       ecrire_reference_derive=args.ecrire_reference_derive,
                                       sans_copie_resultats=args.sans_copie_resultats)
    debut = time.perf_counter()

    corpus_octets = args.corpus.read_bytes()
    corpus = json.loads(corpus_octets)
    c = Constructeur(corpus, sabotage=sabotage, inclusion=Inclusion.charger(args.inclusion))
    lignes = c.construire()
    refs = graphe_debouches.References.charger()
    sources = graphe_debouches.colonnes_source(sources_montrees(c.table_sources() + [
        graphe_fil_maths.source_annexe(), graphe_fil_maths.source_salaires_2022(c.verrou),
        graphe_annees_ouvertes.source_ligne(c.verrou), graphe_poursuites_onisep.source_ligne(c.verrou)]
        + graphe_metiers.sources_table()), refs)
    constructeur_graphe = graphe_debouches.ConstructeurGraphe(
        lignes.formation, lignes.valeur, lignes.insertion_ligne, corpus,
        lire_csv(chemin_verifie("insersup")), lire_csv(chemin_verifie("inserjeunes_bts")), refs,
        paysage_par_gta(),
        inserjeunes_cfa=lire_csv(chemin_verifie("inserjeunes_cfa_bts")))
    graphe, lignes.valeur = constructeur_graphe.construire()
    # Domaines (ordre 2026-10-03-1255, M1) : ajoutés au graphe, lus par rien.
    refs_domaines = graphe_domaines.ReferencesDomaines.charger()
    rangement = graphe_domaines.Rangement(
        constructeur_graphe.g, lignes.formation, lire_csv(chemin_verifie("insersup")),
        json.loads(chemin_verifie("monmaster_2025").read_text(encoding="utf-8")),
        lire_csv(chemin_verifie("inserjeunes_bts")), refs_domaines, constructeur_graphe.version,
        {f"psup:{f['cod_aff_form']}": " ".join(str(f.get(k) or "") for k in ("intitule_officiel", "detail"))
         for f in corpus if f.get("source") == "parcoursup" and f.get("cod_aff_form")},
        inserjeunes_cfa=lire_csv(chemin_verifie("inserjeunes_cfa_bts")))
    rangement.construire()
    # Fil des maths (ordre 2026-10-04-1315, F1) : liens licence vers master et insertion des masters, lus par rien.
    refs_fil = graphe_fil_maths.ReferencesFil.charger()
    fil = graphe_fil_maths.FilMaths(constructeur_graphe, lignes.formation,
                                    json.loads(chemin_verifie("monmaster_2025").read_text(encoding="utf-8")),
                                    lire_csv(chemin_verifie("insersup")), refs_fil,
                                    insersup_2022=lire_csv(chemin_verifie("insersup_salaires_2022")))
    fil.construire()
    lignes.valeur = fil.resumes(lignes.valeur)
    # Lot insertion (ordre 2026-10-12-1120) : chiffre national InserSup de la mention, après les liens de mention.
    nationale = graphe_insertion_nationale.InsertionNationale(constructeur_graphe, lignes.formation,
                                                              lire_csv(chemin_verifie("insersup")))
    nationale.construire()
    # Vague 2 (ordre 2026-11-16-1340) : années ouvertes (inscrits en L2, L3, M2) des licences et masters déjà en base.
    annees = graphe_annees_ouvertes.AnneesOuvertes(constructeur_graphe, lignes.formation,
                                                   lire_csv(chemin_verifie("sise_diplomes_2024_25")))
    annees.construire()
    # Métiers (ordre 2026-10-05-1505, phase B) : noeuds métier, liens propose, étapes génériques, lus par rien.
    refs_metiers = graphe_metiers.ReferencesMetiers.charger()
    metiers = graphe_metiers.Metiers(constructeur_graphe, fil, graphe_metiers.Sources.charger(), refs_metiers)
    metiers.construire()
    # Lot Dauphine (ordre 2026-10-30-0840, contrat docs/universites/dauphine/lot/CONTRAT-lot-dauphine.md) : fiches,
    # valeurs, poursuites et métiers du site, posés APRÈS toutes les étapes du graphe (aucune ne voit une fiche univ:).
    site = sites_universite.SiteUniversite(constructeur_graphe.g, lignes.formation, lignes.lieu, lignes.valeur,
                                           c.centres, lire_csv(chemin_verifie("insersup")), c.affichage_sise,
                                           c.inclusion)
    site.construire()
    # Vague 2 : fiches neuves nées de SISE (licences pro, L3 et M2 sans ancre), posées après le lot Dauphine.
    fiches_sise = graphe_fiches_sise.FichesSise(constructeur_graphe, lignes.formation, lignes.lieu,
                                                lire_csv(chemin_verifie("sise_diplomes_2024_25")), c.centres,
                                                c.affichage_sise, c.inclusion, annees.servies, lignes.valeur,
                                                lire_csv(chemin_verifie("insersup")))
    fiches_sise.construire()
    # V3b couche 1 (ordre 2026-11-16-1340, docs/catalogue/v3b/PLAN-construction-couche1.md, C2) : enrichissement des
    # fiches Parcoursup des écoles, fiches neuves `univ:e…`, fiches des concours, depuis les seules tables relues de
    # data/reference/v3b_*. AVANT remplir_departements (M20), qui nomme aussi le département de leurs lieux ; la règle
    # M16 est passée par le module à ses lieux neufs (elle ne vit qu'à la création des lieux Parcoursup).
    ecoles = ecoles_v3b.EcolesV3b(lignes.formation, lignes.lieu, lignes.valeur, g=constructeur_graphe.g,
                                  communes=lignes.commune, centres=c.centres)
    ecoles.construire()
    # Refus du 18/11 (T-PRINCIPAL, T-ECO-AFFICHAGE) : les fiches neuves sont rangées par le même mécanisme que les autres
    # (Rangement.ranger, regles_par_type.csv, règles V3B-NSF-*), après le rangement de tout le reste.
    rangement.ranger(ecoles.nouvelles)
    for ch in ecoles_v3b.CHAMPS if ecoles.sabotage != "construction_a_blanc" else ():
        if ch["champ"] in c.champs:
            raise ValueError(f"V3b : champ {ch['champ']} déjà déclaré dans {TABLE_CHAMPS.name}")
        c.champs[ch["champ"]] = ch
    # M20 (relecture de la prod) : après toutes les étapes qui posent un lieu.
    Constructeur.remplir_departements(lignes, sabotage)
    # Vague 2 : poursuites d'études nationales de l'Onisep, après les licences pro nées de SISE (arrivées dn:lp).
    onisep_brut = graphe_poursuites_onisep.lire_poursuites(chemin_verifie(graphe_poursuites_onisep.SOURCE))
    poursuites = graphe_poursuites_onisep.PoursuitesOnisep(constructeur_graphe, lignes.formation, onisep_brut)
    poursuites.construire()
    # Vague métiers (ordre 2026-11-16-2350) : liens des licences pro de la vague 2 (L3, propose), puis un noeud par
    # fiche Onisep et ses textes cités, en dernier (la règle « reliée » se lit sur tous les liens construits).
    metiers.licences_pro()
    metiers.vague_metiers()
    sources += site.sources(refs.sources[sites_universite.FAMILLE])
    sources += [] if ecoles.sabotage == "construction_a_blanc" else [dict(s) for s in ecoles_v3b.SOURCES]
    graphe["noeud"] = list(constructeur_graphe.g.noeud.values())
    graphe["identifiant"] = list(constructeur_graphe.g.identifiant.values())
    graphe["fait"] = list(constructeur_graphe.g.fait.values())
    graphe["lien"] = list(constructeur_graphe.g.lien.values())
    entrees = {
        "corpus": {"chemin": str(args.corpus), "sha256": hashlib.sha256(corpus_octets).hexdigest(), "fiches": len(corpus)},
        "verrou": {"sha256": sha256_fichier(RACINE / "data/reference/sources_officielles.json")},
        "table_domaines": {"sha256": sha256_fichier(TABLE_DOMAINES)},
        "table_types": {"sha256": sha256_fichier(TABLE_TYPES)},
        "table_champs": {"sha256": sha256_fichier(TABLE_CHAMPS)},
        "table_inclusion": {"chemin": str(args.inclusion), "sha256": sha256_fichier(args.inclusion)},
        "bruts": {k: c.verrou[k]["sha256"] for k in ("parcoursup_2025", "parcoursup_apprentissage_2025",
                                                     "monmaster_2025", "geo_api_communes", "insee_cog_communes_2025",
                                                     "insersup", "insersup_salaires_2022", "inserjeunes_bts",
                                                     "inserjeunes_cfa_bts",
                                                     "cartographie_parcoursup_2025", "sise_diplomes_2024_25",
                                                     "onisep_ideo_fiches_formations")},
        # Vague 1 : catalogue qui a piloté les lignes de session, et manifeste des fichiers écrits par session_catalogue.
        "catalogue": catalogue_demande(),
        "references_debouches": {p.name: sha256_fichier(p) for p in refs.fichiers()},
        "references_domaines": {p.name: sha256_fichier(p) for p in refs_domaines.fichiers()},
        "references_fil_maths": {p.name: sha256_fichier(p) for p in refs_fil.fichiers()},
        "references_metiers": {p.name: sha256_fichier(p) for p in refs_metiers.fichiers()},
        "bruts_metiers": {k: c.verrou[k]["sha256"] for k in (graphe_metiers.SOURCE_FICHES, graphe_metiers.SOURCE_ROME,
                                                             graphe_metiers.SOURCE_RNCP)},
        "site_dauphine": {p.relative_to(RACINE).as_posix(): sha256_fichier(p) for p in sites_universite.entrees()},
        "ecoles_v3b": {p.relative_to(RACINE).as_posix(): sha256_fichier(p) for p in controles_v3b.entrees()},
        "pages_publiques": {"manifeste": str(MANIFESTE_PAGES.relative_to(RACINE)),
                            "sha256": sha256_fichier(MANIFESTE_PAGES),
                            "empreinte_cache": c.releve_pages.get("empreinte_cache")},
    }
    # B733 : posés une fois sur toutes les fiches, quelle que soit l'étape qui les a ajoutées.
    lignes.compte("noms_parcoursup_poses", poser_noms_parcoursup(lignes.formation, noms_parcoursup_par_gta()))
    meta = {"commande": "python -m src.collect.base_etape_c", "contrat": "results/donnee_etape_c/CONTRACT.md v1.2",
            "sabotage": sabotage, "entrees": entrees, "comptes_construction": dict(sorted(lignes.comptes.items())),
            "exclusions": c.inclusion.exclusions_postbac, "fil_maths": fil.meta(),
            "metiers": metiers.meta(), "insertion_nationale": nationale.meta(), "annees_ouvertes": annees.meta(), "fiches_sise": fiches_sise.meta(), "poursuites_onisep": poursuites.meta(), "site_dauphine": site.meta(),
            "ecoles_v3b": ecoles.bilan()}
    # Ce que les contrôles lisent de la construction elle-même (et non du fichier) : écrit dans le fichier, relu puis
    # retiré par controler_et_promouvoir, dans ce processus comme dans un autre.
    meta[CLE_ETAT] = {"fautes_lot": {k: v[:5] for k, v in c.fautes_lot.items() if v},   # lot PASS/LAS : B31, bloc santé
                      "alarmes": constructeur_graphe.alarmes + rangement.alarmes + fil.alarmes + metiers.alarmes,
                      "sabotages": leviers_sabotage()}
    # Construction dans un fichier provisoire : une base refusée par un contrôle bloquant ne prend jamais la place
    # de la base attendue (contrat 1 : « rejeté par construction », la construction s'arrête).
    provisoire = base.with_name(base.name + ".en_construction")
    ecrire_sqlite(lignes, sources, c.champs, meta, provisoire, graphe)
    print(f"durée de la construction : {time.perf_counter() - debut:.0f} s", file=sys.stderr)
    if args.sans_controles:
        provisoire.replace(a_controler)
        print(f"construite, non contrôlée : {a_controler}")
        return 0
    return controler_et_promouvoir(provisoire, base, manifeste, sabotage, args.sortie, suffixe,
                                   ecrire_reference_derive=args.ecrire_reference_derive,
                                   sans_copie_resultats=args.sans_copie_resultats)


CLE_ETAT = "etat_construction"


def leviers_sabotage() -> dict[str, str]:
    """Les variables ORIENTIA_SABOTAGE_* vues par ce processus : la construction et ses contrôles doivent voir les mêmes."""
    return {k: v for k, v in sorted(os.environ.items()) if k.startswith("ORIENTIA_SABOTAGE_") and v}


def controles_globaux(con: sqlite3.Connection, refs, onisep_brut, sabotage: str | None = None,
                      sabotage_socle: str | None = None) -> tuple[dict, list]:
    """Les contrôles bloquants qui lisent la base écrite (hors fautes vues à la construction), leviers de la base
    appliqués d'abord. Sortie de `controler_et_promouvoir` le 18/11 (refus de la base V3b par T-PRINCIPAL, T-UNIV-CLE,
    T-ECO-PERIMETRE et T-ECO-AFFICHAGE, que les tests de la couche 1 ne jouaient pas) : la construction et
    `tests/test_v3b_controles_globaux.py` appellent la même liste."""
    if sabotage_socle:
        graphe_debouches.saboter(con, sabotage_socle)
    if sabotage in controles_eco.SABOTAGES:
        controles_eco.saboter(con, sabotage)
    if sabotage in controles_domaine.SABOTAGES:
        controles_domaine.saboter(con, sabotage)
    if sabotage in controles_v3b.SABOTAGES_CONTROLE:
        controles_v3b.saboter(con, sabotage)
    if sabotage == "jargon_affiche":
        jargon.saboter(con)
    if sabotage == "cause_affirmee":
        jargon.saboter_cause(con)
    fautes, alarmes = graphe_debouches.controler(con, refs)
    fautes.update(controles_domaine.controler_tous(con))   # un lot par ligne de controles_lots.csv (L0), dont l'éco
    fautes.update({k: v[:5] for k, v in sites_universite.controler(con).items()})   # lot Dauphine
    fautes.update({k: v[:5] for k, v in controles_v3b.controler(con).items()})      # V3b couche 1
    fautes.update(graphe_annees_ouvertes.controler(con))                              # vague 2, années ouvertes
    fautes.update(graphe_fiches_sise.controler(con))                                  # vague 2, fiches neuves
    fautes.update(graphe_poursuites_onisep.controler(con, onisep_brut))              # vague 2, poursuites Onisep
    fautes.update(session_catalogue.controler_raisons(con))                           # B445, raison des chiffres absents
    fautes.update(jargon.controler(con))                                              # M19, aucun mot de la collecte
    if not refs.derive:
        fautes["T-DERIVE"] = [("référence de dérive absente : la construire par --ecrire-reference-derive",)]
    return fautes, alarmes


def controler_et_promouvoir(provisoire: Path, base: Path, manifeste: Path, sabotage: str | None, sortie: Path,
                            suffixe: str, *, ecrire_reference_derive: bool, sans_copie_resultats: bool) -> int:
    """Contrôles bloquants sur le fichier écrit, puis promotion (base, exports, manifeste) ou refus (`.refusee`).

    Ne lit que le fichier et les références : appelée dans le processus de la construction, ou dans un autre
    (`--controler-seulement`), elle fait la même chose."""
    debut = time.perf_counter()
    with sqlite3.connect(provisoire) as con:
        meta = {k: json.loads(v) for k, v in con.execute("SELECT cle, valeur FROM meta")}
        etat = meta.pop(CLE_ETAT, None)
        if etat is None:
            print(f"{provisoire} ne porte pas l'état de sa construction : refusé sans contrôle", file=sys.stderr)
            return 2
        if etat["sabotages"] != leviers_sabotage():
            print(f"leviers de sabotage différents de ceux de la construction : {etat['sabotages']} contre "
                  f"{leviers_sabotage()} ; refusé sans contrôle", file=sys.stderr)
            return 2
        con.execute("DELETE FROM meta WHERE cle = ?", (CLE_ETAT,))
    refs = graphe_debouches.References.charger()
    sabotage_socle = graphe_debouches.sabotage()
    onisep_brut = graphe_poursuites_onisep.lire_poursuites(chemin_verifie(graphe_poursuites_onisep.SOURCE))
    with sqlite3.connect(provisoire) as con:
        if ecrire_reference_derive:
            n = graphe_debouches.ecrire_reference_derive(con, graphe_debouches.REFERENCES / "derive_reference.csv")
            print(f"référence de dérive figée : {n} faits")
            refs = graphe_debouches.References.charger()
        fautes, alarmes = controles_globaux(con, refs, onisep_brut, sabotage, sabotage_socle)
        fautes.update(etat["fautes_lot"])                       # lot PASS/LAS : B31, bloc santé, vus à la construction
        alarmes = etat["alarmes"] + alarmes
        meta["controles_socle"] = {"fautes": {k: [list(map(str, x)) for x in v] for k, v in fautes.items()},
                                   "alarmes": alarmes}
        con.execute("INSERT OR REPLACE INTO meta VALUES ('controles_socle', ?)",
                    (json.dumps(meta["controles_socle"], ensure_ascii=False, sort_keys=True),))
    for a in alarmes:
        print(f"alarme : {a}")
    print(f"durée des contrôles : {time.perf_counter() - debut:.0f} s", file=sys.stderr)
    if fautes:
        refusee = base.with_name(base.name + ".refusee")
        provisoire.replace(refusee)
        for k, v in fautes.items():
            print(f"CONTRÔLE BLOQUANT {k} : {len(v)} faute(s), ex. {v[:3]}", file=sys.stderr)
        print(f"construction refusée : {refusee}", file=sys.stderr)
        return 1
    provisoire.replace(base)
    if sabotage == "table_orpheline":
        with sqlite3.connect(base) as con:
            con.execute("CREATE TABLE fantome (cle TEXT PRIMARY KEY, valeur NUMERIC)")
            con.execute("INSERT INTO fantome VALUES ('psup:7596', 42)")
    empreinte, comptes = empreinte_canonique(base)
    export_meta = {"genere_le": _maintenant(), "corpus_sha256": meta["entrees"]["corpus"]["sha256"][:12],
                   "base_empreinte": empreinte[:12], "commande": meta["commande"], "sabotage": sabotage,
                   "perimetre": "post-bac Parcoursup et apprentissage des domaines informatique, cyber, data/IA, santé, "
                                "maths (règles M01-M03) et économie-gestion (règles E01-E09), masters info, maths et "
                                "économie-gestion MonMaster 2025"}
    exports = exporter(base, sortie / f"base_etape_c{suffixe}.explorateur.json",
                       sortie / f"base_etape_c{suffixe}_formations.csv", export_meta)
    doc = {"genere_le": export_meta["genere_le"], **meta,
           "sortie": {"chemin": str(base), "sha256_fichier": sha256_fichier(base), "empreinte_canonique": empreinte,
                      "lignes": comptes}, "exports": exports}
    manifeste.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not sabotage and not sans_copie_resultats:
        RESULTATS.mkdir(parents=True, exist_ok=True)
        (RESULTATS / "manifest_base.json").write_text(manifeste.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"{base}  empreinte {empreinte[:12]}  {comptes}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
