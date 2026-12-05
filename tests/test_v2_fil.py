"""Cerveau v2, fil des maths, marche F2 (version v2g ; ordre 2026-10-04-1548, choix A de Matteo du 04/10) : filtre
`domaines`, outil `suites`, contrôle C4 du vérificateur (une suite nommée doit sortir d'un résultat d'outil).

La v2f (la prod) doit rester identique à l'octet : catalogue figé contre celui de main, outils et trace sans rien de
neuf. Chaque garantie a son témoin qui rougit (règle 9). Les tests qui lisent la base sautent sans la base F1 (hors
git) ; aucun n'appelle d'API.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sqlite3
from pathlib import Path
from types import SimpleNamespace

import pytest

from src.v2 import outils as o
from src.v2 import verificateur as vf
from src.v2.pipeline import EtatConversation, Pipeline

RACINE = Path(__file__).resolve().parents[1]
BASE = RACINE / "data/processed/base_etape_c.sqlite"
DEMO = RACINE / "results/demo/2026-10-03/reponses.json"


def _base_f1() -> bool:
    if not BASE.exists():
        return False
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        return con.execute("SELECT 1 FROM sqlite_master WHERE name = 'lien_lu'").fetchone() is not None


SANS_BASE = pytest.mark.skipif(not _base_f1(), reason="base F1 (vues lien_lu et rangement_lu) absente")


@pytest.fixture(scope="module")
def fil():
    return o.Outils(fil=True)


def _sha(cat: list[dict]) -> str:
    return hashlib.sha256(json.dumps(cat, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]


# ── La v2f ne bouge pas ────────────────────────────────────────────────────────────────────
def test_catalogue_v2f_inchange():
    # Empreintes mesurées le 04/10 sur main 2fc5f275 (git archive dans une copie jetable) : la prod sert (True, True).
    assert _sha(o.catalogue()) == "b7e027a39069"
    assert _sha(o.catalogue(True)) == "53a764bb976d"
    assert _sha(o.catalogue(True, True)) == "c07ac356c252"


def test_catalogue_v2g_ajoute_suites_et_domaines():
    noms = [t["function"]["name"] for t in o.catalogue(True, True, True)]
    assert noms == [t["function"]["name"] for t in o.catalogue(True, True)] + ["suites"]
    params = {t["function"]["name"]: t["function"]["parameters"] for t in o.catalogue(True, True, True)}
    assert "domaines" in params["chercher_formations"]["properties"] and "domaines" in params["chercher_masters"]["properties"]


@SANS_BASE
def test_cles_de_domaines_egales_a_la_vue():
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        cles = {r[0] for r in con.execute("SELECT DISTINCT cle FROM rangement_lu WHERE role = 'principal'")}
    # Train P1 (B180) : 17 clés sur la base L3 (12 sur la v2p), lues dans perimetre.json.
    assert set(o.DomaineCle.__args__) == cles and len(cles) == 17


@SANS_BASE
def test_ouverture_refuse_un_domaine_absent_de_domainecle(monkeypatch):
    """B180 : un domaine principal de la base que le modèle ne peut pas demander serait invisible au filtre ; l'ouverture
    le refuse. Falsification : le levier `domaines_figes` retire le contrôle, et la même ouverture passe."""
    from typing import Literal
    monkeypatch.setattr(o, "DomaineCle", Literal[tuple(sorted(set(o.DomaineCle.__args__) - {"securite"}))])
    with pytest.raises(ValueError, match="securite"):
        o.Outils(fil=True)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "domaines_figes")
    o.Outils(fil=True)


@SANS_BASE
def test_outils_v2f_refusent_suites_et_domaines():
    v2f = o.Outils()
    assert v2f.executer("suites", {"mention": "Mathématiques"}).erreur == "outil_inconnu"
    assert v2f.executer("chercher_formations", {"domaines": ["maths"]}).erreur == "parametres_invalides"
    assert "Par type" not in v2f.executer("chercher_formations", {"types": ["licence"], "limite": 2}).texte


# ── Filtre domaines ────────────────────────────────────────────────────────────────────────
@SANS_BASE
def test_domaines_filtre_le_principal_et_decompte_par_type(fil):
    r = fil.executer("chercher_formations", {"domaines": ["maths"], "limite": 5})
    assert r.erreur is None and r.meta["nb_resultats"] == sum(r.meta["par_type"].values())
    # Base L3 (train P1, mesuré le 27/10) : 182 licences (165 sur la v2p, que le code v2r redonne sur la base v2p), 165
    # CPGE ; masters 313 (180).
    # Base P2 (7bcdbbe0b031, 29/10, B246) : 199 licences, autant qu'en SQL (rangement principal maths), dont 14 Sciences et technologies (second principal
    # maths, 13655) ; les 3 autres de plus que L3 ne sont pas décomposées (à vérifier). CPGE et masters inchangés.
    # Train 1 (catalogue 2026, rangement principal maths, mesuré le 17/11 contre la base v2t) : licences 199 -> 183 (28
    # sorties, 12 neuves) ; CPGE 165 -> 166 (1 neuve).
    assert r.meta["par_type"]["licence"] == 183 and r.meta["par_type"]["cpge"] == 166 and "las" not in r.meta["par_type"]
    assert "Par type : " in r.texte
    m = fil.executer("chercher_masters", {"domaines": ["maths"], "limite": 5})
    assert m.meta["par_type"] == {"master": 313}
    assert fil.executer("chercher_formations", {"domaines": ["math"]}).erreur == "parametres_invalides"


# ── Outil suites ───────────────────────────────────────────────────────────────────────────
@SANS_BASE
def test_suites_d_une_mention(fil):
    r = fil.executer("suites", {"mention": "Mathématiques"})
    assert r.erreur is None and r.meta["nb"] == 25
    assert "Actuariat" in r.meta["mentions_master"] and "Droit public" not in r.meta["mentions_master"]
    assert o.LIBELLE_SUITE.format(licence="[mention de licence]", master="[mention de master]") in r.texte
    # Compte sur toutes les fiches MonMaster, pas seulement les 180 reliées au fil (défaut vu au premier essai).
    assert "- Informatique : 220 masters de cette mention dans ma base" in r.texte


@SANS_BASE
def test_suites_d_une_fiche_suit_ses_mentions_rendues(fil):
    double = fil.executer("suites", {"id": "psup:22026"})    # double licence Informatique / Mathématiques
    assert double.meta["licences"] == ["Informatique", "Mathématiques"]
    retiree = fil.executer("suites", {"id": "psup:28849"})   # secondes mentions rejetées (Matteo 11360)
    assert retiree.meta["licences"] == ["Economie, mathématiques"]
    hors = fil.executer("suites", {"id": next(i for i in fil.par_id if i.startswith("mm:"))})
    assert hors.meta["nb"] == 0 and "aucune suite connue dans ma base" in hors.texte
    # Couverture, lot 1 (revérification du 07/10 soir) : « seules les licences rangées en maths » était devenu faux.
    # Relecture de la prod (M11, 17/11) : la phrase figée de périmètre était périmée ; un master dit ce qu'il est.
    assert "C'est un master" in hors.texte and "seules les licences rangées" not in hors.texte


@SANS_BASE
def test_suites_refuse_l_ambigu(fil):
    assert fil.executer("suites", {}).erreur == "filtre_invalide"
    assert fil.executer("suites", {"mention": "Mathématiques", "id": "psup:22026"}).erreur == "filtre_invalide"
    r = fil.executer("suites", {"mention": "maths"})
    assert r.erreur == "filtre_invalide" and "Mathématiques" in r.texte


@SANS_BASE
def test_v2g_refuse_une_base_sans_le_fil(tmp_path):
    copie = tmp_path / "base.sqlite"
    shutil.copyfile(BASE, copie)
    with sqlite3.connect(copie) as con:
        con.execute("DROP VIEW lien_lu")
    assert o.Outils(copie).fil is False
    with pytest.raises(ValueError, match="lien_lu"):
        o.Outils(copie, fil=True)


# ── C4 : suites nommées ────────────────────────────────────────────────────────────────────
def _reponse_demo(q: str) -> str:
    conv = next(c for c in json.loads(DEMO.read_text(encoding="utf-8"))["conversations"] if c["id"] == q)
    return next(e for e in conv["tours"][0]["evenements"] if e.get("type") == "token")["content"]


@SANS_BASE
def test_c4_temoin_reel_q3(fil):
    # Q3 du banc démo du 03/10, réponse de la prod : des secteurs MonMaster (lister_valeurs) donnés comme suites.
    q3 = _reponse_demo("Q3")
    fautes = vf.suites_non_adossees(q3, fil.lexique_masters, set())
    assert {x["norme"] for x in fautes} >= {"MATHEMATIQUES", "INFORMATIQUE"}
    # Avec les suites officielles de la licence Mathématiques rendues, seules restent celles qui n'en sont pas.
    rendues = set(fil.executer("suites", {"mention": "Mathématiques"}).meta["mentions_master"])
    restent = {x["norme"] for x in vf.suites_non_adossees(q3, fil.lexique_masters, rendues)}
    assert "MATHEMATIQUES" not in restent and "INFORMATIQUE" not in restent and restent


@SANS_BASE
def test_c4_ne_marque_pas_les_reponses_sans_suite(fil):
    # Mesure avant code : sur le banc démo, rien hors Q3 et Q8 (Q8 = masters rendus par chercher_masters).
    for q in ("Q1", "Q2", "Q4", "Q5", "Q6", "Q7", "Q9"):
        assert vf.suites_nommees(_reponse_demo(q), fil.lexique_masters) == [], q


@SANS_BASE
def test_sabotage_suite_laisse_passer_fait_rougir(fil, monkeypatch):
    q3 = _reponse_demo("Q3")
    assert vf.suites_non_adossees(q3, fil.lexique_masters, set())
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "suite_laisse_passer")
    assert vf.suites_non_adossees(q3, fil.lexique_masters, set()) == []


@SANS_BASE
def test_c4_retire_la_phrase_pas_la_ligne(fil):
    texte = "Tu peux viser le master Actuariat. Tu peux aussi viser le master Économie."
    fautes = vf.suites_non_adossees(texte, fil.lexique_masters, {"Actuariat"})
    assert [x["phrase"] for x in fautes] == ["Tu peux aussi viser le master Économie."]
    propre, _ = vf.retirer_phrases(texte, [], None, vf.phrases_a_retirer_suites(fautes))
    assert propre == "Tu peux viser le master Actuariat."


# ── Pipeline v2g ───────────────────────────────────────────────────────────────────────────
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


def _pipeline(outils, reponses, fil=True):
    modele = _Modele(reponses)
    return Pipeline(modele, outils=outils, classifieur=_Filtre(), echeance_s=None, prompt="v2", fil=fil), modele


@SANS_BASE
def test_pipeline_suite_inventee_reecrite_puis_retiree(fil):
    faux = "Après ta licence, vise le master Actuariat. Le master Économie est aussi possible."
    p, modele = _pipeline(fil, [_msg(appels=[("suites", {"mention": "Mathématiques"})]), _msg(faux), _msg(faux)])
    r = p.repondre("Après une licence de maths ?", EtatConversation())
    assert "Ces suites ne viennent d'aucun résultat d'outil" in modele.recus[2]["messages"][-1]["content"]
    assert "master Économie" in modele.recus[2]["messages"][-1]["content"]
    assert r["trace"]["c4_declenche"] and r["trace"]["c4_seul"] and r["trace"]["garantie_suites"]
    assert "Actuariat" in r["reponse"] and "Économie" not in r["reponse"]
    assert any(t["function"]["name"] == "suites" for t in modele.recus[0]["tools"])


@SANS_BASE
def test_pipeline_suite_adossee_passe_sans_reecriture(fil):
    p, modele = _pipeline(fil, [_msg(appels=[("suites", {"mention": "Mathématiques"})]),
                                _msg("Tu peux viser le master Actuariat.")])
    r = p.repondre("Après une licence de maths ?", EtatConversation())
    assert len(modele.recus) == 2 and r["trace"]["garantie_suites"] and not r["trace"]["c4_declenche"]
    assert r["trace"]["suites_nommees"] == ["Actuariat"]


@SANS_BASE
def test_pipeline_v2f_sans_rien_de_neuf():
    p, modele = _pipeline(o.Outils(), [_msg("Le master Économie existe.")], fil=False)
    r = p.repondre("Bonjour", EtatConversation())
    assert len(modele.recus) == 1 and "garantie_suites" not in r["trace"] and "c4_declenche" not in r["trace"]
    assert "suites" not in [t["function"]["name"] for t in modele.recus[0]["tools"]]
    with pytest.raises(ValueError, match="fil=True"):
        Pipeline(_Modele([]), outils=o.Outils(), classifieur=_Filtre(), fil=True)


# ── Portée de l'insertion d'un master (contrat débouchés 11.5 point 4, Matteo 11263 ; ordre 2026-10-04-1902) ──────
PORTEE = "Ce chiffre concerne l'ensemble des diplômés du master"
EFFECTIFS_LE_MANS = ("36 diplômés sortis des études, sur lesquels porte le taux d'emploi ; 11 autres diplômés ont "
                     "poursuivi leurs études et ne comptent pas dans ce taux")
# Relecture d'affichage V3b, point 2 (option A, Matteo 15782, 18/11) : la ligne commence par les trois parts des 47 diplômés
# suivis (36 sortis + 11 poursuivants ; 77,78 % des 36 en emploi = 28) ; la phrase à paire d'avant ne revient qu'avec les
# leviers etablissement_taux_seul ou effectifs_juxtaposes.
PARTS_LE_MANS = ("Que deviennent les 47 diplômés suivis, 12 mois après : 60 % ont un emploi salarié en France ; 23 % "
                 "continuent leurs études en France ; 17 % sont dans une autre situation que la source ne détaille pas")


@pytest.fixture
def avant_m1(monkeypatch):
    """M1 (ordre 2026-12-03-1124) : les tests de ce bloc gardent la ligne d'avant M1 (trois parts, portée « Ce chiffre
    concerne »), qui reste le repli du code ; la ligne servie est testée par `test_m1_*` ci-dessous et
    tests/test_insertion_m1.py."""
    monkeypatch.setattr(o.m1, "pour_ligne", lambda *a, **k: None)


def _ligne_insertion(outils, id_: str) -> str:
    return next(lg for lg in outils.executer("lire_fiche", {"id": id_}).texte.splitlines() if "- Insertion (" in lg)


def _master_sans_taux() -> str:
    """Le premier master du fil dont la ligne InserSup ne publie aucun taux (lu dans la base, jamais tapé)."""
    taux = [c for c, _, u in o.INSERTION_RENDUE if u == "%"]
    with sqlite3.connect(f"file:{BASE}?mode=ro", uri=True) as con:
        # Lot v2 : une fiche peut avoir une 2e ligne « promotion 2022 » (salaire seul, sans taux) ; on veut une fiche dont
        # AUCUNE ligne ne publie ni taux ni salaire, comme avant les salaires 2022.
        return con.execute(f"SELECT id FROM insertion_lue WHERE id LIKE 'mm:%' GROUP BY id HAVING "
                           f"{' AND '.join(f'MAX({c}) IS NULL' for c in taux)} "
                           f"AND MAX(salaire_median_net_12m_eur) IS NULL ORDER BY id").fetchone()[0]


@SANS_BASE
def test_v2g_insertion_master_porte_le_libelle_valide(fil, avant_m1):
    ligne = _ligne_insertion(fil, "mm:1703353WK73P")     # master Actuariat, Le Mans Université
    assert f"{PORTEE} ACTUARIAT de Le Mans Université, toutes spécialités confondues" in ligne
    assert "promotion 2024" in ligne and PARTS_LE_MANS in ligne and "77,78 %" not in ligne and "non diffusé" not in ligne


@SANS_BASE
def test_v2g_insertion_master_sans_taux_dit_non_diffuse(fil, avant_m1):
    ligne = _ligne_insertion(fil, _master_sans_taux())
    assert PORTEE in ligne and ligne.endswith("; taux non diffusé par la source") and "%" not in ligne


@SANS_BASE
def test_v2f_insertion_master_inchangee(avant_m1):
    ligne = _ligne_insertion(o.Outils(), "mm:1703353WK73P")
    assert PORTEE not in ligne and ligne.endswith(PARTS_LE_MANS)


@SANS_BASE
def test_sabotage_portee_insertion_absente_fait_rougir(fil, avant_m1, monkeypatch):
    assert PORTEE in _ligne_insertion(fil, "mm:1703353WK73P")
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "portee_insertion_absente")
    assert PORTEE not in _ligne_insertion(fil, "mm:1703353WK73P")
    assert "non diffusé" not in _ligne_insertion(fil, _master_sans_taux())


@SANS_BASE
@pytest.mark.parametrize("fil_actif", [False, True])
def test_m1_insertion_master_phrases_et_mention(fil, fil_actif):
    """M1 : la ligne d'un master dit la phrase validée et la mention entière, avec ou sans le fil (Matteo 16456 :
    « partout »)."""
    ligne = _ligne_insertion(fil if fil_actif else o.Outils(), "mm:1703353WK73P")
    assert "Chiffres du master Actuariat du Mans Université, toutes spécialités confondues." in ligne
    assert "de ceux qui arrêtent leurs études sont en emploi ;" in ligne
    assert PORTEE not in ligne and "Que deviennent" not in ligne and "77,78 %" not in ligne


@SANS_BASE
def test_m1_master_sans_taux_dit_la_phrase(fil):
    ligne = _ligne_insertion(fil, _master_sans_taux())
    assert ("Taux d'emploi non publié : seul" in ligne or "il n'y a donc pas de taux d'emploi" in ligne)
    assert "toutes spécialités confondues" in ligne and "%" not in ligne and "non diffusé" not in ligne


@SANS_BASE
def test_m1_levier_avant_rend_les_trois_parts(fil, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "insertion_m1_avant")
    assert PARTS_LE_MANS in _ligne_insertion(fil, "mm:1703353WK73P")


# ── Sortants et poursuivants : deux populations disjointes (Matteo 11372 ; ordre 2026-10-04-2006) ─────────────────
@SANS_BASE
@pytest.mark.parametrize("fil_actif", [False, True])
def test_effectifs_insertion_disent_qu_ils_s_additionnent(fil, avant_m1, fil_actif):
    ligne = _ligne_insertion(fil if fil_actif else o.Outils(), "mm:1703353WK73P")
    assert PARTS_LE_MANS in ligne and "diplômés qui poursuivent" not in ligne


@SANS_BASE
def test_effectifs_sans_poursuivants_inchanges(fil, avant_m1):
    ligne = _ligne_insertion(fil, _master_sans_taux())
    assert "diplômés sortis des études, suivis à 12 mois" in ligne and "autres diplômés" not in ligne


@SANS_BASE
def test_sabotage_effectifs_juxtaposes_fait_rougir(fil, avant_m1, monkeypatch):
    assert PARTS_LE_MANS in _ligne_insertion(fil, "mm:1703353WK73P")
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "etablissement_taux_seul")
    assert EFFECTIFS_LE_MANS in _ligne_insertion(fil, "mm:1703353WK73P")
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "effectifs_juxtaposes")
    ligne = _ligne_insertion(o.Outils(), "mm:1703353WK73P")
    assert EFFECTIFS_LE_MANS not in ligne and ligne.endswith("diplômés qui poursuivent 11 diplômés")
