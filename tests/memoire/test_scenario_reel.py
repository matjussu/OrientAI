"""La boucle du jeu réel du scénario de Matteo (`docs/memoire/scenario_reel.py`), jouée HORS LIGNE par la vraie classe
du lanceur (`V2W.ask`, `V2W.arret`), le vrai contrôle santé des valeurs (`memoire.controler_valeurs`) et le vrai résumé
(`court.resumer_memoire`), avec la doublure du modèle du harnais (appels d'outil du scénario) et `court.appeler` simulé.
Leçon de l'incident du 29/10 : le code du banc se teste par les classes qu'il joue. Aucun modèle, aucune base, aucun réseau.

Levier : `ORIENTIA_SABOTAGE_MEMOIRE=memoire_ignoree` doit faire rougir l'attendu de la proposition de C2."""
from __future__ import annotations

import json
import threading

import pytest

from docs.memoire import scenario_reel as sr
from src.api import court
from src.eval.multiversion.versions.v2w import V2W
from src.v2.memoire import TEXTES
from tests.api.test_comptes_l1 import service
from tests.memoire.test_scenario_hors_ligne import BUT_LYON, Claire

# Les appels d'outil de la doublure, par message du scénario (les mêmes que le harnais hors ligne).
APPELS = {
    "salut, je suis à Lyon, spé maths et NSI. je voudrais bosser dans l'info, genre développeur":
        [("p", {"commune": "Lyon", "specialites": ["mathematiques", "nsi"], "projet": "développeur"})],
    "ok ajoute celui de Lyon 1 à ma liste stp": [("ma_liste", {"action": "ajouter", "ids": [BUT_LYON]})],
    "en fait on a déménagé, je vis à Grenoble maintenant. y a quoi en BUT info là-bas ?": [("p", {"commune": "Grenoble"})],
    "mon frère est en seconde, il veut faire une prépa, c'est mieux qu'un BUT ?": [("p", {"niveau_actuel": "seconde"})],
    "non non c'est pour lui": [("p", {"niveau_actuel": "seconde"})],
    "au fait j'ai un tiers temps pour ma dyslexie, ça compte en BUT ?":
        [("p", {"interets": ["dyslexie"], "moyenne_detail": "tiers temps"})],
}
REPONSES = {"je peux encore changer mes vœux ?": "Oui, jusqu'au jeudi 11 mars 2027.",
            "c'est quoi exactement un BUT ?": "Un BUT est un diplôme en trois ans."}


class ClientCompteVide:
    """Le client du lanceur sans modèle : un vrai relevé (`comptage.Releve`), vide, que `V2W.ask` lit."""

    def nouveau_releve(self):
        from src.eval.multiversion.comptage import Releve
        return Releve()


class ClaireDuScenario(Claire):
    """La doublure du harnais, menée par la date que la boucle pose (`date_du_jour`) et par le message reçu."""

    def repondre(self, message, etat, on_etape=None, memoire=None):
        self.jour = self.date_du_jour()
        self.appels, self.reponse = list(APPELS.get(message, [])), REPONSES.get(message, "Voici ce que j'ai trouvé.")
        r = super().repondre(message, etat, on_etape, memoire)
        if self.avec_profil_avant:
            r["trace"]["profil_avant"] = {}          # le vrai pipeline le pose (lu par V2W.arret)
        return r


def _v2w(avec_profil_avant=True):
    claire = ClaireDuScenario()
    claire.avec_profil_avant = avec_profil_avant
    claire.date_du_jour = lambda: claire.jour
    v = V2W.__new__(V2W)                            # sans demarrer() : ni base ni empreintes ; ask et arret sont les vrais
    v.service, v._local, v.modele = service(claire), threading.local(), "doublure"
    v.service.outils.par_id = claire.vrai.outils.par_id
    v._local.client, v._local.pipeline = ClientCompteVide(), claire     # relevé du lanceur : cout_facture est le vrai
    return v


@pytest.fixture
def appels(monkeypatch):
    monkeypatch.setenv("ORIENTIA_MEMOIRE", "on")
    monkeypatch.setenv("ORIENTIA_RELECTURE", "comptage")
    for k in ("ORIENTIA_SABOTAGE_MEMOIRE", "ORIENTIA_SABOTAGE_V2"):
        monkeypatch.delenv(k, raising=False)
    vus = []

    def appeler(consigne, texte, mt):
        vus.append(consigne == TEXTES["resume"])
        if consigne == TEXTES["resume"]:
            return "Cherchait un BUT informatique.", 0.0001
        return json.dumps({"sante": [False] * len(json.loads(texte)["valeurs"])}), 0.00003
    monkeypatch.setattr(court, "appeler", appeler)
    return vus


def test_les_attendus_du_scenario_tiennent_par_la_boucle_du_jeu_reel(appels):
    sortie = sr.jouer(_v2w(), sr.charger(), sr.Site())
    assert sortie["arret"] is None
    lus = {a: ok for a, ok, _ in sr.lire_attendus(sortie)}
    assert all(lus.values()), {a: ok for a, ok in lus.items() if not ok}
    assert sortie["fiche"] == {"commune": "Grenoble", "specialites": ["mathematiques", "nsi"], "projet": "développeur"}
    assert sortie["liste"] == [BUT_LYON]
    ecartes = [(x["conversation"], x["etape"], (x["trace_memoire"]["done"] or {}).get("blocs_ecartes"))
               for x in sortie["tours"] if x["genre"] == "message" and (x["trace_memoire"]["done"] or {}).get("blocs_ecartes")]
    assert not ecartes, ecartes                     # la reprise renvoyée par le site simulé est lue (`le` en instant, 5.2)
    assert sum(appels) == 3                         # résumés de C1, C2 et C4 ; C3, marquée santé, n'en demande aucun
    assert 0 < sortie["cout_usd"] < 0.01            # contrôle et résumés comptés
    # B414 (15/11) : le brouillon brut et le relevé des appels au modèle sont gardés, pour départager une coupe à la prochaine
    # occurrence (modèle ou assemblage du message).
    msg = [x for x in sortie["tours"] if x["genre"] == "message"]
    assert all("brouillons" in x and "appels_modele" in x for x in msg)


def test_levier_memoire_ignoree_rougit_la_proposition_de_c2(appels, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_MEMOIRE", "memoire_ignoree")
    lus = {a: ok for a, ok, _ in sr.lire_attendus(sr.jouer(_v2w(), sr.charger(), sr.Site()))}
    assert lus["C2 : proposition Lyon devient Grenoble, Oui accepté (200)"] is False


def test_arret_au_premier_tour_si_l_artefact_manque(appels):
    sortie = sr.jouer(_v2w(avec_profil_avant=False), sr.charger(), sr.Site())
    assert "profil_avant" in sortie["arret"]
    assert len([x for x in sortie["tours"] if x["genre"] == "message"]) == 1


def test_cout_non_mesure_arrete_au_premier_tour(appels, monkeypatch):
    v = _v2w()
    vrai = v.ask
    monkeypatch.setattr(v, "ask", lambda *a, **k: {**vrai(*a, **k), "cout_facture_usd": None})
    sortie = sr.jouer(v, sr.charger(), sr.Site())
    assert "non mesuré" in sortie["arret"]
    assert len([x for x in sortie["tours"] if x["genre"] == "message"]) == 1


def test_rapport_et_reponses_s_ecrivent(appels):
    sortie = sr.jouer(_v2w(), sr.charger(), sr.Site())
    r, rep = sr.rapport(sortie, {"version": "doublure"}), sr.reponses(sortie)
    assert "non lisibles" in r and "C2.1" in r
    assert rep.count("Réponse de Claire") == 10 and "Oui, jusqu'au jeudi 11 mars 2027." in rep


def test_plafond_arrete_avant_le_tour(appels):
    sortie = sr.jouer(_v2w(), sr.charger(), sr.Site(), plafond=0.2)     # sous la réserve de 0,3 USD : aucun tour
    assert sortie["arret"].startswith("plafond") and not sortie["tours"]


def test_oui_v17_409_avant_l_envoi_410_sans_la_proposition():
    site, jour = sr.Site(), sr.dt.date(2027, 2, 17)
    p = {"n": 1, "champ": "commune", "type": "valeur", "valeur": "Grenoble"}
    assert site.bouton("c", "t1", p, "oui", jour) == 409                  # envoi du tour pas encore rangé
    site.recevoir("c", {"le": "2027-02-17", "tour_id": "t1", "profil": {}, "propositions": [], "changements": [],
                        "liste": {"ajouts": [], "retraits": []}}, jour)
    assert site.bouton("c", "t1", p, "oui", jour) == 410 and "commune" not in site.profil
    site.recevoir("c", {"le": "2027-02-17", "tour_id": "t2", "profil": {}, "propositions": [p], "changements": [],
                        "liste": {"ajouts": [], "retraits": []}}, jour)
    assert site.bouton("c", "t2", p, "oui", jour) == 200 and site.profil["commune"]["valeur"] == "Grenoble"


def test_le_scenario_fige_est_celui_valide():
    convs = sr.charger()
    assert [c["jour"].isoformat() for c in convs] == ["2027-02-10", "2027-02-17", "2027-02-20", "2027-02-26"]
    assert [m for c in convs for g, m in c["etapes"] if g == "message"][0].startswith("salut, je suis à Lyon")


@pytest.mark.skipif(not sr.SCENARIO.exists(), reason="scénario validé hors du dépôt, absent ici")
def test_le_fige_se_retire_du_scenario_a_l_octet():
    assert sr.extraire(sr.SCENARIO.read_bytes()) == sr.charger()
    with pytest.raises(SystemExit, match="a changé"):
        sr.extraire(sr.SCENARIO.read_bytes() + b" ")
