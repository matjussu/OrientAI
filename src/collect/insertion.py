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

Levier de falsification (jamais en usage normal) : `ORIENTIA_SABOTAGE_INSERTION=niveau_ignore` rebranche l'ancienne
règle (aucun contrôle de niveau).
"""
from __future__ import annotations

import os
import re
import unicodedata
from collections import defaultdict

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
SABOTAGES = ("niveau_ignore",)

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
                "établissement de la formation non identifié dans la cartographie Parcoursup",
                INSERSUP, rattachement="paysage_etablissement",
            )
        if fili == "Ecole d'Ingénieur":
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
                return self.ref.non_disponible(
                    "InserSup ne publie pas ce diplôme pour cet établissement (effectif trop faible "
                    "ou diplôme absent du dispositif)",
                    INSERSUP, rattachement="paysage_etablissement",
                )
        publiee = self.ligne_insersup(ligne)
        if not _a_un_taux(publiee):
            effectif = publiee["effectif_sortants"]
            return self.ref.non_disponible(
                "InserSup ne diffuse aucun taux pour ce diplôme dans cet établissement"
                + (f" ({effectif} sortant{'s' if effectif > 1 else ''}, effectif trop faible)" if effectif is not None else ""),
                INSERSUP, f"promotion {ligne.get('promo')}", "paysage_etablissement",
            )
        valeur = {"dispositif": "InserSup", "promotion": ligne.get("promo"), "regime": "ensemble",
                  "lignes": [publiee]}
        return self.ref.disponible(valeur, INSERSUP, f"promotion {ligne.get('promo')}", "paysage_etablissement")

    # ── InserJeunes ───────────────────────────────────────────────────────────────────────
    @staticmethod
    def _option(libelle: str | None) -> str | None:
        m = re.search(r"\bOPTION ([A-Z])\b", norme_libelle(libelle))
        return m.group(1) if m else None

    def _ciel(self, fiche: dict) -> dict:
        """B17 : la ligne CIEL de ce lycée et de cette option si elle porte un taux ; sinon celle du SN, prédécesseur."""
        uai, option = fiche.get("cod_uai"), self._option(fiche.get("filiere_detaillee"))
        propres = [x for x in self.inserjeunes.get((uai, CIEL), []) if self._option(x.get("libelle_formation")) == option]
        if propres and any(_a_un_taux(x) for x in self._lignes(propres)):
            return self._publiees(propres, "uai_specialite")
        sn = [x for x in self.inserjeunes.get((uai, PREDECESSEUR_CIEL["specialite"]), [])
              if self._option(x.get("libelle_formation")) == option]
        relation = (f"prédécesseur du BTS CIEL option {option}, dernière session en "
                    f"{PREDECESSEUR_CIEL['derniere_session']} ; {PREDECESSEUR_CIEL['texte']}")
        if not sn:
            return self.ref.non_disponible(
                "InserJeunes ne publie pas encore ce BTS (première session en 2025), ni le "
                f"{PREDECESSEUR_CIEL['nom']}, son prédécesseur, de la même option dans ce lycée",
                INSERJEUNES, INSERJEUNES_ANNEE, RATTACHEMENT_PREDECESSEUR,
            )
        return self._publiees(sn, RATTACHEMENT_PREDECESSEUR, predecesseur=relation)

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
                "code_formation_mefstat11": ligne.get("code_formation_mefstat11"),
            }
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

    def _publiees(self, lignes: list[dict], rattachement: str, predecesseur: str | None = None) -> dict:
        sortie = self._lignes(lignes, predecesseur)
        if not any(_a_un_taux(x) for x in sortie):
            return self.ref.non_disponible(
                "InserJeunes ne diffuse aucun taux pour ce BTS dans ce lycée (effectif trop faible)" if not predecesseur
                else "InserJeunes ne publie pas encore ce BTS (première session en 2025), et ne diffuse aucun taux "
                     f"pour le {PREDECESSEUR_CIEL['nom']}, son prédécesseur, de la même option dans ce lycée "
                     "(effectif trop faible)",
                INSERJEUNES, INSERJEUNES_ANNEE, rattachement,
            )
        valeur = {"dispositif": "InserJeunes", "promotion": INSERJEUNES_ANNEE, "regime": "voie scolaire",
                  "lignes": sortie}
        return self.ref.disponible(valeur, INSERJEUNES, INSERJEUNES_ANNEE, rattachement)

    def _inserjeunes(self, fiche: dict) -> dict:
        cle = (fiche.get("cod_uai"), norme_libelle(fiche.get("filiere_detaillee")))
        if re.sub(r"\s+OPTION\s+.*$", "", cle[1]) == CIEL:
            return self._ciel(fiche)
        lignes = self.inserjeunes.get(cle, [])
        if not lignes:
            return self.ref.non_disponible(
                "InserJeunes ne publie pas ce BTS pour ce lycée (effectif trop faible ou lycée hors "
                "dispositif)",
                INSERJEUNES, INSERJEUNES_ANNEE, "uai_specialite",
            )
        return self._publiees(lignes, "uai_specialite")

    def calculer(self, fiche: dict) -> dict:
        fili = fiche.get("fili_code")
        if fiche.get("source") == "parcoursup_apprentissage":
            return self.ref.non_disponible(
                "l'insertion des formations en apprentissage n'est pas dans les jeux ouverts utilisés "
                "(InserJeunes lycée ne couvre que la voie scolaire)"
            )
        if fili in SANS_SOURCE:
            return self.ref.non_disponible(SANS_SOURCE[fili])
        if fili == "Autre formation" and fiche.get("domaine") == "sante":
            return self.ref.non_disponible(SANS_SOURCE["IFSI"])
        if fili == "BTS":
            return self._inserjeunes(fiche)
        if fili in TYPES_INSERSUP:
            return self._insersup(fiche)
        return self.ref.non_disponible(
            "aucune source d'insertion par formation rattachée pour ce type de formation"
        )
