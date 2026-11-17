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
    # 974 sur la base de prod c44cb994d85e (972 clés de données + 2 groupes d'étape) ; sur la base relue 77ab04b31eb8
    # (lots 1-2, 11784) : + 269 c- (268 compatibilités de l'annexe des licences info et doubles, 1 par l'alias MIASHS),
    # + 93 m- (liens métier relus), + 131 f- (faits Onisep des métiers de santé, d'info, et des 7 de la licence Droit
    # atteinte par une double validée) ; aucun id de prod changé. B15 (08/10, base construite bdee737287fa) : + 2 f-
    # (niveau et voie d'accès de MET.51, noeud créé par la ligne L8 encore à relire, qu'aucun lien lisible n'atteint :
    # rendu « professeur de collège et de lycée » identique à la prod) ; aucun id de prod changé. Après la relecture de
    # Matteo (11812, base f9caea1b938f) : + 18 (9 f- des faits F11 à F19, 8 e- : 6 licences vers le CAPES NSI, le CAPES
    # vers le M2E, le groupe de licences du CAPES NSI ; 1 m- : le M2E vers MET.51).
    # Lot 4 (08/10, base f33ec6d7e1e8, relue en 11821 et 11824) : + 48 m- (46 liens validés, 2 ajouts du programme
    # national) et + 20 f- (niveau d'accès des 11 métiers créés, voie d'accès de 9 d'entre eux) ; aucun id retiré.
    # B16 (08/10, base 943d7a1d9d2d) : + 3 m- (L1 à L3, 11869) et + 2 f- (niveau et voie d'accès de MET.298, créé) ;
    # aucun id retiré ni changé (comparé à 0174aadc8313).
    # Lot 1 éco-gestion (base 83e045a43393, relue en 13393) : + 333 m-, + 342 c-, + 205 f- ; R1 retirée des BUT (Matteo,
    # 22/10, base 3bf1c42f6f27) : + 37 m-. Aucun id de prod (8f1827b322de) retiré ni changé, mesuré le 22/10 sur 83e045a43393 et 3bf1c42f6f27.
    # Base P2 (7bcdbbe0b031, 29/10, B246) : 6 653, une clé par enregistrement des vues (1 824 m-, 3 465 c-, 1 311 f-, 49 e- + 4 groupes), identique sur
    # la base du 28/10 (80174b854543). La stabilité des ids de prod n'est pas re-mesurée ici (base L3 absente).
    # Vague métiers (17/11, ordre 2026-11-16-2350) : 10 018 = 6 653 + 3 365 f- (885 salaires, 852 textes marché, 931 listes
    # de formations non reliées, niveau des 417 métiers neufs, voie d'accès de 280 d'entre eux). Mesuré sur la base VM
    # 0397e8be8489 contre la référence construite sur git archive de cd12b036 : 0 id retiré, 0 changé.
    # Règle L3 de Matteo 15603 (17/11, base_vm4) : 10 268 = 10 018 + 279 m- (liens licence pro validés) - 29 f- (listes de
    # formations non reliées devenues vides) ; mesuré : 4 647 f-, 3 465 c-, 2 103 m-, 53 e-.
    # Train 1 (catalogue 2026, mesuré le 17/11 contre la base v2t) : 10 247 = 10 268 - 5 m- (liens de 3 diplômes sortis
    # du catalogue, nommés par Claudette 1 sur fix/metiers-comptes-train1) - 16 c- (les 16 compatibilités de la licence
    # « Acoustique et vibrations », dont les 2 fiches, psup:15917 et psup:43227 du Mans, sont sorties du catalogue).
    assert len(ids) == 10247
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


def test_rendu_leger_sans_parenthese_et_limite_une_fois(outils6, monkeypatch):
    # Décision de Matteo 11659 : aucune parenthèse de source dans la prose ; la limite, une phrase après la liste.
    r = _metiers(outils6, metier="data scientist")
    mins = [e for e in r.meta["enregistrements"].values() if e["relation"] == "formation_minimale"]
    texte = ("Les formations minimales de ce métier :\n" + "\n".join(
        f"- master « {e['diplome']['libelle']} » [[{e['id']}]]" for e in mins) + "\n\nBonne chance.")
    rendu, _, met = vf.rendre_citations_v06(texte, {}, {}, {e["id"]: e for e in mins})
    corps = rendu.split("\n\nSources :")[0]
    assert "[[" not in rendu and "(Onisep" not in corps and "(MESR" not in corps
    assert corps.count(vf.PHRASE_LISTE_LIMITEE) == 1
    assert corps.index(vf.PHRASE_LISTE_LIMITEE) < corps.index("Bonne chance.")
    assert rendu.split("\n\nSources :\n")[1] == "- Onisep : fiches métiers citées (export Idéo du 15/09/2026, licence ODbL)"
    assert {m["url"] for m in met} == {e["url"] for e in mins}            # les liens fiche par fiche : la trame
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "rendu_sans_limite")
    assert vf.PHRASE_LISTE_LIMITEE not in vf.rendre_citations_v06(texte, {}, {}, {e["id"]: e for e in mins})[0]


def test_rendu_leger_limite_deja_dite_pas_repetee(outils6):
    e = _enr(outils6, "formation_minimale", "Science des données", metier="data scientist")
    texte = f"Parmi les mentions de ma base (liste limitée), le master Science des données [[{e['id']}]]."
    assert vf.PHRASE_LISTE_LIMITEE not in vf.rendre_citations_v06(texte, {}, {}, {e["id"]: e})[0]


def test_rendu_leger_voie_reliee_seulement_si_physique_chimie_en_jeu(outils6):
    e = _enr(outils6, "acces_par_etape", metier="prof de maths")
    maths = f"Après le CAPES puis le master M2E, tu deviens professeur de maths [[{e['id']}]]."
    pc = f"Après le CAPES puis le master M2E, tu deviens professeur de maths ou de physique-chimie [[{e['id']}]]."
    voie = "Seule la voie des mathématiques est reliée dans mes sources ; celle de la physique-chimie ne l'est pas encore."
    assert voie not in vf.rendre_citations_v06(maths, {}, {}, {e["id"]: e}, "Je veux être prof de maths au lycée")[0]
    assert voie in vf.rendre_citations_v06(pc, {}, {}, {e["id"]: e}, "Je veux être prof de maths au lycée")[0]
    assert voie in vf.rendre_citations_v06(maths, {}, {}, {e["id"]: e}, "Et pour la physique-chimie ?")[0]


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
    assert "(Onisep" not in r["reponse"] and "- Onisep : fiches métiers citées" in r["reponse"]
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


def test_crise_sans_source_onisep(outils6):
    """Banc v2j du 13/10 : le texte de crise nomme « infirmier/ère scolaire », et `_source_onisep` collait « Sources :
    Onisep » sous les 22 crises (déjà en v2i, recette du 12/10). Un court-circuit rend son texte figé à l'octet."""
    from src.rag.scope_classifier import URGENT_RESPONSE
    from src.v2 import routeur as rt
    from src.v2.pipeline import EtatConversation, Pipeline
    modele = _Modele([])
    p = Pipeline(modele, outils=outils6, classifieur=rt.RouteurV2j(client=None), connaissance=True, conversation=True,
                 fil=True, metiers=True, sources_par_lien=True, echeance_s=None, prompt="v5")
    r = p.repondre("je pense au suicide", EtatConversation())
    assert r["trace"]["court_circuit"] and r["reponse"] == URGENT_RESPONSE
    assert not r["trace"].get("source_onisep_ajoutee")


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


def test_f3_cite_en_trace_seule(outils6):
    # Règle 4.1 : F3 (a) mesuré 0/5 sur les sorties v2i du 06/10 ; il est tracé, il ne réécrit pas.
    from src.v2.pipeline import EtatConversation
    maths = _enr(outils6, "formation_minimale", "Mathématiques", metier="data scientist")
    texte = f"Le master Science des données y prépare [[{maths['id']}]]."
    p, modele = _pipeline(outils6, [_msg(appels=[("metiers", {"metier": "data scientist"})]), _msg(texte)])
    r = p.repondre("Data scientist ?", EtatConversation())
    assert len(modele.recus) == 2 and r["trace"]["verifications"][0]["F3_cite"]
    assert "F3_cite" in vf.F06_TRACE and "F3_cite" not in vf.F06_REECRIT
