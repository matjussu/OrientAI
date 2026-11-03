"""Prototype A (ordre 2026-11-02-1500) : un appel décide, le code cherche et lit, un appel rédige (`src/un_coup`).

Garanties :
- G1 : le plan est exécuté entier, puis les fiches retrouvées par trouver_formation sont lues AVANT la rédaction
  (levier `ORIENTIA_SABOTAGE_UN_COUP=lecture_office_absente`, qui doit faire rougir `_fiches_lues_avant_redaction`) ;
- G2 : aucune réécriture (structurelle : aucun appel au cerveau après le brouillon ; vérifiée au nombre d'appels avec
  un brouillon qui porte un chiffre que le vérificateur de la prod ferait réécrire) ;
- G3 : une seule série de recherches de plus à la rédaction, puis un dernier appel sans outils ;
- G4 : l'exécution des outils est celle de la boucle de la prod (même trace, même état) ;
- G5 : réglages de réflexion par rôle, configuration de la prod reprise telle quelle.
Aucun appel d'API : le modèle, les outils et le filtre sont des doublures.
"""
from __future__ import annotations

import json
import re
from types import SimpleNamespace

import pytest

from src.un_coup import pipeline as uc
from src.un_coup.pipeline import (LECTURE_GROUPE_MAX, LISTE_COURTE_MAX, NOTE_FIN, NOTE_PLAN, NOTE_REDACTION,
                                  PHRASE_IDENTIFIANT, PipelineUnCoup, consigne, lecture_office)
from src.v2.outils import Resultat
from src.v2.pipeline import EtatConversation, Pipeline
from tests.test_v2 import VALEURS, FiltreFaux, ModeleFaux, _msg


@pytest.fixture(autouse=True)
def _sans_levier(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_UN_COUP", raising=False)
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)


def _cands(*ids_scores):
    return [{"id": i, "score": s} for i, s in ids_scores]


class OutilsTrouve:
    """trouver_formation rend des candidats (meta « candidats », comme `Outils.trouver_formation`) ; lire_fiche rend
    les valeurs de la fiche lue ; tout autre outil rend un texte simple."""
    index: list = []

    def __init__(self, candidats=None):
        self.candidats = candidats if candidats is not None else _cands(("psup:7596", 1.0), ("psup:1", 0.5))
        self.executes = []

    def executer(self, nom, arguments, etat=None, embed=None):
        args = json.loads(arguments) if isinstance(arguments, str) else (arguments or {})
        self.executes.append((nom, args))
        if nom == "trouver_formation":
            return Resultat(texte="candidats", ids=[c["id"] for c in self.candidats], meta={"candidats": self.candidats})
        if nom == "lire_fiche":
            ids = args.get("ids") or [args.get("id")]
            return Resultat(texte=f"fiches {ids} : taux d'accès 34 %", ids=ids,
                            valeurs=[v for v in VALEURS if v["id"] in ids])
        return Resultat(texte=f"{nom} fait")


def _a(reponses, outils=None, effort_redaction=None, effort_plan=None):
    modele, outils = ModeleFaux(reponses), outils or OutilsTrouve()
    p = PipelineUnCoup(modele, outils=outils, classifieur=FiltreFaux(), sommeil=lambda s: None,
                       effort_plan=effort_plan, effort_redaction=effort_redaction)
    return p, modele, outils


PLAN = [("trouver_formation", {"texte": "BUT info Lens"}), ("chercher_connaissance", {"question": "BUT STI2D"})]


# ── G1 : plan exécuté, fiches lues avant la rédaction ──

def _fiches_lues_avant_redaction() -> bool:
    p, modele, outils = _a([_msg(appels=PLAN), _msg("Le BUT info de Lens a un taux d'accès de 34 %.")])
    p.repondre("le BUT info de Lens c'est jouable ?", EtatConversation())
    redaction = modele.recus[1]["messages"]
    lectures = [m for m in redaction if m["role"] == "assistant" and m.get("tool_calls")
                and any(tc["function"]["name"] == "lire_fiche" for tc in m["tool_calls"] if isinstance(tc, dict))]
    resultats = [m for m in redaction if m["role"] == "tool" and m["name"] == "lire_fiche"]
    return bool(lectures) and any("psup:7596" in m["content"] for m in resultats)


def test_g1_plan_execute_puis_fiches_lues_avant_redaction():
    p, modele, outils = _a([_msg(appels=PLAN), _msg("Le BUT info de Lens a un taux d'accès de 34 %.")])
    r = p.repondre("le BUT info de Lens c'est jouable ?", EtatConversation())
    assert [n for n, _ in outils.executes] == ["trouver_formation", "chercher_connaissance", "lire_fiche"]
    assert outils.executes[2][1] == {"ids": ["psup:7596"], "detail": False}      # le seul candidat au meilleur score
    t = r["trace"]
    assert t["un_coup"]["plan"] == ["trouver_formation", "chercher_connaissance"]
    assert t["un_coup"]["lectures_office"] == [{"ids": ["psup:7596"], "detail": False, "lus": ["psup:7596"]}]
    assert [o.get("par_le_code", False) for o in t["outils"]] == [False, False, True]
    assert _fiches_lues_avant_redaction()
    assert modele.recus[1]["messages"][-1] == {"role": "user", "content": f"{NOTE_REDACTION} {PHRASE_IDENTIFIANT}"}
    assert NOTE_PLAN in modele.recus[0]["messages"][0]["content"]
    # La liste des messages est partagée entre les appels (la doublure garde une référence) : seul le système du plan
    # est lu ici. La phrase de l'identifiant n'entre que dans les consignes de rédaction.
    assert PHRASE_IDENTIFIANT not in modele.recus[0]["messages"][0]["content"]


def test_g1_falsification_lecture_office_absente(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_UN_COUP", "lecture_office_absente")
    assert not _fiches_lues_avant_redaction()


def test_g1_lecture_en_detail_quand_l_eleve_parle_de_cout():
    p, _, outils = _a([_msg(appels=PLAN), _msg("Réponse.")])
    p.repondre("le BUT info de Lens ça coûte combien ?", EtatConversation())
    assert outils.executes[-1] == ("lire_fiche", {"ids": ["psup:7596"], "detail": True})


def test_g1_id_de_lecture_accepte_par_mistral():
    assert re.fullmatch(r"[A-Za-z0-9]{9}", uc.ID_LECTURE.format(1))


@pytest.mark.parametrize("candidats, deja_lus, attendu", [
    (_cands(("a", 1.0), ("b", 1.0), ("c", 0.5)), [], ["a", "b"]),             # le groupe au meilleur score
    (_cands(*[(f"x{i}", 1.0) for i in range(LECTURE_GROUPE_MAX)]), [], [f"x{i}" for i in range(LECTURE_GROUPE_MAX)]),
    (_cands(*[(f"x{i}", 1.0) for i in range(LECTURE_GROUPE_MAX + 1)]), [], []),  # une école : non identifiée
    (_cands(("a", 1.0), ("b", 1.0)), ["a"], ["b"]),                             # une fiche déjà lue ne se relit pas
    ([], [], []),
])
def test_lecture_office_regle_trouver(candidats, deja_lus, attendu):
    res = Resultat(texte="", ids=[c["id"] for c in candidats], meta={"candidats": candidats})
    assert lecture_office([("trouver_formation", res)], deja_lus) == attendu


@pytest.mark.parametrize("n, lue", [(1, True), (LISTE_COURTE_MAX, True), (LISTE_COURTE_MAX + 1, False)])
def test_lecture_office_liste_courte_seulement(n, lue):
    res = Resultat(texte="", ids=[f"m{i}" for i in range(n)])
    for nom in ("chercher_formations", "chercher_masters"):
        assert lecture_office([(nom, res)], []) == ([f"m{i}" for i in range(n)] if lue else [])


def test_lecture_office_ignore_erreurs_et_autres_outils_et_borne_le_tour():
    erreur = Resultat(texte="", meta={"candidats": _cands(("b", 1.0))}, erreur="refus")
    autre = Resultat(texte="", ids=["s"])
    assert lecture_office([("trouver_formation", erreur), ("suites", autre)], []) == []
    ecoles = [("trouver_formation", Resultat(texte="", meta={"candidats": _cands(*[(f"{k}{i}", 1.0)
                                                                                  for i in range(LECTURE_GROUPE_MAX)])}))
              for k in "abc"]
    assert len(lecture_office(ecoles, [])) == uc.LECTURE_TOUR_MAX


# ── G2 : aucune réécriture ──

def test_g2_aucune_reecriture_meme_avec_un_chiffre_non_adosse():
    texte = "Le taux d'accès est de 34 %. Tes chances sont de 80 %."
    p, modele, _ = _a([_msg(appels=PLAN), _msg(texte)])
    r = p.repondre("question", EtatConversation())
    assert len(modele.recus) == 2 and r["reponse"] == texte
    assert r["trace"]["verifications"][0]["non_adosses"]           # la prod aurait réécrit : tracé, pas réécrit
    assert r["trace"]["phrases_retirees"] == []


def test_g2_la_prod_aurait_reecrit_le_meme_brouillon():
    """Témoin de G2 : le même brouillon fait réécrire la boucle de la prod (3 appels au lieu de 2)."""
    texte = "Le taux d'accès est de 34 %. Tes chances sont de 80 %."
    modele = ModeleFaux([_msg(appels=PLAN), _msg(texte), _msg("Le taux d'accès est de 34 %.")])
    Pipeline(modele, outils=OutilsTrouve(), classifieur=FiltreFaux(), sommeil=lambda s: None).repondre(
        "question", EtatConversation())
    assert len(modele.recus) == 3


def test_g2_plan_sans_recherche_est_la_reponse():
    p, modele, outils = _a([_msg("Bonjour, dis-m'en plus.")])
    r = p.repondre("salut", EtatConversation())
    assert len(modele.recus) == 1 and outils.executes == [] and r["trace"]["un_coup"]["plan_sans_recherche"]


# ── G3 : une relance, puis un appel sans outils ──

def test_g3_une_seule_relance_puis_redaction_sans_outils():
    relance = [("trouver_formation", {"texte": "BUT informatique Lens"})]
    p, modele, outils = _a([_msg(appels=PLAN), _msg(appels=relance), _msg("Réponse finale.")])
    r = p.repondre("question", EtatConversation())
    assert len(modele.recus) == 3
    assert "tools" in modele.recus[1] and "tools" not in modele.recus[2]
    assert modele.recus[2]["messages"][-1] == {"role": "user", "content": consigne(NOTE_FIN)}
    assert PHRASE_IDENTIFIANT in modele.recus[2]["messages"][-1]["content"]
    t = r["trace"]
    assert t["un_coup"]["relances"] == 1 and t["un_coup"]["relance"] == ["trouver_formation"]
    assert [a["role"] for a in t["appels_modele"]] == ["plan", "redaction", "redaction_apres_relance"]
    assert r["reponse"] == "Réponse finale."


def test_g3_pas_de_relance_quand_le_plafond_est_atteint():
    huit = [("chercher_connaissance", {"question": f"q{i}"}) for i in range(8)]
    p, modele, _ = _a([_msg(appels=huit), _msg("Réponse.")])
    r = p.repondre("question", EtatConversation())
    assert "tools" not in modele.recus[1] and r["trace"]["plafond_atteint"]


# ── G4 : exécution identique à la boucle de la prod ──

def _sans_temps(outils):
    return [{k: v for k, v in o.items() if k != "secondes"} for o in outils]


def test_g4_execution_identique_a_la_prod():
    appels = [("chercher_connaissance", {"question": "BUT"}), ("mettre_a_jour_profil", {"ville": "Lens"}),
              ("lire_fiche", {"id": "psup:7596"})] + [("chercher_connaissance", {"question": f"q{i}"}) for i in range(6)]
    texte = "Le taux d'accès est de 34 %."
    eA, eP = EtatConversation(), EtatConversation()
    rA = _a([_msg(appels=appels), _msg(texte)], outils=OutilsTrouve(candidats=[]))[0].repondre("q", eA)
    rP = Pipeline(ModeleFaux([_msg(appels=appels), _msg(texte)]), outils=OutilsTrouve(candidats=[]),
                  classifieur=FiltreFaux(), sommeil=lambda s: None).repondre("q", eP)
    for k in ("etapes", "etapes_detail", "plafond_atteint"):
        assert rA["trace"][k] == rP["trace"][k], k
    assert _sans_temps(rA["trace"]["outils"]) == _sans_temps(rP["trace"]["outils"])
    assert (eA.valeurs, eA.ids_rendus, eA.ids_lus) == (eP.valeurs, eP.ids_rendus, eP.ids_lus)


# ── G5 : réflexion par rôle, configuration de la prod, empreinte ──

def test_g5_reflexion_par_role():
    relance = [("trouver_formation", {"texte": "x"})]
    p, modele, _ = _a([_msg(appels=PLAN), _msg(appels=relance), _msg("R.")], effort_redaction="none")
    r = p.repondre("question", EtatConversation())
    assert [k.get("reasoning_effort") for k in modele.recus] == [None, "none", "none"]
    assert [a["effort"] for a in r["trace"]["appels_modele"]] == [None, "none", "none"]
    assert p.reasoning_effort is None                       # rendu à sa valeur après chaque appel


def test_g5_depuis_garde_la_configuration_de_la_prod():
    base = Pipeline(ModeleFaux([]), outils=OutilsTrouve(), classifieur=FiltreFaux(), sommeil=lambda s: None,
                    prompt="v1", echeance_s=120.0)
    a = PipelineUnCoup.depuis(base, effort_redaction="none")
    assert isinstance(a, PipelineUnCoup) and a.effort_redaction == "none" and a.effort_plan is None
    assert {k: v for k, v in vars(a).items() if k not in ("effort_plan", "effort_redaction", "modele_plan", "modele_redaction", "plan_decide")} == vars(base)
    assert a.modele_plan == a.modele_redaction == base.modele

