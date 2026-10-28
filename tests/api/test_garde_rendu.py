"""Garde de rendu B174 (ordre 2026-10-27-1515) : jamais le raisonnement du modèle ni un bloc « Sources » écrit par lui.

Témoin rouge (règle 9) : sous `ORIENTIA_SABOTAGE_PROD=garde_rendu_absente`, un texte qui porte « </think> » part tel
quel ; sans le levier, jamais. Les extraits viennent des textes servis au banc vertical v2q du 27/10
(`results/multiversion/2026-10-27_banc_v2q/v2q__vertical.jsonl`, V-INF-14.1 en entier, V-INF-10.1 autour de la balise).
"""
from __future__ import annotations

import json
import logging

import pytest

from src.api import garde_rendu as gr
from tests.api.test_v2_route import api, poster, trames  # noqa: F401 (fixture)

V_INF_14_1 = ("Je n'ai pas pas pu terminer ma réponse à temps. fois 2. Repose-moi la question, ou précise-la (une "
              "formation, une ville), et je reprends.</think>Je n'ai pas pas pu terminer ma réponse à temps. fois 2. "
              "Repose-moi la question, ou précise-la (une formation, une ville), et je reprends.")
V_INF_10_1 = ("- Il est accessible en priorité aux bacs généraux et technologiques (STI2D, STL).\n\n</think>Oui, le BTS "
              "CIEL est une vraie porte d'entrée vers la cyber, mais c'est une porte en deux temps.")
BLOC_CODE = ("Voici ce que j'ai trouvé.\n\nSources :\n- Service-public.fr : « Parcoursup | Service Public », "
             "https://www.service-public.gouv.fr/particuliers/vosdroits/F23476 (relevé le 2026-09-27)\n"
             "- Onisep : fiches métiers (export Idéo du 15/09/2026, licence ODbL)")
SOURCES_DU_MODELE = (BLOC_CODE + "\n- Sources : Ministère de l'éducation nationale : « Le parcours d'accès spécifique "
                     "santé (PASS) », https://www.parcoursup.fr/... (relevé le 2027-01-01)")
VALEURS = [{"valeur": 71.0, "unite": "pct", "id": "psup:12345", "cle": "taux_acces@2025", "source_id": "parcoursup_2025",
            "portee": "formation", "libelle": "Taux d'accès"},
           {"valeur": 20.0, "unite": "places", "id": "psup:12345", "cle": "places@2025", "source_id": "parcoursup_2025",
            "portee": "formation", "libelle": "Places"}]
OUTILS_LUS = [{"nom": "lire_fiche", "execute": True, "erreur": None, "valeurs": VALEURS}]


# ─────────────────────────── motif ───────────────────────────

@pytest.mark.parametrize("texte,attendu", [
    (V_INF_14_1, "raisonnement"),
    (V_INF_10_1, "raisonnement"),
    ("<think>je réfléchis</think>Réponse.", "raisonnement"),
    ("Réponse. </THINK>", "raisonnement"),
    (SOURCES_DU_MODELE, "sources_du_modele"),
    ("Texte.\n\n**Sources :**\n- a\n\nSources :\n- b", "sources_du_modele"),
    (BLOC_CODE, None),
    ("Sources : Parcoursup (session 2025) ; InserJeunes (promotions 2023-2024)", None),
    ("Le mot « sources » dans une phrase : rien à voir.", None),
    ("", None),
])
def test_motif(texte, attendu):
    assert gr.motif(texte) == attendu


# ─────────────────────────── remplacement ───────────────────────────

def test_sans_fiche_lue_la_phrase_fixe():
    trace = {"secours": None, "designees": ["psup:999"]}
    servi = gr.appliquer(V_INF_14_1, trace)
    assert servi == "Désolée, je n'ai pas réussi à finaliser ma réponse. Tu peux reposer ta question ?"
    assert trace["secours"] == "vide" and trace["designees"] == [] and trace["designees_par"] == "garde"
    assert trace["garde_rendu"] == {"motif": "raisonnement", "secours_avant": "aucun",
                                    "caracteres_retires": len(V_INF_14_1)}


def test_avec_fiches_lues_les_chiffres_du_code_et_rien_du_modele():
    trace = {"secours": "brouillon", "outils": OUTILS_LUS}
    servi = gr.appliquer(V_INF_10_1, trace, {"psup:12345": {"intitule": "BTS CIEL", "etablissement": "Lycée X",
                                                            "commune": "Lille"}})
    assert servi.startswith(gr.GARDE_TETE) and servi.endswith("Tu peux reposer ta question ?")
    assert "**BTS CIEL, Lycée X, Lille**" in servi and "Taux d'accès (2025) : 71 %" in servi
    assert "think" not in servi and "porte d'entrée" not in servi
    assert trace["secours"] == "fiches" and trace["designees"] == ["psup:12345"]
    assert trace["garde_rendu"]["secours_avant"] == "brouillon"
    # Chaque chiffre servi est revérifié contre les valeurs des outils : aucun non adossé.
    assert len(trace["verification_finale"]["adosses"]) == 2 and trace["garantie_adosses"] is True


def test_sans_motif_rien_ne_change():
    trace = {"secours": None, "designees": ["psup:12345"]}
    assert gr.appliquer(BLOC_CODE, trace) == BLOC_CODE
    assert trace == {"secours": None, "designees": ["psup:12345"]}


# ─────────────────────────── route complète, témoin rouge ───────────────────────────

@pytest.mark.parametrize("levier", [None, "garde_rendu_absente"])
def test_route_ne_sert_jamais_le_raisonnement(api, monkeypatch, caplog, levier):  # noqa: F811
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", levier)
    c, _, _ = api({"reponse": V_INF_10_1})
    with caplog.at_level(logging.INFO, logger="orientia.api.v2"):
        t = trames(poster(c).text)
    texte = next(x["content"] for x in t if x["type"] == "token")
    fin = t[-1]
    journal = [json.loads(r.getMessage()) for r in caplog.records if r.getMessage().startswith('{"route"')][-1]
    if levier is None:
        assert "</think>" not in texte and texte == "Désolée, je n'ai pas réussi à finaliser ma réponse. Tu peux reposer ta question ?"
        assert fin["secours"] == "vide"
        assert journal["garde_rendu"]["motif"] == "raisonnement"
    else:
        # Le levier posé, le défaut d'avant revient : la garde est bien ce qui l'arrête.
        assert "</think>" in texte and fin["secours"] == "aucun" and journal["garde_rendu"] is None


def test_route_sources_du_modele_remplacees_par_les_fiches(api):  # noqa: F811
    c, _, _ = api({"reponse": SOURCES_DU_MODELE, "trace": {"outils": OUTILS_LUS}})
    t = trames(poster(c).text)
    texte = next(x["content"] for x in t if x["type"] == "token")
    assert "parcoursup.fr/..." not in texte and "2027" not in texte
    assert "**Licence Informatique, Université de Lille, Villeneuve-d'Ascq**" in texte
    assert t[-1]["secours"] == "fiches"


def test_route_texte_propre_inchange(api):  # noqa: F811
    c, _, _ = api({"reponse": BLOC_CODE})
    t = trames(poster(c).text)
    assert next(x["content"] for x in t if x["type"] == "token") == BLOC_CODE and t[-1]["secours"] == "aucun"
