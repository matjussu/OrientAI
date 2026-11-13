"""Première relecture réelle (13/11, questions de test de Matteo, lues dans la console) : trois retraits à tort, aucune
fuite (ordre 2026-11-13-0921). Le cas est reconstitué sans donnée personnelle : la question de test, la réponse de Claire
telle que la console l'a montrée (le lycée retiré est rendu d'après la base, la seule MPSI parisienne absente de la liste
affichée), et ses trois étapes. Trace de prod : consigne 7625536ef986, caviardage aa2e95de5c73.

Témoin positif : ce fichier rougit sur le caviardage d'avant (git archive de ee844010), sur les trois retraits.
"""
from __future__ import annotations

import json

import pytest

from src.relecture.caviardage import caviarder, lien_public, signes_forts, suivre
from src.relecture.copie import preparer

QUESTION = "Prépa MPSI à Paris : mes chances ?"
LIEN = "https://www.parcoursup.gouv.fr/le-dossier-candidat/comment-les-formations-examinent-les-candidatures"
REPONSE = (
    "À Paris, j'ai trouvé 14 classes de MPSI ; en 2025, leur taux d'accès va de 4 % (Louis-le-Grand) à 28 % (Pierre-Gilles "
    "de Gennes - ENCPB). Mais ce taux n'est pas ta chance d'être admis : c'est la part des candidats qui ont reçu une "
    "proposition — ta chance, elle, se joue sur ton dossier.\n\n"
    "**Les 14 MPSI parisiennes, par taux d'accès (session 2025)**\n"
    "- Les plus accessibles : Pierre-Gilles de Gennes - ENCPB 28 % (48 places), Paul Valéry 27 %, Fénelon Sainte-Marie "
    "27 %, Chaptal 23 % (144 places), Jacques Decour 23 %.\n"
    "- Sélectives : Fénelon 22 %, Janson-de-Sailly 22 % (142 places), Charlemagne 18 %, Condorcet 18 %, Buffon 18 %.\n"
    "- Très sélectives : Stanislas 14 %, Saint-Louis 13 % (192 places), Henri IV 6 %, Louis-le-Grand 4 % (144 places).\n\n"
    "Pour te situer parmi ces classes, il me manque ton profil : quelle moyenne as-tu, surtout en maths et en physique, "
    "et quelles spécialités suis-tu en terminale ?\n\n"
    f"Sources :\n- Parcoursup : « Comment les formations examinent les candidatures ? | Parcoursup », {LIEN} "
    "(relevé le 2026-09-27)")
TRACE = {"outils": [
    {"nom": "chercher_formations", "arguments": {"communes": ["Paris"], "intitule_contient": "MPSI", "limite": 50,
                                                 "tri": "{\"champ\": \"taux_acces\", \"sens\": \"desc\"}",
                                                 "types": ["cpge"]}},
    {"nom": "chercher_connaissance", "arguments": {"question": "Sur quels critères les classes préparatoires scientifiques "
                                                               "sélectionnent-elles les candidats sur Parcoursup ?",
                                                   "theme": "T3"}},
    {"nom": "mettre_a_jour_profil", "arguments": {"interets": ["prépa MPSI"], "zone_visee": ["Paris"]}}]}


def _copie(question=QUESTION, reponse=REPONSE, trace=TRACE, precedents=()):
    corps = preparer("t-reel", question, reponse, trace, "chances", False, False, 0.08, 53.36, "v2v",
                     consigne_classement_sha="7625536ef986", caviardage_sha="000000000000", precedents=precedents)
    return json.loads(corps) if corps else None


def test_cas_reel_rien_retire():
    c = _copie()
    assert c is not None, "la copie doit partir : aucun signe fort, le lien public n'en est pas un"
    assert c["question"] == QUESTION
    assert c["reponse"] == REPONSE
    assert set(c["retraits"].values()) == {0}


def test_cas_reel_le_lycee_reste():
    assert "Jacques Decour 23 %" in caviarder(QUESTION, REPONSE).reponse


def test_cas_reel_les_communes_des_etapes_restent():
    etapes = _copie()["etapes"]
    assert etapes[0]["args"]["communes"] == ["Paris"]
    assert etapes[2]["args"]["zone_visee"] == ["Paris"]


def test_cas_reel_le_lien_parcoursup_reste():
    assert LIEN in caviarder(QUESTION, REPONSE).reponse


def test_falsification_regles_completes_rougit(monkeypatch):
    """Le levier remet la réponse et les étapes sous toutes les règles (le comportement de prod du 13/11) : les deux
    premiers retraits à tort reviennent. Si ce test passait sans eux, il ne prouverait rien."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_RELECTURE", "reponse_regles_completes")
    assert "Jacques Decour" not in caviarder(QUESTION, REPONSE).reponse
    assert _copie()["etapes"][0]["args"]["communes"] == ["[prénom]"]


# ── Ce qui ne doit pas s'affaiblir ──────────────────────────────────────────────────────────────────────────────────

# Seul le suivi peut retirer « maelys » ici : en minuscules au milieu d'une phrase, aucune règle de la réponse ne le voit.
PRECEDENTS = ["je m'appelle maelys, je suis en terminale"]
SUITE = "Les prépas ECG recrutent sur dossier, bon courage maelys pour la suite."


def test_un_prenom_donne_plus_tot_part_de_la_reponse():
    c = _copie("et en prépa ECG ?", SUITE, {"outils": [{"nom": "chercher_formations",
                                                       "arguments": {"intitule_contient": "ECG maelys"}}]}, PRECEDENTS)
    assert "maelys" not in c["reponse"] and "[prénom]" in c["reponse"]
    assert "maelys" not in json.dumps(c["etapes"], ensure_ascii=False)


def test_sans_les_messages_precedents_il_resterait():
    """Témoin : le retrait tient aux messages précédents, pas à une règle de la réponse."""
    assert "maelys" in caviarder("et en prépa ECG ?", SUITE).reponse


def test_un_prenom_donne_plus_tot_falsification(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_RELECTURE", "reponse_libre")
    assert "maelys" in caviarder("et en prépa ECG ?", SUITE, PRECEDENTS).reponse


def test_messages_precedents_illisibles_pas_de_copie():
    assert _copie(precedents=None) is None


def test_la_reponse_rattrape_ce_que_la_question_rate():
    """Une règle de la réponse désigne un prénom que l'élève a écrit : il part des deux côtés (garde le bénéfice
    d'avant le 13/11, mesuré sur le banc témoin)."""
    c = caviarder("Salut, Romain Nancy ici, le BUT MMI de Lille ça vaut quoi ?", "Romain, le BUT MMI de Lille recrute "
                                                                                  "sur dossier.")
    assert "Romain" not in c.question and "Romain" not in c.reponse


def test_un_nom_absent_des_messages_reste_dans_la_reponse():
    c = caviarder("Quelles prépas à Lyon ?", "Regarde le lycée du Parc et Jean Perrin, ou Thomas Pesquet comme modèle.")
    assert "Jean Perrin" in c.reponse


def test_les_forts_restent_retires_dans_la_reponse():
    c = caviarder("mon mail c'est lea point roux chez exemple point fr", "Je ne garde pas lea.roux@exemple.fr, "
                                                                          "appelle le 06 12 34 56 78.")
    assert "lea.roux@exemple.fr" not in c.reponse and "06 12 34 56 78" not in c.reponse


# ── Communes et liens ───────────────────────────────────────────────────────────────────────────────────────────────

def test_commune_retiree_comme_prenom_jamais_dans_un_argument_de_lieu():
    connus = [("Paris", "prenom")]
    assert suivre("Paris", connus, lieu=True) == "Paris"
    assert suivre("je vise à Paris", connus) == "je vise à Paris"
    assert suivre("Paris", connus) == "[prénom]"


@pytest.mark.parametrize("url", [LIEN, "https://www.onisep.fr/ressources/univers-formation", "www.parcoursup.fr",
                                 "https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=45640",
                                 "https://information.monmaster.gouv.fr/"])
def test_liens_publics_gardes_et_intacts(url):
    assert lien_public(url)
    c = caviarder(f"j'ai lu {url}", f"Oui, la page {url} le dit.")
    assert url in c.question and url in c.reponse
    assert signes_forts(c.reponse) == []


@pytest.mark.parametrize("url", ["https://monsite-perso.fr/lea", "https://www.instagram.com/lea_mrtn",
                                 "https://www.youtube.com/@leamartin", "https://exemple.parcoursup.fr.pirate.com/x",
                                 "https://parcoursup.fr@pirate.com/x"])
def test_autres_liens_retires(url):
    assert not lien_public(url)
    c = caviarder(f"mon lien {url}", "D'accord.")
    assert url not in c.question
