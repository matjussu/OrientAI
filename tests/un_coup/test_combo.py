"""Combo corrigé (ordre 2026-11-03-1116). Aucun appel d'API : SDK, outils et filtre sont des doublures. Tout passe par
`bras_combo`, les bras réellement joués (règle 13779).

Garanties, chacune avec son sabotage ou son témoin :
- C1 : la seconde série est décidée par le modèle du plan ; la rédaction n'a jamais les outils
  (levier `decision_par_redaction`, le défaut de V-INF-05.0 m) ;
- C2 : un plan sans recherche repasse une fois, sur le modèle du plan (levier `plan_sans_repasse`, le défaut de V-INF-17.0 m) ;
- C3 : le modèle du plan peut confirmer qu'il ne faut rien chercher ;
- C4 : la rédaction ne voit ni les notes de décision ni « PRET », et sa consigne ne lui promet aucune recherche ;
- C5 : le contrôle de chaque tour rougit sur les vrais tours fautifs du banc du 02/11 ;
- C6 : conversations, bras par question, réponse vide comptée à chaque tour ;
- C7 : B383, au plafond la rédaction de Large 4 n'entend plus qu'elle peut chercher (levier `consigne_fausse_au_plafond`).
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.eval.multiversion import comptage
from src.un_coup import eclaireur as ec
from src.un_coup import eclaireur_combo as ecc
from src.un_coup import eclaireur_modeles as em
from src.un_coup.pipeline import NOTE_DECISION, NOTE_FIN, NOTE_REDACTION, NOTE_REPASSE, PHRASE_IDENTIFIANT, consigne
from src.v2.pipeline import EtatConversation, Pipeline
from tests.test_v2 import FiltreFaux, _msg
from tests.un_coup.test_eclaireur_modeles import CerveauFaux, SdkFaux
from tests.un_coup.test_pipeline_un_coup import PLAN, OutilsTrouve

ESSAI_02_11 = Path(__file__).resolve().parents[2] / "results/un_coup/2026-11-02_modeles/tours.jsonl"
PROFIL = [("mettre_a_jour_profil", {"niveau_actuel": "terminale"})]
SANS_ID = [("lire_fiche", {"detail": True})]       # ce que Flash a demandé à V-INF-05.0 m
TEXTE = "Réponse de la rédaction."


@pytest.fixture(autouse=True)
def _propre(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_UN_COUP", raising=False)
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    monkeypatch.setattr(comptage, "REFUS", comptage.RegistreRefus())


def _combo(glm, flash, bras="ch", outils=None):
    brain, sdk = CerveauFaux(glm), SdkFaux(flash, "mistral")
    client = em.ClientModeles(brain, sdk)
    base = Pipeline(brain, outils=outils or OutilsTrouve(), classifieur=FiltreFaux(), sommeil=lambda s: None, modele=em.GLM)
    client.nouveau_releve()
    return ecc.bras_combo(base, client)[bras], brain.sdk, sdk


# ── C1 : le modèle du plan décide de la seconde série ──

def test_c1_seconde_serie_par_le_plan_et_redaction_sans_outils():
    lecture = [("lire_fiche", {"ids": ["psup:130"], "detail": True})]
    p, glm, flash = _combo([_msg(appels=PLAN), _msg(appels=lecture)], [_msg(TEXTE)])
    r = p.repondre("question", EtatConversation())
    assert [d["model"] for d in glm.demandes] == [em.GLM, em.GLM] and [d["model"] for d in flash.demandes] == [em.FLASH]
    assert "tools" in glm.demandes[1] and "tools" not in flash.demandes[0]
    assert glm.demandes[1]["messages"][-1] == {"role": "user", "content": NOTE_DECISION}
    uc = r["trace"]["un_coup"]
    assert uc["decision"] == "serie" and uc["relance"] == ["lire_fiche"] and uc["relances"] == 1
    assert [a["role"] for a in r["trace"]["appels_modele"]] == ["plan", "decision", "redaction_apres_relance"]
    assert any(o["nom"] == "lire_fiche" and o["arguments"].get("ids") == ["psup:130"] for o in r["trace"]["outils"])
    assert r["reponse"] == TEXTE


def test_c1_decision_sans_demande_part_a_la_redaction():
    p, glm, flash = _combo([_msg(appels=PLAN), _msg("PRET")], [_msg(TEXTE)])
    r = p.repondre("question", EtatConversation())
    assert r["trace"]["un_coup"]["decision"] == "rien" and r["trace"]["un_coup"]["relances"] == 0
    assert [a["role"] for a in r["trace"]["appels_modele"]] == ["plan", "decision", "redaction"]
    assert r["reponse"] == TEXTE


def test_c1_falsification_la_redaction_retrouve_les_outils(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_UN_COUP", "decision_par_redaction")
    p, glm, flash = _combo([_msg(appels=PLAN)], [_msg(appels=SANS_ID), _msg(TEXTE)])
    r = p.repondre("question", EtatConversation())
    assert "tools" in flash.demandes[0], "le levier rend le défaut de V-INF-05.0 m"
    assert ecc.defauts_mecanisme({"bras": "ch", "trace": r["trace"]}), "le contrôle du tour doit le voir"


def test_c1_plafond_atteint_aucun_appel_de_decision():
    huit = [("chercher_connaissance", {"question": f"q{i}"}) for i in range(8)]
    p, glm, flash = _combo([_msg(appels=huit)], [_msg(TEXTE)])
    r = p.repondre("question", EtatConversation())
    assert len(glm.demandes) == 1 and r["trace"]["un_coup"]["decision"] == "plafond" and "tools" not in flash.demandes[0]
    assert flash.demandes[0]["messages"][-1]["content"] == consigne(NOTE_FIN), "B383 : on lui dit qu'il ne peut plus chercher"
    assert ecc.defauts_mecanisme({"bras": "ch", "trace": r["trace"]}) == []


# ── C2, C3 : la repasse ──

def test_c2_plan_sans_recherche_repasse_et_cherche():
    p, glm, flash = _combo([_msg(appels=PROFIL), _msg(appels=PLAN), _msg("PRET")], [_msg(TEXTE)])
    r = p.repondre("quelles voies après le bac ?", EtatConversation())
    assert glm.demandes[1]["messages"][-1] == {"role": "user", "content": NOTE_REPASSE}
    assert [a["role"] for a in r["trace"]["appels_modele"]] == ["plan", "plan_repasse", "decision", "redaction"]
    assert r["trace"]["un_coup"]["repasse"] == [n for n, _ in PLAN]
    assert {o["nom"] for o in r["trace"]["outils"]} >= {"trouver_formation", "chercher_connaissance"}


def test_c2_falsification_plan_sans_repasse(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_UN_COUP", "plan_sans_repasse")
    p, glm, flash = _combo([_msg(appels=PROFIL)], [_msg("Une liste de voies de mémoire.")])
    r = p.repondre("quelles voies après le bac ?", EtatConversation())
    assert len(glm.demandes) == 1, "le levier rend le défaut de V-INF-17.0 m"
    assert "plan sans recherche non repassé" in ecc.defauts_mecanisme({"bras": "ch", "trace": r["trace"]})


def test_c3_profil_seul_confirme_la_redaction_ecrit_sans_decision():
    p, glm, flash = _combo([_msg(appels=PROFIL), _msg("PRET")], [_msg("Bonjour Lina, que cherches-tu ?")])
    r = p.repondre("je m'appelle Lina", EtatConversation())
    assert [a["role"] for a in r["trace"]["appels_modele"]] == ["plan", "plan_repasse", "redaction"]
    assert r["reponse"] == "Bonjour Lina, que cherches-tu ?"
    assert ecc.defauts_mecanisme({"bras": "ch", "trace": r["trace"]}) == []


def test_c3_plan_qui_repond_et_confirme_garde_sa_reponse():
    p, glm, flash = _combo([_msg("Je ne connais pas ton prénom."), _msg("PRET")], [])
    r = p.repondre("tu connais mon prénom ?", EtatConversation())
    assert r["reponse"] == "Je ne connais pas ton prénom." and flash.demandes == []
    assert glm.demandes[1]["messages"][-2] == {"role": "assistant", "content": "Je ne connais pas ton prénom."}
    assert r["trace"]["un_coup"]["plan_sans_recherche"] is True


def test_c3_plan_qui_repond_puis_cherche_ne_garde_pas_son_texte():
    p, glm, flash = _combo([_msg("Texte de mémoire."), _msg(appels=PLAN), _msg("PRET")], [_msg(TEXTE)])
    r = p.repondre("question", EtatConversation())
    assert r["reponse"] == TEXTE
    assert "Texte de mémoire." not in json.dumps(flash.demandes[0]["messages"], ensure_ascii=False)


# ── C4 : ce que voit la rédaction ──

def test_c4_la_redaction_ne_voit_ni_les_notes_ni_pret():
    p, glm, flash = _combo([_msg(appels=PROFIL), _msg(appels=PLAN), _msg("PRET")], [_msg(TEXTE)])
    p.repondre("question", EtatConversation())
    vus = json.dumps(flash.demandes[0]["messages"], ensure_ascii=False)
    for absent in (NOTE_DECISION, NOTE_REPASSE, NOTE_REDACTION, "PRET"):
        assert absent not in vus
    assert flash.demandes[0]["messages"][-1]["content"] == consigne(NOTE_FIN)
    assert PHRASE_IDENTIFIANT in flash.demandes[0]["messages"][-1]["content"]


def test_c4_reglage_de_chaque_bras():
    for bras, effort in (("ch", "high"), ("cm", "max")):
        p, glm, flash = _combo([_msg(appels=PLAN), _msg("PRET")], [_msg(TEXTE)], bras=bras)
        p.repondre("question", EtatConversation())
        assert all("reasoning_effort" not in d for d in glm.demandes), "GLM au réglage de la prod"
        assert flash.demandes[0]["reasoning_effort"] == effort


def test_c4_reponse_vide_sert_le_secours_comme_la_v2v():
    p, glm, flash = _combo([_msg(appels=PLAN), _msg("PRET")], [_msg(""), _msg("")])
    r = p.repondre("question", EtatConversation())
    assert r["trace"].get("echeance") and r["trace"]["echeance"]["motif"].startswith("réponse vide")


# ── C5 : témoin du contrôle sur les vrais tours fautifs (les plans réels du 02/11) ──

def _tours_m():
    return {t["id"]: t for t in map(json.loads, ESSAI_02_11.read_text().splitlines()) if t["bras"] == "m"}


def test_c5_controle_rougit_sur_les_vrais_tours_du_02_11():
    tours = _tours_m()
    assert len(tours) == 12, "une preuve sur zéro tour ne prouve rien"
    def ch(q):
        return ecc.defauts_mecanisme({**tours[q], "bras": "ch"})
    assert "plan sans recherche non repassé" in ch("V-INF-17.0")
    assert "recherches faites sans appel de décision" in ch("V-INF-05.0")
    assert all(ch(q) for q in tours), "aucun tour de l'ancien montage n'a de décision par GLM"


def test_c5_manques_rougit_sur_prod_sans_observation():
    t = {"bras": "prod", "reponse": "x", "reponse_designee": "x", "messages_eleve": ["q"],
         "appels": [{"entree": 1, "sortie": 1, "fournisseur": "scaleway"}], "valeurs": [], "ids_rendus": [],
         "cout_facture_usd": 0.1, "appariement_sur": True, "erreur": None,
         "trace": {"echeance_s": 210.0, "date_du_jour": ec.DATE_FIGEE, "verificateur": {"mode": "observation"}}}
    assert ecc.manques_banc(t) == []
    assert any("vérificateur" in m for m in ecc.manques_banc({**t, "trace": {**t["trace"], "verificateur": {"mode": "actif"}}}))
    assert any("échéance" in m for m in ecc.manques_banc({**t, "trace": {**t["trace"], "echeance_s": 120.0}}))
    assert any("reponse" in m for m in ecc.manques_banc({**t, "reponse": ""}))


# ── C6 : le banc ──

def _faux_tour(q, b, reponse="r", court=False):
    return {"id": q["id"], "bras": b, "erreur": None, "reponse": reponse, "latence_s": 1.0, "premier_mot_s": 1.0,
            "cout_facture_usd": 0.01, "trace": {"court_circuit": court}}


def test_c6_bras_par_question_et_tour_2_avec_son_etat(tmp_path, monkeypatch):
    joues = []
    def tour(client, pipeline, bras, q, rang, etat=None):
        joues.append((q["id"], bras, len(etat.historique)))
        etat.historique += [{"role": "user", "content": q["question"]}, {"role": "assistant", "content": "r"}]
        return _faux_tour(q, bras)
    monkeypatch.setattr(ec, "jouer_tour", tour)
    qs = [{"id": "N-01.0", "question": "a", "conversation": "N-01", "tour": 0, "bras": ecc.NOMS},
          {"id": "N-01.1", "question": "b", "conversation": "N-01", "tour": 1, "bras": ecc.NOMS},
          {"id": "V-INF-01.0", "question": "c", "conversation": "V-INF-01", "tour": 0, "bras": ecc.COMBO}]
    b = ec.jouer(None, dict.fromkeys(ecc.NOMS), qs, tmp_path, 8.0, log=lambda s: None, noms=ecc.NOMS,
                 controle=lambda t: [], etats=ecc.Etats(tmp_path))
    assert b["arret"] is None and len(joues) == 8
    assert [(i, n) for i, _, n in joues if i == "N-01.1"] == [("N-01.1", 2)] * 3, "le tour 2 a l'historique de son tour 1"
    assert {x for i, x, _ in joues if i == "V-INF-01.0"} == set(ecc.COMBO), "la prod ne rejoue pas les anciennes"


def test_c6_etat_reel_survit_a_la_reprise_et_tour_2_sans_etat_refuse(tmp_path):
    e = ecc.Etats(tmp_path)
    q0, q1 = {"id": "N-01.0", "conversation": "N-01", "tour": 0}, {"id": "N-01.1", "conversation": "N-01", "tour": 1}
    with pytest.raises(SystemExit):
        e.lire(q1, "ch")
    etat = e.lire(q0, "ch")
    etat.historique.append({"role": "user", "content": "a"})
    etat.profil.citer(["psup:1"])
    e.garder(q0, "ch", etat)
    relu = ecc.Etats(tmp_path).lire(q1, "ch")
    assert relu.historique == etat.historique and relu.profil.pour_le_modele() == etat.profil.pour_le_modele()


def test_c6_premier_tour_court_circuite_le_controle_attend_le_suivant(tmp_path, monkeypatch):
    vus = []
    def tour(client, pipeline, bras, q, rang):
        return _faux_tour(q, bras, court=q["id"] == "A.0")
    monkeypatch.setattr(ec, "jouer_tour", tour)
    qs = [{"id": "A.0", "question": "q"}, {"id": "B.0", "question": "q"}]
    ec.jouer(None, {"ch": None}, qs, tmp_path, 8.0, log=lambda s: None, noms=("ch",), controle=lambda t: vus.append(t["id"]) or [])
    assert vus == ["B.0"]


def test_c6_controle_du_premier_tour_arrete(tmp_path, monkeypatch):
    monkeypatch.setattr(ec, "jouer_tour", lambda client, pipeline, bras, q, rang: _faux_tour(q, bras))
    qs = [{"id": f"A.{i}", "question": "q"} for i in range(3)]
    b = ec.jouer(None, {"ch": None}, qs, tmp_path, 8.0, log=lambda s: None, noms=("ch",), controle=lambda t: ["manque"])
    assert "artefacts" in b["arret"] and b["tours_joues"] == 1


def test_c6_controle_de_chaque_tour_arrete_au_tour_meme(tmp_path, monkeypatch):
    monkeypatch.setattr(ec, "jouer_tour", lambda client, pipeline, bras, q, rang: _faux_tour(q, bras))
    qs = [{"id": f"A.{i}", "question": "q"} for i in range(3)]
    b = ec.jouer(None, {"ch": None}, qs, tmp_path, 8.0, log=lambda s: None, noms=("ch",), controle=lambda t: [],
                 controle_chaque_tour=lambda t: ["défaut"] if t["id"] == "A.1" else [])
    assert b["tours_joues"] == 2 and "A.1" in b["arret"]


def test_c6_reponse_vide_compte_comme_panne_a_chaque_tour(tmp_path, monkeypatch):
    monkeypatch.setattr(ec, "jouer_tour", lambda client, pipeline, bras, q, rang: _faux_tour(q, bras, reponse=""))
    qs = [{"id": f"A.{i}", "question": "q"} for i in range(4)]
    b = ec.jouer(None, {"ch": None}, qs, tmp_path, 8.0, log=lambda s: None, noms=("ch",), controle=lambda t: [])
    assert b["tours_joues"] == 2 and "panne" in b["arret"]


def test_c6_questions_neuves_empreinte_et_famille(tmp_path):
    f = tmp_path / "q.json"
    f.write_text(json.dumps({"questions": [{"id": "N-01", "famille": "SECRET", "tours": ["a", "b"]}, {"id": "N-02", "famille": "SECRET", "tours": ["c"]}]}))
    import hashlib
    qs = ecc.questions_neuves(f, hashlib.sha256(f.read_bytes()).hexdigest())
    assert [(q["id"], q["tour"], q["conversation"]) for q in qs] == [("N-01.0", 0, "N-01"), ("N-01.1", 1, "N-01"), ("N-02.0", 0, "N-02")]
    assert "SECRET" not in json.dumps(qs), "le champ famille ne va pas au modèle"
    with pytest.raises(SystemExit):
        ecc.questions_neuves(f, "0" * 64)


def test_c6_le_plafond_compte_la_sonde():
    assert ecc.PLAFOND_USD < 8.0


# ── C7 : B383, le bras Large 4 de l'avenant ──

SIX = [("chercher_connaissance", {"question": f"q{i}"}) for i in range(6)]


class Large4Rejoue(SdkFaux):
    """Rejoue Large 4 du 02/11 : si la consigne lui promet une recherche, il appelle des outils même non déclarés, et recommence à la
    relance (V-INF-20.0 l4, deux appels sans texte) ; avec NOTE_FIN, il écrit (sonde du 02/11)."""

    def __init__(self):
        super().__init__([], "mistral")
        self.reponses = None

    def complete(self, **kw):
        self.demandes.append(kw)
        derniere = kw["messages"][-1].get("content") or ""
        if len(self.demandes) == 1:
            r = _msg(appels=SIX)
        elif derniere == consigne(NOTE_FIN):
            r = _msg(TEXTE)
        else:
            r = _msg(appels=[("chercher_connaissance", {"question": "encore"})])
        from types import SimpleNamespace
        r.model, r.usage = kw["model"], SimpleNamespace(prompt_tokens=1000, completion_tokens=100)
        return r


def _large4():
    brain, sdk = CerveauFaux(), Large4Rejoue()
    client = em.ClientModeles(brain, sdk)
    base = Pipeline(brain, outils=OutilsTrouve(), classifieur=FiltreFaux(), sommeil=lambda s: None, modele=em.GLM)
    client.nouveau_releve()
    return ecc.bras_large4(base, client)[ecc.LARGE4], sdk


def test_c7_plafond_atteint_large_4_ecrit():
    p, sdk = _large4()
    r = p.repondre("question", EtatConversation())
    assert r["reponse"] == TEXTE and not r["trace"].get("echeance")
    assert "tools" not in sdk.demandes[1] and sdk.demandes[1]["messages"][-1]["content"] == consigne(NOTE_FIN)
    assert [d["model"] for d in sdk.demandes] == [em.LARGE, em.LARGE] and all(d["reasoning_effort"] == "high" for d in sdk.demandes)


def test_c7_falsification_consigne_fausse_au_plafond(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_UN_COUP", "consigne_fausse_au_plafond")
    p, sdk = _large4()
    r = p.repondre("question", EtatConversation())
    assert sdk.demandes[1]["messages"][-1]["content"] != consigne(NOTE_FIN), "le levier rend la consigne de V-INF-20.0 l4"
    assert r["trace"]["echeance"]["motif"].startswith("réponse vide"), "sans la correction, pas de texte : le secours sert"


def test_c7_sous_le_plafond_la_consigne_ne_change_pas():
    from src.un_coup.pipeline import note_de_redaction
    assert note_de_redaction({"recherches": 5}) == NOTE_REDACTION and note_de_redaction({"recherches": 6}) == NOTE_FIN


def test_c7_large4_sans_decision_de_glm():
    p, sdk = _large4()
    assert p.plan_decide is False and p.modele_plan == p.modele_redaction == em.LARGE
    assert (p.effort_plan, p.effort_redaction) == ("high", "high")


def test_c7_questions_de_l_avenant(monkeypatch):
    monkeypatch.setattr(ec, "questions", lambda: [{"id": "V-INF-20.0", "question": "q"}, {"id": "V-INF-01.0", "question": "x"}])
    monkeypatch.setattr(ecc, "questions_neuves", lambda: [{"id": "N-01.0", "question": "a", "conversation": "N-01", "tour": 0, "bras": ecc.NOMS}])
    assert [q["id"] for q in ecc.questions_large4(True)] == ["V-INF-20.0"]
    tous = ecc.questions_large4(False)
    assert [q["id"] for q in tous] == ["V-INF-20.0", "N-01.0"] and all(q["bras"] == (ecc.LARGE4,) for q in tous)
