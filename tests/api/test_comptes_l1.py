"""L1 du chantier comptes (docs/comptes/CONTRACT.md) : billet, verrou par sujet, arrêt après le filtre, budget, avis, titre.

Aucun appel au modèle : le pipeline et le classifieur sont doublés. Chaque garantie a son levier `ORIENTIA_SABOTAGE_PROD` et un
test qui exige le comportement fautif quand on le pose (règle 9).
"""
from __future__ import annotations

import asyncio
import json
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.api import avis, billet, budget, court, garde_filtre, server
from src.api import v2 as sv2
from src.v2.conversations import Memoire
from src.v2.pipeline import PanneModele
from src.v2.routeur import Routage

RACINE = Path(__file__).resolve().parents[2]
V = json.loads((RACINE / "docs/comptes/CONTRACT-vecteurs.json").read_text(encoding="utf-8"))
CID = V["cid"]
SUJET = "sujetBBBBBBBBBBBBBBBBBBBBBBBBBBB"
QUESTION = "Quelles licences d'informatique près de Lille ?"
NORMAL = Routage("in_scope", "formations", "llm")
CRISE = Routage("urgent", "vital", "regex", "Texte de crise figé", "fort")
SALUT = Routage("greeting", "bonjour", "regex", "Bonjour, je suis Claire.")
HORS = Routage("out_of_scope", "cuisine", "llm", "Hors de mon sujet.")
LEGER = Routage("in_scope", "fatigue", "llm", None, "leger", (), "doux")
FORT = Routage("in_scope", "dévalorisation", "regex_mal_etre", None, "fort", ("m",), "complet")


class Releve:
    appels = ()

    def par_modele(self):
        return {"zai-glm-5-3": {"appels": 1, "entree": 100_000, "sortie": 0, "non_mesures": 0}}   # 0,14 USD


class ClientFaux:
    def nouveau_releve(self):
        return Releve()


class Classifieur:
    def __init__(self, scope):
        self.scope, self.appels = scope, 0

    def classify(self, question, history=None):
        self.appels += 1
        return self.scope


class Pipeline:
    """Reproduit l'ordre de `Pipeline._repondre` : le message noté, le filtre, le court-circuit, puis le cerveau."""

    def __init__(self, scope, dormir=0.0, panne=False):
        self.classifieur, self.dormir, self.panne, self.cerveau = Classifieur(scope), dormir, panne, 0

    def repondre(self, message, etat, on_etape=None):
        etat.messages_eleve.append(message)
        scope = self.classifieur.classify(message, history=None)
        filtre = {"label": scope.label, "mal_etre": scope.mal_etre, "encart": scope.encart}
        if scope.label != "in_scope":
            return {"reponse": scope.pre_written_response, "sources": [], "trace": {"court_circuit": True, "filtre": filtre}}
        self.cerveau += 1
        if self.dormir:
            time.sleep(self.dormir)
        if self.panne:
            e = PanneModele("panne simulée")
            e.trace = {"filtre": filtre}
            raise e
        return {"reponse": "Réponse du cerveau.", "sources": [], "trace": {"court_circuit": False, "filtre": filtre}}


class Outils:
    par_id: dict = {}


def service(pipeline) -> sv2.ServiceV2:
    return sv2.ServiceV2(outils=Outils(), fabriquer=lambda: (ClientFaux(), pipeline), memoire=Memoire(), empreinte={"src_v2_sha": "x"})


def charge(tour="tourAAAAAAAAAAAAAAAAAAAAAAAAAAAA", sujet=SUJET, cid=CID, classe="gratuit", mode="complet", **extra) -> dict:
    t = int(time.time())
    return {"v": 1, "tour_id": tour, "sujet": sujet, "cid": cid, "classe": classe, "mode": mode, "iat": t, "exp": t + 200, **extra}


@pytest.fixture(autouse=True)
def env(monkeypatch):
    for nom in ("ORIENTIA_API_KEY", "ORIENTIA_SABOTAGE_PROD", "ORIENTIA_BILLET", "CLAIRIERE_BILLET_SECRET_PRECEDENT",
                "CLAIRIERE_SITE_URL", "CLAIRIERE_AVIS_SECRET"):
        monkeypatch.delenv(nom, raising=False)
    monkeypatch.setenv("CLAIRIERE_BILLET_SECRET", V["secrets_de_test"]["billet"])
    server._rate_buckets.clear()


def trames(corps: str) -> list[dict]:
    return [json.loads(b[6:]) for b in corps.split("\n\n") if b.startswith("data: ")]


def poster(client, ch=None, question=QUESTION, cid=CID, **extra):
    entetes = {"x-clairiere-billet": billet.signer(ch)} if ch else {}
    return client.post("/v2/answer/stream", json={"question": question, "conversation_id": cid, **extra}, headers=entetes)


def monter(monkeypatch, scope=NORMAL, **kw):
    p = Pipeline(scope, **kw)
    monkeypatch.setattr(server, "_v2", service(p))
    return TestClient(server.app), p


# ─────────────────────────── Vecteurs du billet ───────────────────────────


@pytest.mark.parametrize("v", V["billets"], ids=lambda v: v["id"])
def test_vecteurs_billet(v, monkeypatch):
    monkeypatch.setenv("CLAIRIERE_BILLET_SECRET_PRECEDENT", V["secrets_de_test"]["billet_precedent"])
    if v["valide"]:
        b = billet.verifier(v["billet"], CID, maintenant=V["maintenant"])
        assert (b.tour_id, b.sujet, b.classe, b.mode) == tuple(v["charge"][k] for k in ("tour_id", "sujet", "classe", "mode"))
    else:
        with pytest.raises(billet.BilletRefuse) as e:
            billet.verifier(v["billet"], CID, maintenant=V["maintenant"])
        assert e.value.motif == v["motif"]


def test_compte_de_vecteurs():
    # Une preuve sur zéro élément doit échouer : le fichier porte bien des refus et des acceptations.
    assert sum(v["valide"] for v in V["billets"]) == 6 and sum(not v["valide"] for v in V["billets"]) == 12


def test_levier_signature_non_verifiee(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "billet_non_verifie")
    r1 = next(v for v in V["billets"] if v["id"] == "R1")
    assert billet.verifier(r1["billet"], CID, maintenant=V["maintenant"]).tour_id


def test_sans_secret_tout_est_refuse(monkeypatch):
    monkeypatch.delenv("CLAIRIERE_BILLET_SECRET")
    b1 = next(v for v in V["billets"] if v["id"] == "B1")
    with pytest.raises(billet.BilletRefuse) as e:
        billet.verifier(b1["billet"], CID, maintenant=V["maintenant"])
    assert e.value.motif == "secret_absent"


# ─────────────────────────── États de la vérification ───────────────────────────


@pytest.mark.parametrize("valeur,etat,anomalie", [(None, "verifie", False), ("off", "off", False), ("verifie", "verifie", False),
                                                  ("exige", "exige", False), ("exigee", "exige", True), ("", "verifie", False)])
def test_etat_verification(monkeypatch, valeur, etat, anomalie):
    if valeur is not None:
        monkeypatch.setenv("ORIENTIA_BILLET", valeur)
    e = billet.etat_verification()
    assert e["etat"] == etat and bool(e["anomalie"]) == anomalie


def test_bonne_cle_sans_billet_refusee_en_exige(monkeypatch):
    monkeypatch.setenv("ORIENTIA_API_KEY", "la-bonne-cle")
    monkeypatch.setenv("ORIENTIA_BILLET", "exige")
    client, p = monter(monkeypatch)
    r = client.post("/v2/answer/stream", json={"question": QUESTION, "conversation_id": CID}, headers={"authorization": "Bearer la-bonne-cle"})
    assert r.status_code == 401 and r.json()["code"] == "BILLET_INVALIDE" and p.cerveau == 0


def test_motif_jamais_dans_la_reponse(monkeypatch):
    client, _ = monter(monkeypatch)
    r = client.post("/v2/answer/stream", json={"question": QUESTION, "conversation_id": CID}, headers={"x-clairiere-billet": "v1.abc.def"})
    assert r.status_code == 401 and "signature" not in r.text and "forme" not in r.text


def test_sans_billet_tolere_en_verifie(monkeypatch):
    client, p = monter(monkeypatch)
    r = poster(client)
    assert r.status_code == 200 and p.cerveau == 1 and "sensible" not in trames(r.text)[-1]


def test_billet_faux_refuse_meme_en_verifie(monkeypatch):
    client, p = monter(monkeypatch)
    r = client.post("/v2/answer/stream", json={"question": QUESTION, "conversation_id": CID},
                    headers={"x-clairiere-billet": billet.signer(charge(), "autre-secret")})
    assert r.status_code == 401 and p.cerveau == 0


def test_autre_conversation_refusee(monkeypatch):
    client, p = monter(monkeypatch)
    assert poster(client, charge(cid="autre-conversation-000")).status_code == 401 and p.cerveau == 0


def test_off_ne_lit_rien(monkeypatch):
    monkeypatch.setenv("ORIENTIA_BILLET", "off")
    client, _ = monter(monkeypatch)
    r = client.post("/v2/answer/stream", json={"question": QUESTION, "conversation_id": CID}, headers={"x-clairiere-billet": "n'importe quoi"})
    assert r.status_code == 200


# ─────────────────────────── Une seule fois, verrous ───────────────────────────


def test_billet_rejoue_refuse(monkeypatch):
    client, p = monter(monkeypatch)
    ch = charge()
    assert poster(client, ch).status_code == 200
    r = poster(client, ch)
    assert r.status_code == 409 and r.json()["code"] == "BILLET_DEJA_UTILISE" and p.cerveau == 1


def test_levier_billet_rejouable(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "billet_rejouable")
    client, p = monter(monkeypatch)
    ch = charge()
    assert poster(client, ch).status_code == 200 and poster(client, ch).status_code == 200 and p.cerveau == 2


def _deux_en_meme_temps(client, ch1, ch2, **kw2):
    res = {}
    t = threading.Thread(target=lambda: res.update(a=poster(client, ch1)))
    t.start()
    time.sleep(0.15)
    res["b"] = poster(client, ch2, **kw2)
    t.join()
    return res["a"], res["b"]


def test_verrou_par_sujet_entre_deux_conversations(monkeypatch):
    client, p = monter(monkeypatch, dormir=0.5)
    a, b = _deux_en_meme_temps(client, charge(tour="tour-un-000000"), charge(tour="tour-deux-0000", cid="autre-conversation-001"), cid="autre-conversation-001")
    assert a.status_code == 200 and b.status_code == 409 and b.json()["code"] == "COMPTE_OCCUPE" and p.cerveau == 1
    # Le verrou se rend à la fin du tour, et le 409 n'a consommé ni le tour ni le budget.
    time.sleep(0.05)
    assert poster(client, charge(tour="tour-deux-0000", cid="autre-conversation-001"), cid="autre-conversation-001").status_code == 200


def test_levier_verrou_sujet_absent(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "verrou_sujet_absent")
    client, p = monter(monkeypatch, dormir=0.5)
    a, b = _deux_en_meme_temps(client, charge(tour="tour-un-000000"), charge(tour="tour-deux-0000", cid="autre-conversation-001"), cid="autre-conversation-001")
    assert a.status_code == 200 and b.status_code == 200 and p.cerveau == 2


def test_409_de_conversation_ne_consomme_pas_le_tour(monkeypatch):
    client, _ = monter(monkeypatch, dormir=0.5)
    a, b = _deux_en_meme_temps(client, charge(tour="tour-un-000000", sujet="sujet-un-00000"), charge(tour="tour-deux-0000", sujet="sujet-deux-000"))
    assert a.status_code == 200 and b.status_code == 409 and b.json()["code"] == "CONVERSATION_OCCUPEE"
    time.sleep(0.05)
    assert poster(client, charge(tour="tour-deux-0000", sujet="sujet-deux-000")).status_code == 200


def test_debit_par_sujet(monkeypatch):
    client, _ = monter(monkeypatch)
    for i in range(10):
        assert poster(client, charge(tour=f"tour-debit-{i:04d}"), cid=CID).status_code == 200
    assert poster(client, charge(tour="tour-debit-0011")).status_code == 429
    assert poster(client, charge(tour="tour-debit-0012", sujet="sujet-autre-00")).status_code == 200


def test_trop_de_tours_en_vol_503(monkeypatch):
    monkeypatch.setenv("ORIENTIA_TOURS_MAX", "1")
    monkeypatch.setattr(server, "_budget", budget.Budget(dossier=server._budget.dossier, alerter=lambda *_: None))
    client, _ = monter(monkeypatch, dormir=0.5)
    a, b = _deux_en_meme_temps(client, charge(tour="tour-un-000000", sujet="sujet-un-00000"),
                               charge(tour="tour-deux-0000", sujet="sujet-deux-000", cid="autre-conversation-001"), cid="autre-conversation-001")
    assert a.status_code == 200 and b.status_code == 503
    assert server._budget.tours_en_vol == 0 and server._v2._sujets == set() and server._v2._occupees == set()


# ─────────────────────────── Arrêt après le filtre : la table du contrat, 3.3 ───────────────────────────

CAS = [("complet", NORMAL, "cerveau"), ("complet", FORT, "cerveau"), ("complet", CRISE, "court"), ("complet", SALUT, "court"), ("complet", HORS, "court"),
       ("quota", NORMAL, "mur"), ("quota", LEGER, "cerveau"), ("quota", FORT, "cerveau"), ("quota", CRISE, "court"), ("quota", SALUT, "court"), ("quota", HORS, "court"),
       ("pause", NORMAL, "mur"), ("pause", LEGER, "aide"), ("pause", FORT, "aide"), ("pause", CRISE, "court"), ("pause", SALUT, "court"), ("pause", HORS, "court")]


@pytest.mark.parametrize("mode,scope,attendu", CAS, ids=lambda x: x if isinstance(x, str) else x.label + "-" + x.mal_etre)
def test_table_du_filtre(monkeypatch, mode, scope, attendu):
    client, p = monter(monkeypatch, scope)
    r = poster(client, charge(mode=mode, motif_pause="quarante" if mode == "pause" else None))
    t = trames(r.text)
    assert r.status_code == 200 and p.classifieur.appels == 1
    types = [x["type"] for x in t]
    if attendu == "mur":
        assert types == ["mur"] and p.cerveau == 0
        assert t[0]["code"] == ("PAUSE" if mode == "pause" else "QUOTA_EPUISE")
    elif attendu == "cerveau":
        assert p.cerveau == 1 and types[-1] == "done" and "mur" not in types
    elif attendu == "aide":
        assert p.cerveau == 0 and types[-1] == "done" and "mur" not in types
        token = next(x for x in t if x["type"] == "token")["content"]
        assert t[-1]["court_circuit"] is True and t[-1]["aide"] and t[-1]["aide"]["texte"] in token and t[-1]["sensible"] is True
    else:
        assert p.cerveau == 0 and types[-1] == "done" and t[-1]["court_circuit"] is True
        assert next(x for x in t if x["type"] == "token")["content"] == scope.pre_written_response


@pytest.mark.parametrize("classe,mode,motif,code,motif_attendu", [("sans_compte", "quota", None, "COMPTE_REQUIS", None), ("gratuit", "quota", None, "QUOTA_EPUISE", None),
                                                                  ("premium", "pause", "quarante", "PAUSE", "quarante"), ("gratuit", "pause", "blocage", "PAUSE", "blocage"),
                                                                  ("sans_compte", "pause", "indisponible", "PAUSE", "indisponible"), ("gratuit", "pause", None, "PAUSE", "budget")])
def test_codes_du_mur(monkeypatch, classe, mode, motif, code, motif_attendu):
    client, _ = monter(monkeypatch)
    extra = {"motif_pause": motif} if motif else {}
    t = trames(poster(client, charge(classe=classe, mode=mode, **extra)).text)
    assert t[0]["type"] == "mur" and t[0]["code"] == code and t[0]["motif"] == motif_attendu and len(t) == 1


EN_PANNE = Routage("in_scope", "filtre en erreur : TimeoutError", "fallback_in_scope")


@pytest.mark.parametrize("v", V["murs"], ids=lambda v: f"{v['classe']}-{v['mode']}-{v['filtre']}")
def test_vecteurs_mur(monkeypatch, v):
    client, p = monter(monkeypatch, EN_PANNE if v["filtre"] == "en_panne" else NORMAL)
    t = trames(poster(client, charge(classe=v["classe"], mode=v["mode"])).text)
    assert len(t) == 1 and {k: t[0][k] for k in v["trame"]} == v["trame"] and p.cerveau == 0


def test_compte_de_vecteurs_mur():
    assert sum(v["filtre"] == "en_panne" for v in V["murs"]) == 3 and sum(v["filtre"] == "normal" for v in V["murs"]) == 2


@pytest.mark.parametrize("mode", ["quota", "pause"])
def test_levier_panne_sans_aide(monkeypatch, mode):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "panne_sans_aide")
    client, _ = monter(monkeypatch, EN_PANNE)
    t = trames(poster(client, charge(mode=mode)).text)
    assert t[0]["type"] == "mur" and t[0]["aide"] is False


def test_vrai_repli_du_filtre_donne_l_aide(monkeypatch):
    """Le vrai routeur, client qui lève : la forme réelle du repli, pas une valeur inventée par le test."""
    from src.v2.routeur import RouteurV2j

    class ClientEnPanne:
        class chat:
            @staticmethod
            def complete(**_):
                raise TimeoutError("filtre muet")

    scope = RouteurV2j(client=ClientEnPanne()).classify("Quelles licences d'informatique près de Lille ?")
    assert scope.label == "in_scope" and garde_filtre.filtre_en_panne(scope) is True
    assert garde_filtre.filtre_en_panne(RouteurV2j(client=None).classify("Quelles licences d'informatique ?")) is True


def test_reponse_illisible_du_filtre_donne_l_aide():
    from types import SimpleNamespace

    from src.v2.routeur import RouteurV2j

    class ClientIllisible:
        class chat:
            @staticmethod
            def complete(**_):
                return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="pas du json"))])

    scope = RouteurV2j(client=ClientIllisible()).classify("Quelles licences d'informatique près de Lille ?")
    assert scope.label == "in_scope" and scope.via == "llm" and garde_filtre.filtre_en_panne(scope) is True
    assert garde_filtre.filtre_en_panne(NORMAL) is False


def test_en_complet_la_panne_du_filtre_va_au_cerveau(monkeypatch):
    client, p = monter(monkeypatch, EN_PANNE)
    assert trames(poster(client, charge()).text)[-1]["type"] == "done" and p.cerveau == 1


def test_mur_ne_garde_pas_le_message_en_memoire(monkeypatch):
    client, _ = monter(monkeypatch)
    poster(client, charge(mode="quota"))
    etat = server._v2.memoire.etat(CID)
    assert etat.messages_eleve == [] and etat.historique == []


def test_classifieur_rendu_apres_le_tour(monkeypatch):
    client, p = monter(monkeypatch)
    origine = p.classifieur
    poster(client, charge(mode="quota"))
    assert p.classifieur is origine


def test_levier_mur_ouvert(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "mur_ouvert")
    client, p = monter(monkeypatch)
    t = trames(poster(client, charge(mode="quota")).text)
    assert p.cerveau == 1 and t[-1]["type"] == "done"


@pytest.mark.parametrize("scope", [CRISE, FORT, LEGER], ids=["crise", "fort", "leger"])
@pytest.mark.parametrize("mode", ["quota", "pause"])
def test_levier_detresse_au_mur(monkeypatch, scope, mode):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "detresse_au_mur")
    client, _ = monter(monkeypatch, scope)
    assert trames(poster(client, charge(mode=mode)).text)[0]["type"] == "mur"


def test_aide_seule_avec_les_vrais_textes():
    r = garde_filtre.resultat_aide_seule("je me sens nul, une autre voie ?", FORT)
    assert "Besoin d'en parler" in r["reponse"] and r["aide"]["niveau"] == "fort" and r["trace"]["court_circuit"] is True


# ─────────────────────────── Budget ───────────────────────────


def horloge(texte):
    return lambda: datetime.fromisoformat(texte).astimezone(timezone.utc)


def un_budget(tmp_path, h="2026-11-05T12:00:00+01:00", alertes=None, **env):
    return budget.Budget(dossier=tmp_path, horloge=horloge(h), alerter=(lambda c, t: alertes.append(c)) if alertes is not None else (lambda *_: None))


def test_ordre_de_pause(tmp_path):
    b = un_budget(tmp_path)
    b.compter(14.0)
    assert b.permet("sans_compte") and b.permet("gratuit")
    b.compter(1.0)   # 15 USD : la moitié de 30
    assert not b.permet("sans_compte") and b.permet("gratuit") and b.permet("premium")
    b.compter(9.0)   # 24 USD
    assert not b.permet("gratuit") and b.permet("premium")
    b.compter(6.0)
    assert not b.permet("premium") and not b.permet("temoin")


def test_reservation_compte_les_tours_en_vol(tmp_path):
    b = un_budget(tmp_path)
    b.compter(14.0)
    r = b.ouvrir("sans_compte", "complet")     # 14 + 0,50 : reste sous 15
    assert r.mode == "complet"
    r2 = b.ouvrir("sans_compte", "complet")    # 14,50 + 0,50 : atteint 15
    assert r2.mode == "complet"
    r3 = b.ouvrir("sans_compte", "complet")
    assert r3.mode == "pause" and r3.motif == "budget" and r3.reserve_usd == budget.RESERVE_FILTRE_USD
    for x, c in ((r, 0.1), (r2, 0.1), (r3, 0.0)):
        b.solder(x, c)
    assert b.en_vol_usd == 0 and b.tours_en_vol == 0 and round(b.depense, 2) == 14.2


def test_un_tour_en_vol_ne_passe_pas_pour_une_depense(tmp_path, monkeypatch):
    """Vu au témoin navigateur du 05/11 : près du plafond, la réservation d'un tour faisait refuser son propre titre."""
    monkeypatch.setenv("ORIENTIA_BUDGET_JOUR_USD", "0.6")
    b = un_budget(tmp_path)
    r = b.ouvrir("gratuit", "complet")
    assert r.mode == "complet" and b.en_vol_usd == 0.5
    assert b.permet("gratuit") and b.sante()["classes_en_pause"] == []
    # Mais un second tour, lui, voit le premier : c'est tout le rôle de la réservation.
    assert b.ouvrir("gratuit", "complet").mode == "pause"


def test_cout_inconnu_compte_le_maximum(tmp_path):
    b = un_budget(tmp_path)
    b.solder(b.ouvrir("gratuit", "complet"), None)
    assert b.depense == budget.RESERVE_TOUR_USD


def test_solde_une_seule_fois(tmp_path):
    b = un_budget(tmp_path)
    r = b.ouvrir("gratuit", "complet")
    b.solder(r, 0.2)
    b.solder(r, 0.2)
    assert round(b.depense, 2) == 0.2


def test_jour_de_paris(tmp_path):
    # 23h30 UTC le 05/11, c'est le 06/11 à Paris : le compteur repart.
    b = un_budget(tmp_path, "2026-11-05T22:30:00+00:00")
    b.compter(5.0)
    assert b.jour == "2026-11-05"
    b.horloge = horloge("2026-11-05T23:30:00+00:00")
    assert b.sante()["jour"] == "2026-11-06" and b.sante()["depense_usd"] == 0.0


def test_etat_relu_au_redemarrage(tmp_path):
    a = un_budget(tmp_path)
    a.compter(12.5)
    assert un_budget(tmp_path).depense == 12.5
    assert un_budget(tmp_path, "2026-11-06T12:00:00+01:00").depense == 0.0   # autre jour : le compte repart


def test_levier_budget_oublie(tmp_path, monkeypatch):
    a = un_budget(tmp_path)
    a.compter(12.5)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "budget_oublie")
    assert un_budget(tmp_path).depense == 0.0


def test_levier_budget_inerte(tmp_path, monkeypatch):
    b = un_budget(tmp_path)
    b.compter(100.0)
    assert not b.permet("premium")
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "budget_inerte")
    assert b.permet("sans_compte") and b.ouvrir("sans_compte", "complet").mode == "complet"


def test_levier_cout_ignore(tmp_path, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "cout_ignore")
    b = un_budget(tmp_path)
    b.solder(b.ouvrir("gratuit", "complet"), 5.0)
    assert b.depense == 0.0


def test_alertes_une_fois_par_seuil(tmp_path):
    vues: list[str] = []
    b = un_budget(tmp_path, alertes=vues)
    b.compter(16.0)
    b.compter(0.1)
    b.compter(9.0)
    b.compter(6.0)
    b.ouvrir("gratuit", "complet")
    b.ouvrir("gratuit", "complet")
    assert vues == ["seuil:50", "seuil:80", "seuil:100", "pause:gratuit"]
    # Relu au redémarrage : pas de seconde alerte le même jour.
    vues2: list[str] = []
    un_budget(tmp_path, alertes=vues2).compter(0.1)
    assert vues2 == []


@pytest.mark.parametrize("valeur", ["abc", "-3", "0"])
def test_plafond_illisible_garde_30_et_le_dit(tmp_path, monkeypatch, valeur):
    monkeypatch.setenv("ORIENTIA_BUDGET_JOUR_USD", valeur)
    b = un_budget(tmp_path)
    assert b.plafond == 30.0 and "ORIENTIA_BUDGET_JOUR_USD" in b.sante()["anomalie"]


def test_ecriture_impossible_garde_le_compte_et_le_dit(tmp_path):
    (tmp_path / "fichier").write_text("x")
    b = budget.Budget(dossier=tmp_path / "fichier" / "sous", alerter=lambda *_: None)
    b.compter(1.0)
    assert b.depense == 1.0 and "non écrit" in b.sante()["anomalie"]


def test_route_budget_atteint_mur_et_crise_servie(monkeypatch):
    client, p = monter(monkeypatch)
    server._budget.compter(24.0)
    t = trames(poster(client, charge(classe="gratuit")).text)
    assert t[0]["type"] == "mur" and t[0]["code"] == "PAUSE" and t[0]["motif"] == "budget" and p.cerveau == 0
    client, p = monter(monkeypatch, CRISE)
    t = trames(poster(client, charge(classe="gratuit", tour="tour-crise-0000")).text)
    assert t[-1]["type"] == "done" and next(x for x in t if x["type"] == "token")["content"] == CRISE.pre_written_response


def test_route_le_cout_reel_entre_au_budget(monkeypatch):
    client, _ = monter(monkeypatch)
    poster(client, charge())
    assert server._budget.depense == pytest.approx(0.14) and server._budget.tours_en_vol == 0


def test_route_sans_billet_passe_aussi_par_le_budget(monkeypatch):
    client, _ = monter(monkeypatch)
    server._budget.compter(24.0)
    assert trames(poster(client).text)[0]["code"] == "PAUSE"


def test_eleve_parti_le_cout_entre_quand_meme(monkeypatch):
    p = Pipeline(NORMAL, dormir=0.2)
    s = service(p)
    envoyes: list[dict] = []
    monkeypatch.setenv("CLAIRIERE_SITE_URL", "http://site.test")
    monkeypatch.setenv("CLAIRIERE_AVIS_SECRET", V["secrets_de_test"]["avis"])
    monkeypatch.setattr(avis, "envoyer", lambda **k: envoyes.append(k))
    b = server._budget

    async def scenario():
        r = b.ouvrir("gratuit", "complet")
        c = sv2.ContexteTour(reservation=r, budget=b, sujet=SUJET, tour_id="tour-parti-0000", avec_billet=True)
        s.prendre(CID), s.prendre_sujet(SUJET)
        tour = sv2.lancer(s, QUESTION, CID, None, c)
        gen = sv2.flux(s, tour, CID, "tour-parti-0000")
        await gen.aclose()                     # l'élève part : le générateur n'a jamais été lu
        await asyncio.wait_for(asyncio.shield(tour.tache), 5)
        await asyncio.sleep(0)
        return tour

    asyncio.run(scenario())
    # Générateur jamais démarré : son `finally` ne s'exécute pas. L'avis de ce cas part après le délai, testé plus bas.
    assert b.depense == pytest.approx(0.14) and SUJET not in s._sujets and CID not in s._occupees


# ─────────────────────────── Avis ───────────────────────────


@pytest.mark.parametrize("v", V["avis"], ids=lambda v: v["id"])
def test_vecteurs_avis(v):
    t = int(v["signature"].split(",")[0][2:])
    attendu = avis.signature(v["corps"], t, V["secrets_de_test"]["avis"])
    bon = attendu == v["signature"] and abs(V["maintenant"] - t) <= 300
    assert bon == v["valide"]


def _avis_de(monkeypatch, scope=NORMAL, ch=None, **kw) -> list[dict]:
    envoyes: list[dict] = []
    monkeypatch.setattr(avis, "envoyer", lambda **k: envoyes.append(k))
    client, _ = monter(monkeypatch, scope, **kw)
    poster(client, ch or charge())
    for _ in range(50):
        if envoyes:
            break
        time.sleep(0.01)
    return envoyes


@pytest.mark.parametrize("scope,ch,fin,cc,sens", [
    (NORMAL, None, "normale", False, False), (CRISE, None, "normale", True, True), (SALUT, None, "normale", True, False),
    (FORT, None, "normale", False, True), (LEGER, None, "normale", False, True),
    (NORMAL, {"mode": "quota"}, "mur", False, False), (FORT, {"mode": "pause"}, "aide_seule", True, True)], ids=["normal", "crise", "salut", "fort", "leger", "mur", "aide"])
def test_avis_selon_le_tour(monkeypatch, scope, ch, fin, cc, sens):
    e = _avis_de(monkeypatch, scope, charge(**(ch or {})))
    assert len(e) == 1 and e[0]["fin"] == fin and e[0]["court_circuit"] is cc and e[0]["sensible"] is sens
    assert e[0]["tour_id"] and e[0]["sujet"] == SUJET and e[0]["version"] == sv2.VERSION


def test_avis_panne_garde_le_sensible(monkeypatch):
    e = _avis_de(monkeypatch, FORT, panne=True)
    assert e[0]["fin"] == "erreur" and e[0]["erreur"] == "MODELE_EN_PANNE" and e[0]["sensible"] is True


def test_pas_d_avis_sans_billet(monkeypatch):
    envoyes: list[dict] = []
    monkeypatch.setattr(avis, "envoyer", lambda **k: envoyes.append(k))
    client, _ = monter(monkeypatch)
    poster(client)
    time.sleep(0.05)
    assert envoyes == []


def _flux_quitte(monkeypatch, sabotage=None):
    if sabotage:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", sabotage)
    envoyes: list[dict] = []
    monkeypatch.setattr(avis, "envoyer", lambda **k: envoyes.append(k))
    p = Pipeline(NORMAL, dormir=0.1)
    s = service(p)
    b = server._budget

    async def scenario():
        r = b.ouvrir("gratuit", "complet")
        c = sv2.ContexteTour(reservation=r, budget=b, sujet=SUJET, tour_id="tour-parti-0000", avec_billet=True)
        tour = sv2.lancer(s, QUESTION, CID, None, c)
        gen = sv2.flux(s, tour, CID, "tour-parti-0000")
        attente = asyncio.ensure_future(gen.__anext__())   # lu puis quitté avant la dernière trame
        await asyncio.sleep(0.02)
        attente.cancel()
        try:
            await attente
        except (asyncio.CancelledError, StopAsyncIteration):
            pass
        await gen.aclose()
        await asyncio.wait_for(asyncio.shield(tour.tache), 5)
        await asyncio.sleep(0.01)
        return tour

    return asyncio.run(scenario()), envoyes


def test_avis_eleve_parti(monkeypatch):
    _, e = _flux_quitte(monkeypatch)
    assert len(e) == 1 and e[0]["fin"] == "quitte" and e[0]["cout_usd"] == pytest.approx(0.14)


def _flux_lu_jusqu_au_texte(monkeypatch, sabotage=None):
    """L'élève reçoit le texte, puis coupe avant `done` (décision 14329 de Matteo : il compte)."""
    if sabotage:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", sabotage)
    envoyes: list[dict] = []
    monkeypatch.setattr(avis, "envoyer", lambda **k: envoyes.append(k))
    s = service(Pipeline(NORMAL))
    b = server._budget

    async def scenario():
        c = sv2.ContexteTour(reservation=b.ouvrir("gratuit", "complet"), budget=b, sujet=SUJET, tour_id="tour-parti-0000", avec_billet=True)
        tour = sv2.lancer(s, QUESTION, CID, None, c)
        gen = sv2.flux(s, tour, CID, "tour-parti-0000")
        async for t in gen:
            if '"token"' in str(t):
                break
        await gen.aclose()
        await asyncio.wait_for(asyncio.shield(tour.tache), 5)
        await asyncio.sleep(0.01)

    asyncio.run(scenario())
    return envoyes


def test_avis_quitte_avant_le_texte_ne_le_dit_pas(monkeypatch):
    _, e = _flux_quitte(monkeypatch)
    assert e[0]["fin"] == "quitte" and e[0]["texte_envoye"] is False


def test_avis_quitte_apres_le_texte_le_dit(monkeypatch):
    e = _flux_lu_jusqu_au_texte(monkeypatch)
    assert len(e) == 1 and e[0]["fin"] == "quitte" and e[0]["texte_envoye"] is True


def test_levier_texte_non_note(monkeypatch):
    e = _flux_lu_jusqu_au_texte(monkeypatch, "texte_non_note")
    assert e[0]["fin"] == "quitte" and e[0]["texte_envoye"] is False


def test_levier_avis_perdu(monkeypatch):
    _, e = _flux_quitte(monkeypatch, "avis_perdu")
    assert e == []


def test_avis_generateur_jamais_lu_part_apres_le_delai(monkeypatch):
    monkeypatch.setattr(sv2, "DELAI_AVIS_QUITTE_S", 0.05)
    envoyes: list[dict] = []
    monkeypatch.setattr(avis, "envoyer", lambda **k: envoyes.append(k))
    s = service(Pipeline(NORMAL))
    b = server._budget

    async def scenario():
        c = sv2.ContexteTour(reservation=b.ouvrir("gratuit", "complet"), budget=b, sujet=SUJET, tour_id="tour-parti-0000", avec_billet=True)
        tour = sv2.lancer(s, QUESTION, CID, None, c)
        await asyncio.wait_for(asyncio.shield(tour.tache), 5)
        await asyncio.sleep(0.2)

    asyncio.run(scenario())
    assert [x["fin"] for x in envoyes] == ["quitte"]


def test_corps_de_l_avis_liste_fermee():
    corps = json.loads(avis.corps_avis(tour_id="t", sujet="s", fin="normale", question="SECRET", reponse="SECRET", texte="SECRET"))
    assert set(corps) == set(avis.CLES) and "SECRET" not in json.dumps(corps)


def test_avis_aucun_envoi_sans_url(monkeypatch):
    assert avis.envoyer(tour_id="t") is False


def test_alerte_transmise_au_site_signee(monkeypatch):
    from src.api import alertes
    monkeypatch.setenv("CLAIRIERE_SITE_URL", "http://site.test")
    monkeypatch.setenv("CLAIRIERE_AVIS_SECRET", V["secrets_de_test"]["avis"])
    vus = []
    monkeypatch.setattr(avis, "_poster", lambda u, c, e: vus.append((u, c, e)) or 200)
    assert avis.envoyer_alerte("seuil:50", "Clairière : 50 %", synchrone=True) is True
    u, c, e = vus[0]
    assert u == "http://site.test/api/v1/moteur/alerte" and json.loads(c) == {"seuil": "seuil:50", "texte": "Clairière : 50 %"}
    assert e == avis.signature(c, int(e.split(",")[0][2:]), V["secrets_de_test"]["avis"])
    monkeypatch.setattr(avis, "_poster", lambda *_: (_ for _ in ()).throw(OSError("réseau")))
    alertes.alerter("seuil:80", "x")    # une alerte qui échoue ne lève jamais


def test_alerte_sans_site_ne_part_pas(monkeypatch):
    assert avis.envoyer_alerte("seuil:50", "x", synchrone=True) is False


def test_avis_essais_et_signature(monkeypatch):
    monkeypatch.setenv("CLAIRIERE_SITE_URL", "http://site.test/")
    monkeypatch.setenv("CLAIRIERE_AVIS_SECRET", V["secrets_de_test"]["avis"])
    vus: list[tuple] = []
    reponses = [OSError("réseau"), 500, 200]

    def poster_faux(url, corps, entete):
        vus.append((url, corps, entete))
        r = reponses.pop(0)
        if isinstance(r, Exception):
            raise r
        return r

    monkeypatch.setattr(avis, "_poster", poster_faux)
    assert avis.envoyer(attendre=lambda _: None, synchrone=True, tour_id="t", sujet="s", fin="normale")
    assert len(vus) == 3 and vus[0][0] == "http://site.test/api/v1/moteur/avis"
    t = int(vus[2][2].split(",")[0][2:])
    assert vus[2][2] == avis.signature(vus[2][1], t, V["secrets_de_test"]["avis"])


# ─────────────────────────── Titre et résumé ───────────────────────────


def court_poster(client, usage="titre", ch=None):
    entetes = {"x-clairiere-billet": billet.signer(ch)} if ch else {}
    return client.post("/v2/court", json={"usage": usage, "systeme": "s", "texte": "t"}, headers=entetes)


@pytest.fixture
def modele_court(monkeypatch):
    vus = []

    def faux(systeme, texte, max_tokens):
        vus.append(texte)
        return "Un titre", 0.001

    monkeypatch.setattr(court, "appeler", faux)
    return vus


def test_titre_exige_un_tour_lance(monkeypatch, modele_court):
    client, _ = monter(monkeypatch)
    r = court_poster(client, ch=charge())
    assert r.status_code == 403 and r.json()["code"] == "TOUR_INCONNU" and modele_court == []


def test_titre_une_seule_fois_et_compte(monkeypatch, modele_court):
    client, _ = monter(monkeypatch)
    ch = charge()
    poster(client, ch)
    avant = server._budget.depense
    assert court_poster(client, ch=ch).json()["texte"] == "Un titre"
    r = court_poster(client, ch=ch)
    assert r.status_code == 409 and len(modele_court) == 1 and server._budget.depense == pytest.approx(avant + 0.001)


def test_court_budget_atteint(monkeypatch, modele_court):
    client, _ = monter(monkeypatch)
    ch = charge()
    poster(client, ch)
    server._budget.compter(30.0)
    r = court_poster(client, ch=ch)
    assert r.status_code == 429 and r.json()["code"] == "PAUSE" and modele_court == []


def test_resume_plafonne_par_sujet(monkeypatch, modele_court):
    client, _ = monter(monkeypatch)
    for i in range(court.RESUMES_PAR_JOUR):
        assert court_poster(client, "resume", charge(tour=f"tour-resume-{i:03d}")).status_code == 200
    assert court_poster(client, "resume", charge(tour="tour-resume-999")).status_code == 429
    assert court_poster(client, "resume", charge(tour="tour-resume-998", sujet="sujet-autre-00")).status_code == 200


def test_court_exige_le_billet_en_exige(monkeypatch, modele_court):
    monkeypatch.setenv("ORIENTIA_BILLET", "exige")
    client, _ = monter(monkeypatch)
    assert court_poster(client).status_code == 401 and modele_court == []


def test_court_panne_du_modele_502(monkeypatch):
    def panne(*_):
        raise RuntimeError("réseau")

    monkeypatch.setattr(court, "appeler", panne)
    client, _ = monter(monkeypatch)
    assert court_poster(client, "resume", charge()).status_code == 502


def test_court_refuse_un_usage_inconnu(monkeypatch, modele_court):
    client, _ = monter(monkeypatch)
    assert client.post("/v2/court", json={"usage": "autre", "systeme": "s", "texte": "t"}).status_code == 422


# ─────────────────────────── Historique, /health, empreinte ───────────────────────────


def test_historique_borne():
    h = [{"role": "user", "content": "x" * 9000}] * 6
    assert sum(len(m["content"]) for m in sv2.borner_historique(h)) == sv2.HISTORIQUE_MAX_CARACTERES


def test_historique_court_inchange():
    h = [{"role": "user", "content": "a"}, {"role": "assistant", "content": "b"}]
    assert sv2.borner_historique(h) == h


def test_levier_historique_non_borne(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "historique_non_borne")
    h = [{"role": "user", "content": "x" * 9000}] * 6
    assert sum(len(m["content"]) for m in sv2.borner_historique(h)) == 54_000


def test_route_ne_reprend_que_l_historique_borne(monkeypatch):
    client, _ = monter(monkeypatch)
    h = [{"role": "user", "content": "x" * 9000}] * 6
    assert poster(client, history=h).status_code == 200
    assert sum(len(m["content"]) for m in server._v2.memoire.etat(CID).historique) == sv2.HISTORIQUE_MAX_CARACTERES


def test_health_ajoute_en_dernier(monkeypatch):
    client, _ = monter(monkeypatch)
    corps = client.get("/health").json()
    cles = list(corps)
    # Fiche d'école, variante B (ordre 2026-11-21-1625) : bloc `fiche_ecole` ajouté en dernier, même convention.
    assert cles[-6:] == ["budget", "billet", "relecture", "memoire", "reprise", "fiche_ecole"] and cles.index("v2") < cles.index("mistral_cle") < cles.index("budget")
    rel = corps["relecture"]
    assert {k: rel[k] for k in ("etat", "anomalie", "secret_copie")} == {"etat": "off", "anomalie": None, "secret_copie": False}
    assert len(rel["src_relecture_sha"]) == len(rel["consigne_classement_sha"]) == 12
    assert corps["budget"]["plafond_usd"] == 30.0 and corps["billet"]["etat"] == "verifie" and corps["billet"]["secret"] is True
    assert "secret-de-test" not in json.dumps(corps)


def test_src_v2_inchange():
    """La garantie de ce lot : aucune ligne de `src/v2`, donc le cerveau mesuré reste servi."""
    assert sv2.sha_src_v2() == sv2.ATTENDU["src_v2_sha"]


# ─────────────────────────── La garde autour du vrai Pipeline, sans réseau ───────────────────────────


class ClientInterdit:
    """Le vrai `Pipeline` ne doit jamais l'appeler quand la garde l'arrête : tout appel fait rougir."""

    class chat:
        @staticmethod
        def complete(**_):
            raise AssertionError("le cerveau a été appelé")


def _vrai_pipeline(scope):
    from src.v2.pipeline import Pipeline

    from types import SimpleNamespace

    return Pipeline(ClientInterdit(), outils=SimpleNamespace(conversation=True, par_id={}), classifieur=Classifieur(scope), prompt="v10", connaissance=False, conversation=True, routeur_v2j=True)


@pytest.mark.parametrize("mode,scope,arret", [("quota", NORMAL, "mur"), ("pause", NORMAL, "mur"), ("pause", FORT, "aide_seule"), ("pause", LEGER, "aide_seule")], ids=["quota", "pause", "pause-fort", "pause-leger"])
def test_vrai_pipeline_s_arrete_sans_appeler_le_cerveau(mode, scope, arret):
    from src.v2.conversations import EtatConversation

    p = _vrai_pipeline(scope)
    p.classifieur = garde_filtre.GardeFiltre(p.classifieur, mode)
    etat = EtatConversation()
    with pytest.raises(garde_filtre.ArretFiltre) as e:
        p.repondre(QUESTION, etat)
    assert e.value.arret == arret and p._fin_tour is None and etat.historique == []


@pytest.mark.parametrize("scope", [CRISE, SALUT, HORS], ids=["crise", "salut", "hors"])
@pytest.mark.parametrize("mode", ["quota", "pause"])
def test_vrai_pipeline_sert_les_courts_circuits_au_mur(mode, scope):
    from src.v2.conversations import EtatConversation

    p = _vrai_pipeline(scope)
    p.classifieur = garde_filtre.GardeFiltre(p.classifieur, mode)
    r = p.repondre("bonjour", EtatConversation())
    assert scope.pre_written_response in r["reponse"] and r["trace"]["court_circuit"] is True


def test_vraie_trace_de_crise_est_sensible():
    from src.v2.conversations import EtatConversation

    p = _vrai_pipeline(CRISE)
    r = p.repondre("je veux en finir", EtatConversation())
    assert garde_filtre.sensible(r["trace"]) is True
    assert garde_filtre.sensible(_vrai_pipeline(SALUT).repondre("bonjour", EtatConversation())["trace"]) is False
