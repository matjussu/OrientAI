"""v2m, ordre 2026-10-14-1310 (D7 du banc v2m, Matteo 12453).

(1a) Les phrases que le code écrit pour l'élève ne parlent plus de « mes sources » ni de « ma base » : la phrase de
limite, la phrase de voie, la présentation, les fins d'étape. Mesure d'origine : `lecture_D7.json` du tag
2026-10-14_recette_v2m (4 des 13 réponses méta portaient la phrase de limite écrite par le rendu).
(1b) Les tirets longs du modèle sont normalisés par le code après la vérification et avant l'aide ; ni le bloc Sources,
ni les noms officiels de la base, ni l'aide ne sont touchés. Mesure des règles : `docs/v2/mesures/tirets_v2m.txt`.
Levier de falsification : `ORIENTIA_SABOTAGE_V2=tirets_laisses`.
"""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path

import pytest

from src.eval import clarte
from src.v2 import routeur as rt
from src.v2 import verificateur as vf
from src.v2.outils import Resultat
from src.v2.pipeline import EtatConversation, Pipeline, phrase_resultat
from tests.test_routeur_v2j import FiltreModele
from tests.test_v2 import ModeleFaux, OutilsFaux, _msg

RACINE = Path(__file__).resolve().parents[1]
BASE = RACINE / "data/processed/base_etape_c.sqlite"


# ── (1a) phrases du code sans méta ──────────────────────────────────────────────────────────────────────────────────

def _phrases_eleve() -> dict[str, str]:
    """Toutes les phrases que le code écrit pour l'élève et qui pouvaient porter de la méta (grep du 14/10)."""
    return {"PHRASE_LISTE_LIMITEE": vf.PHRASE_LISTE_LIMITEE,
            "PHRASE_VOIE": vf.PHRASE_VOIE.format(reliee="des mathématiques", autre="de la physique-chimie"),
            "IDENTITE[tu]": rt.IDENTITE["tu"], "IDENTITE[vous]": rt.IDENTITE["vous"],
            "etape suites vide": phrase_resultat("suites", Resultat(texte="", meta={"nb": 0}), 0),
            "etape metiers vide": phrase_resultat("metiers", Resultat(texte="", meta={"nb": 0}), 0)}


@pytest.mark.parametrize("nom", list(_phrases_eleve()))
def test_phrase_du_code_sans_meta(nom):
    phrase = _phrases_eleve()[nom]
    assert phrase, nom
    assert not re.findall(clarte.META, phrase, re.I), (nom, phrase)


def test_le_motif_meta_voit_les_anciennes_phrases():
    """Témoin positif du test ci-dessus, dans le même run : les phrases du banc v2m sont vues comme méta."""
    for ancienne in ("Cette liste se limite aux formations de mes sources ; la fiche Onisep en cite d'autres.",
                     "Seule la voie des maths est reliée dans mes sources ; celle de la physique ne l'est pas encore.",
                     "Je cite mes sources, et quand une donnée me manque, je le dis.", "aucune suite connue dans mes sources"):
        assert re.findall(clarte.META, ancienne, re.I), ancienne


def test_limite_nouvelle_et_ancienne_lues_comme_deja_dites():
    """Au 2e tour le modèle imite la phrase du rendu : sous ses deux formes, elle n'est pas redite (R3, B20)."""
    assert vf._LIMITE_TEXTE.search(vf.PHRASE_LISTE_LIMITEE)
    assert vf._LIMITE_TEXTE.search("Cette liste n’est pas complète : l’Onisep cite d’autres formations.")
    assert vf._LIMITE_TEXTE.search("Cette liste se limite aux formations de mes sources ; la fiche Onisep en cite d'autres.")
    assert vf._LIMITE_DITE.search(vf._sans_accents(vf.PHRASE_LISTE_LIMITEE))


def test_restriction_de_voie_lit_la_nouvelle_phrase():
    phrase = vf.PHRASE_VOIE.format(reliee="des mathématiques", autre="de la physique-chimie")
    assert vf._RESTRICTION_VOIE.search(vf._sans_accents(phrase))


# ── (1b) tirets longs du modèle ─────────────────────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("avant, apres", [
    ("Non — le taux d'accès n'est pas ta chance.", "Non : le taux d'accès n'est pas ta chance."),
    ("Elle sélectionne à la fin de l'année — et la rentrée change.", "Elle sélectionne à la fin de l'année, et la rentrée change."),
    ("Mais pour ton profil — 16 de moyenne, maths expertes — la double licence est la meilleure.",
     "Mais pour ton profil (16 de moyenne, maths expertes) la double licence est la meilleure."),
    ("La licence Informatique — donc le BUT — est compatible.", "La licence Informatique, donc le BUT, est compatible."),
    ("| BTS SIO – Lycée Basch, Rennes | 35 |", "| BTS SIO - Lycée Basch, Rennes | 35 |"),
    ("le BUT de l'IUT de Lille – Université de Lille, à 9 km", "le BUT de l'IUT de Lille - Université de Lille, à 9 km"),
    ("en 2024–2025, de 9h–23h, dans le Nord–Pas-de-Calais", "en 2024-2025, de 9h-23h, dans le Nord-Pas-de-Calais"),
    ("Non : elle ne la perd pas — c'est une L1 validée.", "Non : elle ne la perd pas ; c'est une L1 validée."),
    ("CHU de Limoges : 30 %, 109 places — le plus sélectif du coin", "CHU de Limoges : 30 %, 109 places, le plus sélectif du coin"),
    ("Oui, c'est un bon plan B — d'autant que rien ne se voit.", "Oui, c'est un bon plan B, d'autant que rien ne se voit."),
])
def test_regles_des_tirets(avant, apres):
    texte, n = vf.normaliser_tirets(avant)
    assert texte == apres
    assert n == len(re.findall("[—–]", avant)) and not re.search("[—–]", texte)


def test_bloc_sources_et_noms_officiels_gardes():
    nom = "PASS Aubenas – Université Claude Bernard Lyon 1"
    texte = f"Le {nom} ouvre — en septembre.\n\nSources :\n- Service-public.fr – droits"
    rendu, n = vf.normaliser_tirets(texte, (nom,))
    assert rendu == f"Le {nom} ouvre : en septembre.\n\nSources :\n- Service-public.fr – droits" and n == 1


def test_texte_sans_tiret_rendu_a_l_identique():
    texte = "Une phrase - avec un trait d'union, 2 ans.\n\nSources :\n- Parcoursup"
    assert vf.normaliser_tirets(texte) == (texte, 0)


@pytest.mark.skipif(not BASE.exists(), reason="base locale absente")
def test_noms_officiels_lus_dans_la_base_comme_la_mesure():
    """La liste des noms protégés est celle que la mesure D7 retire (`clarte.noms_a_tiret`), lue dans la même base."""
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    noms = vf.noms_a_tiret(con)
    assert noms == clarte.noms_a_tiret(BASE) and len(noms) >= 1
    for nom in noms:
        assert vf.normaliser_tirets(f"Voir {nom}.", noms) == (f"Voir {nom}.", 0)


def _pipeline(texte, tirets=True, niveau="aucun"):
    modele = ModeleFaux([_msg(texte)])
    return Pipeline(modele, outils=OutilsFaux(), classifieur=rt.RouteurV2j(client=FiltreModele("in_scope", niveau)),
                    sommeil=lambda s: None, routeur_v2j=True, tirets_normalises=tirets)


TEXTE_MODELE = "Oui — la licence de maths est possible.\n\nSources :\n- Parcoursup – fiche"


def test_pipeline_normalise_la_reponse_et_l_historique():
    etat = EtatConversation()
    r = _pipeline(TEXTE_MODELE).repondre("la licence de maths après une MPSI, c'est possible ?", etat)
    assert r["reponse"] == "Oui : la licence de maths est possible.\n\nSources :\n- Parcoursup – fiche"
    assert r["trace"]["tirets_normalises"] == 1
    assert etat.historique[-1]["content"] == r["reponse"]


def test_pipeline_sans_le_drapeau_ne_touche_rien():
    """Versions antérieures à la v2m : le texte du modèle reste tel quel."""
    r = _pipeline(TEXTE_MODELE, tirets=False).repondre("la licence de maths après une MPSI, c'est possible ?",
                                                        EtatConversation())
    assert r["reponse"] == TEXTE_MODELE and "tirets_normalises" not in r["trace"]


def test_aide_du_code_jamais_normalisee():
    r = _pipeline(TEXTE_MODELE, niveau="leger").repondre("je craque en MPSI, la fac de maths en L2 c'est possible ?",
                                                         EtatConversation())
    assert r["aide"]["texte"] in r["reponse"]
    assert r["reponse"].startswith("Oui : la licence")


def test_falsification_levier_tirets_laisses(monkeypatch):
    """Le levier coupe la normalisation : la garantie doit rougir (règle 9)."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "tirets_laisses")
    r = _pipeline(TEXTE_MODELE).repondre("la licence de maths après une MPSI, c'est possible ?", EtatConversation())
    assert "Oui — la licence" in r["reponse"]
    assert vf.normaliser_tirets("Oui — et non.") == ("Oui — et non.", 0)
