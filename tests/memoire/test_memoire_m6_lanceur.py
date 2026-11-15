"""Lot M6, lanceur de la v2w (PLAN-MOTEUR 8) : la mémoire écrite à l'avance passe à chaque tour d'une conversation qui la
porte, et le banc s'arrête dès qu'un tour avec mémoire n'a pas son artefact. Aucun modèle, aucune base."""
from __future__ import annotations

from src.eval.multiversion import lanceur
from src.eval.multiversion.versions.v2w import V2W


class Faux:
    nom = "faux"
    PAR_CONVERSATION = True
    MEMOIRE = True

    def __init__(self):
        self.recues = []

    def ask(self, question, history, conversation=None, memoire=None):
        self.recues.append(memoire)
        return {"reponse": "ok", "usage": {"mistral-small-2603": {"appels": 1, "entree": 1, "sortie": 1, "non_mesures": 0}},
                "trace": {"profil_avant": {}, "memoire": {"depart": "memoire"}, "appels_modele": [1]}}


def test_la_memoire_passe_a_chaque_tour():
    v = Faux()
    m = {"v": 1, "allumee": True}
    tours = lanceur._jouer_conversation(v, {"id": "G3-1", "persona": "p", "turns": ["q1", "oui"], "memoire": m}, "banc")
    assert v.recues == [m, m] and all(t["avec_memoire"] for t in tours)


def test_sans_memoire_le_chemin_d_avant():
    v = Faux()
    tours = lanceur._jouer_conversation(v, {"id": "A-1", "persona": "p", "turns": ["q1"]}, "banc")
    assert v.recues == [None] and tours[0]["avec_memoire"] is False


def test_arret_si_l_artefact_manque():
    ok = {"id": "B-1", "turn": 0, "avec_memoire": True, "trace": {"profil_avant": {}, "memoire": {}}}
    assert V2W.arret([ok]) is None
    assert "trace.memoire" in V2W.arret([{**ok, "trace": {"profil_avant": {}}}])
    assert V2W.arret([{**ok, "avec_memoire": False, "trace": {}}]) is None       # A : rien à exiger


def test_la_ligne_de_commande_joue_la_mesure_de_fin(monkeypatch):
    """Tout banc réel passe par `python -m src.eval.multiversion run` (test_artefacts) : le banc de la mesure de fin doit y
    être accepté, avec le plafond dur de 7 USD (PLAN-MOTEUR 8.3) transmis au lanceur."""
    from src.eval.multiversion import __main__ as cli
    from src.eval.multiversion import versions
    vus = {}
    monkeypatch.setattr(versions, "charger", lambda nom: nom)
    monkeypatch.setattr(lanceur, "jouer", lambda v, banc, tag, limite, **kw: vus.update(v=v, banc=banc, **kw) or {"arret": None})
    assert cli.main(["run", "--version", "v2w", "--banc", "mesure_fin", "--tag", "t", "--plafond-mistral", "7",
                     "--reserve-mistral", "0.5"]) == 0
    assert vus["banc"] == "mesure_fin" and vus["plafonds"]["mistral"] == 7.0 and vus["controle_artefacts"] is True
