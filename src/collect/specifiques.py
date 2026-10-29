"""Formations spécifiques du lot L4 (ordre 2026-10-27-1555) : type du lot, spécialité, et poste de rangement lu dans
`data/reference/domaines/specifiques_nsf.csv` (écrite par `docs/couverture/l4/table_specifiques.py`, jamais tapée).

Une seule définition du type et de la spécialité, lue par le script de la table, par l'inclusion de la construction
(`base_etape_c.domaine_par_filiere`, mode « specifique ») et par le rangement (`graphe_domaines.principaux`) : les trois
voient la même fiche de la même façon. Le type se lit sur l'intitulé de type Parcoursup (`form_lib_voe_acc`), présent dans
les deux jeux : le jeu apprentissage range tout ce qui n'est ni BTS ni BUT en « Autre formation » (`alternance.py`), la
filière d'origine (4_EFTS, 3_DEUST...) n'est donc plus lisible dans le corpus.

Une ligne de la table vaut pour (type, spécialité), ou (type, « * ») pour un type rangé d'un bloc.
"""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from pathlib import Path

TABLE = Path(__file__).resolve().parents[2] / "data/reference/domaines/specifiques_nsf.csv"
PAR_INTITULE_DE_TYPE = {
    "Formations  des écoles d'ingénieurs": "ecole_ingenieur",
    "D.E secteur social": "efts",
    "Certificat de Spécialisation": "cs",
    "Certificat de Spécialisation Agricole": "cs",
    "Formation professionnelle": "titre_pro",
    "DEUST": "deust",
    "DN MADE": "dn_made",
    "Diplôme National d'Art": "dna",
    "Formation des écoles supérieures d'art": "ecole_art",
    "BPJEPS": "bpjeps",
    "DEJEPS": "dejeps",
    "Sciences politiques": "iep",
    "Diplôme de spécialisation professionnelle": "dsp",
    "FCIL": "fcil",
}
_APPRENTISSAGE = re.compile(r"(\s*-\s*en apprentissage)+\s*$", re.I)   # parfois en double dans le brut


def _espaces(t: str | None) -> str:
    return " ".join((t or "").split())


_PAR_INTITULE = {_espaces(k): v for k, v in PAR_INTITULE_DE_TYPE.items()}


def type_l4(form_lib_voe_acc: str | None) -> str | None:
    """Type du lot d'une fiche, lu sur l'intitulé de type Parcoursup, espaces normés (« Formations  des écoles
    d'ingénieurs » porte deux espaces dans le jeu scolaire, une dans le jeu apprentissage) ; None hors du lot."""
    return _PAR_INTITULE.get(_espaces(form_lib_voe_acc))


def specialite(filiere_detaillee: str | None) -> str:
    """Spécialité, suffixe d'apprentissage retiré, espaces normés. Train P2 (B263, 28/10) : « Designer numérique  (Bac+3) »
    porte deux espaces dans le jeu scolaire et une dans le jeu apprentissage (4 fiches restées sans ligne)."""
    return _espaces(_APPRENTISSAGE.sub("", filiere_detaillee or ""))


@dataclass
class Specifiques:
    lignes: dict[tuple[str, str], dict] = field(default_factory=dict)

    @classmethod
    def charger(cls, chemin: Path = TABLE) -> "Specifiques":
        r = cls()
        with Path(chemin).open(encoding="utf-8", newline="") as fh:
            for x in csv.DictReader(fh, delimiter=";"):
                k = (x["type"], _espaces(x["specialite"]))
                if k in r.lignes:
                    raise ValueError(f"specifiques_nsf.csv : ligne en double {k}")
                if x["statut"] == "valide" and (not x["relu_par"] or not x["relu_le"]):
                    raise ValueError(f"specifiques_nsf.csv : {k} validée sans relecteur")
                r.lignes[k] = x
        return r

    def ligne(self, form_lib_voe_acc: str | None, filiere_detaillee: str | None) -> dict | None:
        """Ligne de la fiche : celle de son type d'un bloc (« * »), sinon celle de sa spécialité ; None sinon."""
        t = type_l4(form_lib_voe_acc)
        if t is None:
            return None
        return self.lignes.get((t, "*")) or self.lignes.get((t, specialite(filiere_detaillee)))
