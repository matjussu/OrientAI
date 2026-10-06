"""Contrat Métiers v0.6 (docs/metiers/CONTRAT-metiers-v06.md), prototype v2i : enregistrements cités [[id]], rendu par
le code, montants adossés par construction, C1 étendu, source Onisep de la liste. Chaque garantie a son levier
(`ORIENTIA_SABOTAGE_V2`), vu rougir ici. Base de la prod (`c44cb994d85e`), sinon les tests sautent (non joués)."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from types import SimpleNamespace

import pytest

from src.v2 import metiers as mt
from src.v2 import verificateur as vf
from tests.test_metiers_v05 import BASE, pytestmark  # noqa: F401  (saut partagé)

RACINE = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def outils6():
    from src.v2.outils import Outils
    o = Outils(chemin_base=str(BASE), conversation=True, fil=True)
    o.activer_metiers(v06=True)
    return o


@pytest.fixture()
def con():
    c = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    yield c
    c.close()


def _metiers(outils, **kw):
    from src.v2.pipeline import EtatConversation
    r = outils.executer("metiers", kw, EtatConversation())
    assert not r.erreur, r.texte
    return r


# ── Identifiants (contrat 2.1) ────────────────────────────────────────────────────────────────────────────────
def test_identifiants_distincts_et_stables(con):
    ids = mt.cles_enregistrements(con)
    assert len(ids) == 974                     # 972 clés de données + 2 groupes d'étape (licences, masters)
    assert mt.ident("m", "dn:master:ACTUARIAT|met:MET.x|accessible_avec") == mt.ident(
        "m", "dn:master:ACTUARIAT|met:MET.x|accessible_avec")


def test_collision_refuse_le_demarrage(monkeypatch):
    from src.v2.outils import Outils
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "metiers_ids_collision")
    with pytest.raises(ValueError, match="identifiant"):
        Outils(chemin_base=str(BASE), conversation=True, fil=True).activer_metiers(v06=True)


def test_pages_derivees_de_la_source():
    import importlib.util
    spec = importlib.util.spec_from_file_location("pages_v06", RACINE / "docs/metiers/mesures/pages_v06.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert m.deriver() == json.loads((RACINE / "src/v2/metiers_pages.json").read_text(encoding="utf-8"))


def test_organismes_couvrent_exactement_les_sources_des_vues(con):
    lues = {r[0] for v in ("metier_lu", "etape_lue", "fait_metier_lu") for r in con.execute(
        f"SELECT DISTINCT source_id FROM {v}")} | {r[0] for r in con.execute(
            "SELECT DISTINCT source_id FROM lien_lu WHERE nature = 'compatible_reglementaire'")}
    assert set(mt.ORGANISMES) == lues


def test_chaque_identifiant_du_texte_est_un_enregistrement(outils6):
    for kw in ({"metier": "data scientist"}, {"metier": "prof de maths"}, {"mention": "licence Mathématiques"},
               {"metier": "enseignant-chercheur"}):
        r = _metiers(outils6, **kw)
        cites = set(vf.CITATION.findall(r.texte))
        assert cites and cites == set(r.meta["enregistrements"]), kw


# ── Rendu (contrat 3.2) ──────────────────────────────────────────────────────────────────────────────────────
def _enr(outils6, relation, diplome=None, **kw):
    r = _metiers(outils6, **kw)
    return next(e for e in r.meta["enregistrements"].values() if e["relation"] == relation and (
        relation != "acces_par_etape" or e["voie_reliee"]) and (diplome is None or e["diplome"]["libelle"] == diplome))


def test_rendu_ecrit_la_limite_de_liste(outils6, monkeypatch):
    e = _enr(outils6, "formation_minimale", metier="data scientist")
    texte = f"Le master Science des données est une formation minimale pour ce métier [[{e['id']}]]."
    rendu, _, met = vf.rendre_citations_v06(texte, {}, {}, {e["id"]: e})
    assert "(Onisep, formation minimale requise ; la fiche cite aussi d'autres formations)" in rendu
    assert "[[" not in rendu and "\n\nSources :\n- Onisep : fiche métier « data scientist" in rendu
    assert met[0]["url"].endswith("MET.512") and met[0]["url"] in rendu
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "rendu_sans_limite")
    rendu, _, _ = vf.rendre_citations_v06(texte, {}, {}, {e["id"]: e})
    assert "d'autres formations" not in rendu


def test_rendu_ecrit_la_voie_reliee(outils6, monkeypatch):
    e = _enr(outils6, "acces_par_etape", metier="prof de maths")
    texte = f"Après le CAPES et le master M2E, tu deviens professeur [[{e['id']}]]."
    rendu, _, _ = vf.rendre_citations_v06(texte, {}, {}, {e["id"]: e})
    assert ("(Ministère de l'Éducation nationale ; seule la voie des mathématiques est reliée, pas celle de la "
            "physique-chimie)") in rendu
    assert "devenirenseignant.gouv.fr/le-master-m2e" in rendu
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "rendu_sans_limite")
    assert "seule la voie" not in vf.rendre_citations_v06(texte, {}, {}, {e["id"]: e})[0]


def test_rendu_ote_un_identifiant_inconnu():
    rendu, proc, met = vf.rendre_citations_v06("Un fait [[m-00000000]].", {}, {}, {})
    assert rendu == "Un fait." and not proc and not met


# ── Montants (contrat 2.2, F5) ───────────────────────────────────────────────────────────────────────────────
def test_montants_du_m2e_adosses(outils6, monkeypatch):
    phrase = "En M1, la rémunération est d'environ 1 400 € nets par mois, puis 1 800 € en M2."
    r = _metiers(outils6, metier="prof de maths")
    assert {v["valeur"] for v in r.valeurs} == {1400.0, 1800.0}
    assert not vf.verifier(phrase, r.valeurs)["non_adosses"]
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "metiers_sans_valeurs")
    r = _metiers(outils6, metier="prof de maths")
    assert len(vf.verifier(phrase, r.valeurs)["non_adosses"]) == 2


# ── Pipeline v2i, tour complet hors ligne ────────────────────────────────────────────────────────────────────
def _msg(texte="", appels=()):
    calls = [SimpleNamespace(id=f"c{i}", function=SimpleNamespace(name=n, arguments=json.dumps(a)))
             for i, (n, a) in enumerate(appels)]
    return SimpleNamespace(model="zai-glm-5-3", choices=[SimpleNamespace(
        message=SimpleNamespace(content=texte, tool_calls=calls or None), finish_reason="stop")])


class _Modele:
    def __init__(self, reponses):
        self.reponses, self.recus = list(reponses), []
        self.chat = self

    def complete(self, **kw):
        self.recus.append(kw)
        return self.reponses.pop(0)


class _Filtre:
    def classify(self, message, history=None):
        return SimpleNamespace(label="in_scope", via="faux", reason="test", pre_written_response=None)


def _pipeline(outils6, reponses):
    from src.v2.pipeline import Pipeline
    modele = _Modele(reponses)
    return Pipeline(modele, outils=outils6, classifieur=_Filtre(), connaissance=True, conversation=True, fil=True,
                    metiers=True, sources_par_lien=True, echeance_s=None, prompt="v5"), modele


def test_pipeline_v2i_cite_rend_et_retire_l_invente(outils6):
    from src.api import forme
    from src.v2.pipeline import EtatConversation
    e = _enr(outils6, "formation_minimale", "Science des données", metier="data scientist")
    bon = f"Le master Science des données fait partie des formations minimales de ce métier [[{e['id']}]]."
    faux = bon + " Un master Cybersécurité y mène aussi [[m-00000000]]."
    p, modele = _pipeline(outils6, [_msg(appels=[("metiers", {"metier": "data scientist"})]), _msg(faux), _msg(faux)])
    r = p.repondre("Data scientist, c'est possible ?", EtatConversation())
    consigne = modele.recus[2]["messages"][-1]["content"]
    assert "Ces références ne viennent d'aucun résultat d'outil" in consigne and "[[m-00000000]]" in consigne
    assert "Cybersécurité" not in r["reponse"] and "[[" not in r["reponse"]
    assert "(Onisep, formation minimale requise ; la fiche cite aussi d'autres formations)" in r["reponse"]
    assert r["trace"]["garantie_citations"] and r["trace"]["garantie_metiers"]
    assert "Métiers" in modele.recus[0]["messages"][0]["content"]             # prompt v5 envoyé
    desc = next(t["function"]["description"] for t in modele.recus[0]["tools"] if t["function"]["name"] == "metiers")
    assert desc.startswith("Conditions d'accès aux métiers")
    front = forme.sources(r, None, outils6.corpus.sources)
    assert any(s.get("provenance", "").endswith("MET.512") and s["nom"] == "Onisep" for s in front)


def test_pipeline_v2i_source_onisep_ajoutee_sans_citation(outils6, monkeypatch):
    from src.v2.pipeline import EtatConversation
    texte = "Le métier de data scientist demande un bac + 5."
    p, _ = _pipeline(outils6, [_msg(appels=[("metiers", {"metier": "data scientist"})]), _msg(texte)])
    r = p.repondre("Data scientist ?", EtatConversation())
    assert r["trace"].get("source_onisep_ajoutee") and "\n\nSources :\n- Onisep : " in r["reponse"]
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "source_onisep_absente")
    p, _ = _pipeline(outils6, [_msg(appels=[("metiers", {"metier": "data scientist"})]), _msg(texte)])
    assert "Sources :" not in p.repondre("Data scientist ?", EtatConversation())["reponse"]


def test_v2h_garde_son_catalogue(outils6):
    from src.v2.outils import catalogue
    d5 = next(t for t in catalogue(True, True, True, True) if t["function"]["name"] == "metiers")
    d6 = next(t for t in catalogue(True, True, True, True, True) if t["function"]["name"] == "metiers")
    assert d5["function"]["description"].startswith("Métiers accessibles avec un diplôme, selon l'Onisep")
    p5, p6 = d5["function"]["parameters"], d6["function"]["parameters"]
    assert (p5["properties"], p5.get("required"), p5["title"]) == (p6["properties"], p6.get("required"), p6["title"])
    assert d6["function"]["description"].startswith("Conditions d'accès aux métiers")


def test_f3_diplome_cite_sous_le_mauvais_identifiant(outils6):
    from tests.test_metiers_v05 import jouer
    etat, _ = jouer(outils6, [("metiers", {"metier": "data scientist"})])
    maths = _enr(outils6, "formation_minimale", "Mathématiques", metier="data scientist")
    sdd = _enr(outils6, "formation_minimale", "Science des données", metier="data scientist")

    def releves(phrase):
        a = vf.AnalyseC5(phrase, outils6.lexique_metiers, outils6.lexique_diplomes)
        return vf.couples_cites_v06(a, etat.metiers_enregistrements)
    assert releves(f"Le master Science des données y prépare [[{maths['id']}]].")
    assert not releves(f"Le master Science des données y prépare [[{sdd['id']}]].")
    assert not releves(f"Les masters Science des données et Mathématiques y préparent [[{sdd['id']}]] [[{maths['id']}]].")


def test_f3_diplome_ecrit_dans_le_texte_cite(outils6):
    # Prototype du 06/10, Q5 1er brouillon : relevé à tort ; la voie d'accès de la fiche Onisep nomme ces masters.
    from tests.test_metiers_v05 import jouer
    etat, _ = jouer(outils6, [("metiers", {"metier": "data scientist"})])
    voie = next(e for e in etat.metiers_enregistrements.values() if e["relation"] == "voie_acces")
    a = vf.AnalyseC5(f"La fiche cite le master Mathématiques et applications comme voie d'accès [[{voie['id']}]].",
                     outils6.lexique_metiers, outils6.lexique_diplomes)
    assert not vf.couples_cites_v06(a, etat.metiers_enregistrements)
    a = vf.AnalyseC5(f"La fiche cite le master Actuariat comme voie d'accès [[{voie['id']}]].",
                     outils6.lexique_metiers, outils6.lexique_diplomes)
    assert vf.couples_cites_v06(a, etat.metiers_enregistrements)       # Actuariat n'est pas dans ce texte


def test_front_sans_entree_orpheline_pour_un_montant_metier(outils6):
    from src.api import forme
    from src.v2.pipeline import EtatConversation
    e = _enr(outils6, "remuneration", metier="prof de maths")
    texte = f"En M1, la rémunération est d'environ 1 400 € nets par mois [[{e['id']}]]."
    p, _ = _pipeline(outils6, [_msg(appels=[("metiers", {"metier": "prof de maths"})]), _msg(texte)])
    r = p.repondre("Prof de maths ?", EtatConversation())
    front = forme.sources(r, None, outils6.corpus.sources)
    assert front and all(s.get("provenance") for s in front)
