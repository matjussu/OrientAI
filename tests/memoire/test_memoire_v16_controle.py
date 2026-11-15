"""CONTRAT-memoire v1.6, section 7 : contrôle santé des valeurs nouvelles par le modèle (option A, Matteo 15410). Doublure du
modèle ; aucun réseau, aucune dépense."""
from __future__ import annotations

import json
from datetime import date

import pytest

from src.api import memoire as mem
from src.api import memoire_sante as ms
from src.v2 import memoire as vm
from src.v2.pipeline import EtatConversation
from src.v2.profil import MettreAJourMemoire, Profil


def modele(sante_de):
    """Doublure : rend le JSON attendu, `sante_de(valeur)` décidant ; garde les appels."""
    appels = []

    def appeler(consigne, texte, mt):
        valeurs = json.loads(texte)["valeurs"]
        appels.append(valeurs)
        return json.dumps({"sante": [sante_de(v) for v in valeurs]}), 0.0001
    appeler.appels = appels
    return appeler


def _tour(appels, profil=None):
    etat = EtatConversation(profil=Profil(**(profil or {})))
    etat.dernier_tour = "tour0AAAAAAAAAAA"
    t = vm.TourMemoire(vm.depart({}, etat, date(2026, 11, 14)), "question", True)
    for a in appels:
        vm.executer_profil(MettreAJourMemoire.model_validate(a), t, etat)
    vm.finir_tour(t, etat, "tour1AAAAAAAAAAA")
    return t, etat


@pytest.fixture(autouse=True)
def _sans_levier(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_MEMOIRE", raising=False)


def test_m_s8_valeur_refusee_hors_de_l_envoi_et_de_l_etat():
    t, etat = _tour([{"a_eviter": ["les postes debout, varices sévères"], "projet": "géographe"},
                     {"projet": "licence de géo, malgré une polyarthrite"}], profil={})
    # « géographe » puis la polyarthrite sur une case vide : une seule entrée, la dernière (5.5.1).
    a = modele(lambda v: "varices" in v or "polyarthrite" in v)
    cout = mem.controler_valeurs(t, etat, a)
    corps = json.loads(mem.corps_envoi("tourXAAAAAAAAAAA", "2026-11-14T15:00:00Z", t, etat.profil.model_dump()))
    assert corps["changements"] == [] and "a_eviter" not in corps["profil"] and "projet" not in corps["profil"]
    assert set(corps["ecartes"]) == {"a_eviter", "projet"} and cout == 0.0001
    assert etat.profil.a_eviter is None and etat.profil.projet is None          # retirées de l'état du moteur


def test_m_s8_proposition_refusee_ne_peut_plus_etre_confirmee():
    t, etat = _tour([{"projet": "STAPS avec une prothèse de hanche"}], profil={"projet": "kiné"})
    assert [p["champ"] for p in t.propositions] == ["projet"] and etat.propositions
    mem.controler_valeurs(t, etat, modele(lambda v: "prothèse" in v))
    assert t.propositions == [] and etat.propositions == []
    # Tour suivant : « oui » et le même appel ne confirment rien (plus en attente) ; déjà demandé.
    t2 = vm.TourMemoire(vm.depart({}, etat, date(2026, 11, 14)), "oui", True)
    vm.executer_profil(MettreAJourMemoire.model_validate({"projet": "STAPS avec une prothèse de hanche"}), t2, etat)
    assert t2.liste_changements() == [] and etat.profil.projet == "kiné"


@pytest.mark.parametrize("sortie", ["pas du json", '{"sante": [true]}', '{"sante": ["non", false]}', '{"autre": []}'])
def test_m_s9_reponse_illisible_tout_refuse(sortie):
    t, etat = _tour([{"projet": "développeur", "a_eviter": ["la vente"]}])
    mem.controler_valeurs(t, etat, lambda c, x, mt: (sortie, 0.0))
    assert t.liste_changements() == [] and set(t.ecartes_modele) == {"projet", "a_eviter"}


def test_m_s9_panne_tout_refuse_et_valeurs_fermees_intactes():
    t, etat = _tour([{"projet": "développeur", "commune": "Lyon", "budget": "serre"}])

    def panne(c, x, mt):
        raise TimeoutError("délai")
    mem.controler_valeurs(t, etat, panne)
    assert [c["champ"] for c in t.liste_changements()] == ["commune", "budget"]   # codes et commune : jamais envoyés au contrôle


def test_m_s10_sans_valeur_texte_aucun_appel():
    t, etat = _tour([{"commune": "Lyon", "moyenne": 14}])
    a = modele(lambda v: True)
    assert mem.controler_valeurs(t, etat, a) == 0.0 and a.appels == []


def test_le_lexique_reste_le_premier_filtre():
    """Une valeur que le lexique écarte déjà ne part pas au modèle (et reste écartée)."""
    t, etat = _tour([{"a_eviter": ["dyslexie", "la vente"]}])
    a = modele(lambda v: False)
    mem.controler_valeurs(t, etat, a)
    assert a.appels == [["la vente"]]


def test_levier_controle_sante_muet_rougit_m_s8(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_MEMOIRE", "controle_sante_muet")
    t, etat = _tour([{"a_eviter": ["les postes debout, varices sévères"]}])
    mem.controler_valeurs(t, etat, modele(lambda v: True))
    assert t.liste_changements() != []


def test_lecture_stricte():
    assert ms.lire_controle('{"sante": [true, false]}', 2) == [True, False]
    assert ms.lire_controle('{"sante": [true, false]}', 3) is None
    assert ms.lire_controle('{"sante": [1, 0]}', 2) is None


def test_v17_un_oui_au_bouton_sur_une_proposition_refusee_n_ecrit_rien_cote_moteur():
    """CONTRAT v1.7 (trou trouvé par Claudette 1, fermé côté site) : même si le site renvoyait un Oui pour une proposition
    refusée par le contrôle, le moteur ne l'applique pas, la proposition n'étant plus en attente dans son état."""
    t, etat = _tour([{"projet": "licence de géo, malgré une polyarthrite"}], profil={"projet": "géographe"})
    n = t.propositions[0]["n"]
    mem.controler_valeurs(t, etat, modele(lambda v: "polyarthrite" in v))
    d = vm.depart({"reponses": {"tour_id": etat.dernier_tour, "items": [{"n": n, "reponse": "oui"}]}}, etat, date(2026, 11, 14))
    assert d.profil.projet == "géographe" and d.en_attente == []
