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
    assert S.titres_annee(t) == []
    assert "admission sur titres (concours propre de l'école) : 35 places en 1re année du programme" in t
    assert "Concours EGC : 70 places" in t and "concours commun" in t


@pytest.mark.parametrize("levier,controle", [("emploi_sans_moitie", S.moitie), ("places_sans_epreuves", S.epreuves),
                                             ("places_portee_tue_rendu", lambda t: S.portee(t, True)),
                                             ("egalite_additionnee", lambda t: S.egalite(t, True)),
                                             ("titres_cours_de_cursus", S.titres_annee)])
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


def test_annee_du_programme_et_niveau_d_entree(monkeypatch):
    """E-03 (relecture d'affichage du 18/11) : l'année est celle du programme, le niveau d'entrée se calcule par le début
    du programme ; au-delà de la sortie, ou sans début, la fiche dit que le document ne le précise pas."""
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    egc = [{**p, "debut_programme": 0, "sortie_programme": 3} for p in EGC]
    t = R.ligne_places(egc)
    assert "35 places en 1re année du programme (entrée après le bac)" in t
    assert "20 en 2e année du programme (entrée après un bac+1)" in t and "15 en 3e année du programme (entrée après un bac+2)" in t
    kedge = [{"n": 172, "page": 9, "colonne": "principale", "libelle": "Concours propre", "nombre": 530, "role": "egalite",
              "debut_programme": 3, "sortie_programme": 5},
             {"n": 172, "page": 9, "colonne": "ast_2e_annee", "libelle": "", "nombre": 530, "role": "egalite_partie",
              "debut_programme": 3, "sortie_programme": 5}]
    t = R.ligne_places(kedge)
    assert "530 places en 2e année du programme (entrée après un bac+4)" in t and "le même nombre" in t
    assert "le document ne dit pas à quel niveau" in R.ligne_places(EGC)          # sans début du programme
    trop = [{**kedge[1], "colonne": "ast_3e_annee", "role": None}]
    assert "le document ne dit pas à quel niveau" in R.ligne_places(trop)         # bac+5 pour un programme à bac+5


def test_places_parcoursup_distinctes(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    assert S.parcoursup_distinct(R.ligne_places(EGC, parcoursup=True)) == []
    assert "tous campus de l'école confondus" in R.ligne_places(EGC) and "toute l'école (" not in R.ligne_places(EGC)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "places_parcoursup_confondues")
    assert S.parcoursup_distinct(R.ligne_places(EGC, parcoursup=True))
