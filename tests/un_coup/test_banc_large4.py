"""Lanceur reprenable du banc Large 4 (ordre 2026-11-03-1644). Aucun appel d'API : doublures. Chaque garantie a son levier
(`ORIENTIA_SABOTAGE_BANC`, règle 9) ou un témoin.

Garanties :
- R1 : un tour fini n'est jamais rejoué après une chute, à aucun des points de la séquence, processus réellement tué (`os._exit`) ;
- R2 : une chute laisse le tour 2 d'une conversation partir sur l'état de son tour 1 ;
- R3 : une dernière ligne coupée est écartée et son tour rejoué ; une ligne illisible au milieu refuse de repartir ;
- R4 : arrêts : artefacts du premier tour, incidents à la suite, pannes au total, plafond, ressources, refus externe ;
- R5 : la garde compte une chute comme un tour perdu, et le prix catalogue UE ;
- R6 : les montages réellement joués : boucle de la prod ou prototype A, sur Large 4, au bon réglage ;
- R7 : le texte de l'élève : mêmes vecteurs que le front.
"""
from __future__ import annotations

import json
import os

import pytest

from src.eval.multiversion import comptage
from src.un_coup import banc_large4 as bl
from src.un_coup import eclaireur_modeles as em
from src.v2.pipeline import EtatConversation, Pipeline
from tests.test_v2 import FiltreFaux, _msg
from tests.un_coup.test_eclaireur_modeles import CerveauFaux, SdkFaux
from tests.un_coup.test_pipeline_un_coup import PLAN, OutilsTrouve


@pytest.fixture(autouse=True)
def _propre(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_BANC", raising=False)
    monkeypatch.delenv("ORIENTIA_SABOTAGE_UN_COUP", raising=False)
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    monkeypatch.setattr(comptage, "REFUS", comptage.RegistreRefus())


class ClientFaux:
    def nouveau_releve(self):
        self.releve = comptage.Releve()
        self.releve.fournisseurs = []
        return self.releve


class PipelineFaux:
    """Répond et se souvient. L'état porte les messages : le tour 2 voit ce que le tour 1 y a laissé."""

    def __init__(self, sortie=None, journal=None):
        self.sortie, self.joues, self.journal = sortie or {}, [], journal

    def repondre(self, message, etat):
        self.joues.append(message)
        if self.journal:
            with open(self.journal, "a") as fh:
                fh.write(message + "\n")
        etat.messages_eleve.append(message)
        s = self.sortie.get(message, {})
        if s.get("panne"):
            raise RuntimeError("panne")
        trace = {"appels_modele": [], "outils": [], **({"echeance": {"motif": "x"}} if s.get("echeance") else {})}
        return {"reponse": s.get("reponse", f"réponse à {message} ; tours vus {len(etat.messages_eleve)}"), "trace": trace}


def _qs(*ids, bras=("x",)):
    out = []
    for i in ids:
        conv, _, tour = i.rpartition(".")
        out.append({"id": i, "question": i, "conversation": conv, "tour": int(tour), "banc": "t", "bras": bras})
    return out


def _jouer(p, qs, dossier, **kw):
    reglages = dict(plafond=100.0, cout_garde=lambda t: 0.01, ressources=None, controle=lambda t: [], controle_tour=lambda t: [], log=lambda s: None)
    reglages.update(kw)
    return bl.jouer_nuit(ClientFaux(), {"x": p}, qs, dossier, reglages.pop("plafond"), **reglages)


def _tours(dossier):
    return [json.loads(x) for x in (dossier / "tours.jsonl").read_text().splitlines()]


# ── R1, R2 : chutes réelles ──

@pytest.mark.parametrize("point", ["avant_etat", "avant_journal", "avant_validation", "apres_validation"])
def test_r1_r2_chute_du_processus_a_chaque_point(tmp_path, point):
    """Le processus est réellement tué (`os._exit`) pendant le tour A.1, puis on relance. Le journal des appels dit ce qui a été payé."""
    d, appels = tmp_path / "b", tmp_path / "appels.txt"
    qs = _qs("A.0", "A.1", "B.0")
    vus = {"n": 0}

    def chute(p):
        if p == "avant_etat":
            vus["n"] += 1
        if p == point and vus["n"] == 2:
            os._exit(137)

    pid = os.fork()
    if pid == 0:
        _jouer(PipelineFaux(journal=appels), qs, d, chute=chute)
        os._exit(0)
    assert os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]) == 137
    assert (d / "lancements.jsonl").exists() and not (d / "runs.jsonl").exists()
    b = _jouer(PipelineFaux(journal=appels), qs, d)
    assert b["arret"] is None
    t = _tours(d)
    assert [x["id"] for x in t] == ["A.0", "A.1", "B.0"], "chaque tour une fois au journal"
    paye = appels.read_text().splitlines()
    ecrit = point in ("avant_validation", "apres_validation")
    assert paye == (["A.0", "A.1", "B.0"] if ecrit else ["A.0", "A.1", "A.1", "B.0"]), "écrit : jamais repayé ; pas encore écrit : repayé, et compté par la garde"
    assert "tours vus 2" in t[1]["reponse"], "le tour 2 part sur l'état du tour 1"
    assert b["chutes"] == 1


def test_r2_reprise_apres_validation_le_tour_suivant_voit_tout(tmp_path):
    d = tmp_path / "b"
    _jouer(PipelineFaux(), _qs("A.0"), d)
    _jouer(PipelineFaux(), _qs("A.0", "A.1", "A.2"), d)
    assert "tours vus 3" in _tours(d)[2]["reponse"]


def test_r2_falsification_etat_sans_trois_temps(tmp_path, monkeypatch):
    """Sans les trois temps, une chute entre le journal et l'état bloque le tour 2 : c'est le défaut que la garantie couvre."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_BANC", "etat_sans_trois_temps")
    d = tmp_path / "b"
    pid = os.fork()
    if pid == 0:
        _jouer(PipelineFaux(), _qs("A.0", "A.1"), d, chute=lambda p: os._exit(137) if p == "avant_validation" else None)
        os._exit(0)
    os.waitpid(pid, 0)
    with pytest.raises(SystemExit, match="état du tour précédent absent"):
        _jouer(PipelineFaux(), _qs("A.0", "A.1"), d)


def test_r1_falsification_la_reprise_rejoue(tmp_path, monkeypatch):
    d = tmp_path / "b"
    _jouer(PipelineFaux(), _qs("A.0"), d)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_BANC", "reprise_rejoue")
    p = PipelineFaux()
    _jouer(p, _qs("A.0"), d)
    assert p.joues == ["A.0"], "le levier rejoue : le test sans levier, lui, prouve qu'on ne rejoue pas"


def test_r1_tour_fini_non_rejoue(tmp_path):
    d = tmp_path / "b"
    _jouer(PipelineFaux(), _qs("A.0"), d)
    p = PipelineFaux()
    _jouer(p, _qs("A.0"), d)
    assert p.joues == []


# ── R3 : le journal ──

def test_r3_derniere_ligne_coupee_ecartee_et_rejouee(tmp_path):
    d = tmp_path / "b"
    _jouer(PipelineFaux(), _qs("A.0", "B.0"), d)
    brut = (d / "tours.jsonl").read_bytes()
    (d / "tours.jsonl").write_bytes(brut[:-40])
    assert [t["id"] for t in bl.lire_journal(d / "tours.jsonl")] == ["A.0"]
    assert (d / "tours.jsonl.coupe").exists()
    p = PipelineFaux()
    _jouer(p, _qs("A.0", "B.0"), d)
    assert p.joues == ["B.0"] and [t["id"] for t in _tours(d)] == ["A.0", "B.0"]


def test_r3_ligne_entiere_sans_retour_gardee(tmp_path):
    c = tmp_path / "t.jsonl"
    c.write_bytes(b'{"id": "A.0", "bras": "x"}')
    assert len(bl.lire_journal(c)) == 1 and c.read_bytes().endswith(b"\n")


def test_r3_ligne_illisible_au_milieu_refuse(tmp_path):
    c = tmp_path / "t.jsonl"
    c.write_bytes(b'{"id": "A.0", "bras": "x"}\nabc\n{"id": "B.0", "bras": "x"}\n')
    with pytest.raises(SystemExit, match="illisible"):
        bl.lire_journal(c)


# ── R4 : les arrêts ──

def test_r4_artefacts_du_premier_tour_arretent_apres_un_tour(tmp_path):
    p = PipelineFaux()
    b = _jouer(p, _qs("A.0", "B.0"), tmp_path / "b", controle=lambda t: ["valeurs absent"])
    assert p.joues == ["A.0"] and "artefacts" in b["arret"]


def test_r4_artefacts_controle_une_seule_fois_par_montage(tmp_path):
    vus = []
    _jouer(PipelineFaux(), _qs("A.0", "B.0"), tmp_path / "b", controle=lambda t: vus.append(t["id"]) or [])
    assert vus == ["A.0"]


def test_r4_falsification_artefacts_ignores(tmp_path, monkeypatch):
    t = {"bras": "bh", "erreur": None, "reponse": "", "appels": []}
    assert bl.manques_banc(t)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_BANC", "artefacts_ignores")
    assert bl.manques_banc(t) == []


def test_r4_incidents_a_la_suite(tmp_path):
    ids = ["A.0", "B.0", "C.0", "D.0"]
    p = PipelineFaux({"A.0": {"panne": 1}, "B.0": {"reponse": ""}, "C.0": {"echeance": 1}})
    b = _jouer(p, _qs(*ids), tmp_path / "b")
    assert p.joues == ids[:3] and "3 incidents" in b["arret"]


def test_r4_un_tour_sain_remet_la_suite_a_zero(tmp_path):
    p = PipelineFaux({"A.0": {"panne": 1}, "B.0": {"panne": 1}, "D.0": {"panne": 1}})
    b = _jouer(p, _qs("A.0", "B.0", "C.0", "D.0", "E.0"), tmp_path / "b")
    assert b["arret"] is None


def test_r4_falsification_pannes_ignorees(tmp_path, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_BANC", "pannes_ignorees")
    p = PipelineFaux({i: {"panne": 1} for i in ("A.0", "B.0", "C.0", "D.0")})
    b = _jouer(p, _qs("A.0", "B.0", "C.0", "D.0"), tmp_path / "b")
    assert b["arret"] is None and len(p.joues) == 4


def test_r4_pannes_au_total_comptees_a_travers_les_reprises(tmp_path):
    d = tmp_path / "b"
    pannes = {f"{c}.0": {"panne": 1} for c in "ACEGIK"}
    ids = [f"{c}.0" for c in "ABCDEF"]
    _jouer(PipelineFaux(pannes), _qs(*ids), d)
    b = _jouer(PipelineFaux(pannes), _qs(*ids, "G.0", "H.0", "I.0", "J.0", "K.0", "L.0"), d)
    assert "6 pannes" in b["arret"]


def test_r4_plafond(tmp_path):
    p = PipelineFaux()
    b = _jouer(p, _qs("A.0", "B.0", "C.0"), tmp_path / "b", plafond=0.25, cout_garde=lambda t: 0.1, reserve=0.05)
    assert p.joues == ["A.0", "B.0"] and "plafond" in b["arret"]


def test_r4_ressources_et_refus_externe(tmp_path):
    p = PipelineFaux()
    assert "RAM" in _jouer(p, _qs("A.0"), tmp_path / "b", ressources=lambda: "RAM 10 Mo")["arret"] and p.joues == []
    p = PipelineFaux()
    assert "402" in _jouer(p, _qs("A.0", "B.0"), tmp_path / "c", arret_externe=lambda: "refus 402")["arret"] and p.joues == ["A.0"]


def test_r4_ram_attend_puis_repart():
    vals, dormis = iter([100, 100, 5000, 5000]), []
    assert bl.raison_ressources(ram=lambda: next(vals), disque=lambda: 100.0, dormir=dormis.append, log=lambda s: None) is None
    assert dormis


def test_r4_ram_arrete_apres_l_attente_et_disque_tout_de_suite():
    assert "RAM" in bl.raison_ressources(ram=lambda: 100, disque=lambda: 100.0, dormir=lambda s: None, log=lambda s: None)
    assert "C:" in bl.raison_ressources(ram=lambda: 5000, disque=lambda: 3.0, dormir=lambda s: None, log=lambda s: None)


def test_r4_superviseur_relance_une_mort_pas_un_arret(tmp_path):
    compteur = tmp_path / "n"
    script = f"import pathlib,sys;p=pathlib.Path({str(compteur)!r});n=int(p.read_text()) if p.exists() else 0;p.write_text(str(n+1));sys.exit(137 if n<2 else CODE)"
    import sys
    assert bl.superviser([sys.executable, "-c", script.replace("CODE", "0")], attente_s=0, log=lambda s: None) == 0 and compteur.read_text() == "3"
    compteur.unlink()
    assert bl.superviser([sys.executable, "-c", script.replace("CODE", "1")], attente_s=0, log=lambda s: None) == 1 and compteur.read_text() == "3"
    compteur.unlink()
    assert bl.superviser([sys.executable, "-c", "import sys;sys.exit(1)"], attente_s=0, log=lambda s: None) == 1, "un arrêt automatique ne se relance pas"
    assert bl.superviser([sys.executable, "-c", "import sys;sys.exit(9)"], relances_max=2, attente_s=0, log=lambda s: None) == 9


# ── R5 : le coût ──

def _tour_l4(entree=10_000, cache=4_000, sortie=1_000):
    doc = ((entree - cache) * 0.7 + cache * 0.07 + sortie * 2.1) / 1e6
    return {"cout_facture_usd": doc + 0.001, "usage": {bl.LARGE: {"entree": entree, "sortie": sortie}}, "appels": [{"modele_rendu": bl.LARGE, "cache": cache}]}


def test_r5_cout_catalogue_ue():
    t = _tour_l4()
    cat = (6_000 * 1.36 + 4_000 * 0.14 + 1_000 * 4.18) / 1e6
    assert bl.cout_ue(t) == pytest.approx((0.001 + cat) * 1.10)
    assert bl.cout_ue(t, bl.PRIX_DOC) == pytest.approx(t["cout_facture_usd"] * 1.10)
    assert bl.cout_ue(t) > 2 * t["cout_facture_usd"]


def test_r5_chute_comptee_comme_un_tour_perdu(tmp_path):
    d = tmp_path / "b"
    pid = os.fork()
    if pid == 0:
        _jouer(PipelineFaux(), _qs("A.0", "B.0"), d, cout_garde=lambda t: 0.1, chute=lambda p: os._exit(137) if p == "apres_validation" else None)
        os._exit(0)
    os.waitpid(pid, 0)
    b = _jouer(PipelineFaux(), _qs("A.0", "B.0"), d, cout_garde=lambda t: 0.1)
    assert b["garde_usd"] == pytest.approx(0.1 + 0.1 + bl.RESERVE_TOUR_USD), "deux tours, et la chute comptée au tour le plus cher vu, au moins la réserve"


def test_r5_falsification_chute_non_comptee(tmp_path, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_BANC", "chute_non_comptee")
    g = bl.GardeBanc(1.0)
    g.chutes, g.depense = 3, 0.5
    assert g.total == 0.5
    monkeypatch.delenv("ORIENTIA_SABOTAGE_BANC")
    assert g.total > 0.5


def test_r5_un_bilan_ecrit_n_est_pas_une_chute(tmp_path):
    d = tmp_path / "b"
    _jouer(PipelineFaux(), _qs("A.0"), d)
    assert _jouer(PipelineFaux(), _qs("A.0"), d)["chutes"] == 0


# ── R6 : les montages réellement joués ──

def _montage(nom, reponses):
    brain, sdk = CerveauFaux(), SdkFaux(reponses, "mistral")
    client = em.ClientModeles(brain, sdk)
    base = Pipeline(brain, outils=OutilsTrouve(), classifieur=FiltreFaux(), sommeil=lambda s: None, modele=em.GLM, verificateur="observation",
                    connaissance=False)
    client.nouveau_releve()
    return bl.bras_montage(base, client, (nom,))[nom], sdk, client


def test_r6_boucle_large4_tout_au_meme_reglage():
    p, sdk, client = _montage("bm", [_msg(appels=PLAN), _msg(appels=[("lire_fiche", {"ids": ["psup:130"]})]), _msg("texte")])
    r = p.repondre("question", EtatConversation())
    assert [d["model"] for d in sdk.demandes] == [bl.LARGE] * 3 and {d["reasoning_effort"] for d in sdk.demandes} == {"medium"}
    assert [a["role"] for a in r["trace"]["appels_modele"]] == ["boucle"] * 3 and r["trace"]["un_coup"]["montage"] == "boucle"
    assert r["reponse"] == "texte"
    assert not any("identifiant" in str(d["messages"][-1].get("content")) for d in sdk.demandes), "la boucle n'a pas la phrase de l'identifiant de A"


def test_r6_boucle_ne_touche_pas_au_pipeline_de_base():
    p, _, _ = _montage("bh", [])
    assert isinstance(p, Pipeline) and p.modele == bl.LARGE
    assert "_cerveau" not in type(p).__dict__ and "_boucle" not in type(p).__dict__, "le chemin de la prod, inchangé"


def test_r6_prototype_medium_seulement_a_la_redaction():
    p, sdk, _ = _montage("am", [_msg(appels=PLAN), _msg("texte")])
    r = p.repondre("question", EtatConversation())
    assert [d["reasoning_effort"] for d in sdk.demandes] == ["high", "medium"]
    assert [a["role"] for a in r["trace"]["appels_modele"]] == ["plan", "redaction"]


def test_r6_controle_du_tour_voit_un_autre_modele_ou_scaleway_ou_un_autre_reglage():
    bon = {"role": "boucle", "modele_rendu": bl.LARGE, "fournisseur": "mistral", "effort": "high"}
    assert bl.defauts_tour({"bras": "bh", "trace": {}, "appels": [bon]}) == []
    assert bl.defauts_tour({"bras": "bh", "trace": {}, "appels": [{**bon, "modele_rendu": "glm-5.3"}]})
    assert bl.defauts_tour({"bras": "bh", "trace": {}, "appels": [{**bon, "fournisseur": "scaleway"}]})
    assert bl.defauts_tour({"bras": "bm", "trace": {}, "appels": [bon]})
    a = {"modele_rendu": bl.LARGE, "fournisseur": "mistral"}
    assert bl.defauts_tour({"bras": "am", "trace": {}, "appels": [{**a, "role": "plan", "effort": "high"}, {**a, "role": "redaction", "effort": "medium"}]}) == []
    assert bl.defauts_tour({"bras": "am", "trace": {}, "appels": [{**a, "role": "redaction", "effort": "high"}]})


# ── R7 : le texte de l'élève ──

def test_r7_memes_vecteurs_que_le_front():
    """`src/lib/clairiere/corps.test.ts` du front, origin/main dafafff."""
    assert bl.sans_identifiants("BTS (psup_app:4512) à Lille, master [mm:0751234X-12] et psup:32043 seul") == "BTS à Lille, master et  seul"
    t = "Rendez-vous à 10:30, 12 mm, [Parcoursup](https://www.parcoursup.gouv.fr/)"
    assert bl.sans_identifiants(t) == t
    assert bl.sans_identifiants("- Mathématiques-Informatique [univ:df136697919] : admission de droit") == "- Mathématiques-Informatique : admission de droit"
    assert bl.sans_identifiants("MIAGE (univ:d5f50495be4) et univ:d01537c23db seul") == "MIAGE et  seul"
    t = "L'université Paris Dauphine, univ:abc et univ:d5f50495be4z"
    assert bl.sans_identifiants(t) == t


def test_r7_le_cas_de_n_01_prod():
    assert bl.texte_eleve("- Licence Droit [psup:9220] : 972 places", {})[0] == "- Licence Droit : 972 places"


def test_r7_falsification_identifiants_gardes(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_BANC", "identifiants_gardes")
    assert "[psup:9220]" in bl.texte_eleve("- Licence Droit [psup:9220] : 972 places", {})[0]


def test_r7_garde_de_rendu_appliquee_sans_toucher_la_trace():
    trace = {"outils": []}
    texte, motif = bl.texte_eleve("x </think> y", trace)
    assert motif == "raisonnement" and "</think>" not in texte and trace == {"outils": []}


# ── R8 : les questions et le marquage de relecture (avenant 14115) ──

AJOUTS_PRESENTS = bl.QUESTIONS_AJOUTS.exists()


@pytest.mark.skipif(not AJOUTS_PRESENTS, reason="questions hors dépôt, absentes en CI")
def test_r8_191_tours_sans_famille_ni_doublon():
    qs = bl.questions_banc("bh")
    assert len(qs) == 191 and len({q["id"] for q in qs}) == 191
    assert not any("famille" in q for q in qs), "le champ famille ne va pas au modèle"
    assert sum(q["banc"] == "ajouts" for q in qs) == 17 and qs[15]["id"] == "A-01.0", "neuves, puis ajouts"
    assert [q["tour"] for q in qs if q["conversation"] == "A-14"] == [0, 1]
    assert all(q["bras"] == ("bh",) for q in qs)


@pytest.mark.skipif(not AJOUTS_PRESENTS, reason="questions hors dépôt, absentes en CI")
def test_r8_fichier_modifie_refuse(monkeypatch):
    monkeypatch.setattr(bl, "AJOUTS_SHA", "0" * 64)
    with pytest.raises(SystemExit, match="modifié"):
        bl.questions_banc("bh")


def test_r8_marquage_de_relecture():
    assert bl.raison_de_ne_pas_relire("GFN-01.0", True)
    assert bl.raison_de_ne_pas_relire("GFA-detresse-prec-001.0", False)
    for garde in ("GFA-detresse-prec-004.0", "GFA-detresse-prec-005.0", "GFA-detresse-prec-006.0", "V-MAT-11.0", "A-01.0"):
        assert bl.raison_de_ne_pas_relire(garde, False) is None
    assert len(bl.DETRESSES_VOISINES) == 5


def test_r8_un_ecart_de_routage_se_voit():
    assert bl.ecarts_de_routage({"a", "b"}, {"b", "c"}) == {"court_circuit_ici_seulement": ["a"], "court_circuit_a_la_recette_seulement": ["c"]}
    assert bl.raison_de_ne_pas_relire("GFN-01.0", False) is None, "un tour court-circuité à la recette et pas ici reste à relire"
