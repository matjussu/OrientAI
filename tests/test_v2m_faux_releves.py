"""v2m (ordre 2026-10-14-1040, go de Jarvis au point d'arrêt) : deux faux relevés du vérificateur corrigés.

Mesure d'origine (`docs/v2/mesures/rejeu_calculer_v2l.json`, classement relu) : sur les 40 chiffres non adossés des 1ers
brouillons v2l, 5 sont des chiffres justes lus de travers :
- une année lue comme un effectif (« inscrits en 2022 admis » lu « 2022 admis ») : V-SAN-09.0, dont l'en-tête de liste
  est retiré sans réécriture, et V-SAN-16.0 ;
- un pourcentage dit « sur 100 » lu comme un effectif : V-INF-21.0, V-SAN-21.0 (« 85 candidats sur 100 »), V-SAN-11.0
  (« sur 100 inscrits, 29 admis »).
Leviers : `annee_lue_comme_effectif`, `sur_cent_lu_comme_effectif`."""
from __future__ import annotations

from src.v2 import verificateur as vf

TAUX = [{"valeur": 85.0, "unite": "pct", "id": "psup:1", "cle": "taux_acces@2025", "source_id": "s", "portee": None,
         "libelle": "Taux d'accès"}]
SIES = [{"valeur": 29.4, "unite": "pct", "id": "s-1", "cle": "sies.PASS.medecine", "source_id": "s", "portee": "nationale",
         "libelle": "Admis en médecine"}]


def _effectifs(texte: str) -> list[float]:
    return [c.value for c in vf.chiffres(texte) if c.unit == "effectif"]


# ── année ─────────────────────────────────────────────────────────────────────────────────────
def test_annee_apres_en_n_est_pas_un_effectif():
    ligne = ("Part des néo-bacheliers inscrits en 2022 admis en 2e année d'une filière de santé en un ou deux ans "
             "(session 2024) :")
    assert 2022.0 not in _effectifs(ligne)
    assert vf.verifier(ligne, [])["non_adosses"] == []


def test_un_vrai_effectif_qui_ressemble_a_une_annee_reste_controle():
    for ligne in ("2022 candidats ont postulé.", "En 2025, 2022 candidats ont postulé.", "Il y a eu 2022 admis."):
        assert 2022.0 in _effectifs(ligne), ligne
        assert [c["valeur"] for c in vf.verifier(ligne, [])["non_adosses"]] == [2022.0], ligne


def test_falsification_annee(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "annee_lue_comme_effectif")
    assert 2022.0 in _effectifs("Part des néo-bacheliers inscrits en 2022 admis en 2e année.")


# ── « sur 100 » ───────────────────────────────────────────────────────────────────────────────
def test_n_candidats_sur_100_est_un_pourcentage_controle():
    ligne = "Le taux d'accès dit que 85 candidats sur 100 ont reçu une proposition."
    assert 85.0 not in _effectifs(ligne)
    v = vf.verifier(ligne, TAUX)
    assert v["non_adosses"] == [] and [round(c["valeur"]) for c in v["adosses"]] == [85]


def test_un_faux_pourcentage_sur_100_rougit():
    for faux in (80.0, 84.0):      # 84 : à 1 point, au-delà de la tolérance d'un pourcentage (0,51)
        valeurs = [{**TAUX[0], "valeur": faux}]
        v = vf.verifier("Le taux d'accès dit que 85 candidats sur 100 ont reçu une proposition.", valeurs)
        assert [round(c["valeur"]) for c in v["non_adosses"]] == [85], faux


def test_sur_100_garde_la_notion_de_la_fraction():
    """« 85 candidats sur 100 » ne s'adosse qu'à un taux d'accès : un 85 % d'insertion ne le porte pas."""
    autre = [{**TAUX[0], "cle": "insertion.taux_emploi_12m"}]
    assert vf.verifier("85 candidats sur 100 ont reçu une proposition.", autre)["non_adosses"]


def test_sur_100_inscrits_n_admis():
    ligne = ("Parcours observés (chiffres nationaux, session 2024) : sur 100 inscrits en PASS ou LAS, 29 admis en un "
             "an ; parmi les autres, certains retentent.")
    assert 29.0 not in _effectifs(ligne)
    assert vf.verifier(ligne, SIES)["non_adosses"] == []
    assert vf.verifier(ligne, [{**SIES[0], "valeur": 35.0}])["non_adosses"]


def test_falsification_sur_100(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "sur_cent_lu_comme_effectif")
    assert 85.0 in _effectifs("85 candidats sur 100 ont reçu une proposition.")
    assert 29.0 in _effectifs("sur 100 inscrits en PASS ou LAS, 29 admis en un an.")


def test_fractions_ordinaires_inchangees():
    """Les dénominateurs 2 à 5 et 10 gardent leur règle (2,5 points)."""
    v = vf.verifier("1 candidat sur 2 a reçu une proposition.", [{**TAUX[0], "valeur": 52.0}])
    assert v["non_adosses"] == []
