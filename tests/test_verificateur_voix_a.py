"""Vérificateur, lot v2 (voix A, retours de Jarvis du 13/10) : (i) pourcentages dits en fraction, (ii) la phrase qui
ouvre une liste et « toute la France » nomment les chiffres de la liste. Hors ligne. Leviers : ORIENTIA_SABOTAGE_V2 =
`fraction_laisse_passer`, `fraction_sans_notion`, `intro_ignoree`."""
from __future__ import annotations

import pytest

from src.v2 import verificateur as vf


def V(cle, valeur, unite="pct", portee=None, libelle=None, id_="psup:1"):
    v = {"id": id_, "cle": cle, "valeur": valeur, "unite": unite, "source_id": "s", "libelle": libelle or cle}
    if portee:
        v["portee"] = portee
    return v


ACCES_51 = [V("taux_acces@2025", 51.0)]
INSERTION_70 = [V("insertion.taux_emploi_salarie_fr_12m", 70.59)]


def statut(texte, valeurs):
    r = vf.verifier(texte, valeurs)
    return ("adosse" if r["adosses"] and not r["non_adosses"] else "non_adosse" if r["non_adosses"] else "rien")


# ── (i) fractions orales ─────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("texte", [
    "Environ 1 candidat sur 2 a reçu une proposition.",
    "1 candidat sur 2 a reçu une proposition.",
    "Près de un candidat sur deux a reçu une proposition.",
    "La moitié des candidats a reçu une proposition.",
])
def test_fraction_juste_adossee(texte):
    assert statut(texte, ACCES_51) == "adosse"


@pytest.mark.parametrize("texte", [
    "3 candidats sur 4 ont reçu une proposition.",          # piège du banc : 75 pour 51
    "Plus de 1 candidat sur 2 a reçu une proposition.",     # 51 > 50, mais...
    "Moins de 1 candidat sur 2 a reçu une proposition.",    # 51 n'est pas sous 50
    "Presque 1 candidat sur 2 a reçu une proposition.",     # « presque » : jamais au-dessus
])
def test_fraction_fausse_ou_qualificatif_contredit(texte):
    attendu = "adosse" if texte.startswith("Plus de") else "non_adosse"
    assert statut(texte, ACCES_51) == attendu


def test_plus_de_exige_strictement_au_dessus():
    assert statut("Plus de 1 candidat sur 2 a reçu une proposition.", [V("taux_acces@2025", 50.0)]) == "non_adosse"
    assert statut("Plus de 1 candidat sur 2 a reçu une proposition.", [V("taux_acces@2025", 50.5)]) == "adosse"
    # sous la fraction suivante seulement : « plus de 1 sur 2 » ne dit pas 96 %
    assert statut("Plus de 1 candidat sur 2 a reçu une proposition.", [V("taux_acces@2025", 96.0)]) == "non_adosse"


def test_tolerance_de_2_points_et_demi():
    assert statut("1 candidat sur 2 a reçu une proposition.", [V("taux_acces@2025", 52.5)]) == "adosse"
    assert statut("1 candidat sur 2 a reçu une proposition.", [V("taux_acces@2025", 52.6)]) == "non_adosse"


def test_fraction_sans_aucun_pourcentage_source():
    assert statut("7 diplômés sur 10 ont un emploi.", []) == "non_adosse"
    assert statut("7 diplômés sur 10 ont un emploi.", [V("x", 70.0, unite="effectif")]) == "non_adosse"


def test_la_notion_du_nom_choisit_le_pourcentage():
    assert statut("7 diplômés sur 10 ont un emploi salarié un an après.", INSERTION_70) == "adosse"
    # V-INF-01.0 en voix A : « plus de 9 diplômés sur 10 continuent » adossé à un taux d'accès de 96 %, à tort
    assert statut("Plus de 9 diplômés sur 10 continuent leurs études.", [V("taux_acces@2025", 96.0)]) == "non_adosse"
    assert statut("1 candidat sur 2 a reçu une proposition.", [V("insertion.taux_emploi_salarie_fr_12m", 50.0)]) \
        == "non_adosse"
    assert statut("9 étudiants sur 10 réussissent.", [V("taux_acces@2025", 90.0)]) == "adosse"   # nom général


def test_un_compte_n_est_pas_une_fraction():
    r = vf.verifier("J'ai lu 3 fiches sur 5.", ACCES_51)
    assert not r["adosses"] and not r["non_adosses"]
    r = vf.verifier("Tu peux ne valider que la moitié des ECTS santé.", ACCES_51)     # rejeu du 13/10, F-QSAN-18
    assert not r["adosses"] and not r["non_adosses"]
    # « 1 candidat » dans la fraction n'est pas un effectif
    assert all(c["unite"] != "effectif" for c in vf.verifier("1 candidat sur 2 a reçu une proposition.", ACCES_51)
               ["adosses"])


def test_retrait_de_la_phrase_a_la_fraction_fausse():
    texte, retirees = vf.retirer_phrases("Le BUT est sélectif. 3 candidats sur 4 ont reçu une proposition.", ACCES_51)
    assert texte == "Le BUT est sélectif." and retirees == ["3 candidats sur 4 ont reçu une proposition."]


def test_levier_fraction_laisse_passer(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "fraction_laisse_passer")
    assert statut("3 candidats sur 4 ont reçu une proposition.", ACCES_51) == "adosse"


def test_levier_fraction_sans_notion(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "fraction_sans_notion")
    assert statut("Plus de 9 diplômés sur 10 continuent leurs études.", [V("taux_acces@2025", 96.0)]) == "adosse"


# ── (ii) phrase d'ouverture de liste, « toute la France » ────────────────────────────────────
NATIONAL = [V("insertion_nationale_emploi_salarie_fr@2024", 65.12, portee="nationale",
              libelle="Emploi salarié en France à 12 mois, chiffre national")]


def _mal_nommes(texte, valeurs):
    r = vf.verifier(texte, valeurs)
    return vf.mal_nommes(texte, r["adosses"], valeurs)


def test_portee_dite_en_tete_de_liste():
    texte = "Part des diplômés en emploi salarié, chiffre national :\n- MIAGE : 65 %\n- Autre : rien"
    assert _mal_nommes(texte, NATIONAL) == []


def test_toute_la_france_dit_national():
    assert _mal_nommes("- MIAGE, toute la France : 65 %", NATIONAL) == []


def test_sans_portee_le_chiffre_national_reste_mal_nomme():
    assert len(_mal_nommes("- MIAGE à Toulouse : 65 %", NATIONAL)) == 1
    # une phrase d'ouverture qui ne finit pas par « : » ne compte pas
    assert len(_mal_nommes("Chiffre national.\n- MIAGE : 65 %", NATIONAL)) == 1


def test_levier_intro_ignoree(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "intro_ignoree")
    texte = "Part des diplômés en emploi salarié, chiffre national :\n- MIAGE : 65 %"
    assert len(_mal_nommes(texte, NATIONAL)) == 1
