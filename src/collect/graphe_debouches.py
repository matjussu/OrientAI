"""Socle du graphe des débouchés dans la base C (étape 3 du chantier débouchés).

Contrat : `docs/debouches/CONTRAT-donnees-debouches.md` v1.1 (sections 2, 5, 6, 7, 13). Ordre
2026-10-02-2125 (Jarvis), plan court validé avec les décisions D1 à D7.

Ce module :
- construit les tables du graphe (noeud, identifiant, indicateur, fait, lien, regle, compatibilite,
  compatibilite_domaine, projection_lecture) à partir des lignes déjà calculées par `base_etape_c` ;
- y migre les débouchés existants (D1) : l'insertion (ex-`insertion_ligne`), les taux nationaux de passage en
  MMOPK et le concept de la réforme 2027 (ex-`valeur` de portée nationale), les capacités MMOPK des universités
  (ex-`valeur` de portée université). Les lignes migrées sortent de `valeur` ; `insertion_ligne` disparaît : une
  donnée, un seul endroit ;
- écrit les vues de lecture (`fait_expose`, `valeur_lue`, `insertion_lue`) qui remettent les faits à la forme que
  lisent les outils, de sorte que leurs sorties restent identiques à l'octet (preuve : docs/debouches/socle/) ;
- contrôle la base construite (contrôles bloquants du contrat, 7.4) et liste les alarmes non bloquantes.

Non migré, et pourquoi (D1, décision Jarvis du 02/10) : le coût, l'alternance et les chiffres d'admission
(règles constante_type_statut, onisep_uai*, regle_legale_apprentissage, meme_diplome_meme_uai_ou_meme_commune)
ne sont pas des débouchés ; ils restent dans `valeur`, hors du graphe. Les absences (`non_disponible` et leur
raison) restent aussi dans `valeur` : elles ne portent aucun chiffre.

Levier de falsification (jamais en prod) : `ORIENTIA_SABOTAGE_SOCLE=<nom>` (liste dans SABOTAGES) ; chaque
sabotage casse une garantie dans la base construite et le contrôle qui la garde doit arrêter la construction.
"""
from __future__ import annotations

import csv
import json
import os
import re
import sqlite3
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from src.base_c import CLES_GRAPHE, SCHEMA_GRAPHE  # noqa: F401 - réexportés pour la construction
from src.collect.insertion import (CIEL, INSERJEUNES_CFA, PREDECESSEURS, RATTACHEMENT_CFA, RATTACHEMENT_INGENIEUR,
                                   RATTACHEMENT_CFA_PREDECESSEUR, RATTACHEMENT_PREDECESSEUR, SUFFIXE_APPRENTISSAGE,
                                   norme_libelle)

RACINE = Path(__file__).resolve().parents[2]
REFERENCES = RACINE / "data/reference/debouches"

STATUTS_EXPOSES = ("exact_code", "valide")
LICENCES_EXPOSEES = ("ouverte", "ouverte_info_publique", "accord_ecrit")
# Fraîcheur (contrat 8, Q10 validée) : un fait dont l'observation a fini il y a plus de 8 ans n'est jamais rendu.
FRAICHEUR_MAX_ANS = 8
# Raison écrite quand tous les liens d'insertion d'une fiche attendent une relecture. Texte provisoire : aucune mise
# en prod tant que Matteo n'a pas relu ces liens (Q8, décision Jarvis D2) ; le libellé définitif est au lot d'affichage.
RAISON_A_RELIRE = "rattachement de cette formation à la ligne de la source en cours de relecture"
# Prédicat des doubles diplômes, repris de la mesure C11 (docs/debouches/mesures/contrat.py).
MOTS_DOUBLE = ("double", "bi-licence", "bidisciplinaire")
SYSTEMES_SUPPOSES = ("nsf_mefstat11_supposee", "nsf_cfd_suppose")
# Amendement P1 bis (contrat v1.2, socle du 02/10/2026, A3 tranché par Jarvis, à valider par Matteo avant toute prod) :
# un fait au grain de la mention ou de la spécialité accréditée (InserSup « Licence générale » et « but », plus tard
# les masters) a pour domaine celui de la mention, fixé par l'accréditation de l'établissement et publié par la seule
# source (arrêté cadre national du 22/01/2014, relevé dans data/reference/debouches/sources/). Son étage large est
# gardé par l'égalité de mention au même établissement (T-COHERENCE, liens exact_code ET valide), jamais comparé au
# domaine de la fiche, qui décrit son parcours. La contrainte de niveau (T-MATRICE) reste entière.
TYPES_MENTION = ("Licence générale", "but")
# v1.5 (fil des maths) : un fait de master InserSup est au grain de la mention (contrat 10.4, 11.5). Il reçoit l'égalité
# de mention au même établissement (T-COHERENCE, liens valide compris) SANS quitter T-DOMAINE : aucun relâchement. Mesure
# du 04/10 : 30 des 172 rattachements (16 MIASHS, 14 masters rangés informatique) attendent deux lignes de
# compatibilite_domaine, soumises à Matteo (question F1-1).
TYPES_COHERENCE = TYPES_MENTION + ("Master LMD",)
NOMENCLATURE_LICENCE = REFERENCES / "sources/legifrance_JORFTEXT000028543633_annexe.txt"

COLONNES_INSERTION = ("id", "rang", "dispositif", "promotion", "regime", "granularite", "etablissement", "diplome",
                      "effectif_sortants", "effectif_poursuivants", "taux_emploi_6m", "taux_emploi_12m",
                      "taux_poursuite_etudes", "taux_emploi_salarie_fr_6m", "taux_emploi_salarie_fr_12m",
                      "taux_emploi_salarie_fr_18m", "taux_emploi_stable_12m", "salaire_median_net_12m_eur",
                      "non_diffuse", "perimetre_json", "source_id")
COLONNES_VALEUR = ("id", "champ", "session", "valeur_num", "valeur_texte", "unite", "statut", "raison", "source_id",
                   "millesime", "identifiant_source", "rattachement", "portee")

SABOTAGES = {
    "matrice": "S1 : les taux de passage en MMOPK (filière PASS) reliés à un master d'informatique",
    "domaine_cle": "S1 bis : une licence d'informatique reliée en exact_code au noeud InserSup d'une mention de santé",
    "domaine_large": "S1 ter : une LAS rangée informatique reliée par un lien valide (relu à tort) à la filière LAS : hors "
                     "grain de la mention, l'étage large reste comparé au domaine de la fiche",
    "mention_relue_a_tort": "S1 ter au grain de la mention : un BUT de santé relié par un lien valide au BUT Informatique",
    "mention_autre_domaine": "une ligne InserSup « Economie et gestion » (DEG) reliée à une licence de mention Lettres (ALL)",
    "portee": "S2 : un fait de la filière PASS porté par une formation",
    "origine": "S3 : un fait sans origine",
    "niveau": "S4 : un fait dérivé de deux sources de niveaux différents",
    "statut": "S5 : la vue de lecture rend aussi les liens propose",
    "relecteur": "S6 : un lien valide sans relecteur",
    "derive": "S7 : un taux d'emploi d'un même millésime modifié (+1)",
    "b1": "S9 : une LAS reliée à une ligne InserSup « Licence générale »",
    "qualificatifs": "S10 : un taux sans millésime ni population",
    "licence": "S15 : la vue de lecture rend une source « interdite »",
    "sous_type": "S16 : un bachelor relié au diplôme d'ingénieur de son école",
    "resume": "un résumé d'insertion qui ne dit plus le nombre de lignes rendues",
    "predecesseur_option_croisee": "T-B17-OPTION : une fiche CIEL reliée à la ligne du BTS SN de l'autre option (B17)",
    # Domaines (contrat v1.3, section 16 ; src.collect.graphe_domaines).
    "rangement_sans_principal": "une licence sans rangement principal",
    "rangement_supplementaire_hors_perimetre": "un second principal marqué sur une fiche hors CIEL A (lot 4)",
    "rangement_double_un_principal": "une double licence réduite à un seul principal",
    "rangement_cycle": "un domaine SISE rendu enfant d'un de ses secteurs (cycle)",
    "rangement_orphelin": "le groupe NSF 331 « Santé » détaché de son sous-domaine",
    "rangement_sans_affichage": "plus aucun poste n'est affiché « Santé »",
    "rangement_secondaire_egal": "un secondaire qui s'affiche comme le principal de la même formation",
    "rangement_nature": "un rangement principal qui pointe vers un libellé d'affichage au lieu d'un poste officiel",
    "rangement_relu_sans_regle": "un rattachement d'affichage passé valide sans sa ligne de référence (plan M2, 1.1)",
    # Lot 1 éco-gestion (ordre 2026-10-22-1450) : T-PRINCIPAL, T-HIERARCHIE, T-AFFICHAGE vus rougir sur le domaine.
    "rangement_eco_sans_principal": "une école de commerce sans rangement principal",
    "rangement_eco_orphelin": "le groupe NSF 314 (DCG) détaché de son sous-domaine",
    "rangement_eco_sans_affichage": "plus aucun poste n'est affiché « Économie et gestion »",
    # Fil des maths (contrat v1.5, section 17 ; src.collect.graphe_fil_maths).
    "fil_statut": "S5 étendu aux liens : la vue lien_lu rend aussi les liens propose",
    "fil_licence": "S15 étendu aux liens : la source de l'annexe « non établie » rendue par lien_lu",
    "fil_relecteur": "S6 étendu aux liens : une compatibilité passée valide sans relecteur",
    "fil_hors_texte": "un lien absent du texte : licence Mathématiques vers master Droit public",
    "fil_relu_sans_regle": "un rattachement d'insertion de master dont statut ou relecteur ne vient pas de la ligne de sa règle",
    "fil_niveau": "un master relié à une mention de licence",
    "fil_relu_hors_perimetre": "la validation d'une règle du fil étendue à un master hors de son périmètre de relecture",
    # Métiers (contrat docs/metiers/CONTRAT-metiers.md v0.2, 7.3 ; src.collect.graphe_metiers).
    "metier_brut_altere": "T-SOURCE : une page archivée altérée d'un octet au chargement",
    "metier_par_ressemblance": "T-METIER-EXACT : une mention reliée à un métier par une FOR qui n'est pas la sienne",
    "metier_sans_relecture": "T-METIER-RELU : un lien mention vers métier passé valide sans ligne relue",
    "metier_sens_observe": "T-METIER-NATURE : un master relié à un métier par mene_a_observe",
    "metier_salaire": "T-METIER-INDICATEURS : un salaire InserSup chiffré porté par un noeud métier",
    # Vague métiers (ordre 2026-11-16-2350, src.collect.metiers_vm).
    "metier_salaire_chiffre_altere": "T-METIER-SALAIRE-EXACT : un chiffre changé dans un texte de salaire",
    "metier_salaire_autre_fiche": "T-METIER-SALAIRE-EXACT : le texte de salaire d'une autre fiche",
    "metier_salaire_coupe": "T-METIER-SALAIRE-EXACT : un texte de salaire privé de son qualificatif",
    "metier_salaire_perdu": "T-METIER-SALAIRE-COMPTE : un texte de salaire de la fiche absent de la base",
    "metier_salaire_numerique": "T-METIER-SANS-CALCUL : un montant écrit en valeur_num sur un fait de salaire",
    "metier_salaire_exclu": "T-METIER-SALAIRE-EXCLU : un salaire posé sur une fiche exclue par la relecture",
    "metier_salaire_suspect_non_relu": "T-METIER-SALAIRE-RELU : un texte désigné par le détecteur sans ligne relue",
    "metier_marche_altere": "T-METIER-SALAIRE-EXACT : une phrase retirée du texte « marché du travail »",
    "metier_citee_inventee": "T-METIER-CITEES : une formation non reliée qui n'est pas citée par la fiche",
    "metier_citee_rejetee": "T-METIER-REJET-CACHE : une formation au lien rejeté réexposée comme non reliée",
    "metier_lp_autre_for": "T-METIER-EXACT : un lien licence pro vers métier par la FOR d'une autre licence pro",
    "metier_lp_regle_inversee": "T-METIER-L3 : un lien licence pro vers un métier sous bac+2 passé valide",
    "metier_lp_propose_reste": "T-METIER-L3 : un lien licence pro resté propose malgré la règle de Matteo",
    "metier_vue_source_nulle": "T-VUE-PROJECTION : des liens releve_de sans source, écartés par lien_lu sans erreur",
    "metier_source_fermee": "T-METIER-LICENCE : la source des fiches « non établie » rendue par metier_lu",
    "metier_statut_expose": "T-METIER-STATUT : metier_lu et etape_lue rendent aussi les liens propose",
    "metier_decision_orpheline": "T-METIER-DECIDE : une décision de Matteo qui ne désigne plus aucun lien construit",
    "metier_sante_autre_diplome": "T-SANTE-RELEVE : une fiche de santé reliée au diplôme d'une autre ligne de correspondance",
    "metier_nom_invente": "T-METIER-NOMS : un nom de métier écrit à la main, absent du brut Onisep (contrat Métiers v0.4)",
    "etape_extrait_paraphrase": "T-ETAPE-EXTRAIT : l'extrait d'un lien d'étape paraphrasé",
    "etape_transition_echue": "T-ETAPE-PERIODE : une disposition transitoire échue rendue par fait_metier_lu",
    "etape_nsi_hors_informatique": "T-ETAPE-NSI : une licence sans « informatique » reliée au CAPES NSI (B15)",
    "metier_lot4_autre_option": "T-LOT4-RELEVE : une fiche CIEL A reliée au noeud de l'option B (lot 4)",
    "metier_lot4_parcours_non_ouvert": "T-LOT4-RELEVE : un BUT relié à un parcours que sa formation n'ouvre pas (lot 4)",
    "metier_cs_relie_au_bts": "T-LOT4-RELEVE : un certificat de spécialisation relié au noeud d'une option du BTS SIO (B16)",
}


def sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_SOCLE") or None
    if s is not None and s not in SABOTAGES:
        raise ValueError(f"ORIENTIA_SABOTAGE_SOCLE={s!r} inconnu ; connus : {', '.join(SABOTAGES)}")
    return s


# ── Références versionnées ─────────────────────────────────────────────────────────────────
def lire_csv(p: Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def _horizon(texte: str) -> int | None:
    return int(texte) if texte not in ("", None) else None


@dataclass
class References:
    dossier: Path = REFERENCES
    indicateurs: list[dict] = field(default_factory=list)
    projection: list[dict] = field(default_factory=list)
    compatibilite: list[dict] = field(default_factory=list)
    compatibilite_domaine: list[dict] = field(default_factory=list)
    regles: dict[str, dict] = field(default_factory=dict)
    sources: dict[str, dict] = field(default_factory=dict)
    liens_releves: list[dict] = field(default_factory=list)
    derive: list[dict] = field(default_factory=list)
    acquittements: list[dict] = field(default_factory=list)
    # Train P2 : règles d'inférence validées par une relecture (regle_id -> ligne : statut, relu_par, relu_le, note).
    regles_relues: dict[str, dict] = field(default_factory=dict)

    @classmethod
    def charger(cls, dossier: Path = REFERENCES) -> "References":
        r = cls(dossier=dossier)
        r.indicateurs = lire_csv(dossier / "indicateurs.csv")
        r.projection = lire_csv(dossier / "projection_lecture.csv")
        r.compatibilite = lire_csv(dossier / "compatibilite.csv")
        r.compatibilite_domaine = lire_csv(dossier / "compatibilite_domaine.csv")
        r.regles = {x["regle_id"]: x for x in lire_csv(dossier / "regles.csv")}
        r.sources = {x["source_id"]: x for x in lire_csv(dossier / "sources_statut.csv")}
        r.liens_releves = lire_csv(dossier / "liens_releves.csv")
        r.derive = lire_csv(dossier / "derive_reference.csv") if (dossier / "derive_reference.csv").exists() else []
        r.acquittements = lire_csv(dossier / "acquittements.csv")
        # Absente (copie de références d'un test) : aucune règle relue, les liens restent proposés (le sens prudent).
        for x in (lire_csv(dossier / "regles_relues.csv") if (dossier / "regles_relues.csv").exists() else []):
            if x["regle_id"] in r.regles_relues or x["regle_id"] not in r.regles:
                raise ValueError(f"regles_relues.csv : règle {x['regle_id']!r} en double ou absente de regles.csv")
            if x["statut"] not in ("propose", "valide") or (x["statut"] == "valide" and not (x["relu_par"] and x["relu_le"])):
                raise ValueError(f"regles_relues.csv : {x['regle_id']} au statut {x['statut']!r} ou validée sans relecteur")
            r.regles_relues[x["regle_id"]] = x
        return r

    def fichiers(self) -> list[Path]:
        return sorted(p for p in self.dossier.glob("*.csv"))


def colonnes_source(sources: list[dict], refs: References) -> list[dict]:
    """Ajoute niveau et statut de licence à chaque source ; une source sans statut écrit arrête la construction."""
    manquantes = sorted({s["source_id"] for s in sources} - set(refs.sources))
    if manquantes:
        raise ValueError(f"sources sans niveau ni statut de licence dans sources_statut.csv : {manquantes}")
    out = []
    for s in sources:
        st = refs.sources[s["source_id"]]
        out.append({**s, "niveau": st["niveau"], "licence_statut": st["licence_statut"],
                    "licence_etablie": int(st["licence_etablie"]), "licence_motif": st["motif"]})
    return out


# ── Construction ───────────────────────────────────────────────────────────────────────────
def type_matrice(formation: dict) -> str:
    """Type de la fiche sur l'axe niveau (contrat 0) : les écoles d'ingénieurs se coupent en sous-types d'après
    `type_libelle` (mesure E-M5 : 10 cycles « (bac + 5) », 30 bachelors « (bac + 3) »)."""
    if formation["type"] != "ecole_ingenieur":
        return formation["type"]
    tl = formation.get("type_libelle") or ""
    if "(bac + 5)" in tl:
        return "ingenieur_cycle"
    if "(bac + 3)" in tl:
        return "bachelor_ecole"
    return "ecole_autre"


def fin_observation(millesime: str | None, horizon: int | None) -> int | None:
    """Année de fin d'observation, approchée à l'année (contrat 8) : dernière année citée par le millésime, plus
    l'horizon en années entamées. InserSup « 2024 » à 18 mois : 2026 ; InserJeunes « cumul 2023-2024 » à 12 mois :
    2025 ; « rentrée 2026/27 » : 2026."""
    annees = [int(a) for a in re.findall(r"(?<!\d)(20\d\d)(?!\d)", millesime or "")]
    if not annees:
        return None
    return max(annees) + (-(-horizon // 12) if horizon else 0)


class Graphe:
    """Lignes des tables du graphe, avec dédoublonnage contrôlé : un noeud, un fait ou un lien vus deux fois doivent
    être identiques, sinon la construction s'arrête (deux fiches qui partagent une ligne de source en partagent la
    valeur, P2)."""

    def __init__(self) -> None:
        self.noeud: dict[str, dict] = {}
        self.identifiant: dict[tuple, dict] = {}
        self.fait: dict[str, dict] = {}
        self.lien: dict[tuple, dict] = {}

    @staticmethod
    def _une_fois(table: dict, cle, ligne: dict, quoi: str) -> None:
        if cle in table:
            if table[cle] != ligne:
                diff = {k: (table[cle].get(k), ligne.get(k)) for k in ligne if table[cle].get(k) != ligne.get(k)}
                raise ValueError(f"{quoi} {cle} vu deux fois avec des valeurs différentes : {diff}")
            return
        table[cle] = ligne

    def ajouter_noeud(self, noeud_id: str, type_noeud: str, libelle: str, regle: str, *, type_formation=None,
                      formation_id=None, attributs: dict | None = None) -> None:
        self._une_fois(self.noeud, noeud_id, {
            "noeud_id": noeud_id, "type_noeud": type_noeud, "libelle": libelle, "type_formation": type_formation,
            "formation_id": formation_id, "cree_par_regle": regle,
            "attributs_json": json.dumps(attributs, ensure_ascii=False, sort_keys=True) if attributs else None}, "noeud")

    def ajouter_identifiant(self, noeud_id: str, systeme: str, valeur, source_id: str | None = None) -> None:
        if valeur in (None, ""):
            return
        cle = (noeud_id, systeme, str(valeur))
        self._une_fois(self.identifiant, cle, {"noeud_id": noeud_id, "systeme": systeme, "valeur": str(valeur),
                                               "source_id": source_id}, "identifiant")

    def ajouter_fait(self, ligne: dict) -> None:
        base = {k: None for k in ("valeur_num", "valeur_texte", "unite", "horizon_mois", "population",
                                  "denominateur_type", "effectif", "millesime", "methode_code", "methode_texte",
                                  "source_id", "cible", "origine", "date_releve", "derive_de", "formule", "statistique",
                                  "primes", "domaine_portee", "periode_debut", "periode_fin", "voie_admission",
                                  "groupe_parent", "fin_observation")}
        base.update({"comparateur": "=", "ligne_regroupement": 0, "double_comptage_possible": 0,
                     "denombre_par_nous": 0, "non_diffuse": 0, "courant": 1})
        base.update(ligne)
        base["fait_id"] = f"{base['portee']}|{base['indicateur']}|{base['horizon_mois'] if base['horizon_mois'] is not None else '-'}|{base['millesime']}"
        self._une_fois(self.fait, base["fait_id"], base, "fait")

    def ajouter_lien(self, de: str, vers: str, regle: str, version: str, *, ordre=None, preuve=None,
                     nature: str = "releve_de", statut: str = "exact_code", relu_par=None, relu_le=None) -> None:
        self._une_fois(self.lien, (de, vers, nature), {
            "de": de, "vers": vers, "nature": nature, "statut": statut, "regle_id": regle,
            "regle_version": version, "relu_par": relu_par, "relu_le": relu_le, "preuve": preuve, "motif": None,
            "ordre": ordre, "raison_affichee": None, "role": None, "source_id": None}, "lien")


class ConstructeurGraphe:
    """Migration des débouchés de `valeur` et `insertion_ligne` vers le graphe (contrat 2.6 et 13)."""

    def __init__(self, formations: list[dict], valeurs: list[dict], insertion_lignes: list[dict], corpus: list[dict],
                 insersup: list[dict], inserjeunes: list[dict], refs: References,
                 paysage_par_formation: dict[str, str] | None = None, inserjeunes_cfa: list[dict] | None = None) -> None:
        self.formations = {f["id"]: f for f in formations}
        # Paysage de chaque fiche Parcoursup (cartographie, même table que B-1) : contrôle « même établissement ».
        self.paysage = paysage_par_formation or {}
        self.valeurs = valeurs
        self.insertion_lignes = insertion_lignes
        self.corpus = {f"psup:{f['cod_aff_form']}": f for f in corpus if f.get("source") == "parcoursup"}
        self.refs = refs
        self.ind = {i["indicateur"]: i for i in refs.indicateurs}
        self.proj_insertion = sorted((p for p in refs.projection if p["cible"] == "insertion"), key=lambda p: int(p["ordre"]))
        self.g = Graphe()
        self.alarmes: list[str] = []
        # InserSup : la ligne brute d'une ligne du corpus (code SISE, libellé d'établissement, libellé, promo).
        self.insersup: dict[tuple, list[dict]] = defaultdict(list)
        for r in insersup:
            self.insersup[(r["diplome"], r["uo_lib"], r["libelle_diplome"], r["promo"])].append(r)
        self.insersup_par_noeud: dict[tuple, list[dict]] = defaultdict(list)
        for r in insersup:
            self.insersup_par_noeud[(r["id_paysage_actuel"], r["diplome"])].append(r)
        self.inserjeunes: dict[tuple, list[dict]] = defaultdict(list)
        for r in inserjeunes:
            self.inserjeunes[(r["uai"], r["code_formation_mefstat11"], r["annee"])].append(r)
        # Lot insertion : jeu InserJeunes des CFA (BTS en apprentissage), clé (UAI, code de formation, période).
        self.inserjeunes_cfa: dict[tuple, list[dict]] = defaultdict(list)
        for r in inserjeunes_cfa or []:
            self.inserjeunes_cfa[(r["uai"], r["code_formation_apprentissage"], r["annee"])].append(r)

    def version(self, regle: str) -> str:
        if regle not in self.refs.regles:
            raise ValueError(f"règle {regle!r} absente de regles.csv")
        return self.refs.regles[regle]["version"]

    # formations
    @property
    def campus_etranger(self) -> dict[str, str]:
        """B262 : fiche -> Paysage de son établissement en France, lignes validées de campus_etranger.csv seulement."""
        if not hasattr(self, "_campus"):
            chemin = REFERENCES.parent / "domaines/campus_etranger.csv"
            lignes = lire_csv(chemin) if chemin.exists() else []
            for x in lignes:
                if x["statut"] == "valide" and not (x["relu_par"] and x["relu_le"] and x["paysage"] and x["extrait"]):
                    raise ValueError(f"campus_etranger.csv : {x['id']} validée sans relecteur, paysage ou extrait")
            self._campus = {x["id"]: x["paysage"] for x in lignes if x["statut"] == "valide"}
        return self._campus

    def formations_noeuds(self) -> None:
        for fid, f in sorted(self.formations.items()):
            self.g.ajouter_noeud(fid, "formation", f["intitule"], "formation_de_la_base", type_formation=type_matrice(f),
                                 formation_id=fid)
            self.g.ajouter_identifiant(fid, "uai", f.get("uai"))
            cle = {"psup": "cod_aff_form", "psup_app": "cod_aff_form", "mm": "ifc"}[f["espace"]]
            self.g.ajouter_identifiant(fid, cle, f["identifiant_source"])
            fiche = self.corpus.get(fid)
            if fiche and fiche.get("filiere_detaillee"):
                self.g.ajouter_identifiant(fid, "cle_fine", norme_libelle(fiche["filiere_detaillee"]))
            if f["espace"] == "psup" and self.paysage.get(f["identifiant_source"]):
                self.g.ajouter_identifiant(fid, "paysage", self.paysage[f["identifiant_source"]])
            elif fid in self.campus_etranger:
                # B262 (train P2) : campus à l'étranger relié à son établissement en France par une ligne relue de
                # campus_etranger.csv (page officielle de l'école) ; lu par la recherche par commune (B240).
                self.g.ajouter_identifiant(fid, "paysage", self.campus_etranger[fid])

    # insertion
    def _faits_ligne(self, noeud: str, ligne: dict, communs: dict, effectifs: dict) -> None:
        non_diffuse = json.loads(ligne["non_diffuse"])
        for p in self.proj_insertion:
            col, h = p["colonne"], _horizon(p["horizon_mois"])
            v = ligne[col]
            ind = self.ind[p["indicateur"]]
            if col in non_diffuse:
                if v is not None:
                    raise ValueError(f"{ligne['id']} : {col} à la fois publié ({v}) et non diffusé")
                fait = {"non_diffuse": 1}
            elif v is not None:
                fait = {"valeur_num": v}
            else:
                continue
            taux = ind["unite"] == "%"
            fait.update(communs)
            fait.update({"portee": noeud, "indicateur": p["indicateur"], "famille": ind["famille"],
                         "unite": ind["unite"], "horizon_mois": h,
                         "statistique": "taux" if taux else ("mediane" if p["indicateur"] == "salaire_median_net" else "effectif"),
                         "primes": "non_dit" if p["indicateur"] == "salaire_median_net" else None,
                         "fin_observation": fin_observation(communs["millesime"], h)})
            if taux:
                fait["denominateur_type"], fait["effectif"] = effectifs.get(h, ("inconnu", None))
            self.g.ajouter_fait(fait)

    def insertion(self) -> None:
        resume = {v["id"]: v for v in self.valeurs if v["champ"] == "insertion" and v["statut"] == "disponible"}
        for ligne in sorted(self.insertion_lignes, key=lambda x: (x["id"], x["rang"])):
            fid = ligne["id"]
            regle = resume[fid]["rattachement"]
            per = json.loads(ligne["perimetre_json"])
            attributs = {k: ligne[k] for k in ("dispositif", "regime", "granularite", "etablissement", "diplome",
                                               "perimetre_json")}
            if ligne["dispositif"] == "InserSup":
                m = self.insersup.get((per["code_diplome_sise"], per["etablissement"], per["diplome"], ligne["promotion"]), [])
                if len(m) != 1:
                    raise ValueError(f"{fid} : {len(m)} lignes InserSup brutes pour {per}")
                r = m[0]
                noeud = f"de:insersup:{r['id_paysage_actuel']}:{r['diplome']}"
                self.g.ajouter_noeud(noeud, "diplome_etablissement", f"{r['libelle_diplome']} ({r['uo_lib']})", regle,
                                     type_formation=r["type_diplome"], attributs=attributs)
                for sys_, val in (("paysage", r["id_paysage"]), ("paysage", r["id_paysage_actuel"]),
                                  ("uai", r["etablissement"]), ("sise_diplome", r["diplome"]),
                                  ("libelle_officiel_norme", norme_libelle(r["libelle_diplome"]))):
                    self.g.ajouter_identifiant(noeud, sys_, val, "insersup")
                communs = {"millesime": ligne["promotion"], "source_id": ligne["source_id"],
                           "population": "diplômés sortants, ensemble (genre, nationalité, régime d'inscription)",
                           "methode_code": "insersup_appariement", "origine": f"insersup:id={r['id']}",
                           "domaine_portee": f"insersup_sectdis:{r['sectdis_lib']}"}
                effectifs = {h: ("sortants", _nombre(r.get(f"nb_sortants_{h}"))) for h in (6, 12, 18)}
            elif ligne["dispositif"] == "InserJeunes" and "code_formation_apprentissage" in per:
                # Lot insertion : apprentissage, jeu des CFA ; noeud distinct de la voie scolaire du même UAI.
                uai = self.formations[fid]["uai"]
                cfd = per["code_formation_apprentissage"]
                m = self.inserjeunes_cfa.get((uai, cfd, ligne["promotion"]), [])
                if len(m) != 1:
                    raise ValueError(f"{fid} : {len(m)} lignes InserJeunes CFA brutes pour {(uai, cfd, ligne['promotion'])}")
                r = m[0]
                noeud = f"de:inserjeunes_cfa:{uai}:{cfd}"
                self.g.ajouter_noeud(noeud, "diplome_etablissement", f"BTS {r['libelle_formation']} ({r['libelle']}, apprentissage)",
                                     regle, type_formation=r["type_diplome"], attributs=attributs)
                for sys_, val in (("uai", uai), ("code_formation_apprentissage", cfd),
                                  ("libelle_officiel_norme",
                                   re.sub(r"\s+OPTION\s+.*$", "", norme_libelle(r["libelle_formation"])))):
                    self.g.ajouter_identifiant(noeud, sys_, val, INSERJEUNES_CFA)
                communs = {"millesime": ligne["promotion"], "source_id": ligne["source_id"],
                           "population": "apprentis sortants du CFA",
                           "methode_code": "inserjeunes_cfa_appariement",
                           "origine": f"inserjeunes_cfa:uai={uai};code_formation_apprentissage={cfd};annee={r['annee']}",
                           # Position du groupe NSF dans le code de formation (CFD) : SUPPOSÉE, alarme seulement.
                           "domaine_portee": f"nsf_cfd_suppose:{cfd[3:6]}"}
                effectifs = {}
            elif ligne["dispositif"] == "InserJeunes":
                uai = self.formations[fid]["uai"]
                mef = per["code_formation_mefstat11"]
                m = self.inserjeunes.get((uai, mef, ligne["promotion"]), [])
                if len(m) != 1:
                    raise ValueError(f"{fid} : {len(m)} lignes InserJeunes brutes pour {(uai, mef, ligne['promotion'])}")
                r = m[0]
                noeud = f"de:inserjeunes:{uai}:{mef}"
                self.g.ajouter_noeud(noeud, "diplome_etablissement", f"BTS {r['libelle_formation']} ({r['libelle']})",
                                     regle, type_formation=r["type_diplome"], attributs=attributs)
                for sys_, val in (("uai", uai), ("mefstat11", mef),
                                  ("libelle_officiel_norme",
                                   re.sub(r"\s+OPTION\s+.*$", "", norme_libelle(r["libelle_formation"])))):
                    self.g.ajouter_identifiant(noeud, sys_, val, "inserjeunes_bts")
                communs = {"millesime": ligne["promotion"], "source_id": ligne["source_id"],
                           "population": "sortants de la voie scolaire",
                           "methode_code": "inserjeunes_appariement",
                           "origine": f"inserjeunes:uai={uai};mefstat11={mef};annee={r['annee']}",
                           # Position du groupe NSF dans le MEFSTAT11 : SUPPOSÉE (D5), alarme seulement.
                           "domaine_portee": f"nsf_mefstat11_supposee:{mef[6:9]}"}
                effectifs = {}
            else:
                raise ValueError(f"{fid} : dispositif {ligne['dispositif']!r} inconnu")
            self._faits_ligne(noeud, ligne, communs, effectifs)
            # Lot L4 : le diplôme unique d'une école d'ingénieurs est une inférence (un seul diplôme d'ingénieur InserSup à
            # l'établissement) : proposée, montrée après la relecture de la règle (T-INGENIEUR-UNIQUE la vérifie). Train P2 :
            # statut et relecteur lus dans regles_relues.csv (validée par Matteo, 13693 c).
            relue = self.refs.regles_relues.get(regle, {}) if regle == RATTACHEMENT_INGENIEUR else {}
            self.g.ajouter_lien(fid, noeud, regle, self.version(regle), ordre=ligne["rang"], preuve=communs["origine"],
                                statut=(relue.get("statut") or "propose") if regle == RATTACHEMENT_INGENIEUR else "exact_code",
                                relu_par=relue.get("relu_par") or None, relu_le=relue.get("relu_le") or None)

    # santé : taux nationaux, concept, capacités
    def sante(self) -> list[dict]:
        restent = []
        for v in self.valeurs:
            if not (v["portee"] in ("nationale", "universite") and v["statut"] == "disponible"):
                restent.append(v)
                continue
            f = self.formations[v["id"]]
            regle = v["rattachement"]
            # La portée écrite par le corpus doit être celle qu'implique la règle : le graphe ne la corrige pas en
            # silence (levier ORIENTIA_SABOTAGE_C=portee : un taux national présenté comme propre à l'université).
            attendue = {"voie_nationale": "nationale", "concept_national": "nationale",
                        "universite_de_la_fiche": "universite"}.get(regle)
            if attendue is not None and v["portee"] != attendue:
                raise ValueError(f"{v['id']} {v['champ']} : portée {v['portee']!r} contraire à la règle {regle} ({attendue})")
            if regle == "voie_nationale":
                voie = f["type"].upper()
                noeud, type_noeud, libelle, type_source = f"filiere:{voie}", "filiere", voie, voie
                domaine = f"voie_sies:{voie}"
            elif regle == "concept_national":
                noeud, type_noeud, libelle, type_source = "national", "national", "France", "national"
                domaine = "concept:systeme_pass_las"
            elif regle == "universite_de_la_fiche":
                nom = dict(x.split("=", 1) for x in v["identifiant_source"].split(";"))["universite"]
                noeud, type_noeud, libelle, type_source = f"etab:univ:{nom}", "etablissement", nom, "universite_panel"
                domaine = "panel_sante:universite"
            else:
                raise ValueError(f"{v['id']} {v['champ']} : rattachement {regle!r} sans traduction dans le graphe")
            self.g.ajouter_noeud(noeud, type_noeud, libelle, regle, type_formation=type_source)
            if type_noeud == "etablissement":
                self.g.ajouter_identifiant(noeud, "nom_panel_sante", libelle)
            ind = self.ind[v["champ"]]
            taux = v["unite"] == "%"
            self.g.ajouter_fait({
                "portee": noeud, "indicateur": v["champ"], "famille": ind["famille"], "valeur_num": v["valeur_num"],
                "valeur_texte": v["valeur_texte"], "unite": v["unite"], "millesime": v["millesime"],
                "source_id": v["source_id"], "origine": v["identifiant_source"], "domaine_portee": domaine,
                "statistique": "taux" if taux else ("texte" if v["valeur_num"] is None else "nombre"),
                "population": "néo-bacheliers inscrits dans la voie" if taux else None,
                "denominateur_type": "inscrits" if taux else None,
                "fin_observation": fin_observation(v["millesime"], None)})
            self.g.ajouter_lien(v["id"], noeud, regle, self.version(regle))
        return restent

    # statuts
    def statuts(self) -> None:
        domaines = {(d["systeme"], d["discipline"], d["domaine"]): d["statut"] for d in self.refs.compatibilite_domaine}
        domaine_noeud: dict[str, set] = defaultdict(set)
        for fa in self.g.fait.values():
            domaine_noeud[fa["portee"]].add(fa["domaine_portee"])
        for (de, vers, _), li in sorted(self.g.lien.items()):
            f = self.formations[de]
            motifs = []
            if f["type"] == "licence" and any(m in (f["intitule"] or "").lower() for m in MOTS_DOUBLE):
                motifs.append(("intitule_double_diplome",
                               "intitulé de double diplôme : la ligne de source ne décrit peut-être qu'une des deux mentions"))
            mention = self.g.noeud[vers]["type_formation"] in TYPES_MENTION
            for dp in ([] if mention else sorted(domaine_noeud.get(vers, ()))):
                systeme, _, discipline = dp.partition(":")
                st = domaines.get((systeme, discipline, f["domaine"]))
                if st is None and systeme in SYSTEMES_SUPPOSES:
                    self.alarmes.append(f"domaine supposé non concordant : {de} ({f['domaine']}) vers {vers} ({dp})")
                elif st is None:
                    motifs.append(("discipline_non_concordante",
                                   f"discipline de la source « {discipline} » non concordante avec le domaine "
                                   f"« {f['domaine']} » de la fiche"))
            if motifs:
                # regle_id reste la règle qui a créé le lien (contrat 2.2) ; la règle qui le met à relire est dans le motif.
                for r, _ in motifs:
                    self.version(r)
                li.update({"statut": "propose", "motif": " ; ".join(f"{r} : {m}" for r, m in motifs)})
        for d in self.refs.liens_releves:
            if d["de"] not in self.formations:
                # Décision sur une fiche absente de cette construction (périmètre changé) : rien à rendre, on le dit.
                self.alarmes.append(f"décision de liens_releves.csv sur une fiche absente de la base : {d['de']} -> {d['vers']}")
                continue
            cle = (d["de"], d["vers"], d["nature"])
            if d["vers"] not in self.g.noeud:
                self._noeud_releve(d["vers"])
            li = self.g.lien.get(cle) or {"de": d["de"], "vers": d["vers"], "nature": d["nature"], "ordre": None,
                                          "preuve": None, "raison_affichee": None, "role": None, "source_id": None}
            li.update({"statut": d["statut"], "regle_id": d["regle_id"], "regle_version": self.version(d["regle_id"]), "relu_par": d["relu_par"] or None, "relu_le": d["relu_le"] or None,
                       "preuve": d["preuve"] or li.get("preuve"), "motif": d["motif"] or None,
                       "raison_affichee": d.get("raison_affichee") or None})
            self.g.lien[cle] = li

    def _noeud_releve(self, noeud: str) -> None:
        """Noeud cible d'une décision humaine qui n'a pas de fait (ex. le diplôme d'ingénieur refusé à un bachelor)."""
        _, sys_, paysage, diplome = noeud.split(":")
        lignes = self.insersup_par_noeud.get((paysage, diplome), [])
        if sys_ != "insersup" or not lignes:
            raise ValueError(f"liens_releves.csv : noeud {noeud!r} introuvable dans InserSup")
        r = lignes[0]
        self.g.ajouter_noeud(noeud, "diplome_etablissement", f"{r['libelle_diplome']} ({r['uo_lib']})",
                             "liens_releves", type_formation=r["type_diplome"])
        self.g.ajouter_identifiant(noeud, "paysage", paysage, "insersup")
        self.g.ajouter_identifiant(noeud, "sise_diplome", diplome, "insersup")

    def resumes(self, valeurs: list[dict]) -> list[dict]:
        """Le résumé d'insertion de chaque fiche (champ `insertion`, « n lignes ») suit les liens rendus."""
        rendus: dict[str, int] = defaultdict(int)
        caches: dict[str, list[dict]] = defaultdict(list)
        for (de, vers, _), li in self.g.lien.items():
            if vers.startswith("de:"):
                if li["statut"] in STATUTS_EXPOSES:
                    rendus[de] += 1
                else:
                    caches[de].append(li)
        out = []
        for v in valeurs:
            if v["champ"] == "insertion" and v["statut"] == "disponible" and rendus[v["id"]] != v["valeur_num"]:
                if rendus[v["id"]] == 0:
                    # Rien de rendu : la raison écrite par le relecteur pour un rejet (décision de Matteo 11277 pour
                    # les doubles diplômes), sinon la raison provisoire d'un lien à relire. Sans source ni millésime :
                    # aucun chiffre de la ligne cachée n'est évoqué.
                    rejets = sorted({li["raison_affichee"] for li in caches[v["id"]] if li["statut"] == "rejete"} - {None})
                    if any(li["statut"] == "rejete" and not li["raison_affichee"] for li in caches[v["id"]]):
                        raise ValueError(f"{v['id']} : rejet qui cache un chiffre affiché sans raison_affichee "
                                         "(liens_releves.csv)")
                    raison = rejets[0] if len(rejets) == 1 else RAISON_A_RELIRE
                    v = {**v, "statut": "non_disponible", "raison": raison, "valeur_num": None,
                         "valeur_texte": None, "unite": None, "source_id": None, "millesime": None}
                else:
                    v = {**v, "valeur_num": rendus[v["id"]]}
            out.append(v)
        return out

    def construire(self) -> tuple[dict[str, list[dict]], list[dict]]:
        self.formations_noeuds()
        self.insertion()
        restent = self.sante()
        self.statuts()
        restent = self.resumes(restent)
        tables = {
            "noeud": list(self.g.noeud.values()), "identifiant": list(self.g.identifiant.values()),
            "indicateur": self.refs.indicateurs, "regle": list(self.refs.regles.values()),
            "fait": list(self.g.fait.values()), "lien": list(self.g.lien.values()),
            "compatibilite": [{**c, "autorise": 1} for c in self.refs.compatibilite],
            "compatibilite_domaine": [{**d, "note": d["note"] or None} for d in self.refs.compatibilite_domaine],
            "projection_lecture": [{**p, "horizon_mois": _horizon(p["horizon_mois"]), "ordre": int(p["ordre"])}
                                   for p in self.refs.projection],
        }
        return tables, restent


def _nombre(texte) -> int | None:
    try:
        return int(float(str(texte).replace(",", ".")))
    except (TypeError, ValueError):
        return None


# ── Vues de lecture ────────────────────────────────────────────────────────────────────────
def vues(con: sqlite3.Connection, *, filtre_statut: bool = True, filtre_licence: bool = True) -> str:
    """DDL des vues, écrite depuis la table projection_lecture (ordre des colonnes et des listes non_diffuse)."""
    statuts = ", ".join(f"'{s}'" for s in STATUTS_EXPOSES)
    licences = ", ".join(f"'{s}'" for s in LICENCES_EXPOSEES)
    proj = con.execute("SELECT indicateur, horizon_mois, colonne FROM projection_lecture WHERE cible = 'insertion' "
                       "ORDER BY ordre").fetchall()
    pivots = {col: f"MAX(CASE WHEN p.colonne = '{col}' AND fe.non_diffuse = 0 THEN fe.valeur_num END)"
              for _, _, col in proj}
    nd = " || ".join(f"(CASE WHEN MAX(CASE WHEN p.colonne = '{col}' AND fe.non_diffuse = 1 THEN 1 END) = 1 "
                     f"THEN ', \"{col}\"' ELSE '' END)" for _, _, col in proj)
    attr = lambda k: f"json_extract(n.attributs_json, '$.{k}')"  # noqa: E731
    cols_ins = {"id": "fe.id", "rang": "MAX(fe.ordre)", "dispositif": attr("dispositif"),
                "promotion": "MAX(fe.millesime)", "regime": attr("regime"), "granularite": attr("granularite"),
                "etablissement": attr("etablissement"), "diplome": attr("diplome"), **pivots,
                "non_diffuse": f"'[' || substr({nd}, 3) || ']'", "perimetre_json": attr("perimetre_json"),
                "source_id": "MAX(fe.source_id)"}
    manquantes = set(COLONNES_INSERTION) - set(cols_ins)
    if manquantes:
        raise ValueError(f"projection_lecture ne couvre pas les colonnes {sorted(manquantes)}")
    select_ins = ",\n    ".join(f"{cols_ins[c]} AS {c}" for c in COLONNES_INSERTION)
    cond_statut = f"AND l.statut IN ({statuts})" if filtre_statut else ""
    cond_licence = f"AND s.licence_statut IN ({licences})" if filtre_licence else ""
    return f"""
CREATE VIEW fait_expose AS
SELECT l.de AS id, l.vers AS vers, l.regle_id AS regle_id, l.ordre AS ordre, l.statut AS statut_lien,
       v.type_noeud AS type_noeud_portee, v.type_formation AS type_source, f.*
FROM lien l
JOIN noeud fo ON fo.noeud_id = l.de AND fo.type_noeud = 'formation'
JOIN formation fm ON fm.id = fo.formation_id
JOIN noeud v ON v.noeud_id = l.vers
JOIN fait f ON f.portee = l.vers
JOIN source s ON s.source_id = f.source_id
WHERE l.nature = 'releve_de' {cond_statut} AND f.courant = 1 {cond_licence}
  AND (f.fin_observation IS NULL OR f.fin_observation >= CAST(strftime('%Y', 'now') AS INTEGER) - {FRAICHEUR_MAX_ANS})
  AND EXISTS (SELECT 1 FROM compatibilite c WHERE c.indicateur = f.indicateur AND c.type_source = v.type_formation
              AND c.type_formation = fo.type_formation AND c.espace = fm.espace);

CREATE VIEW valeur_lue AS
SELECT {", ".join(COLONNES_VALEUR)} FROM valeur
UNION ALL
SELECT fe.id, p.colonne, '-', fe.valeur_num, fe.valeur_texte, fe.unite, 'disponible', NULL, fe.source_id,
       fe.millesime, fe.origine, fe.regle_id,
       CASE fe.type_noeud_portee WHEN 'etablissement' THEN 'universite' WHEN 'diplome_etablissement' THEN 'universite'
            ELSE 'nationale' END
FROM fait_expose fe
JOIN projection_lecture p ON p.indicateur = fe.indicateur AND p.cible = 'valeur' AND p.horizon_mois IS fe.horizon_mois
WHERE fe.non_diffuse = 0;

CREATE VIEW insertion_lue AS
SELECT
    {select_ins}
FROM fait_expose fe
JOIN noeud n ON n.noeud_id = fe.vers
JOIN projection_lecture p ON p.indicateur = fe.indicateur AND p.cible = 'insertion' AND p.horizon_mois IS fe.horizon_mois
GROUP BY fe.id, fe.vers;
"""


def ecrire_vues(con: sqlite3.Connection, **kw) -> None:
    from src.collect import graphe_domaines, graphe_fil_maths, graphe_metiers
    con.executescript(vues(con, **kw))
    con.executescript(graphe_domaines.VUE_RANGEMENT)
    con.executescript(graphe_fil_maths.vue_lien(**kw))
    con.executescript(graphe_metiers.vues(**kw))


def base_vide(con: sqlite3.Connection, refs: References | None = None) -> None:
    """Schéma complet (étape C, graphe, vues) d'une base sans formation : pour les bases miniatures des tests."""
    from src.base_c import SCHEMA
    refs = refs or References.charger()
    con.executescript(SCHEMA)
    con.executescript(SCHEMA_GRAPHE)
    con.executemany("INSERT INTO indicateur VALUES (:indicateur, :famille, :unite, :type_portee, :definition, :ne_dit_pas)",
                    refs.indicateurs)
    con.executemany("INSERT INTO projection_lecture VALUES (?, ?, ?, ?, ?)",
                    [(p["indicateur"], _horizon(p["horizon_mois"]), p["cible"], p["colonne"], int(p["ordre"]))
                     for p in refs.projection])
    ecrire_vues(con)


# ── Sabotages : chacun casse une garantie dans la base construite ──────────────────────────
def saboter(con: sqlite3.Connection, nom: str) -> None:
    un = lambda sql, *a: con.execute(sql, a).fetchone()  # noqa: E731
    if nom.startswith("fil_"):
        from src.collect import graphe_fil_maths
        graphe_fil_maths.saboter(con, nom)
        con.commit()
        return
    if nom.startswith(("metier_", "etape_")):
        from src.collect import graphe_metiers
        graphe_metiers.saboter(con, nom)
        con.commit()
        return
    if nom.startswith("rangement_"):
        from src.collect import graphe_domaines
        graphe_domaines.saboter(con, nom)
        con.commit()
        return
    if nom == "predecesseur_option_croisee":
        # B17 : la première fiche CIEL A reliée à son SN A pointe une ligne SN B (d'un autre lycée).
        de, vers = un("SELECT l.de, l.vers FROM lien l JOIN noeud n ON n.noeud_id = l.vers WHERE l.regle_id = ? AND "
                      "n.libelle LIKE 'BTS systemes numeriques option a %' ORDER BY l.de", RATTACHEMENT_PREDECESSEUR)
        b = un("SELECT noeud_id FROM noeud WHERE libelle LIKE 'BTS systemes numeriques option b %' ORDER BY noeud_id")[0]
        con.execute("UPDATE lien SET vers = ? WHERE de = ? AND vers = ?", (b, de, vers))
    elif nom == "apprentissage_vers_voie_scolaire":
        # Lot insertion (K0-3) : la première fiche en apprentissage reliée au jeu CFA pointe une ligne de la voie scolaire.
        de, vers = un("SELECT de, vers FROM lien WHERE regle_id = ? ORDER BY de", RATTACHEMENT_CFA)
        scolaire = un("SELECT noeud_id FROM noeud WHERE noeud_id LIKE 'de:inserjeunes:%' ORDER BY noeud_id")[0]
        con.execute("UPDATE lien SET vers = ? WHERE de = ? AND vers = ?", (scolaire, de, vers))
    elif nom == "predecesseur_sante_croise":
        # Lot insertion (K0-1) : une fiche Biologie médicale reliée à son ancien BTS pointe une ligne de l'ancien BTS
        # Diététique (autre relation de l'arrêté du 27/11/2024).
        de, vers = un("SELECT l.de, l.vers FROM lien l JOIN identifiant b ON b.noeud_id = l.vers AND b.systeme = "
                      "'libelle_officiel_norme' AND b.valeur = 'ANALYSES DE BIOLOGIE MEDICALE' WHERE l.regle_id = ? "
                      "ORDER BY l.de", RATTACHEMENT_PREDECESSEUR)
        autre = un("SELECT noeud_id FROM identifiant WHERE systeme = 'libelle_officiel_norme' AND valeur = 'DIETETIQUE' "
                   "AND noeud_id LIKE 'de:inserjeunes:%' ORDER BY noeud_id")[0]
        con.execute("UPDATE lien SET vers = ? WHERE de = ? AND vers = ?", (autre, de, vers))
    elif nom == "national_mention_etrangere":
        # Lot insertion (K0-8) : une licence d'informatique reliée au national d'une autre mention.
        de, vers = un("SELECT de, vers FROM lien WHERE regle_id = 'insersup_national_mention' AND vers = "
                      "'nat:insersup:Licence générale:INFORMATIQUE' ORDER BY de")
        con.execute("UPDATE lien SET vers = 'nat:insersup:Licence générale:MATHEMATIQUES' WHERE de = ? AND vers = ?",
                    (de, vers))
    elif nom == "matrice":
        master = un("SELECT id FROM formation WHERE type = 'master' AND intitule LIKE '%nformatique%' ORDER BY id")[0]
        con.execute("INSERT INTO lien (de, vers, nature, statut, regle_id, regle_version) "
                    "VALUES (?, 'filiere:PASS', 'releve_de', 'exact_code', 'voie_nationale', 'sabotage')", (master,))
    elif nom == "domaine_cle":
        de = un("SELECT l.de FROM lien l JOIN formation f ON f.id = l.de WHERE f.type = 'licence' AND f.domaine = "
                "'informatique' AND l.statut = 'exact_code' AND l.vers LIKE 'de:insersup:%' ORDER BY l.de")[0]
        vers = un("SELECT DISTINCT portee FROM fait WHERE domaine_portee = 'insersup_sectdis:Sciences de la vie, biologie, "
                  "santé' AND portee IN (SELECT noeud_id FROM noeud WHERE type_formation = 'Licence générale') "
                  "ORDER BY portee")[0]
        con.execute("UPDATE lien SET vers = ? WHERE de = ? AND vers LIKE 'de:insersup:%'", (vers, de))
    elif nom == "domaine_large":
        # Fait hors du grain de la mention (filière LAS) : l'étage large reste comparé au domaine de la fiche.
        de = un("SELECT de FROM lien WHERE vers = 'filiere:LAS' ORDER BY de")[0]
        con.execute("UPDATE formation SET domaine = 'informatique' WHERE id = ?", (de,))
        con.execute("UPDATE lien SET statut = 'valide', relu_par = 'sabotage', relu_le = '2026-10-02' "
                    "WHERE de = ? AND vers = 'filiere:LAS'", (de,))
    elif nom == "mention_relue_a_tort":
        de = un("SELECT l.de FROM lien l JOIN formation f ON f.id = l.de WHERE f.type = 'but' AND f.domaine = 'sante' "
                "AND l.statut = 'exact_code' ORDER BY l.de")[0]
        vers = un("SELECT DISTINCT portee FROM fait WHERE domaine_portee = 'insersup_sectdis:Informatique' "
                  "AND portee IN (SELECT noeud_id FROM noeud WHERE type_formation = 'but') ORDER BY portee")[0]
        con.execute("UPDATE lien SET vers = ?, statut = 'valide', relu_par = 'sabotage', relu_le = '2026-10-02' "
                    "WHERE de = ? AND vers LIKE 'de:insersup:%'", (vers, de))
    elif nom == "mention_autre_domaine":
        # Une ligne InserSup d'une mention DEG (Economie et gestion) reliée à une fiche de mention ALL (Lettres).
        de = un("SELECT l.de FROM lien l JOIN formation f ON f.id = l.de WHERE f.specialite = 'mention Lettres' "
                "AND l.vers LIKE 'de:insersup:%' ORDER BY l.de")[0]
        vers = un("SELECT noeud_id FROM noeud WHERE type_formation = 'Licence générale' AND libelle LIKE 'ECONOMIE ET GESTION%' "
                  "ORDER BY noeud_id")[0]
        con.execute("UPDATE lien SET vers = ?, statut = 'exact_code' WHERE de = ? AND vers LIKE 'de:insersup:%'", (vers, de))
    elif nom == "portee":
        con.execute("UPDATE fait SET portee = (SELECT de FROM lien WHERE vers = 'filiere:PASS' ORDER BY de LIMIT 1) "
                    "WHERE fait_id = (SELECT min(fait_id) FROM fait WHERE portee = 'filiere:PASS')")
    elif nom == "origine":
        con.execute("UPDATE fait SET origine = NULL WHERE fait_id = (SELECT min(fait_id) FROM fait)")
    elif nom == "niveau":
        etat = un("SELECT fait_id FROM fait WHERE source_id = 'insersup' ORDER BY fait_id")[0]
        etab = un("SELECT fait_id FROM fait WHERE source_id LIKE 'univ_%' ORDER BY fait_id")[0]
        con.execute("UPDATE fait SET derive_de = ?, formule = 'a / b' WHERE fait_id = ?", (json.dumps([etat, etab]), etat))
    elif nom == "statut":
        con.executescript("DROP VIEW insertion_lue; DROP VIEW valeur_lue; DROP VIEW fait_expose; "
                          "DROP VIEW rangement_lu; DROP VIEW lien_lu; DROP VIEW metier_lu; DROP VIEW etape_lue; "
                          "DROP VIEW fait_metier_lu;")
        ecrire_vues(con, filtre_statut=False)
    elif nom == "relecteur":
        con.execute("UPDATE lien SET statut = 'valide', relu_par = NULL WHERE (de, vers) = "
                    "(SELECT de, vers FROM lien WHERE statut = 'exact_code' ORDER BY de, vers LIMIT 1)")
    elif nom == "derive":
        # Cible : le premier fait que la référence de dérive couvre, seuls ceux-là étant comparés par T-DERIVE. Le plus
        # petit fait_id ne l'était plus depuis le lot 1 éco-gestion (fait InserSup ajouté hors référence : levier vert
        # sur la base 3bf1c42f6f27, mesuré le 22/10 ; la référence couvre 312 des 2 392 taux d'emploi publiés).
        couverts = {cle_derive(r) for r in References.charger().derive}
        cur = con.cursor()
        cur.row_factory = sqlite3.Row
        cible = next(f["fait_id"] for f in cur.execute("SELECT * FROM fait WHERE indicateur = 'taux_emploi_salarie_fr' "
                                                       "AND non_diffuse = 0 ORDER BY fait_id") if cle_derive(f) in couverts)
        con.execute("UPDATE fait SET valeur_num = valeur_num + 1 WHERE fait_id = ?", (cible,))
    elif nom == "b1":
        las = un("SELECT id FROM formation WHERE type = 'las' ORDER BY id")[0]
        vers = un("SELECT noeud_id FROM noeud WHERE type_formation = 'Licence générale' AND noeud_id IN "
                  "(SELECT portee FROM fait) ORDER BY noeud_id")[0]
        con.execute("INSERT INTO lien (de, vers, nature, statut, regle_id, regle_version) "
                    "VALUES (?, ?, 'releve_de', 'exact_code', 'paysage_etablissement', 'sabotage')", (las, vers))
    elif nom == "qualificatifs":
        con.execute("UPDATE fait SET millesime = NULL, population = NULL WHERE fait_id = (SELECT min(fait_id) FROM fait "
                    "WHERE unite = '%' AND non_diffuse = 0)")
    elif nom == "licence":
        con.execute("UPDATE source SET licence_statut = 'interdite' WHERE source_id = 'insersup'")
        con.executescript("DROP VIEW insertion_lue; DROP VIEW valeur_lue; DROP VIEW fait_expose; "
                          "DROP VIEW rangement_lu; DROP VIEW lien_lu; DROP VIEW metier_lu; DROP VIEW etape_lue; "
                          "DROP VIEW fait_metier_lu;")
        ecrire_vues(con, filtre_licence=False)
    elif nom == "sous_type":
        de, vers = un("SELECT l.de, l.vers FROM lien l JOIN noeud v ON v.noeud_id = l.vers WHERE l.statut = 'rejete' "
                      "AND v.type_formation = 'Formation ingénieur' ORDER BY l.de")
        con.execute("UPDATE lien SET statut = 'exact_code' WHERE de = ? AND vers = ?", (de, vers))
        # Le noeud refusé n'a pas de fait : on lui en donne un, celui que le bachelor recevait avant le correctif.
        con.execute("INSERT INTO fait (fait_id, portee, indicateur, famille, valeur_num, unite, horizon_mois, millesime, "
                    "source_id, origine, population, denominateur_type, statistique, courant) VALUES (?, ?, "
                    "'taux_emploi_salarie_fr', 'insertion', 80, '%', 12, '2024', 'insersup', 'sabotage', 'x', "
                    "'sortants', 'taux', 1)", (f"{vers}|sabotage", vers))
    elif nom == "resume":
        con.execute("UPDATE valeur SET valeur_num = valeur_num + 1 WHERE champ = 'insertion' AND statut = 'disponible' "
                    "AND id = (SELECT min(id) FROM valeur WHERE champ = 'insertion' AND statut = 'disponible')")
    else:
        raise ValueError(f"sabotage {nom!r} inconnu")
    con.commit()


# ── Contrôles bloquants (contrat 7.4) et alarmes ───────────────────────────────────────────
def _cle_fiche(cle_fine: str | None, specialite: str | None) -> str:
    """Spécialité normée d'une fiche BTS : la clé fine (voie scolaire), sinon la spécialité de la fiche (apprentissage,
    sans clé fine), « spécialité » et « en apprentissage » retirés."""
    if cle_fine:
        return cle_fine
    return SUFFIXE_APPRENTISSAGE.sub("", norme_libelle(re.sub(r"^spécialité\s+", "", specialite or "", flags=re.I)))


def _option_de(texte: str | None) -> str | None:
    m = re.search(r"\bOPTION ([AB])\b", (texte or "").upper())
    return m.group(1) if m else None


def controle_predecesseur(con: sqlite3.Connection) -> list[tuple]:
    """B17, étendu par le lot insertion (3 prédécesseurs, voie scolaire et apprentissage) : ce que T-COHERENCE vérifie pour
    tout autre lien d'insertion, vérifié ici pour la règle du prédécesseur (qui en sort) : une fiche du nouveau BTS (clé),
    reliée à une ligne InserJeunes de l'ANCIEN BTS (libellé officiel normé), du MÊME établissement (UAI), de la MÊME option
    quand l'arrêté fait correspondre les options (CIEL), sous le jeu de sa voie. Lu sur la base construite, pas sur le code."""
    fautes = []
    for de, vers, regle, espace, cle, spec, lib_norme, lib, meme_uai in con.execute(
            "SELECT l.de, l.vers, l.regle_id, f.espace, a.valeur, f.specialite, b.valeur, n.libelle, EXISTS (SELECT 1 FROM "
            "identifiant x JOIN identifiant y ON y.noeud_id = l.vers AND y.systeme = 'uai' AND y.valeur = x.valeur WHERE "
            "x.noeud_id = l.de AND x.systeme = 'uai') FROM lien l JOIN formation f ON f.id = l.de JOIN noeud n ON "
            "n.noeud_id = l.vers LEFT JOIN identifiant a ON a.noeud_id = l.de AND a.systeme = 'cle_fine' "
            "LEFT JOIN identifiant b ON b.noeud_id = l.vers AND b.systeme = 'libelle_officiel_norme' "
            "WHERE l.nature = 'releve_de' AND l.regle_id IN (?, ?)", (RATTACHEMENT_PREDECESSEUR, RATTACHEMENT_CFA_PREDECESSEUR)):
        fiche = _cle_fiche(cle, spec)
        pred = PREDECESSEURS.get(re.sub(r"\s+OPTION\s+.*$", "", fiche))
        voie_ok = (vers.startswith("de:inserjeunes_cfa:") and espace == "psup_app") if regle == RATTACHEMENT_CFA_PREDECESSEUR \
            else (vers.startswith("de:inserjeunes:") and espace == "psup")
        option_ok = pred is not None and (not pred["option"] or (_option_de(fiche) is not None
                                                                 and _option_de(fiche) == _option_de(lib)))
        if not (pred and meme_uai and voie_ok and option_ok and lib_norme == pred["specialite"]):
            fautes.append((de, vers, fiche, lib))
    return fautes[:5]


def controle_apprentissage(con: sqlite3.Connection) -> list[tuple]:
    """Lot insertion (K0-3) : une fiche en apprentissage n'est JAMAIS reliée à une ligne de la voie scolaire (elle décrit
    des élèves, pas des apprentis) ; un lien du jeu CFA part d'une fiche en apprentissage, vers une ligne CFA du même
    UAI et de la même spécialité. Lu sur la base construite."""
    fautes = [tuple(r) for r in con.execute(
        "SELECT l.de, l.vers, 'apprentissage relié à la voie scolaire', NULL FROM lien l JOIN formation f ON f.id = l.de "
        "WHERE l.nature = 'releve_de' AND f.espace = 'psup_app' AND l.vers LIKE 'de:inserjeunes:%' LIMIT 5")]
    fautes += [tuple(r) for r in con.execute(
        "SELECT l.de, l.vers, 'règle CFA hors apprentissage', f.espace FROM lien l JOIN formation f ON f.id = l.de "
        "WHERE l.nature = 'releve_de' AND l.regle_id IN (?, ?) AND (f.espace <> 'psup_app' "
        "OR l.vers NOT LIKE 'de:inserjeunes_cfa:%') LIMIT 5", (RATTACHEMENT_CFA, RATTACHEMENT_CFA_PREDECESSEUR))]
    for de, vers, spec, lib_norme, meme_uai in con.execute(
            "SELECT l.de, l.vers, f.specialite, b.valeur, EXISTS (SELECT 1 FROM identifiant x JOIN identifiant y ON "
            "y.noeud_id = l.vers AND y.systeme = 'uai' AND y.valeur = x.valeur WHERE x.noeud_id = l.de AND x.systeme = 'uai') "
            "FROM lien l JOIN formation f ON f.id = l.de LEFT JOIN identifiant b ON b.noeud_id = l.vers "
            "AND b.systeme = 'libelle_officiel_norme' WHERE l.nature = 'releve_de' AND l.regle_id = ?", (RATTACHEMENT_CFA,)):
        if not (meme_uai and lib_norme == re.sub(r"\s+OPTION\s+.*$", "", _cle_fiche(None, spec))):
            fautes.append((de, vers, spec, lib_norme))
    return fautes[:5]


def controler(con: sqlite3.Connection, refs: References) -> tuple[dict[str, list], list[str]]:
    """{contrôle: [exemples de fautes]} (vide = vert) et la liste des alarmes non bloquantes."""
    q = lambda sql, *a: [tuple(r) for r in con.execute(sql, a).fetchall()]  # noqa: E731
    statuts = ", ".join(f"'{s}'" for s in STATUTS_EXPOSES)
    licences = ", ".join(f"'{s}'" for s in LICENCES_EXPOSEES)
    # Paires (fiche, fait) qu'un lien rendu fait atteindre, AVANT tout filtre de la vue : la vue filtre aussi la
    # matrice, mais un filtre qui cache n'est pas un contrôle (contrat 1) ; la construction doit échouer.
    paires = f"""FROM lien l JOIN noeud fo ON fo.noeud_id = l.de JOIN formation fm ON fm.id = fo.formation_id
                 JOIN noeud v ON v.noeud_id = l.vers JOIN fait f ON f.portee = l.vers
                 WHERE l.nature = 'releve_de' AND l.statut IN ({statuts}) AND f.courant = 1"""
    supposes = ", ".join(f"'{s}'" for s in SYSTEMES_SUPPOSES)
    mentions = ", ".join(f"'{s}'" for s in TYPES_MENTION)
    coherence = ", ".join(f"'{s}'" for s in TYPES_COHERENCE)
    fautes = {
        "T-MATRICE": q(f"""SELECT l.de, f.fait_id, v.type_formation, fo.type_formation {paires} AND NOT EXISTS (
            SELECT 1 FROM compatibilite c WHERE c.indicateur = f.indicateur AND c.type_source = v.type_formation
            AND c.type_formation = fo.type_formation AND c.espace = fm.espace) LIMIT 5"""),
        "T-DOMAINE": q(f"""SELECT l.de, fm.domaine, f.domaine_portee {paires}
            AND v.type_formation NOT IN ({mentions})
            -- Lot insertion : un nœud national InserSup (secteur « Tous secteurs disciplinaires ») n'est atteint que par
            -- la clé EXACTE de la mention de la fiche (T-NATIONAL) ; comme pour les mentions, le domaine vient d'elle.
            AND v.noeud_id NOT LIKE 'nat:insersup:%'
            AND substr(f.domaine_portee, 1, instr(f.domaine_portee, ':') - 1) NOT IN ({supposes})
            -- Vague 2 : une fiche univ née de SISE porte le domaine technique site_universite ; son domaine de discipline
            -- est celui de sa clé (identifiant domaine_cle_site), auquel le fait d'insertion est comparé.
            AND NOT EXISTS (SELECT 1 FROM compatibilite_domaine d WHERE d.systeme || ':' || d.discipline = f.domaine_portee
            AND d.domaine IN (fm.domaine, (SELECT i.valeur FROM identifiant i WHERE i.noeud_id = l.de
                                           AND i.systeme = 'domaine_cle_site'))) LIMIT 5"""),
        # B17 : la règle du prédécesseur relie par construction un AUTRE diplôme (le SN pour un CIEL) ; elle sort de
        # T-COHERENCE et passe sous T-B17-OPTION, qui vérifie pour elle même lycée, CIEL, SN et même option. Lot insertion :
        # les deux règles du jeu CFA (fiches sans clé fine) en sortent aussi et passent sous T-APPRENTISSAGE et T-B17-OPTION.
        # Vague 2 (ordre 2026-11-16-1340) : les années ouvertes (règle sise_annees_ouvertes) relient au grain de la
        # mention, pas de la clé fine ; elles sortent aussi de T-COHERENCE et passent sous T-ANNEES
        # (src/collect/graphe_annees_ouvertes.py), qui contrôle Paysage et mention.
        "T-COHERENCE": q(f"""SELECT l.de, l.vers, a.valeur, b.valeur FROM lien l
            JOIN noeud v ON v.noeud_id = l.vers AND v.type_noeud = 'diplome_etablissement'
            LEFT JOIN identifiant a ON a.noeud_id = l.de AND a.systeme = 'cle_fine'
            LEFT JOIN identifiant b ON b.noeud_id = l.vers AND b.systeme = 'libelle_officiel_norme'
            WHERE (l.statut = 'exact_code' OR (l.statut = 'valide' AND v.type_formation IN ({coherence})))
            AND l.regle_id NOT IN ('{RATTACHEMENT_PREDECESSEUR}', '{RATTACHEMENT_CFA}', '{RATTACHEMENT_CFA_PREDECESSEUR}',
                                   '{RATTACHEMENT_INGENIEUR}', 'sise_annees_ouvertes', 'sise_fiches_neuves',
                                   'sise_lp_insersup')
            AND (a.valeur IS NULL OR b.valeur IS NULL OR a.valeur <> b.valeur OR NOT EXISTS (
                SELECT 1 FROM identifiant x JOIN identifiant y ON y.noeud_id = l.vers AND y.systeme = x.systeme
                AND y.valeur = x.valeur WHERE x.noeud_id = l.de
                AND x.systeme = CASE WHEN l.vers LIKE 'de:insersup:%' THEN 'paysage' ELSE 'uai' END)) LIMIT 5"""),
        # Lot L4 : une école d'ingénieurs reliée au diplôme d'ingénieur InserSup de son MÊME établissement (paysage), seul
        # de son type à cet établissement ; jamais exposée sans relecture (statut propose, ou valide avec relecteur).
        "T-INGENIEUR-UNIQUE": q(f"""SELECT l.de, l.vers, l.statut FROM lien l JOIN formation f ON f.id = l.de
            JOIN noeud v ON v.noeud_id = l.vers WHERE l.regle_id = '{RATTACHEMENT_INGENIEUR}' AND (
                f.type <> 'ecole_ingenieur' OR v.type_formation <> 'Formation ingénieur'
                OR l.statut NOT IN ('propose', 'valide') OR NOT EXISTS (
                    SELECT 1 FROM identifiant x JOIN identifiant y ON y.noeud_id = l.vers AND y.systeme = 'paysage'
                    AND y.valeur = x.valeur WHERE x.noeud_id = l.de AND x.systeme = 'paysage')) LIMIT 5"""),
        "T-PORTEE": q("""SELECT f.fait_id, n.type_noeud, i.type_portee FROM fait f JOIN noeud n ON n.noeud_id = f.portee
            JOIN indicateur i ON i.indicateur = f.indicateur WHERE n.type_noeud <> i.type_portee LIMIT 5"""),
        "T-ORIGINE": q("""SELECT fait_id FROM fait WHERE source_id IS NULL OR origine IS NULL OR origine = ''
            OR (derive_de IS NOT NULL AND (formule IS NULL OR formule = '')) LIMIT 5"""),
        "T-NIVEAU": q("""SELECT f.fait_id, count(DISTINCT s.niveau) FROM fait f, json_each(f.derive_de) j
            JOIN fait g ON g.fait_id = j.value JOIN source s ON s.source_id = g.source_id
            WHERE f.derive_de IS NOT NULL GROUP BY f.fait_id HAVING count(DISTINCT s.niveau) > 1 LIMIT 5"""),
        "T-STATUT": q(f"""SELECT fe.id, fe.vers, l.statut FROM fait_expose fe JOIN lien l ON l.de = fe.id
            AND l.vers = fe.vers AND l.nature = 'releve_de' WHERE l.statut NOT IN ({statuts}) LIMIT 5"""),
        "T-LICENCE": q(f"""SELECT fe.id, fe.source_id, s.licence_statut FROM fait_expose fe JOIN source s
            ON s.source_id = fe.source_id WHERE s.licence_statut NOT IN ({licences}) LIMIT 5"""),
        "T-RELECTEUR": q("""SELECT de, vers, statut FROM lien WHERE statut IN ('valide', 'rejete')
            AND (relu_par IS NULL OR relu_par = '' OR relu_le IS NULL OR relu_le = '') LIMIT 5"""),
        "T-QUALIFICATIFS": q("""SELECT fait_id FROM fait WHERE millesime IS NULL OR millesime = ''
            OR (unite = '%' AND non_diffuse = 0 AND (population IS NULL OR denominateur_type IS NULL)) LIMIT 5"""),
        "T-FAMILLE": q("""SELECT f.fait_id FROM fait f JOIN indicateur i ON i.indicateur = f.indicateur
            WHERE f.famille <> i.famille LIMIT 5"""),
        "T-REGLE": q("""SELECT DISTINCT l.regle_id FROM lien l LEFT JOIN regle r ON r.regle_id = l.regle_id
            WHERE r.regle_id IS NULL LIMIT 5"""),
        "T-RESUME": q("""SELECT v.id, v.valeur_num, (SELECT count(*) FROM insertion_lue i WHERE i.id = v.id)
            FROM valeur v WHERE v.champ = 'insertion' AND v.statut = 'disponible'
            AND v.valeur_num <> (SELECT count(*) FROM insertion_lue i WHERE i.id = v.id) LIMIT 5""")
            + q("""SELECT DISTINCT i.id, 'lignes sans résumé disponible', NULL FROM insertion_lue i WHERE NOT EXISTS
            (SELECT 1 FROM valeur v WHERE v.id = i.id AND v.champ = 'insertion' AND v.statut = 'disponible') LIMIT 5"""),
        "T-DOUBLON": q("""SELECT id, champ, session, count(*) FROM valeur_lue GROUP BY id, champ, session
            HAVING count(*) > 1 LIMIT 5"""),
        "T-DERIVE": controle_derive(con, refs),
        "T-B17-OPTION": controle_predecesseur(con),
        "T-APPRENTISSAGE": controle_apprentissage(con),
    }
    from src.collect import graphe_domaines, graphe_fil_maths
    fautes.update(graphe_domaines.controler(con))
    fautes.update(graphe_fil_maths.controler(con))
    from src.collect import graphe_metiers
    fautes.update(graphe_metiers.controler(con))
    from src.collect import graphe_insertion_nationale
    fautes.update(graphe_insertion_nationale.controler(con))
    fautes = {k: v for k, v in fautes.items() if v}
    alarmes = [f"source au statut de licence SUPPOSÉ : {sid} ({st}) : {motif}" for sid, st, motif in q(
        "SELECT source_id, licence_statut, licence_motif FROM source WHERE licence_etablie = 0 ORDER BY source_id")]
    alarmes += [f"lien à relire (propose) : {de} -> {vers} : {motif}" for de, vers, motif in q(
        "SELECT de, vers, motif FROM lien WHERE statut = 'propose' AND nature = 'releve_de' ORDER BY de, vers")]
    alarmes += graphe_domaines.alarmes(con)
    alarmes += graphe_fil_maths.alarmes(con)
    alarmes += graphe_metiers.alarmes(con)
    nationales = mentions_nationales()
    alarmes += [f"mention spécifique (hors liste nationale des mentions de licence) rendue : {de} « {spe} »"
                for de, spe in q("""SELECT DISTINCT l.de, fm.specialite FROM lien l JOIN formation fm ON fm.id = l.de
                    JOIN noeud v ON v.noeud_id = l.vers WHERE v.type_formation = 'Licence générale'
                    AND l.statut IN ('exact_code', 'valide') ORDER BY l.de""")
                if norme_libelle(re.sub(r"^mention\s+", "", spe or "", flags=re.I)) not in nationales]
    alarmes += [f"règle exact_code sur une liste non officielle : {r} ({n})" for r, n in q(
        "SELECT DISTINCT l.regle_id, count(*) FROM lien l WHERE l.statut = 'exact_code' "
        "AND l.regle_id = 'universite_de_la_fiche' GROUP BY 1")]
    return fautes, alarmes


def mentions_nationales(chemin: Path = NOMENCLATURE_LICENCE) -> set[str]:
    """Mentions génériques nationales de licence, normées, depuis le relevé archivé de l'annexe de l'arrêté du
    22/01/2014 (version en vigueur, modifiée le 11/12/2025 ; sha dans sources/releves.json). Une ligne « X : Y » donne
    aussi « X » (STAPS, théologie)."""
    out = set()
    for ligne in chemin.read_text(encoding="utf-8").splitlines()[1:]:
        ligne = ligne.strip().rstrip(".")
        if ligne:
            out |= {norme_libelle(ligne), norme_libelle(ligne.split(" : ")[0])}
    return out


def cle_derive(r) -> tuple:
    return (r["source_id"], r["millesime"], r["portee"], r["indicateur"], "" if r["horizon_mois"] in (None, "") else str(r["horizon_mois"]))


def valeur_derive(r) -> str:
    v = r["valeur_num"] if r["valeur_num"] not in (None, "") else r["valeur_texte"]
    return "nd" if str(r["non_diffuse"]) == "1" else repr(v) if not isinstance(v, str) else v


def controle_derive(con: sqlite3.Connection, refs: References) -> list:
    """P9 : même source, même millésime, même portée, même indicateur : la valeur ne change jamais. Nouveau millésime :
    plus de 20 points d'écart avec le précédent exige un acquittement écrit (seuil SUPPOSÉ, contrat 7.4).

    Couverture (B137, décision de Matteo 13521 du 26/10, option B) : un fait hors de la référence n'est protégé par
    rien ; T-DERIVE rougit tant qu'il en reste un, et se remet au vert par le geste nommé `--ecrire-reference-derive`.
    Mesure qui l'a décidé : le 22/10, la référence (04/10) couvrait 312 des 2 392 taux d'emploi publiés."""
    cur = con.cursor()
    cur.row_factory = sqlite3.Row
    faits = cur.execute("SELECT * FROM fait").fetchall()
    ref = {cle_derive(r): r["valeur"] for r in refs.derive}
    acq = {(a["source_id"], a["millesime"], a["portee"], a["indicateur"], a["horizon_mois"], a["nouvelle_valeur"])
           for a in refs.acquittements}
    fautes = []
    precedent = defaultdict(list)
    for r in refs.derive:
        precedent[(r["portee"], r["indicateur"], r["horizon_mois"])].append(r)
    for f in faits:
        k = cle_derive(f)
        v = valeur_derive(f)
        if k in ref and ref[k] != v and (*k, v) not in acq:
            fautes.append((*k, ref[k], v))
        if k not in ref and f["unite"] == "%" and f["valeur_num"] is not None:
            for p in precedent[(f["portee"], f["indicateur"], k[4])]:
                if p["millesime"] != f["millesime"] and p["valeur"] not in ("nd", "") and \
                        abs(float(p["valeur"]) - float(f["valeur_num"])) > 20 and (*k, v) not in acq:
                    fautes.append((*k, f"millésime précédent {p['millesime']} : {p['valeur']}", v))
    hors = [f for f in faits if cle_derive(f) not in ref]
    if hors:
        fautes.insert(0, ("couverture", f"{len(hors)} faits sur {len(faits)} hors de la référence de dérive : la "
                                         "réécrire par --ecrire-reference-derive (B137)", *cle_derive(hors[0])))
    return fautes[:5]


def ecrire_reference_derive(con: sqlite3.Connection, cible: Path) -> int:
    """Geste nommé (`--ecrire-reference-derive`) : fige les valeurs de la base construite comme référence."""
    cur = con.cursor()
    cur.row_factory = sqlite3.Row
    faits = cur.execute("SELECT * FROM fait ORDER BY fait_id").fetchall()
    with cible.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter=";", lineterminator="\n")
        w.writerow(["source_id", "millesime", "portee", "indicateur", "horizon_mois", "valeur"])
        for f in faits:
            w.writerow([*cle_derive(f), valeur_derive(f)])
    return len(faits)
