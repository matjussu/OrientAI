"""Insertion professionnelle (étape B-1, champ `insertion`).

Forme : `results/donnee_etape_b/CONTRACT.md`, section 5 (version 1.1). Seule la granularité
« diplôme x établissement » est admise : une ligne de la source qui décrit CE diplôme (même
spécialité, même mention) dans CET établissement. Un agrégat régional, national ou « tous les BUT
de l'université » n'est pas une information sur la formation : `non_disponible`.

Rattachement, mesuré le 23/09/2026 :
- InserSup (BUT, licence, école d'ingénieurs, grade licence) : InserSup compte par
  **établissement d'inscription** (l'université, pas l'IUT ni le site). Les UAI Parcoursup des
  IUT ne sont pas dans InserSup (0 fiche BUT sur 820 par l'UAI) ; l'identifiant Paysage de
  l'établissement, publié par la cartographie Parcoursup (`etablissement_id_paysage`), l'est
  (797 BUT sur 820). La valeur couvre donc tous les sites de l'université, et le dit.
- InserJeunes (BTS en lycée) : UAI du lycée + libellé de la spécialité. Une spécialité à
  options (BTS SIO option A / option B) donne une ligne par option ; toutes sont gardées.

Concordance de niveau (correctif du 02/10/2026, ordre 2026-10-02-1910) : InserSup ne publie, pour une école
d'ingénieurs, que ses diplômes d'ingénieur. Seule une fiche de cycle d'ingénieur peut les recevoir ; un bachelor
(bac + 3) de la même école ne le peut pas. Mesure qui a fait poser la règle : les 19 fiches d'écoles de la base C avec
une insertion étaient toutes des bachelors portant le taux du diplôme d'ingénieur de leur école
(`docs/debouches/mesures/contrat.json`, C13).

Leviers de falsification (jamais en usage normal), `ORIENTIA_SABOTAGE_INSERTION=` : `niveau_ignore` rebranche l'ancienne
règle (aucun contrôle de niveau) ; `predecesseurs_coupes` (lot insertion) ne garde que le prédécesseur du CIEL (K0-1
rougit : 0 des 62 fiches santé, mesuré le 12/10 sur 84659551). La garantie « jamais la voie scolaire pour un BTS en
apprentissage » (K0-3) se falsifie sur la base construite (`graphe_debouches.saboter`, `apprentissage_vers_voie_scolaire`,
T-APPRENTISSAGE) : un levier ici, mesuré le 12/10, arrêtait la construction sur un nœud créé deux fois, avant le contrôle,
et ne prouvait donc pas T-APPRENTISSAGE.
"""
from __future__ import annotations

import csv
import os
import re
import unicodedata
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

from src.collect.valeur_sourcee import Referentiel

INSERSUP = "insersup"
INSERJEUNES = "inserjeunes_bts"
INSERJEUNES_ANNEE = "cumul 2023-2024"  # dernière période du jeu au 20/07/2026
GRANULARITE = "diplome_etablissement"

# Promotions InserSup, de la plus récente à la plus ancienne. InserSup publie aussi des promotions
# cumulées (« 2023,2024 ») ; une seule ligne est retenue par diplôme, la première de cet ordre.
ORDRE_PROMOS = ("2024", "2023,2024", "2023", "2022,2023")

# Filière Parcoursup -> types InserSup (`type_diplome`) du même diplôme.
TYPES_INSERSUP = {
    "BUT": frozenset({"but"}),
    "Licence": frozenset({"Licence générale"}),
    "Ecole d'Ingénieur": frozenset({"Formation ingénieur"}),
}

# Filière détaillée Parcoursup (`fil_lib_voe_acc`) des cycles d'ingénieur : la seule, dans la filière « Ecole
# d'Ingénieur », dont le diplôme est un diplôme d'ingénieur. Mesure du 02/10 (corpus de l'étape B-2, 585 fiches de la
# filière) : 508 « Formation d'ingénieur Bac + 5 », 76 « Formation Bac + 3 » (bachelors), 1 « Formation Bac + 4 ».
# Liste blanche : une filière détaillée inconnue n'est jamais tenue pour un cycle d'ingénieur.
NIVEAU_INGENIEUR = frozenset({"Formation d'ingénieur Bac + 5"})
NIVEAU_LIBELLE = {"Formation Bac + 3": "d'un bachelor (bac + 3)", "Formation Bac + 4": "d'une formation en bac + 4"}
SABOTAGES = ("niveau_ignore", "predecesseurs_coupes", "lignes_par_secteur_ignorees", "paramedical_ignore")

# B17 (ordre 2026-10-08-1350, conception docs/couverture/b16_b17/CONCEPTION-b16-b17.md, section 2, go de Matteo 11869) :
# le BTS CIEL remplace le BTS « systèmes numériques » (arrêté du 25/01/2023, art. 5 : 1re session du CIEL en 2025,
# dernière du SN en 2024) et l'annexe VI fait correspondre les options A à A et B à B. Extrait archivé :
# data/reference/metiers/sources/legifrance_JORFTEXT000047226070_ciel_art4_art5_annexe6.txt (tests/test_couverture_b16_b17.py
# relit ces deux en-têtes). Une fiche CIEL sans taux CIEL dans son lycée reçoit la ligne SN de même UAI et de même option,
# nommée comme prédécesseur, jamais comme le CIEL (contrôle T-B17-OPTION, graphe_debouches). InserJeunes cumul 2023-2024, mesuré le 08/10
# (docs/couverture/b16_b17/mesures/etat_b16_b17_0174aadc8313.json) : CIEL 1 ligne sans taux, SN A 147, SN B 109.
CIEL = "CYBERSECURITE INFORMATIQUE ET RESEAUX ELECTRONIQUE"
PREDECESSEUR_CIEL = {"specialite": "SYSTEMES NUMERIQUES", "nom": "BTS systèmes numériques (SN)",
                     "derniere_session": "2024",
                     "texte": "arrêté du 25/01/2023, art. 5, et annexe VI pour l'option"}
RATTACHEMENT_PREDECESSEUR = "uai_specialite_predecesseur"

# Lot insertion (ordre 2026-10-12-1120, conception docs/couverture/insertion/CONCEPTION-lot-insertion.md, go de Matteo
# 12097 puis 12106) : deux BTS de santé renommés suivent la même règle que le CIEL. Arrêtés du 27/11/2024, art. 5 de
# chacun (extraits archivés : data/reference/metiers/sources/jorf_2024-12-17_t21_ESRS2430544A_*.txt et _t22_ESRS2430582A_*.txt) :
# première session du nouveau BTS en 2027, dernière de l'ancien en 2026, pas d'option. Mesuré le 12/10 sur la base
# 3b0cd297de49 (mesures/match_bts.json) : 34 fiches Biologie médicale et 28 Diététique et nutrition trouvent, dans leur
# lycée, la ligne de l'ancien BTS avec un taux.
# Clé : spécialité normée du nouveau BTS. « nouveau » : le nom court dans la relation ; « option » : l'annexe fait
# correspondre les options (CIEL seulement).
PREDECESSEURS = {
    CIEL: {**PREDECESSEUR_CIEL, "nouveau": "CIEL", "premiere_session": "2025", "option": True},
    "BIOLOGIE MEDICALE": {"specialite": "ANALYSES DE BIOLOGIE MEDICALE", "nom": "BTS analyses de biologie médicale",
                          "derniere_session": "2026", "texte": "arrêté du 27/11/2024 (NOR ESRS2430544A), art. 5",
                          "nouveau": "biologie médicale", "premiere_session": "2027", "option": False},
    "DIETETIQUE ET NUTRITION": {"specialite": "DIETETIQUE", "nom": "BTS diététique",
                                "derniere_session": "2026", "texte": "arrêté du 27/11/2024 (NOR ESRS2430582A), art. 5",
                                "nouveau": "diététique et nutrition", "premiere_session": "2027", "option": False},
}

# Lot insertion : BTS en apprentissage, jeu InserJeunes des CFA (fr-en-inserjeunes-cfa-formation_fine). Clé UAI + spécialité,
# comme la voie scolaire. Mesure du 12/10 (mesures/pont_catalogue.json) : pour les 36 fiches retrouvées dans le catalogue
# des formations en apprentissage, l'UAI de Parcoursup est celui du formateur, sous lequel InserJeunes range ses lignes.
# Jamais la ligne de la voie scolaire du même UAI (elle décrit des élèves, pas des apprentis ; critère K0-3).
INSERJEUNES_CFA = "inserjeunes_cfa_bts"
# Lot L4 (ordre 2026-10-27-1555) : école d'ingénieurs post-bac reliée au seul diplôme d'ingénieur InserSup de son
# établissement (paysage) ; intitulés différents par construction, donc hors T-COHERENCE, sous T-INGENIEUR-UNIQUE.
RATTACHEMENT_INGENIEUR = "diplome_unique_ecole_ingenieur"
RATTACHEMENT_CFA = "uai_specialite_apprentissage"
RATTACHEMENT_CFA_PREDECESSEUR = "uai_specialite_apprentissage_predecesseur"
SUFFIXE_APPRENTISSAGE = re.compile(r"\s+EN APPRENTISSAGE$")


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_INSERTION") or None
    if s is not None and s not in SABOTAGES:
        raise ValueError(f"ORIENTIA_SABOTAGE_INSERTION={s!r} inconnu ; connus : {', '.join(SABOTAGES)}")
    return s

# Filières sans source d'insertion par formation : la raison est écrite telle quelle.
SANS_SOURCE = {
    "PASS": "l'insertion professionnelle n'est pas mesurée pour une première année d'accès aux études de santé",
    "Licence_Las": (
        "l'insertion d'une LAS n'est pas mesurée en tant que telle : elle ouvre l'accès aux études "
        "de santé, et InserSup ne distingue pas la licence suivie avec l'option santé"
    ),
    "CPGE": "une classe préparatoire ne délivre pas de diplôme : aucun dispositif d'insertion ne la couvre",
    "IFSI": (
        "aucune source nationale récente ne publie l'insertion par institut pour les formations "
        "paramédicales"
    ),
}

RAISON_INSERSUP_SANS_LIGNE = "aucune ligne InserSup trouvée pour ce diplôme sous l'identifiant de cet établissement"
# Relecture d'affichage V3b (18/11, point 1, S-14 et S-34) : les raisons InserJeunes et la raison InserSup « sans taux »
# affirmaient encore une cause (« effectif trop faible ou lycée hors dispositif », « effectif trop faible ») que la source
# ne dit pas. Elles disent désormais ce qui est su : aucune ligne, ou une ligne publiée sans taux. Contrôle T-CAUSE
# (`src/collect/jargon.py`), levier `ORIENTIA_SABOTAGE_C=cause_affirmee`.
RAISON_INSERJEUNES_SANS_LIGNE = "aucune ligne InserJeunes trouvée pour ce BTS dans ce lycée"
RAISON_SANS_STATISTIQUE = "aucune statistique d'insertion publiée n'est rattachée à cette formation"
RAISON_SANTE_HORS_PARAMEDICAL = "aucune source nationale ne publie l'insertion de cette formation"


_TYPES = Path(__file__).resolve().parents[2] / "data/reference/types_etape_c.csv"


@lru_cache(maxsize=1)
def _motifs_paramedicaux() -> tuple:
    with _TYPES.open(encoding="utf-8") as fh:
        motifs = tuple(re.compile(r["type_formation"]) for r in csv.DictReader(fh, delimiter=";")
                       if r["type"] == "diplome_sante" and r["type_formation"] != "*")
    if not motifs:
        raise ValueError("types_etape_c.csv : aucune règle diplome_sante, M15c ne sait plus reconnaître le paramédical")
    return motifs


def est_paramedical(type_formation: str | None) -> bool:
    return any(m.search(type_formation or "") for m in _motifs_paramedicaux())


def norme_libelle(texte: str | None) -> str:
    """Majuscules sans accents ni ponctuation ; le parcours d'un BUT est retiré (InserSup publie
    la spécialité, pas le parcours)."""
    s = unicodedata.normalize("NFKD", texte or "")
    s = "".join(c for c in s if not unicodedata.combining(c)).upper()
    s = re.sub(r"\s+PARCOURS\s+.*$", "", s)
    return " ".join(re.findall(r"[A-Z0-9]+", s))


def _taux(v) -> float | None:
    """Taux publié (0 à 100) ; None si vide ou « nd » (non diffusé par la source)."""
    if v is None:
        return None
    s = str(v).strip().replace(",", ".")
    if not s or s.lower() == "nd":
        return None
    try:
        return float(s)  # valeur publiée telle quelle, jamais arrondie
    except ValueError:
        return None


def _entier(v) -> int | None:
    t = _taux(v)
    return None if t is None else int(t)


def _nd(v) -> bool:
    return str(v or "").strip().lower() == "nd"


def _a_un_taux(ligne: dict) -> bool:
    """Une ligne dont tous les indicateurs sont non diffusés ne dit rien de la formation : elle
    ne compte pas comme une insertion disponible (sinon le taux de remplissage mentirait)."""
    return any(v is not None for v in ligne["indicateurs"].values())


class CalculInsertion:
    def __init__(
        self,
        insersup: list[dict],
        inserjeunes: list[dict],
        paysage_par_formation: dict[str, str],
        referentiel: Referentiel,
        inserjeunes_cfa: list[dict] | None = None,
    ) -> None:
        self.ref = referentiel
        self.paysage = paysage_par_formation
        # InserSup : (id_paysage, type, libellé normé) -> ligne de la promo la plus récente.
        rang = {p: i for i, p in enumerate(ORDRE_PROMOS)}
        self.insersup: dict[tuple[str, str, str], dict] = {}
        for ligne in insersup:
            if ligne.get("libelle_diplome", "").startswith("Tout"):
                continue  # agrégat « tous les diplômes du type » : pas une formation
            promo = ligne.get("promo") or ""
            if promo not in rang:
                continue
            for pid in {ligne.get("id_paysage"), ligne.get("id_paysage_actuel")} - {None, ""}:
                cle = (pid, ligne.get("type_diplome"), norme_libelle(ligne.get("libelle_diplome")))
                garde = self.insersup.get(cle)
                if garde is None or rang[promo] < rang[garde["promo"]]:
                    self.insersup[cle] = ligne
        # B181 (lot L4) : InserSup publie un même diplôme d'un même établissement en plusieurs lignes, une par secteur
        # disciplinaire (BUT Carrières sociales à Grenoble : 22 sortants en sciences de l'éducation, 7 en information-
        # communication, promo 2024), sans dire quel parcours relève de laquelle. Clé = celle où le graphe relit la ligne
        # brute (graphe_debouches.insertion) : code SISE, UAI, libellé, promotion. Une telle ligne n'est jamais choisie.
        self.par_secteur: dict[tuple, int] = defaultdict(int)
        for ligne in insersup:
            self.par_secteur[(ligne.get("diplome"), ligne.get("etablissement"), ligne.get("libelle_diplome"),
                              ligne.get("promo"))] += 1
        self.ingenieur_par_paysage: dict[str, list[dict]] = defaultdict(list)
        for (pid, typ, _), ligne in self.insersup.items():
            if typ == "Formation ingénieur":
                self.ingenieur_par_paysage[pid].append(ligne)
        # InserJeunes : (UAI, libellé normé sans option) -> lignes de la dernière période.
        self.inserjeunes: dict[tuple[str, str], list[dict]] = defaultdict(list)
        for ligne in inserjeunes:
            if ligne.get("annee") != INSERJEUNES_ANNEE:
                continue
            specialite = re.sub(r"\s+OPTION\s+.*$", "", norme_libelle(ligne.get("libelle_formation")))
            self.inserjeunes[(ligne.get("uai"), specialite)].append(ligne)
        # InserJeunes CFA : même clé. None = jeu non fourni : une fiche BTS en apprentissage lève (jamais de repli muet).
        self.cfa: dict[tuple[str, str], list[dict]] | None = None
        self.cfa_uai: set[str] = set()
        if inserjeunes_cfa is not None:
            self.cfa = defaultdict(list)
            for ligne in inserjeunes_cfa:
                if ligne.get("annee") != INSERJEUNES_ANNEE:
                    continue
                specialite = re.sub(r"\s+OPTION\s+.*$", "", norme_libelle(ligne.get("libelle_formation")))
                self.cfa[(ligne.get("uai"), specialite)].append(ligne)
                self.cfa_uai.add(ligne.get("uai"))

    # ── InserSup ──────────────────────────────────────────────────────────────────────────
    @staticmethod
    def ligne_insersup(ligne: dict) -> dict:
        """Une ligne InserSup brute à la forme d'une ligne d'insertion (aussi lue pour les masters du fil des maths,
        src/collect/graphe_fil_maths.py)."""
        non_diffuse = []
        indicateurs = {}
        for cle, col in (
            ("taux_emploi_salarie_fr_6m", "tx_sortants_en_emploi_sal_fr_6"),
            ("taux_emploi_salarie_fr_12m", "tx_sortants_en_emploi_sal_fr_12"),
            ("taux_emploi_salarie_fr_18m", "tx_sortants_en_emploi_sal_fr_18"),
            ("taux_emploi_stable_12m", "tx_sortants_en_emploi_stable_12"),
            ("salaire_median_net_12m_eur", "salaire_q2_12"),
        ):
            indicateurs[cle] = _taux(ligne.get(col))
            if _nd(ligne.get(col)):
                non_diffuse.append(cle)
        if indicateurs["salaire_median_net_12m_eur"] is not None:
            indicateurs["salaire_median_net_12m_eur"] = int(indicateurs["salaire_median_net_12m_eur"])
        return {
            "perimetre": {
                "etablissement": ligne.get("uo_lib"),
                "diplome": ligne.get("libelle_diplome"),
                "type_diplome": ligne.get("type_diplome_long"),
                "granularite": GRANULARITE,
                "code_diplome_sise": ligne.get("diplome"),
            },
            "effectif_sortants": _entier(ligne.get("nb_sortants_12")),
            "effectif_poursuivants": _entier(ligne.get("nb_poursuivants_12")),
            "indicateurs": indicateurs,
            "non_diffuse": non_diffuse,
        }

    def _insersup(self, fiche: dict) -> dict:
        fili = fiche.get("fili_code")
        filiere = fiche.get("filiere_detaillee")
        # Le niveau d'abord, avant même l'établissement : aucun diplôme d'ingénieur ne décrit un bachelor, quelle que
        # soit l'école.
        if fili == "Ecole d'Ingénieur" and filiere not in NIVEAU_INGENIEUR and _sabotage() != "niveau_ignore":
            return self.ref.non_disponible(
                "le taux publié par InserSup est celui du diplôme d'ingénieur de l'école, pas "
                + NIVEAU_LIBELLE.get(filiere, f"de cette formation ({filiere})"),
                INSERSUP, rattachement="niveau_ingenieur",
            )
        pid = self.paysage.get(str(fiche.get("cod_aff_form")))
        if not pid:
            return self.ref.non_disponible(
                "établissement de la formation non identifié dans les données Parcoursup",
                INSERSUP, rattachement="paysage_etablissement",
            )
        rattachement = "paysage_etablissement"
        if fili == "Ecole d'Ingénieur":
            # Lot L4 : la fiche post-bac d'une école ne nomme pas le diplôme ; le seul diplôme d'ingénieur InserSup de
            # l'établissement est relié par une règle à part, proposée à la relecture (graphe_debouches, T-INGENIEUR-UNIQUE).
            rattachement = RATTACHEMENT_INGENIEUR
            lignes = self.ingenieur_par_paysage.get(pid, [])
            if len(lignes) != 1:
                raison = (
                    "aucun diplôme d'ingénieur de cette école dans InserSup" if not lignes else
                    f"{len(lignes)} diplômes d'ingénieur de cette école dans InserSup : "
                    "impossible de dire lequel suit cette formation post-bac"
                )
                return self.ref.non_disponible(raison, INSERSUP, rattachement="paysage_etablissement")
            ligne = lignes[0]
        else:
            libelle = norme_libelle(fiche.get("filiere_detaillee"))
            ligne = next(
                (self.insersup[(pid, t, libelle)] for t in TYPES_INSERSUP[fili] if (pid, t, libelle) in self.insersup),
                None,
            )
            if ligne is None:
                # M15a de la relecture de la prod : la raison affirmait une cause (effectif trop faible, diplôme absent)
                # sur 350 fiches, dont des composantes (IUT) dont InserSup publie la ligne au nom de l'université (2 cas
                # établis le 18/11 : psup:4096, psup:3985). Sans la relation Paysage composante -> établissement (B542),
                # la raison dit ce qui est su : aucune ligne sous cet identifiant.
                return self.ref.non_disponible(
                    RAISON_INSERSUP_SANS_LIGNE,
                    INSERSUP, rattachement="paysage_etablissement",
                )
        n = self.par_secteur[(ligne.get("diplome"), ligne.get("etablissement"), ligne.get("libelle_diplome"),
                              ligne.get("promo"))]
        if n > 1 and _sabotage() != "lignes_par_secteur_ignorees":
            return self.ref.non_disponible(
                f"InserSup publie ce diplôme pour cet établissement en {n} lignes, une par secteur disciplinaire, sans dire "
                "laquelle correspond à cette formation",
                INSERSUP, f"promotion {ligne.get('promo')}", "paysage_etablissement",
            )
        publiee = self.ligne_insersup(ligne)
        if not _a_un_taux(publiee):
            effectif = publiee["effectif_sortants"]
            return self.ref.non_disponible(
                "InserSup ne diffuse aucun taux pour ce diplôme dans cet établissement"
                + (f" ({effectif} diplômé{'s' if effectif > 1 else ''} sorti{'s' if effectif > 1 else ''} des études)"
                   if effectif is not None else ""),
                INSERSUP, f"promotion {ligne.get('promo')}", "paysage_etablissement",
            )
        valeur = {"dispositif": "InserSup", "promotion": ligne.get("promo"), "regime": "ensemble",
                  "lignes": [publiee]}
        return self.ref.disponible(valeur, INSERSUP, f"promotion {ligne.get('promo')}", rattachement)

    # ── InserJeunes ───────────────────────────────────────────────────────────────────────
    @staticmethod
    def _option(libelle: str | None) -> str | None:
        m = re.search(r"\bOPTION ([A-Z])\b", norme_libelle(libelle))
        return m.group(1) if m else None

    @staticmethod
    def _specialite(fiche: dict) -> str:
        """Spécialité normée de la fiche, option et suffixe « en apprentissage » retirés."""
        cle = SUFFIXE_APPRENTISSAGE.sub("", norme_libelle(fiche.get("filiere_detaillee")))
        return re.sub(r"\s+OPTION\s+.*$", "", cle)

    def _predecesseur(self, fiche: dict, index: dict, pred: dict, rattachements: tuple[str, str], regime: str) -> dict:
        """B17, étendu par le lot insertion : la ligne de ce BTS dans cet établissement (et de cette option si l'annexe
        les fait correspondre) si elle porte un taux ; sinon celle de l'ancien BTS, nommée comme prédécesseur."""
        uai, option = fiche.get("cod_uai"), self._option(fiche.get("filiere_detaillee"))
        meme = (lambda x: self._option(x.get("libelle_formation")) == option) if pred["option"] else (lambda x: True)
        propres = [x for x in index.get((uai, self._specialite(fiche)), []) if meme(x)]
        if propres and any(_a_un_taux(x) for x in self._lignes(propres)):
            return self._publiees(propres, rattachements[0], regime=regime)
        anciennes = [x for x in index.get((uai, pred["specialite"]), []) if meme(x)]
        de_option = f" option {option}" if pred["option"] else ""
        relation = (f"prédécesseur du BTS {pred['nouveau']}{de_option}, dernière session en "
                    f"{pred['derniere_session']} ; {pred['texte']}")
        if not anciennes:
            return self.ref.non_disponible(
                f"InserJeunes ne publie pas encore ce BTS (première session en {pred['premiere_session']}), ni le "
                f"{pred['nom']}, son prédécesseur{', de la même option' if pred['option'] else ''} dans "
                + ("ce lycée" if regime == "voie scolaire" else "ce CFA, en apprentissage"),
                *self._source(regime), INSERJEUNES_ANNEE, rattachements[1],
            )
        return self._publiees(anciennes, rattachements[1], predecesseur=relation, pred=pred, regime=regime)

    @staticmethod
    def _source(regime: str) -> tuple[str]:
        return (INSERJEUNES,) if regime == "voie scolaire" else (INSERJEUNES_CFA,)

    def _lignes(self, lignes: list[dict], predecesseur: str | None = None) -> list[dict]:
        sortie = []
        for ligne in sorted(lignes, key=lambda x: x.get("libelle_formation") or ""):
            indicateurs = {
                "taux_emploi_6m": _taux(ligne.get("taux_emploi_6_mois")),
                "taux_emploi_12m": _taux(ligne.get("taux_emploi_12_mois")),
                "taux_poursuite_etudes": _taux(ligne.get("taux_poursuite_etudes")),
            }
            perimetre = {
                "etablissement": ligne.get("libelle"),
                "diplome": f"BTS {ligne.get('libelle_formation')}",
                "granularite": GRANULARITE,
            }
            # Voie scolaire : MEFSTAT11 ; apprentissage : code de formation du CFA (le jeu CFA n'a pas de MEFSTAT11).
            if "code_formation_apprentissage" in ligne:
                perimetre["code_formation_apprentissage"] = ligne.get("code_formation_apprentissage")
                # K2 : la voie est dans le libellé que lit le modèle (lire_fiche et le vérificateur).
                perimetre["diplome"] += " (en apprentissage, apprentis de ce CFA)"
            else:
                perimetre["code_formation_mefstat11"] = ligne.get("code_formation_mefstat11")
            if predecesseur:
                # B17 : le diplôme mesuré est nommé, avec sa relation à la fiche (lue par lire_fiche et le vérificateur).
                perimetre["diplome"] += f" ({predecesseur})"
                perimetre["predecesseur"] = predecesseur
            sortie.append({
                "perimetre": perimetre,
                "effectif_sortants": None,  # non publié par InserJeunes
                "indicateurs": indicateurs,
                "non_diffuse": [k for k, v in indicateurs.items() if v is None],
            })
        return sortie

    def _publiees(self, lignes: list[dict], rattachement: str, predecesseur: str | None = None, pred: dict | None = None,
                  regime: str = "voie scolaire") -> dict:
        sortie = self._lignes(lignes, predecesseur)
        if not any(_a_un_taux(x) for x in sortie):
            ou = "ce lycée" if regime == "voie scolaire" else "ce CFA, en apprentissage"
            return self.ref.non_disponible(
                f"InserJeunes ne diffuse aucun taux pour ce BTS dans {ou}" if not predecesseur
                else f"InserJeunes ne publie pas encore ce BTS (première session en {pred['premiere_session']}), et ne "
                     f"diffuse aucun taux pour le {pred['nom']}, son prédécesseur"
                     f"{', de la même option' if pred['option'] else ''} dans {ou}",
                *self._source(regime), INSERJEUNES_ANNEE, rattachement,
            )
        valeur = {"dispositif": "InserJeunes", "promotion": INSERJEUNES_ANNEE, "regime": regime, "lignes": sortie}
        return self.ref.disponible(valeur, *self._source(regime), INSERJEUNES_ANNEE, rattachement)

    def _inserjeunes(self, fiche: dict) -> dict:
        specialite = self._specialite(fiche)
        if specialite in PREDECESSEURS and (specialite == CIEL or _sabotage() != "predecesseurs_coupes"):
            return self._predecesseur(fiche, self.inserjeunes, PREDECESSEURS[specialite],
                                      ("uai_specialite", RATTACHEMENT_PREDECESSEUR), "voie scolaire")
        cle = (fiche.get("cod_uai"), norme_libelle(fiche.get("filiere_detaillee")))
        lignes = self.inserjeunes.get(cle, [])
        if not lignes:
            return self.ref.non_disponible(
                RAISON_INSERJEUNES_SANS_LIGNE,
                INSERJEUNES, INSERJEUNES_ANNEE, "uai_specialite",
            )
        return self._publiees(lignes, "uai_specialite")

    def _cfa(self, fiche: dict) -> dict:
        """Lot insertion : un BTS en apprentissage, jeu InserJeunes des CFA ; jamais la voie scolaire (K0-3). Raisons du
        manque selon la cause mesurée (D10, mesures/pont_catalogue.json) : ligne sans taux, CFA publié sans ce BTS,
        aucune ligne pour cet UAI."""
        if self.cfa is None:
            raise ValueError("jeu InserJeunes CFA non fourni à CalculInsertion : une fiche BTS en apprentissage ne peut "
                             "pas être calculée")
        specialite = self._specialite(fiche)
        index = self.cfa
        if specialite in PREDECESSEURS:
            return self._predecesseur(fiche, index, PREDECESSEURS[specialite],
                                      (RATTACHEMENT_CFA, RATTACHEMENT_CFA_PREDECESSEUR), "apprentissage")
        uai = fiche.get("cod_uai")
        lignes = index.get((uai, specialite), [])
        if not lignes:
            return self.ref.non_disponible(
                "InserJeunes publie ce CFA en apprentissage, mais pas ce BTS" if uai in self.cfa_uai
                else "InserJeunes ne publie aucun chiffre d'apprentissage pour cet établissement",
                INSERJEUNES_CFA, INSERJEUNES_ANNEE, RATTACHEMENT_CFA,
            )
        return self._publiees(lignes, RATTACHEMENT_CFA, regime="apprentissage")

    def calculer(self, fiche: dict) -> dict:
        fili = fiche.get("fili_code")
        if fiche.get("source") == "parcoursup_apprentissage":
            if fili == "BTS":
                return self._cfa(fiche)
            return self.ref.non_disponible(
                "l'insertion des formations en apprentissage n'est pas dans les données ouvertes utilisées "
                "(InserJeunes lycée ne couvre que la voie scolaire)"
            )
        if fili in SANS_SOURCE:
            return self.ref.non_disponible(SANS_SOURCE[fili])
        if fili == "Autre formation" and fiche.get("domaine") == "sante":
            # M15c de la relecture de la prod : 6 « Formation Bac+6 » vétérinaires et 9 FCIL de secrétariat médical ou de
            # parapharmacie (mesure du 18/11 sur 0cf2d76283bc) recevaient la raison des formations paramédicales, qu'elles
            # ne sont pas. Les diplômes paramédicaux de la même famille (185 : D.E, certificat de capacité, DTS) la gardent :
            # ils se reconnaissent par la règle de type « diplome_sante » de types_etape_c.csv, lue, pas recopiée (une
            # première version les avait emportés, vu sur le corpus de la base de contrôle du 18/11 : 200 au lieu de 15).
            if est_paramedical(fiche.get("type_formation")) and _sabotage() != "paramedical_ignore":
                return self.ref.non_disponible(SANS_SOURCE["IFSI"])
            return self.ref.non_disponible(RAISON_SANTE_HORS_PARAMEDICAL)
        if fili == "BTS":
            return self._inserjeunes(fiche)
        if fili in TYPES_INSERSUP:
            return self._insersup(fiche)
        # Contre-relecture du 19/11 (13 sorties sur 76) : « aucune source d'insertion par formation rattachée pour ce
        # type de formation » était faux tel qu'écrit, des fiches du même type en ont une (couche 1 V3b). On dit ce qui
        # est vrai de CETTE formation (texte de Jarvis, 19/11). Mesure du 19/11 sur bf5d8e0da77a : 1 793 fiches.
        return self.ref.non_disponible(RAISON_SANS_STATISTIQUE)
