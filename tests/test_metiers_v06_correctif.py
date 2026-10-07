"""Correctif hors ligne de la v0.6 (ordre 2026-10-07-1423, contrat v0.6, section 8.8).

Témoins tirés du banc du 07/10 (`results/demo/2026-10-06-metiers-v06/reponses_banc_v2i_passe*.json`), phrases
recopiées des brouillons archivés, avec les appels d'outil du tour. Chaque correctif a son témoin négatif (le relevé à
tort du banc disparaît), son témoin positif (un vrai défaut reste relevé) et son levier (`ORIENTIA_SABOTAGE_V2`), qui
rend le relevé à tort.

Base : celle de la prod (`c44cb994d85e`), `METIERS_BASE=<chemin>` ; sans elle, les tests sautent (non joués).
"""
from __future__ import annotations

import json

import pytest

from src.v2 import verificateur as vf
from tests.test_metiers_v05 import BASE, pytestmark  # noqa: F401  (saut partagé)


@pytest.fixture(scope="module")
def outils6():
    from src.v2.outils import Outils
    o = Outils(chemin_base=str(BASE), conversation=True, fil=True)
    o.activer_metiers(v06=True)
    return o


@pytest.fixture(scope="module")
def p6(outils6):
    from src.v2.pipeline import Pipeline

    class Filtre:
        def classify(self, *a, **k):
            raise AssertionError("non appelé")

    return Pipeline(client=None, outils=outils6, classifieur=Filtre(), connaissance=True, conversation=True, fil=True,
                    metiers=True, sources_par_lien=True)


def _etat(outils6, appels):
    from src.v2.pipeline import EtatConversation, noter_resultat
    etat = EtatConversation()
    for nom, args in appels:
        res = outils6.executer(nom, json.dumps(args), etat)
        assert not res.erreur, res.texte
        noter_resultat(nom, res, etat, True, True)
    return etat


# ── C4 : masters écrits dans une voie d'accès Onisep rendue par metiers (point 2) ──────────────────────────────
STATISTICIEN = [("metiers", {"metier": "statisticien"}), ("suites", {"mention": "Mathématiques"})]   # P1 Q6.1
VOIE_STATISTICIEN = ("- **Voie d'accès** : les grandes écoles spécialisées (ENSAE, ENSAI, ISUP) sont présentées comme la "
                     "« voie royale », mais des licences (maths, MIASHS), des BUT science des données ou des masters "
                     "(économétrie, statistiques, maths appliquées) mènent aussi au métier [[f-e16bc023]].")
ACTUAIRE = [("metiers", {"metier": "actuaire"})]                                                         # P3 Q2.1
LIMITE_ACTUAIRE = ("Attention : cette liste est limitée à ma base, la fiche Onisep en cite d'autres, comme un master "
                   "mention finance.")


@pytest.mark.parametrize("appels,phrase", [(STATISTICIEN, VOIE_STATISTICIEN), (ACTUAIRE, LIMITE_ACTUAIRE)])
def test_c4_master_de_la_voie_d_acces_adosse(outils6, p6, appels, phrase):
    etat = _etat(outils6, appels)
    assert not p6._suites_non_adossees(phrase, etat)


def test_c4_master_hors_voie_reste_releve(outils6, p6):
    """Témoin positif : le master Cybersécurité n'est écrit dans aucune sortie d'outil du tour (la voie d'accès de
    l'actuaire n'en parle pas) : C4 le relève toujours."""
    etat = _etat(outils6, ACTUAIRE)
    assert [x["norme"] for x in p6._suites_non_adossees("Tu peux aussi viser un master Cybersécurité.", etat)] \
        == ["CYBERSECURITE"]


def test_c4_mention_hors_enumeration_de_masters_non_adossee(outils6):
    """Seule l'énumération qui suit « master(s) » adosse : « mathématiques » écrit dans la phrase d'intro d'une voie
    (« études orientées mathématiques et informatique ») n'adosse rien (contre-vérification J : une mention présente
    n'importe où rendrait C4 aveugle)."""
    voie = ("Il est accessible à bac + 5 après des études orientées mathématiques et informatique. Niveau bac + 5 "
            "Diplôme d'ingénieur avec spécialisation en cryptographie")
    assert vf.masters_des_voies([voie], outils6.lexique_masters) == set()
    assert vf.masters_des_voies([voie + " Master en informatique"], outils6.lexique_masters) == {"INFORMATIQUE"}


def test_c4_levier_ignore_voies(outils6, p6, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "c4_ignore_voies")
    etat = _etat(outils6, STATISTICIEN)
    assert [x["norme"] for x in p6._suites_non_adossees(VOIE_STATISTICIEN, etat)] == ["ECONOMETRIE STATISTIQUES"]


BLOC_FAMILLES = (                                                                                       # P2 Q1.1
    "La licence Mathématiques fait partie des licences que le ministère juge compatibles avec **25 mentions de "
    "master** (liste officielle 2026). Les grandes familles de métiers, selon le master choisi :\n\n"
    "- **Finance et assurance** — actuaire [[m-00af357c]], ingénieur/e financier/ère [[m-f96272e3]] : via le master "
    "Actuariat [[c-59e2efbf]] ou Mathématiques et applications [[c-d2984fdd]]")


def test_c4_tete_de_categorie_n_est_pas_une_suite(outils6):
    assert "FINANCE" not in {x["norme"] for x in vf.suites_nommees(BLOC_FAMILLES, outils6.lexique_masters)}


@pytest.mark.parametrize("tete,norme", [
    ("Informatique — Cryptologie et sécurité informatique", "INFORMATIQUE"),     # historique, n° 186
    ("Mathématiques et informatique", "MATHEMATIQUES"),                          # deux mentions
    ("Finance", "FINANCE"),
])
def test_c4_tete_mention_reste_une_suite(outils6, tete, norme):
    texte = f"Les masters possibles :\n- **{tete}** : 12 places."
    assert norme in {x["norme"] for x in vf.suites_nommees(texte, outils6.lexique_masters)}


def test_c4_levier_sans_garde_categorie(outils6, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "c4_sans_garde_categorie")
    assert "FINANCE" in {x["norme"] for x in vf.suites_nommees(BLOC_FAMILLES, outils6.lexique_masters)}


# ── F3 (b) : chaînage d'énumération, phrases sans citation (point 3) ───────────────────────────────────────────
MIASHS = ("- **Master MIASHS** (maths et info appliquées aux sciences humaines et sociales) [[c-ef143d34]] : chargé/e "
          "d'études économiques [[m-95556f00]], démographe [[m-9409db94]] — la voie sciences sociales et économie.")


def test_f3_enumeration_ne_s_allonge_que_d_un_element_retenu(outils6):
    a = vf.AnalyseC5(MIASHS, outils6.lexique_metiers, outils6.lexique_diplomes)
    assert [d["forme"] for u in a.unites for d in u["diplomes"]] == ["MIASHS"]


def test_f3_enumeration_vraie_reste_lue(outils6):
    """Témoin positif du chaînage : « masters : Actuariat, Finance ou Économie » reste une énumération de trois."""
    a = vf.AnalyseC5("Les masters possibles : Actuariat, Finance ou Économie.", outils6.lexique_metiers,
                     outils6.lexique_diplomes)
    assert [d["forme"] for u in a.unites for d in u["diplomes"]] == ["ACTUARIAT", "FINANCE", "ECONOMIE"]


def test_f3b_ne_lit_pas_une_phrase_qui_cite(outils6, p6):
    """P3 Q1.1 : la phrase cite des enregistrements ; F3 (b) ne la lit plus (contrat 4.2), et le tour ne publie plus
    `garantie_metiers=False` à cause d'elle."""
    etat = _etat(outils6, [("metiers", {"mention": "licence Mathématiques"})])
    faux = MIASHS.replace(" [[c-ef143d34]]", "").replace(" [[m-95556f00]]", "").replace(" [[m-9409db94]]", "") \
        .replace("— la voie sciences sociales et économie.", "et cryptologue.")
    assert not p6._f06(MIASHS, etat)["F3_couple"]
    assert p6._f06(faux, etat)["F3_couple"]        # sans citation, un couple non rendu reste relevé
