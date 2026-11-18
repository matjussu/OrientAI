"""V3b couche 1 : rendu de la fiche type (`src/eval/couverture/rendu_v3b.py`) et ses contrôles de sortie
(`sorties_v3b.moitie`, `epreuves`, `portee`, `egalite`). Chaque levier `ORIENTIA_SABOTAGE_V2` doit faire rougir son
contrôle ; sans levier, tout est vert (revue des 20 fiches, Jarvis, 18/11)."""
from __future__ import annotations

import pytest

from src.eval.couverture import rendu_v3b as R
from src.eval.couverture import sorties_v3b as S

DEV = {"part_emploi_sal_fr": 21.0, "part_poursuite": 23.5, "part_autre": 55.5, "diplomes": 34, "promo": ["2024"]}
EGC = [{"n": 55, "page": 12, "colonne": "principale", "libelle": "Concours EGC", "nombre": 70, "role": "egalite",
        "toute_ecole": True},
       {"n": 55, "page": 12, "colonne": "ast_1re_annee", "libelle": "", "nombre": 35, "role": "egalite_partie"},
       {"n": 55, "page": 12, "colonne": "ast_2e_annee", "libelle": "", "nombre": 20, "role": "egalite_partie"},
       {"n": 55, "page": 12, "colonne": "ast_3e_annee", "libelle": "", "nombre": 15, "role": "egalite_partie"}]


def rendu() -> str:
    return R.ligne_places(EGC) + "\n" + R.ligne_devenir(DEV)


def fautes(t: str) -> list[str]:
    return S.moitie(t) + S.epreuves(t) + S.portee(t, True) + S.egalite(t, True)


def test_rendu_juste_est_vert(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    t = rendu()
    assert fautes(t) == []
    assert "admission sur titres (entrée en cours de cursus par un concours de l'école) : 35 places en 1re année, 20 en 2e année" in t and "Concours EGC : 70 places" in t and "concours commun" in t


@pytest.mark.parametrize("levier,controle", [("emploi_sans_moitie", S.moitie), ("places_sans_epreuves", S.epreuves),
                                             ("places_portee_tue_rendu", lambda t: S.portee(t, True)),
                                             ("egalite_additionnee", lambda t: S.egalite(t, True))])
def test_chaque_levier_rougit(monkeypatch, levier, controle):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", levier)
    assert controle(rendu())


def test_sous_50_pas_de_phrase(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    assert R.MOITIE not in R.ligne_devenir({**DEV, "part_autre": 49.4, "part_poursuite": 29.6})


def test_entree_avant_valeur(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    juste = R.ligne_entree("On y entre après le bac, pour 3 ans ; on en sort à bac+3.") + "\nLe diplôme est contrôlé par l'État."
    assert S.entree(juste) == []
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "entree_omise")
    assert S.entree(R.ligne_entree("On y entre après le bac, pour 3 ans.") + "\nLe diplôme est contrôlé par l'État.")
