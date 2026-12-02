"""Lot rendu propre (ordre 2026-10-12-1535, décisions D1 b, D2, D3 a, D4 de Matteo 12154) : R1 à R4, chacun sur ses
tours RÉELS des archives (`docs/couverture/rendu/CONCEPTION-lot-rendu.md`, section 2.2), rouge sous son levier
(`ORIENTIA_SABOTAGE_V2`, règle 9), vert sans.

Partie 1, sans base : les textes d'avant rendu archivés (`reponse_brute`) passent par la fonction corrigée ; le levier
doit rendre le défaut tel que l'archive l'a affiché. Partie 2, avec la base (sautée sans elle, `METIERS_BASE`) : la
chaîne servie entière (`Pipeline._fin`) sur un tour réel rejoué. La portée sur toutes les archives (40 tours changés,
aucun autre) est mesurée par `docs/couverture/rendu/mesures/compare_rejeu.py`, pas ici.
"""
from __future__ import annotations

import re

import importlib.util
import json
import os
import sqlite3
from pathlib import Path

import pytest

from src.v2 import designation as des
from src.v2 import verificateur as vf
from src.v2.outils import Resultat
from src.v2 import phrases as ph
from src.v2.pipeline import EtatConversation

RACINE = Path(__file__).resolve().parents[1]
DEMO = RACINE / "results/demo"


def _tour(fichier: str, conv: str, rang: int = 1) -> dict:
    d = json.loads((DEMO / fichier).read_text(encoding="utf-8"))
    return next(c for c in d["conversations"] if c["id"] == conv)["tours"][rang - 1]


def _noms(texte: str) -> dict:
    return {i: f"«{i}»" for i in des.ecrits(texte)}


@pytest.fixture(autouse=True)
def _sans_levier(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)


# ── R1 : marqueur en position de nom (B28, B40, B51) ───────────────────────────────────────────────────────────────
TROUS = [  # (archive, conversation, ce que l'élève a lu, l'identifiant qui tenait la place du nom)
    ("2026-10-08-b16-b17-rebanc/reponses_rebanc_b16b17_v2i_passe3.json", "M2", "Cannes ( et).", "psup:36480"),
    ("2026-10-08-b16-b17-rebanc/reponses_rebanc_b16b17_v2i_passe1.json", "M5", ": (5 places) et (5 places)",
     "psup_app:19851"),
    ("2026-10-09-prepas-eclaireur/reponses_eclaireur_prepas_v2i.json", "P2", "du Parc, c'est.", "psup:8182"),
    ("2026-10-09-prepas-eclaireur/reponses_rebanc_prepas_v2i_passe3.json", "P10", "est ici :.", "psup:8182"),
    ("2026-10-10-pass-las-eclaireur/reponses_rebanc_pass_las_v2i_passe3.json", "S1", "détaillés : (40 places",
     "psup:28355"),
]


@pytest.mark.parametrize("fichier, conv, troue, id_", TROUS)
def test_r1_le_nom_remplace_le_marqueur(fichier, conv, troue, id_):
    t = _tour(fichier, conv)
    assert troue in t["reponse_rendue"]                                  # le défaut tel que l'élève l'a lu
    rendu = des.retirer(t["reponse_brute"], _noms(t["reponse_brute"]))
    assert troue not in rendu and f"«{id_}»" in rendu and not des.MARQUEUR.search(rendu)


@pytest.mark.parametrize("fichier, conv, troue, id_", TROUS)
def test_r1_levier_nom_efface_rend_le_trou(monkeypatch, fichier, conv, troue, id_):
    t = _tour(fichier, conv)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "nom_efface")
    assert troue in des.retirer(t["reponse_brute"], _noms(t["reponse_brute"]))


@pytest.mark.parametrize("brut, net", [
    ("Le BUT de Rodez [[psup:101]] est sélectif.", "Le BUT de Rodez est sélectif."),   # après un nom : retiré
    ("- [[psup:101]] Lycée Voillaume, Aulnay", "- Lycée Voillaume, Aulnay"),            # un nom suit : retiré
    ("Rodez ([[psup:101]] et [[psup:102]]).", "Rodez (A et B)."),
    ("Versailles [[psup:101]] et [[psup:102]]).", "Versailles A et B)."),                 # coordination
    ("au nombre de 2 : [[psup:101]] [[psup:102]], avec", "au nombre de 2 : A et B, avec"),
    ("c'est [[psup:101]] [[psup:999]].", "c'est A."),                                  # 999 non désigné : sans nom
    ("c'est [[psup:999]].", "c'est."),                                                 # aucun nom : comme avant
])
def test_r1_position_de_nom(brut, net):
    assert des.retirer(brut, {"psup:101": "A", "psup:102": "B"}) == net


def test_r1_sans_noms_comportement_inchange():
    assert des.retirer("c'est [[psup:101]].") == "c'est."


def test_d1b_nom_de_carte():
    assert des.nom_carte({"intitule": "Licence - Parcours d'Accès Spécifique Santé (PASS)",
                          "specialite": "option Droit", "espace": "psup"}) == \
        "Licence - Parcours d'Accès Spécifique Santé (PASS) (option Droit)"
    bts = "BTS - Production - Cybersécurité, Informatique et réseaux, ELectronique - Option A : Informatique et réseaux"
    assert des.nom_carte({"intitule": bts + " - en apprentissage", "espace": "psup",
                          "specialite": "spécialité Cybersécurité, Informatique et réseaux, ELectronique - Option A : "
                                        "Informatique et réseaux"}) == bts + " - en apprentissage"
    assert des.nom_carte({"intitule": "MASTER MIAGE", "specialite": None, "espace": "mm"}) == "Master miage"


def test_d1b_meme_nom_que_la_carte_du_front():
    from src.api.forme import nom_affiche
    for f in ({"intitule": "BUT - Informatique -", "espace": "psup"}, {"intitule": "MASTER MIAGE", "espace": "mm"},
              {"intitule": "METHODES INFORMATIQUES - Données", "espace": "mm"}):
        assert des.nom_carte({**f, "specialite": None}) == nom_affiche(f)


# ── R2 : séparateurs entre marqueurs (B52) ──────────────────────────────────────────────────────────────────────────
SEPARATEURS = [
    ("2026-10-10-pass-las-eclaireur/reponses_rebanc_pass_las_v2i_passe1.json", "S9", "redouble pas,,."),
    ("2026-10-10-pass-las-eclaireur/reponses_rebanc_pass_las_v2i_passe1.json", "S12", "candidater,."),
]


@pytest.mark.parametrize("fichier, conv, troue", SEPARATEURS)
def test_r2_citations_separees_un_seul_groupe(monkeypatch, fichier, conv, troue):
    t = _tour(fichier, conv)
    assert troue in t["reponse_rendue"]
    assert troue not in vf.rendre_citations_v06(t["reponse_brute"], {}, {}, {})[0]
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "separateurs_laisses")
    assert troue in vf.rendre_citations_v06(t["reponse_brute"], {}, {}, {})[0]


def test_r2_designations_separees(monkeypatch):
    assert des.retirer("Le BUT de Rodez [[psup:101]], [[psup:102]].") == "Le BUT de Rodez."
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "separateurs_laisses")
    assert des.retirer("Le BUT de Rodez [[psup:101]], [[psup:102]].") == "Le BUT de Rodez,."


def test_r2_une_virgule_sans_marqueur_apres_reste():
    assert des.retirer("Le BUT [[psup:101]], à Rodez.") == "Le BUT, à Rodez."
    assert vf.rendre_citations_v06("Vrai [[s-1]], puis faux.", {}, {}, {})[0] == "Vrai, puis faux."


# ── R3 : sources fusionnées (B20) ───────────────────────────────────────────────────────────────────────────────────
def _entrees(texte: str) -> list[str]:
    return [lg for lg in texte.split("\n") if lg.startswith("- ")]


def test_r3_fusion_sur_le_tour_reel():
    t = _tour("2026-10-08-b26-b30-eclaireur/reponses_rebanc_b26_v2i_passe1.json", "M3", 2)
    rendu = t["reponse_rendue"]
    assert rendu.count("\nSources :") == 2                               # le défaut archivé
    fusion = vf.fusionner_sources(rendu)
    assert fusion.count("Sources :") == 1 and fusion.rstrip().split("\n")[-1].startswith("- ")
    assert set(_entrees(fusion)) == set(_entrees(rendu))                 # aucune entrée perdue
    assert any("InserJeunes" in x for x in _entrees(fusion))             # la ligne que seul le modèle portait


@pytest.mark.parametrize("texte, attendu", [
    ("A.\n\nSources :\n- x\n- y\n\nSources :\n- y\n- z", "A.\n\nSources :\n- x\n- y\n- z"),
    ("A.\n\nSources : x ; y.\n\nSources :\n- y\n- z", "A.\n\nSources :\n- x\n- y\n- z"),
    ("A.\n\nSources :\n- x", "A.\n\nSources :\n- x"),                     # un seul bloc : inchangé
    ("A.\n\nSources : x ; y.", "A.\n\nSources : x ; y."),
])
def test_r3_fusion(texte, attendu):
    assert vf.fusionner_sources(texte) == attendu


# ── R4 : étiquette d'étape (B57) ────────────────────────────────────────────────────────────────────────────────────
# Textes de fin réécrits par B810 (src/v2/phrases.py) ; la règle de B57 et son levier sont inchangés.
def _fin_etape(nom, args, meta):
    return ph.etape(nom, args, Resultat(texte="chaîne", meta=meta), ph.Affichage()).fin


@pytest.mark.parametrize("nom, args, meta, sans, avec", [
    ("metiers", {"metier": "kinésithérapeute"}, {"nb": 0, "sante": ["metier"], "enregistrements": {"e": {}}},
     "Rien de sûr sur ce métier dans mes sources, je te le dirai", "J'ai trouvé la voie d'accès à ce métier"),
    ("suites", {"mention": "CUPGE"}, {"nb": 0, "prepa": "CUPGE", "enregistrements": {"e": {}}},
     "Rien d'officiel sur la suite, je te le dirai", "J'ai trouvé la suite prévue par l'établissement"),
])
def test_r4_etiquette_dit_ce_qui_est_servi(monkeypatch, nom, args, meta, sans, avec):
    assert _fin_etape(nom, args, meta) == avec
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "etiquette_compte")
    assert _fin_etape(nom, args, meta) == sans


def test_r4_zero_sans_contenu_reste_zero():
    assert _fin_etape("metiers", {"metier": "x"}, {"nb": 0, "sante": ["x"], "enregistrements": {}}) \
        == "Rien de sûr sur ce métier dans mes sources, je te le dirai"
    assert _fin_etape("suites", {"mention": "x"}, {"nb": 0}) == "Rien d'officiel sur la suite, je te le dirai"


# ── R1 dans le pipeline : texte affiché et historique ──────────────────────────────────────────────────────────────
def test_r1_pipeline_texte_et_historique(monkeypatch):
    from tests.test_forme_pipeline import CHERCHER, OutilsDeux, _pipeline
    from tests.test_v2 import _msg

    class Outils(OutilsDeux):
        par_id = {"psup:101": {"intitule": "BUT - Informatique", "specialite": None, "espace": "psup"}, "psup:102": {}}

    def tour():
        p, _ = _pipeline([_msg(appels=CHERCHER), _msg("À Rodez, c'est [[psup:101]].")], outils=Outils())
        etat = EtatConversation()
        return p.repondre("Quels BUT ?", etat)["reponse"], etat.historique[-1]["content"]
    assert tour() == ("À Rodez, c'est BUT - Informatique.",) * 2
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "nom_efface")
    assert tour() == ("À Rodez, c'est.",) * 2


# ── Partie 2 : la chaîne servie sur des tours réels rejoués (base de prod) ─────────────────────────────────────────
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))


def _base_insertion() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT count(*) FROM formation WHERE id = 'psup:8182'").fetchone()[0] > 0


AVEC_BASE = pytest.mark.skipif(not _base_insertion(), reason="base de prod absente (METIERS_BASE)")


@pytest.fixture(scope="module")
def rejeu():
    if not _base_insertion():
        pytest.skip("base absente")
    os.environ.setdefault("METIERS_BASE", str(BASE))
    spec = importlib.util.spec_from_file_location("rejeu_0710", RACINE / "docs/metiers/mesures/rejeu_banc_0710.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.Rejeu()


def _fin(rejeu, fichier: str, conv: str, rang: int) -> str:
    import time
    d = json.loads((DEMO / fichier).read_text(encoding="utf-8"))
    tours = next(c for c in d["conversations"] if c["id"] == conv)["tours"]
    etat = EtatConversation()
    for t in tours[:rang]:
        etat.messages_eleve.append(t["question"])
        for o in t["outils"]:
            if o.get("execute", True):
                rejeu.executer(o, etat)
    t = tours[rang - 1]
    trace = {"outils": t["outils"], "latence_s": {}, "brouillons": t["brouillons"]}
    return rejeu.p._fin(t["question"], t["reponse_brute"], etat, trace, time.time())["reponse"]


@AVEC_BASE
@pytest.mark.parametrize("fichier, conv, rang, troue, levier", [
    ("2026-10-08-b16-b17-rebanc/reponses_rebanc_b16b17_v2i_passe3.json", "M2", 1, "Cannes ( et).", "nom_efface"),
    ("2026-10-09-prepas-eclaireur/reponses_eclaireur_prepas_v2i.json", "P2", 1, "du Parc, c'est.", "nom_efface"),
    ("2026-10-10-pass-las-eclaireur/reponses_rebanc_pass_las_v2i_passe1.json", "S9", 1, "redouble pas,,.",
     "separateurs_laisses"),
])
def test_chaine_servie_tour_reel(rejeu, monkeypatch, fichier, conv, rang, troue, levier):
    assert troue not in _fin(rejeu, fichier, conv, rang)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", levier)
    assert troue in _fin(rejeu, fichier, conv, rang)


@AVEC_BASE
@pytest.mark.parametrize("fichier, conv, rang, levier, compte", [
    ("2026-10-08-b26-b30-eclaireur/reponses_rebanc_b26_v2i_passe1.json", "M3", 2, "sources_doublees",
     lambda t: t.count("\nSources :")),
    ("2026-10-08-couverture-lot4-rebanc/reponses_rebanc_v2i_passe1.json", "N4", 2, "limite_redite",
     lambda t: len(re.findall(r"se limite aux formations de (?:ma base|mes sources)", t.lower()))),
])
def test_chaine_servie_sources_et_limite(rejeu, monkeypatch, fichier, conv, rang, levier, compte):
    assert compte(_fin(rejeu, fichier, conv, rang)) == 1
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", levier)
    assert compte(_fin(rejeu, fichier, conv, rang)) == 2
