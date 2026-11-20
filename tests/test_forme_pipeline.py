"""Lot B « forme » côté pipeline (CONTRAT-forme-lotB v1.0, sections 1 et 4) : désignation par marqueur, retrait,
étapes lisibles. Garanties G1, G2, G8 avec leurs leviers (`ORIENTIA_SABOTAGE_V2`, règle 9) ; G7 et G9 sont
structurelles et prouvées autrement (test exhaustif avec témoin positif, comparaison avec et sans rappel).

Aucun appel d'API : modèle et filtre sont des doublures (`tests/test_v2.py`). Le test exhaustif G7 lit la base C et
est sauté sans elle (CI).
"""
from __future__ import annotations

import sqlite3

import pytest

from src.base_c import outils as bc
from src.v2 import designation as des
from src.v2 import verificateur as vf
from src.v2.outils import Resultat
from src.v2.pipeline import PHRASE_ERREUR, EtatConversation, Pipeline, phrase_etape, phrase_resultat, trouve
from tests.test_v2 import FiltreFaux, ModeleFaux, _msg

VAL = [{"valeur": 49.0, "unite": "pct", "id": "psup:101", "cle": "taux_acces@2025", "source_id": "s", "portee": "formation",
        "libelle": "Taux d'accès"},
       {"valeur": 61.0, "unite": "pct", "id": "psup:102", "cle": "taux_acces@2025", "source_id": "s", "portee": "formation",
        "libelle": "Taux d'accès"}]


class OutilsDeux:
    """Un outil qui rend deux formations ; un `chercher_formations` en erreur si on le demande."""
    index: list = []
    par_id = {"psup:101": {}, "psup:102": {}, "psup:103": {}}

    def __init__(self, erreur=False):
        self.erreur = erreur

    def executer(self, nom, arguments, etat=None):
        if self.erreur and nom == "chercher_formations":
            return Resultat(texte="filtre refusé", erreur="filtre_invalide")
        if nom == "chercher_formations":
            return Resultat(texte="2 formation(s)", ids=["psup:101", "psup:102"], valeurs=list(VAL),
                            meta={"nb_resultats": 2})
        return Resultat(texte="[psup:101] 49 %", ids=["psup:101"], valeurs=list(VAL[:1]))


def _pipeline(reponses, outils=None):
    modele, outils = ModeleFaux(reponses), outils or OutilsDeux()
    return Pipeline(modele, outils=outils, classifieur=FiltreFaux(), sommeil=lambda s: None), modele


CHERCHER = [("chercher_formations", {"types": ["but"], "filieres": ["Informatique"]})]


# ── module designation ─────────────────────────────────────────────────────────────────────
def test_ecrits_ordre_sans_doublon_et_prefixes():
    t = "A [[psup:2]] puis [[mm:0900828A12M7]], [[psup_app:7]] et encore [[psup:2]]. Pas [[psup-voeux-01]] ni [psup:9]."
    assert des.ecrits(t) == ["psup:2", "mm:0900828A12M7", "psup_app:7"]


@pytest.mark.parametrize("brut, net", [
    ("Le BUT de Rodez [[psup:101]] est sélectif.", "Le BUT de Rodez est sélectif."),
    ("Le BUT [[psup:101]], à Rodez.", "Le BUT, à Rodez."),
    ("- BUT Rodez [[psup:101]] [[psup:102]]\n- Licence", "- BUT Rodez\n- Licence"),
    ("| BUT Rodez [[psup:101]] | 49 % |", "| BUT Rodez | 49 % |"),
    ("Voir [[psup-voeux-01]] et [[psup:101]].", "Voir [[psup-voeux-01]] et."),
])
def test_retrait_des_seuls_marqueurs(monkeypatch, brut, net):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    assert des.retirer(brut) == net


def test_designer_valides_et_motifs():
    d = des.designer("[[psup:101]] [[psup:103]] [[psup:999]]", rendus=["psup:101"], connus={"psup:101", "psup:103"})
    assert d["valides"] == ["psup:101"]
    assert d["invalides"] == [{"id": "psup:103", "motif": "non_rendu"}, {"id": "psup:999", "motif": "inconnu"}]


def test_tableaux_designes_hors_code_et_sans_marqueur():
    t = ("Intro\n\n| A | B |\n|---|---|\n| x | 1 |\n\n```\n| C [[psup:101]] |\n|---|\n```\n\n"
         "| Formation | Taux |\n| :-- | --: |\n| BUT [[psup:101]] | 49 % |\n\n| Faux |\n| pas un séparateur |")
    assert len(des.tableaux(t)) == 2
    assert des.tableaux_designes(t, ["psup:101"]) == [1]
    assert des.tableaux_designes(t, []) == []


# ── G1 : aucun marqueur ne sort ────────────────────────────────────────────────────────────
def _tour_marque():
    p, _ = _pipeline([_msg(appels=CHERCHER),
                      _msg("Deux BUT : Rodez [[psup:101]] (49 %) et Albi [[psup:102]] (61 %).")])
    etat = EtatConversation()
    return p.repondre("Quels BUT ?", etat), etat


def test_g1_marqueurs_retires_du_texte_et_de_l_historique(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    r, etat = _tour_marque()
    assert r["reponse"] == "Deux BUT : Rodez (49 %) et Albi (61 %)."
    assert "[[" not in etat.historique[-1]["content"]
    assert r["trace"]["designees"] == ["psup:101", "psup:102"] and r["trace"]["designees_par"] == "modele"
    assert "[[psup:101]]" in r["trace"]["reponse_designee"]
    assert {v["id"] for v in r["trace"]["valeurs_designees"]} == {"psup:101", "psup:102"}


def test_g1_sabotage_marqueur_garde_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "marqueur_garde")
    r, etat = _tour_marque()
    assert "[[psup:101]]" in r["reponse"] and "[[" in etat.historique[-1]["content"]


# ── G2 : seul un identifiant rendu est désigné ─────────────────────────────────────────────
def _tour_invalide():
    p, _ = _pipeline([_msg(appels=CHERCHER), _msg("Rodez [[psup:101]] et un autre [[psup:103]].")])
    return p.repondre("Quels BUT ?", EtatConversation())


def test_g2_identifiant_non_rendu_ignore_et_compte(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    r = _tour_invalide()
    assert r["trace"]["designees"] == ["psup:101"]
    assert r["trace"]["designations_invalides"] == [{"id": "psup:103", "motif": "non_rendu"}]
    assert "psup:103" not in r["reponse"]


def test_g2_sabotage_designation_sans_controle_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "designation_sans_controle")
    assert "psup:103" in _tour_invalide()["trace"]["designees"]


def test_designation_valide_d_un_tour_precedent():
    p, _ = _pipeline([_msg(appels=CHERCHER), _msg("Deux BUT, à 49 % et 61 %."), _msg("La 2e : Albi [[psup:102]].")])
    etat = EtatConversation()
    p.repondre("Quels BUT ?", etat)
    assert p.repondre("Et la deuxième ?", etat)["trace"]["designees"] == ["psup:102"]


# ── G8 : la désignation se lit sur le texte final ──────────────────────────────────────────
def _tour_reecrit():
    p, modele = _pipeline([
        _msg(appels=CHERCHER),
        _msg("Rodez [[psup:101]] : 49 %. Albi [[psup:102]] : 80 % de chances."),
        _msg("Rodez [[psup:101]] : 49 %. Albi [[psup:102]] : je dirais 75 %."),
    ])
    return p.repondre("Quels BUT ?", EtatConversation())


def test_g8_phrase_retiree_emporte_sa_designation(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    r = _tour_reecrit()
    assert r["trace"]["phrases_retirees"] and r["reponse"] == "Rodez : 49 %."
    assert r["trace"]["designees"] == ["psup:101"]


def test_g8_sabotage_designation_du_brouillon_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "designation_du_brouillon")
    assert "psup:102" in _tour_reecrit()["trace"]["designees"]


# ── secours « fiches » : le code désigne les fiches lues ───────────────────────────────────
def test_secours_fiches_designe_les_fiches_lues(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    horloge = iter([0.0, 0.0, 0.0, 0.0, 500.0] + [500.0] * 50)
    modele = ModeleFaux([_msg(appels=[("lire_fiche", {"id": "psup:101"})])])
    p = Pipeline(modele, outils=OutilsDeux(), classifieur=FiltreFaux(), sommeil=lambda s: None,
                 horloge=lambda: next(horloge))
    r = p.repondre("Le BUT de Rodez ?", EtatConversation())
    assert r["trace"]["secours"] == "fiches"
    assert r["trace"]["designees"] == ["psup:101"] and r["trace"]["designees_par"] == "secours"


# ── G7 : aucun nombre lu dans un marqueur (structurelle) ───────────────────────────────────
@pytest.mark.skipif(not __import__("pathlib").Path(bc.BASE_DEFAUT).exists(), reason="base de l'étape C non construite")
def test_g7_aucun_nombre_lu_dans_un_marqueur_sur_toute_la_base():
    ids = [i for (i,) in sqlite3.connect(bc.BASE_DEFAUT).execute("SELECT id FROM formation")]
    sec = {"s1": {"texte": "Les vœux se formulent en janvier.", "source_id": "x"}}
    lus = 0
    for i in ids:
        t = f"La formation [[{i}]] ouvre. Selon la page [[s1]], la formation [[{i}]] ouvre en septembre."
        lus += len(vf.chiffres(t)) + len(vf.nombres_hors_section(t, sec)) + len(vf.citations_invalides(t, sec))
    # 3 945 + 2 585 du lot 1 éco-gestion, mesuré le 22/10 sur 83e045a43393 et 3bf1c42f6f27 ; Base P2 (7bcdbbe0b031, 29/10, B246) : 33 547 fiches.
    # Lot Dauphine, v2t (0942519dcc0e, 30/10) : + 130 fiches univ: nées du site, désignables depuis F1 ; G7 doit tenir
    # sur elles aussi (marqueur [[univ:...]]).
    # Train 1 (catalogue 2026, mesuré le 17/11 contre la base v2t) : 34 895 = 33 677 - 2 696 fiches sorties + 2 645
    # neuves + 1 088 licences professionnelles et 181 M2 nés de SISE (espace univ).
    # Train V3b (base finale 6c6761484548, 19/11) : 35 049 = 34 895 + 154 fiches neuves d'école (univ:e…, désignables).
    assert len(ids) == 35049 and lus == 0
    # Témoin positif dans le même test : sans lui, le zéro ne prouverait rien.
    temoin = "La formation [[psup:2495]] a 52 places. Selon la page [[s1]], il faut 3 ans."
    assert [(c.value, c.unit) for c in vf.chiffres(temoin)] == [(52.0, "places")]
    assert vf.nombres_hors_section(temoin, sec)


# ── G9 : le rappel d'étape ne change pas la réponse (structurelle) ─────────────────────────
def test_g9_reponse_identique_avec_et_sans_rappel(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)

    def jouer(rappel):
        p, _ = _pipeline([_msg(appels=CHERCHER), _msg("Rodez [[psup:101]] : 49 %.")])
        r = p.repondre("Quels BUT ?", EtatConversation(), on_etape=rappel)
        t = {k: v for k, v in r["trace"].items() if k not in ("latence_s", "appels_modele")}
        t["outils"] = [{k: v for k, v in o.items() if k != "secondes"} for o in t["outils"]]
        return r["reponse"], r["sources"], t

    recus = []
    assert jouer(recus.append) == jouer(None)
    assert [e["moment"] for e in recus] == ["debut", "fin"]


# ── étapes lisibles (contrat 4) ────────────────────────────────────────────────────────────
def test_rappel_avant_et_apres_avec_erreur_dite():
    p, _ = _pipeline([_msg(appels=CHERCHER), _msg(appels=CHERCHER), _msg("Rien trouvé.")], OutilsDeux(erreur=True))
    recus = []
    r = p.repondre("Quels BUT ?", EtatConversation(), on_etape=recus.append)
    assert recus[0] == {"moment": "debut", "n": 1, "outil": "chercher_formations",
                        "texte": "je cherche les formations BUT Informatique"}
    assert recus[1] == {"moment": "fin", "n": 1, "trouve": None, "erreur": "filtre_invalide", "texte": PHRASE_ERREUR}
    assert recus[2]["texte"] == "je cherche encore les formations BUT Informatique" and recus[2]["n"] == 2
    assert [e["erreur"] for e in r["trace"]["etapes_detail"]] == ["filtre_invalide", "filtre_invalide"]


@pytest.mark.parametrize("nom, args, attendu", [
    ("lire_fiche", {"id": "None"}, "je lis une fiche"),
    ("lire_fiche", {}, "je lis une fiche"),
    ("chercher_formations", {"types": ["ifsi", "diplome_sante"]}, "je cherche les formations IFSI, diplômes paramédicaux"),
    ("lister_valeurs", {"champ": "secteur_master"}, "je regarde les secteurs de master"),
    ("chercher_connaissance", {"question": "x", "theme": "T7"},
     "je cherche dans les procédures officielles : les bourses et aides"),
    ("chercher_connaissance", {"question": "Comment se passe la procédure complémentaire de Parcoursup quand on n'a "
                                           "reçu aucune proposition en phase principale ?"},
     "je cherche dans les procédures officielles : « Comment se passe la procédure complémentaire de Parcoursup… »"),
    ("chercher_formations", {"types": ["but"], "departements": ["63"]}, "je cherche les formations BUT dans le département 63"),
])
def test_phrases_d_etape_sans_code_brut(nom, args, attendu):
    assert phrase_etape(nom, args) == attendu


def test_repetition_dite_une_seule_fois_encore():
    a = phrase_etape("chercher_masters", {"mention_contient": "MIAGE"})
    b = phrase_etape("chercher_masters", {"mention_contient": "MIAGE"}, precedente=a)
    c = phrase_etape("chercher_masters", {"mention_contient": "MIAGE"}, precedente=b)
    assert (a, b, c) == ("je cherche les masters MIAGE", "je cherche encore les masters MIAGE",
                         "je cherche encore les masters MIAGE")


@pytest.mark.parametrize("nom, res, attendu", [
    ("chercher_formations", Resultat(texte="", meta={"nb_resultats": 6}), "6 formations trouvées"),
    ("chercher_formations", Resultat(texte="", meta={"nb_resultats": 1}), "1 formation trouvée"),
    ("chercher_masters", Resultat(texte="", meta={"nb_resultats": 0}), "aucune formation ne passe ces filtres"),
    ("chercher_formations", Resultat(texte="", erreur="filtre_invalide"), PHRASE_ERREUR),
    ("lire_fiche", Resultat(texte="", ids=["psup:1", "psup:2"]), "2 fiches lues"),
    ("chercher_connaissance", Resultat(texte="", meta={"sections": []}), "aucune page officielle ne couvre la question"),
    ("mettre_a_jour_profil", Resultat(texte="", meta={"profil": {}}), ""),
    ("trouver_formation", Resultat(texte="", ids=[f"psup:{i}" for i in range(10)], meta={"nb_candidats": 287}),
     "10 formations proches"),
    ("trouver_formation", Resultat(texte="", ids=[], meta={"nb_candidats": 0}), "aucune formation ne correspond"),
])
def test_phrases_de_resultat(nom, res, attendu):
    assert phrase_resultat(nom, res, trouve(nom, res)) == attendu


# ── arrêts du re-banc (contrat 8.6) ────────────────────────────────────────────────────────
def test_arrets_v2f_marqueur_affiche_et_deux_pannes():
    from src.eval.multiversion.versions.v2f import V2F
    ok = {"trace": {"garantie_adosses": True}, "error": None, "turn": 0, "answer": "Rodez."}
    assert V2F.arret([ok | {"id": "a"}, ok | {"id": "b"}]) is None
    assert "marqueur" in V2F.arret([ok | {"id": "a", "answer": "Rodez [[psup:101]]."}])
    assert V2F.arret([ok | {"id": "a", "error": "x"}]) is None
    assert "2 pannes" in V2F.arret([ok | {"id": "a", "error": "x"}, ok | {"id": "b", "error": "y"}])
