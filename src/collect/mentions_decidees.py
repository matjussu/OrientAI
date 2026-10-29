"""Mentions de licence ou de BUT tranchées par Matteo (lot L4, relecture L3, 13655).

Une licence ou un BUT entre par le secteur SISE unique de sa mention (lot L3, `base_etape_c.domaine_par_mention`). Quand
InserSup donne plusieurs secteurs, ou aucun, la fiche reste dehors, comptée (B210), sauf si Matteo a tranché : la ligne de
`data/reference/domaines/mention_decidee.csv` donne alors le poste, avec son relecteur. La construction (inclusion) et le
graphe des domaines (rangement principal) lisent la même ligne.

Une mention de BUT se lit sans son parcours (« Carrières sociales Parcours éducation spécialisée » : « Carrières
sociales »), comme le rangement d'un BUT (`graphe_domaines.principaux`).
"""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from pathlib import Path

from src.collect.insertion import norme_libelle

TABLE = Path(__file__).resolve().parents[2] / "data/reference/domaines/mention_decidee.csv"
FILIS = {"Licence", "BUT"}


def cle_mention(fili: str, mention: str | None) -> str:
    m = re.sub(r"\s*-\s*en apprentissage\s*$", "", mention or "", flags=re.I)
    if fili == "BUT":
        m = re.sub(r"\s+parcours\s+.*$", "", m, flags=re.I)
    return norme_libelle(m)


@dataclass
class MentionsDecidees:
    lignes: dict[tuple[str, str], dict] = field(default_factory=dict)

    @classmethod
    def charger(cls, chemin: Path = TABLE) -> "MentionsDecidees":
        r = cls()
        with chemin.open(encoding="utf-8", newline="") as fh:
            for x in csv.DictReader(fh, delimiter=";"):
                if x["fili"] not in FILIS:
                    raise ValueError(f"mention_decidee.csv : filière {x['fili']!r} hors de {sorted(FILIS)}")
                if x["statut"] == "valide" and (not x["relu_par"] or not x["relu_le"]):
                    raise ValueError(f"mention_decidee.csv : {x['mention']!r} validée sans relecteur")
                k = (x["fili"], cle_mention(x["fili"], x["mention"]))
                if k in r.lignes:
                    raise ValueError(f"mention_decidee.csv : mention en double {x['mention']!r}")
                r.lignes[k] = x
        return r

    def ligne(self, fili: str | None, mention: str | None) -> dict | None:
        """Ligne de la mention (`fili` : « Licence » ou « BUT »), ou None."""
        return self.lignes.get((fili or "", cle_mention(fili or "", mention)))
