"""Vérificateur, lot v2l (constat 1 du banc v2k, V-SAN-08.1, ISRP) : quand une ligne porte plusieurs montants, la période
dite (« par an », « du cycle ») se rattache au montant le plus proche, pas à toute la ligne. Hors ligne. Levier :
ORIENTIA_SABOTAGE_V2 = `periode_a_la_ligne` (la période vaut pour toute la ligne, comme en v2k)."""
from __future__ import annotations

import pytest

from src.v2 import verificateur as vf

# Valeurs rendues sur V-SAN-08 (banc v2k, results/multiversion/2026-10-13_recette_v2j/v2k__vertical.jsonl).
ISRP = [
    {"valeur": 11780.0, "unite": "eur", "id": "psup:26071", "cle": "cout.scolarite_annuel_eur",
     "source_id": "onisep_ideo_actions_es", "portee": "formation", "libelle": "Frais de scolarité par an"},
    {"valeur": 35340.0, "unite": "eur", "id": "psup:26071", "cle": "cout.scolarite_total_eur",
     "source_id": "onisep_ideo_actions_es", "portee": "formation", "libelle": "Frais de scolarité du cycle"},
]
# Premier brouillon v2k de V-SAN-08.1, à l'octet : juste, et déclaré mal nommé (35 340 €) par la lecture à la ligne.
BROUILLON_ISRP = ("Oui, l'ISRP est une école privée : ça se paie. D'après sa fiche, les frais de scolarité sont de "
                  "11 780 € par an, soit 35 340 € pour le cycle complet de trois ans (2026).")


def fautes(texte, valeurs=ISRP):
    v = vf.verifier(texte, valeurs)
    assert v["adosses"] and not v["non_adosses"]
    return {c["valeur"] for c in vf.mal_nommes(texte, v["adosses"], valeurs)}


def test_isrp_deux_periodes_dans_une_phrase_rien_de_mal_nomme():
    assert fautes(BROUILLON_ISRP) == set()


def test_sabotage_periode_a_la_ligne_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "periode_a_la_ligne")
    assert fautes(BROUILLON_ISRP) == {35340.0}


@pytest.mark.parametrize("texte, attendu", [
    # Les deux périodes inversées : les deux montants restent relevés.
    ("Les frais de scolarité sont de 11 780 € pour tout le cycle, soit 35 340 € par an.", {11780.0, 35340.0}),
    ("Les frais sont de 35 340 €/an, et 11 780 € au total.", {11780.0, 35340.0}),
    # Une période dite avant le premier montant vaut pour les montants qui n'en ont pas d'autre, comme avant.
    ("Par an, les frais de scolarité sont de 11 780 € et de 35 340 €.", {35340.0}),
    # ... mais pas pour un montant qui porte sa propre période.
    ("Par an, c'est 11 780 € ; pour tout le cycle, 35 340 €.", set()),
    # Un seul montant sur la ligne : lecture inchangée.
    ("Les frais de scolarité sont de 35 340 € par an.", {35340.0}),
    ("Les frais de scolarité sont de 11 780 € par an.", set()),
    # Un montant écrit deux fois prend les mentions de ses deux places (archive v2c, V-SAN-14).
    ("Par an : 11 780 € ; du cycle : 35 340 € (les 35 340 € couvrent les trois ans).", set()),
    ("Du cycle : 11 780 € ; par an : 35 340 € (les 35 340 € couvrent les trois ans).", {11780.0, 35340.0}),
])
def test_periode_rattachee_au_montant_le_plus_proche(texte, attendu):
    assert fautes(texte) == attendu


def test_intro_de_liste_vaut_toujours_pour_toute_la_puce():
    # Lecture inchangée : la phrase qui ouvre une liste nomme les montants de ses puces (lot v2, (ii)).
    texte = "Frais de scolarité par an :\n- ISRP : 11 780 €, soit 35 340 € sur trois ans"
    assert fautes(texte) == {35340.0}
