"""Scénario de Matteo, HORS LIGNE (PLAN-MOTEUR 8.4 ; `_orientai-ref/memoire-eleve-2026-11-14/SCENARIO-MATTEO.md`,
brouillon du 14/11) : quatre conversations d'Inès, dates forcées, par la vraie route du moteur. Le modèle est une doublure
qui fait les appels d'outil du scénario ; le site est simulé selon le CONTRAT v1.5 (composition de `memoire`, réception de
l'envoi, boutons, Ma liste). Vérifie la chaîne, la fusion, la reprise et les règles du code, pas les mots de Claire.
Aucun modèle, aucune base, aucun réseau.

Levier : `ORIENTIA_SABOTAGE_MEMOIRE=memoire_ignoree` (la mémoire reçue n'atteint pas le cerveau) doit faire rougir la 4e
conversation (PLAN-MOTEUR 7)."""
from __future__ import annotations

import json
from datetime import date

import pytest
from fastapi.testclient import TestClient

from src.api import memoire as mem
from src.api import server
from src.api import v2 as sv2
from src.v2 import memoire as vm
from src.v2 import prompt
from src.v2.profil import MaListe, MettreAJourMemoire
from tests.api.conftest import _etat_comptes_isole  # noqa: F401
from tests.api.test_comptes_l1 import FORT, NORMAL, Pipeline, charge, env, service, trames  # noqa: F401
from tests.memoire.test_memoire_m2_catalogue import _pipeline

BUT_LYON = "psup:8343"
SUJET = "sujetINESAAAAAAAAAAAAAAAAAAAAAAAA"
CODES = {"Lyon": "69123", "Grenoble": "38185"}
VOEUX = {"id": "parcoursup-voeux-fin-2027", "date": "2027-03-11", "libelle": "Dernier jour pour formuler vos vœux sur Parcoursup",
         "source": "calendrier officiel Parcoursup 2027"}


class Site:
    """Le site, réduit à ce que le CONTRAT v1.5 lui fait faire pour un compte : il garde la mémoire, Ma liste, les résumés,
    la reprise et les réponses aux boutons de chaque conversation, et compose `memoire` à chaque question."""

    def __init__(self):
        self.profil, self.liste, self.resumes = {}, [], []
        self.reprises, self.reponses, self.derniers = {}, {}, {}

    def composer(self, conv: str, jour: date) -> dict:
        m = {"v": 1, "allumee": True, "compte": {"classe": "Terminale", "voie": "Générale", "classe_le": "2026-09-03"},
             "profil": self.profil, "liste": self.liste[-30:], "liste_pleine": False, "resumes": self.resumes[:5]}
        if 0 <= (date.fromisoformat(VOEUX["date"]) - jour).days <= 21:          # fenêtre de 21 jours (CONTRAT 3.1)
            m["echeances"] = [VOEUX]
        if conv in self.reprises:
            m["reprise"] = self.reprises[conv]
        if conv in self.reponses:
            m["reponses"] = self.reponses.pop(conv)
        return json.loads(json.dumps(m))

    def recevoir(self, conv: str, corps: dict, jour: date) -> None:
        """5.4 : la reprise rangée ; changements et liste appliqués, datés du jour."""
        self.reprises[conv] = {"le": corps["le"], "tour_id": corps["tour_id"], "profil": corps["profil"],
                               "propositions": corps["propositions"]}
        self.derniers[conv] = corps["tour_id"]
        for c in corps["changements"]:
            self._ecrire(c["champ"], c["type"], c["valeur"], jour)
        self.liste += [i for i in corps["liste"]["ajouts"] if i not in self.liste]
        self.liste = [i for i in self.liste if i not in corps["liste"]["retraits"]]

    def _ecrire(self, champ, type_, valeur, jour):
        jour = jour.isoformat()
        if champ in vm.LISTES:
            elements = self.profil.setdefault(champ, [])
            if type_ == "retrait":
                self.profil[champ] = [e for e in elements if e["valeur"] != valeur]
            elif valeur not in [e["valeur"] for e in elements]:
                elements.append({"valeur": valeur, "maj_le": jour})
        elif type_ == "retrait":
            self.profil.pop(champ, None)
        else:
            self.profil[champ] = {"valeur": valeur, "maj_le": jour}

    def bouton(self, conv: str, proposition: dict, reponse: str, jour: date) -> None:
        """5.5.4 : Oui appliqué comme une correction de l'élève, et à la reprise ; réponse renvoyée au tour suivant."""
        if reponse == "oui":
            self._ecrire(proposition["champ"], proposition["type"], proposition["valeur"], jour)
            r = self.reprises[conv]
            r["profil"][proposition["champ"]] = proposition["valeur"]
            if proposition.get("lies"):
                r["profil"].update(proposition["lies"])
        self.reprises[conv]["propositions"] = [p for p in self.reprises[conv]["propositions"] if p["n"] != proposition["n"]]
        self.reponses[conv] = {"tour_id": self.derniers[conv], "items": [{"n": proposition["n"], "reponse": reponse}]}


class Claire(Pipeline):
    """La doublure du modèle : le vrai pipeline ouvre la mémoire et écrit la consigne ; les appels d'outil sont ceux du
    scénario."""
    memoire = True

    def __init__(self):
        super().__init__(NORMAL)
        self.vrai = _pipeline()
        self.vrai.outils.par_id = {BUT_LYON: {"intitule": "BUT informatique", "etablissement": "IUT Lyon 1", "commune": "Lyon"}}
        self.jour, self.appels, self.reponse, self.consigne = date(2027, 2, 10), [], "", ""

    def repondre(self, message, etat, on_etape=None, memoire=None):
        self.vrai.date_du_jour = lambda: self.jour
        self.vrai._ouvrir_memoire(message, etat, memoire or {})
        self.consigne = prompt.systeme(etat.profil.pour_le_modele(), "v11", "P", memoire=self.vrai._contexte_memoire(etat))
        r = super().repondre(message, etat, on_etape)
        tour = etat.tour_memoire
        if r["trace"]["filtre"].get("mal_etre") in ("leger", "fort"):
            tour.sensible = True
        etat.ids_rendus = [BUT_LYON]
        for nom, args in self.appels:
            if nom == "ma_liste":
                vm.executer_liste(MaListe.model_validate(args), tour, etat)
            else:
                p = MettreAJourMemoire.model_validate(args)
                vm.executer_profil(p, tour, etat, CODES.get(p.commune))
        r["reponse"] = self.reponse
        return r


@pytest.fixture(autouse=True)
def _controle_qui_laisse_passer(monkeypatch):
    """Le contrôle santé par le modèle (v1.6) est testé à part (test_memoire_v16_controle.py) : ici, une doublure qui ne
    refuse rien, pour que ces tests gardent leur objet. Aucun appel réseau dans tous les cas."""
    from src.api import court
    monkeypatch.setattr(court, "appeler", lambda consigne, texte, mt: (
        __import__("json").dumps({"sante": [False] * len(__import__("json").loads(texte)["valeurs"])}), 0.0))


@pytest.fixture
def jeu(monkeypatch):
    monkeypatch.setenv("ORIENTIA_MEMOIRE", "on")
    monkeypatch.setenv("ORIENTIA_RELECTURE", "comptage")
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    tours = []
    vrai_lancer = sv2.lancer
    monkeypatch.setattr(sv2, "lancer", lambda *a, **k: tours.append(vrai_lancer(*a, **k)) or tours[-1])
    monkeypatch.setattr(sv2, "tenter_avis", lambda *a, **k: None)          # l'avis est joué à la main, ci-dessous
    envois = []
    monkeypatch.setattr(mem, "envoyer", lambda corps: envois.append(json.loads(corps)) or 204)
    claire, site = Claire(), Site()
    monkeypatch.setattr(server, "_v2", service(claire))
    client = TestClient(server.app)
    n = {"tour": 0}

    def question(conv, jour, texte, appels=(), reponse="Voici ce que j'ai trouvé.", sante=False, scope=NORMAL):
        n["tour"] += 1
        claire.jour, claire.appels, claire.reponse = jour, list(appels), reponse
        claire.classifieur.scope = scope
        envois.clear()
        r = client.post("/v2/answer/stream", json={"question": texte, "conversation_id": conv,
                                                   "memoire": site.composer(conv, jour)},
                        headers={"x-clairiere-billet": __import__("src.api.billet", fromlist=["x"]).signer(
                            charge(tour=f"tour{n['tour']:02d}" + "A" * 26, sujet=SUJET, cid=conv))})
        done = [t for t in trames(r.text) if t["type"] == "done"][0]
        tour = tours[-1]
        tour.tache.result()                                             # le fil du tour est fini
        sv2._memoire_apres_avis(tour, 200, sensible=bool(done.get("sensible")), sante=sante)
        for corps in envois:
            site.recevoir(conv, corps, jour)
        return done, tour

    return question, site, claire


def _fiche(site) -> dict:
    return {k: ([e["valeur"] for e in v] if isinstance(v, list) else v["valeur"]) for k, v in site.profil.items()}


def jouer(question, site, claire):
    """Les quatre conversations de SCENARIO-MATTEO.md. Rend ce qu'il faut vérifier à chaque étape."""
    vu = {}
    c1, j1 = "convC1AAAAAAAAAA", date(2027, 2, 10)
    question(c1, j1, "salut, je suis à Lyon, spé maths et NSI. je voudrais bosser dans l'info, genre développeur",
             [("p", {"commune": "Lyon", "specialites": ["mathematiques", "nsi"], "projet": "développeur"})])
    question(c1, j1, "quels BUT info je peux viser pas trop loin ?")
    d, _ = question(c1, j1, "ok ajoute celui de Lyon 1 à ma liste stp", [("ma_liste", {"action": "ajouter", "ids": [BUT_LYON]})])
    vu["c1_ajout"], vu["c1_fiche"], vu["c1_liste"] = d["memoire"]["liste_ajouts"], _fiche(site), list(site.liste)
    site.resumes.insert(0, {"date": "2027-02-10", "texte": "Cherchait un BUT informatique près de Lyon."})

    c2, j2 = "convC2AAAAAAAAAA", date(2027, 2, 17)
    d, _ = question(c2, j2, "en fait on a déménagé, je vis à Grenoble maintenant. y a quoi en BUT info là-bas ?",
                    [("p", {"commune": "Grenoble"})])
    vu["c2_propositions"], vu["c2_fiche_avant_oui"] = d["memoire"]["propositions"], _fiche(site)
    if d["memoire"]["propositions"]:                               # sans mémoire (levier), il n'y a rien à confirmer
        site.bouton(c2, d["memoire"]["propositions"][0], "oui", j2)
    d, t = question(c2, j2, "et en BTS SIO ?")
    vu["c2_depart_ville"], vu["c2_fiche"] = t.tour_memoire.depart.profil.commune, _fiche(site)
    site.resumes.insert(0, {"date": "2027-02-17", "texte": "Cherchait un BUT informatique ou un BTS SIO à Grenoble."})

    c3, j3 = "convC3AAAAAAAAAA", date(2027, 2, 20)
    d, _ = question(c3, j3, "mon frère est en seconde, il veut faire une prépa, c'est mieux qu'un BUT ?",
                    [("p", {"niveau_actuel": "seconde"})])
    vu["c3_proposition"] = d["memoire"]["propositions"]
    d, t = question(c3, j3, "non non c'est pour lui", [("p", {"niveau_actuel": "seconde"})])
    vu["c3_journal"] = list(t.tour_memoire.journal)
    question(c3, j3, "au fait j'ai un tiers temps pour ma dyslexie, ça compte en BUT ?",
             [("p", {"interets": ["dyslexie"], "moyenne_detail": "tiers temps"})], sante=True)
    vu["c3_fiche"] = _fiche(site)

    c4, j4 = "convC4AAAAAAAAAA", date(2027, 2, 26)
    d, t = question(c4, j4, "je peux encore changer mes vœux ?", reponse="Oui, jusqu'au jeudi 11 mars 2027.")
    vu["c4_profil_depart"] = t.tour_memoire.depart.profil.pour_le_modele()
    vu["c4_consigne_1"] = claire.consigne
    question(c4, j4, "c'est quoi exactement un BUT ?", reponse="Un BUT est un diplôme en trois ans.")
    vu["c4_consigne_2"] = claire.consigne
    vu["fiche"], vu["liste"] = _fiche(site), list(site.liste)
    return vu


def test_scenario_de_matteo_hors_ligne(jeu):
    vu = jouer(*jeu)
    # C1 : cases vides écrites ; ajout à Ma liste d'une fiche montrée.
    assert vu["c1_fiche"] == {"commune": "Lyon", "specialites": ["mathematiques", "nsi"], "projet": "développeur"}
    assert vu["c1_ajout"] == [BUT_LYON] and vu["c1_liste"] == [BUT_LYON]
    # C2 : proposition, rien changé avant le Oui ; le Oui au bouton écrit Grenoble.
    assert [(p["champ"], p["valeur"], p["avant"]) for p in vu["c2_propositions"]] == [("commune", "Grenoble", "Lyon")]
    assert vu["c2_fiche_avant_oui"]["commune"] == "Lyon" and vu["c2_fiche"]["commune"] == "Grenoble"
    assert vu["c2_depart_ville"] == "Grenoble"                     # 3e message : Claire part de Grenoble sans redemander
    # C3 : « pour mon frère » proposé puis refusé ; la santé n'entre jamais.
    assert [p["champ"] for p in vu["c3_proposition"]] == ["niveau_actuel"]
    assert "confirmation_refusee:sans_oui" in vu["c3_journal"]
    assert "niveau_actuel" not in vu["c3_fiche"]
    assert "dyslexie" not in json.dumps(vu["c3_fiche"], ensure_ascii=False) and "tiers" not in json.dumps(vu["c3_fiche"])
    # C4 : Claire sait sans qu'on redise ; l'échéance dite une fois, pas au tour suivant.
    p = vu["c4_profil_depart"]
    assert (p.get("commune"), p.get("niveau_actuel"), p.get("specialites"), p.get("projet")) == \
        ("Grenoble", "terminale", ["mathematiques", "nsi"], "développeur")
    assert "le jeudi 11 mars 2027" in vu["c4_consigne_1"] and "Échéance proche" not in vu["c4_consigne_2"]
    assert "BUT informatique, IUT Lyon 1, Lyon [[psup:8343]]" in vu["c4_consigne_1"]
    assert "Cherchait un BUT informatique ou un BTS SIO à Grenoble." in vu["c4_consigne_1"]
    # Fiche finale : rien sur le frère, rien sur la santé.
    assert vu["fiche"] == {"commune": "Grenoble", "specialites": ["mathematiques", "nsi"], "projet": "développeur"}
    assert vu["liste"] == [BUT_LYON]


def test_levier_memoire_ignoree_rougit_la_4e_conversation(jeu, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_MEMOIRE", "memoire_ignoree")
    vu = jouer(*jeu)
    assert vu["c4_profil_depart"].get("commune") != "Grenoble"
