"""B47 (BACKLOG) : l'extracteur d'effectifs du vérificateur ne lit plus une année de cohorte (« bacheliers 2022
inscrits ») ni la base d'un pourcentage (« pour 100 inscrits ») comme un effectif ; tout autre « N inscrits » reste un
effectif. Mesures du 12/10 (docs/couverture/pass_las/mesures/b2_*) : au rebanc PASS/LAS, 4 réécritures et 3 phrases
justes retirées venaient de là ; dans 3 659 réponses archivées hors du lot, 0 phrase ne change de lecture.
Levier `effectif_cohorte_lu` : les deux lectures reviennent, les tests rougissent."""
import pytest

from src.v2 import verificateur as vf

CITATION_SIES = "Pour 100 bacheliers 2022 inscrits en PASS ou en L.AS, 29 ont été admis en un an."


def _effectifs(texte: str) -> list[float]:
    return [c.value for c in vf.chiffres(texte) if c.unit == "effectif"]


@pytest.mark.parametrize("phrase", [
    CITATION_SIES,
    "Parmi les néo-bacheliers 2022 inscrits en PASS, 47,5 % ont été admis en un ou deux ans.",
    "Au niveau national (néo-bachelières 2022 inscrites en LAS, session 2024), 14,1 % ont été admises.",
    "Pour 100 inscrits en PASS ou LAS, 29 ont été admis en un an.",
    "Sur 100 inscrits, 29 ont été admis."])
def test_cohorte_et_base_ne_sont_pas_des_effectifs(phrase):
    assert 2022.0 not in _effectifs(phrase) and 100.0 not in _effectifs(phrase), phrase


@pytest.mark.parametrize("phrase,attendu", [
    ("Ils étaient 2022 inscrits cette année-là.", 2022.0),          # une année sans « bacheliers » devant reste lue
    ("La formation compte 100 inscrits.", 100.0),                    # 100 sans « pour » ni « sur » devant
    ("Parmi les bacheliers, 2 500 candidats ont été admis.", 2500.0),
    ("pour 120 inscrits", 120.0)])                                   # une base autre que 100 reste un effectif
def test_les_vrais_effectifs_restent_lus(phrase, attendu):
    assert attendu in _effectifs(phrase), phrase


def test_la_citation_sies_n_est_plus_un_non_adosse():
    assert vf.verifier(CITATION_SIES, [])["non_adosses"] == []


def test_levier_effectif_cohorte_lu_rougit(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "effectif_cohorte_lu")
    assert 2022.0 in _effectifs(CITATION_SIES)
    assert 100.0 in _effectifs("Pour 100 inscrits en PASS ou LAS, 29 ont été admis en un an.")
