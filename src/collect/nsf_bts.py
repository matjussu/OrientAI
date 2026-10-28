"""Groupe NSF d'une spécialité de BTS, et sa clé d'affichage (lot L1 de la couverture totale, ordre 2026-10-27-1200).

Trois sources, dans l'ordre :
1. InserJeunes lycée (`fr-en-inserjeunes-lycee_pro-formation-fine`) : groupe lu en positions 7 à 9 du MEFSTAT11 ;
2. InserJeunes CFA (`fr-en-inserjeunes-cfa-formation_fine`) : groupe lu en positions 4 à 6 du code de formation
   (8 caractères) ;
3. la table relue `data/reference/domaines/bts_nsf.csv`, pour une spécialité qu'InserJeunes ne publie pas (BTSA
   agricoles, spécialités rénovées) ou pour confirmer un groupe lu.
Mesure du 27/10 (docs/couverture/l1/RAPPORT-L1.md) : sur les 109 spécialités publiées par les deux jeux InserJeunes, la
lecture lycée et la lecture CFA donnent le même groupe pour 108 ; la seule différence (Design de mode, textile et
environnement : lycée 241 et 242, CFA 242) reste ambiguë par union. Les positions restent SUPPOSÉES (D5 du socle) :
leur concordance entre deux codes différents ne prouve pas qu'elles sont la NSF, elle rend une erreur commune peu
probable ; la table relue tranche.

La clé d'affichage d'un groupe est celle de la ligne de `affiche_comme.csv` la plus proche en remontant la nomenclature
(groupe, puis sous-domaine, puis domaine), quel que soit son statut : c'est le domaine d'inclusion de la fiche
(`formation.domaine`). L'affichage montré à l'élève reste celui des seules lignes validées (`rangement_lu`).
"""
from __future__ import annotations

import csv
import re
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from src.collect.insertion import norme_libelle

DOMAINES = Path(__file__).resolve().parents[2] / "data/reference/domaines"
OPTION = re.compile(r",?\s+(?:-\s+)?option\s+.*$", re.I)


def lire_csv(p: Path | str) -> list[dict]:
    with Path(p).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


# Variantes d'écriture relevées le 27/10 sur les spécialités de Parcoursup 2025 absentes d'InserJeunes : « opt : »,
# « (1ère année commune) ». La « - Spécialité ... » du technico-commercial n'est PAS retirée : elle sépare des groupes
# NSF différents (mesuré : la retirer fait passer les ambiguës de 35 à 236 formations).
VARIANTES = (re.compile(r"\s+opt\.?\s*:.*$", re.I), re.compile(r"\s*-?\s*\(?1[eè]re ann[ée]e commune\)?", re.I))


def cle_specialite(specialite: str | None) -> str:
    """Spécialité sans option, variante ni suffixe d'apprentissage, normée comme InserJeunes."""
    s = re.sub(r"\s*-\s*en apprentissage\s*$", "", specialite or "", flags=re.I)
    s = re.sub(r"\s+-\s+option\s+.*$", "", s, flags=re.I)
    for v in VARIANTES:
        s = v.sub("", s)
    return norme_libelle(OPTION.sub("", s).strip(" -"))


@dataclass
class GroupesBTS:
    lycee: dict[str, set[str]] = field(default_factory=lambda: defaultdict(set))
    cfa: dict[str, set[str]] = field(default_factory=lambda: defaultdict(set))
    table: dict[str, dict] = field(default_factory=dict)
    affichage: dict[str, tuple[str, str]] = field(default_factory=dict)   # poste nsf -> (clé, statut)
    parent: dict[str, str] = field(default_factory=dict)                  # poste nsf -> poste parent

    @classmethod
    def charger(cls, lycee: list[dict], cfa: list[dict], dossier: Path = DOMAINES) -> "GroupesBTS":
        g = cls()
        for r in lycee:
            g.lycee[cle_specialite(r["libelle_formation"])].add(r["code_formation_mefstat11"][6:9])
        for r in cfa:
            g.cfa[cle_specialite(r["libelle_formation"])].add(r["code_formation_apprentissage"][3:6])
        g.table = {cle_specialite(x["specialite"]): x for x in lire_csv(dossier / "bts_nsf.csv")}
        niveaux = {"domaine": "dom", "sous_domaine": "sous", "groupe": "grp"}
        for r in lire_csv(dossier / "nsf.csv"):
            if r["parent"]:
                parent_niveau = {"sous_domaine": "domaine", "groupe": "sous_domaine"}[r["niveau"]]
                g.parent[f"{niveaux[r['niveau']]}:{r['code']}"] = f"{niveaux[parent_niveau]}:{r['parent']}"
        for r in lire_csv(dossier / "affiche_comme.csv"):
            if r["nomenclature"] == "nsf":
                g.affichage[f"{r['niveau']}:{r['code']}"] = (r["affichage"], r["statut"])
        return g

    def lus(self, specialite: str | None) -> set[str]:
        k = cle_specialite(specialite)
        return self.lycee.get(k, set()) | self.cfa.get(k, set())

    def groupe(self, specialite: str | None) -> tuple[str | None, str, dict | None]:
        """(groupe, source, ligne de la table). Source : « inserjeunes », « table », « ambigu », « absent »."""
        lus = self.lus(specialite)
        ligne = self.table.get(cle_specialite(specialite))
        if len(lus) == 1:
            lu = next(iter(lus))
            if ligne and ligne["groupe"] != lu:
                raise ValueError(f"bts_nsf.csv : {specialite} au groupe {ligne['groupe']}, InserJeunes lu {lu}")
            return lu, "inserjeunes", ligne
        if ligne and ligne["groupe"]:
            return ligne["groupe"], "table", ligne
        return None, "ambigu" if lus else "absent", ligne

    def cle_affichage(self, groupe: str) -> tuple[str, str] | None:
        """(clé d'affichage, statut de la ligne) la plus proche en remontant la nomenclature, ou None."""
        poste = f"grp:{groupe}"
        while poste:
            if poste in self.affichage:
                return self.affichage[poste]
            poste = self.parent.get(poste)
        return None
