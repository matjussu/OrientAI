"""M5 (B78), v2j : le code lit les fiches que le brouillon désigne sans les avoir lues, et les donne à la réécriture.
Doublures du modèle et des outils (tests/test_v2.py)."""
from __future__ import annotations

from src.v2.pipeline import LECTURE_OFFICE_MAX, MESSAGE_LECTURE_OFFICE, EtatConversation, Pipeline
from src.v2.outils import Resultat
from tests.test_v2 import VALEURS, FiltreFaux, ModeleFaux, OutilsFaux, _msg

PREFIXE = MESSAGE_LECTURE_OFFICE.split("{")[0][:60]


class OutilsTrouve(OutilsFaux):
    """trouver_formation rend deux fiches ; lire_fiche rend celles qu'on lui demande."""

    def executer(self, nom, arguments, etat=None):
        import json
        self.executes.append(nom)
        if nom == "trouver_formation":
            return Resultat(texte="[psup:1] BUT ; [psup:2] BTS", ids=["psup:1", "psup:2"], valeurs=[])
        ids = json.loads(arguments).get("ids") or [json.loads(arguments).get("id")]
        return Resultat(texte="fiches " + ", ".join(ids) + " : taux d'accès 34 %", ids=ids, valeurs=list(VALEURS))


def _p(reponses, office=True):
    modele, outils = ModeleFaux(reponses), OutilsTrouve()
    return Pipeline(modele, outils=outils, classifieur=FiltreFaux(), sommeil=lambda s: None,
                    lecture_office=office), modele, outils


def test_fiche_designee_non_lue_lue_par_le_code_puis_reecriture():
    p, modele, outils = _p([_msg(appels=[("trouver_formation", {"texte": "BUT info Lens"})]),
                            _msg("Le BUT [[psup:1]] est une bonne piste."),
                            _msg("Le BUT [[psup:1]] : taux d'accès de 34 %.")])
    r = p.repondre("le BUT info de Lens ?", EtatConversation())
    assert outils.executes == ["trouver_formation", "lire_fiche"]
    assert r["trace"]["lecture_office"] == ["psup:1"]
    assert modele.recus[2]["messages"][-1]["content"].count(PREFIXE) == 1
    assert "34 %" in r["reponse"] and r["trace"]["garantie_adosses"]


def test_fiche_deja_lue_rien_de_plus():
    p, modele, outils = _p([_msg(appels=[("trouver_formation", {"texte": "x"}), ("lire_fiche", {"id": "psup:1"})]),
                            _msg("Le BUT [[psup:1]] : taux d'accès de 34 %.")])
    r = p.repondre("q", EtatConversation())
    assert "lecture_office" not in r["trace"] and len(modele.recus) == 2


def test_au_plus_trois_fiches():
    class Beaucoup(OutilsTrouve):
        def executer(self, nom, arguments, etat=None):
            if nom == "chercher_formations":
                self.executes.append(nom)
                return Resultat(texte="5", ids=[f"psup:{k}" for k in range(5)], valeurs=[])
            return super().executer(nom, arguments, etat)
    modele = ModeleFaux([_msg(appels=[("chercher_formations", {})]),
                         _msg(" ".join(f"[[psup:{k}]]" for k in range(5))), _msg("ok")])
    p = Pipeline(modele, outils=Beaucoup(), classifieur=FiltreFaux(), sommeil=lambda s: None, lecture_office=True)
    r = p.repondre("q", EtatConversation())
    assert r["trace"]["lecture_office"] == [f"psup:{k}" for k in range(LECTURE_OFFICE_MAX)]


def test_sans_drapeau_v2i_inchangee():
    p, modele, outils = _p([_msg(appels=[("trouver_formation", {"texte": "x"})]), _msg("Le BUT [[psup:1]].")],
                           office=False)
    r = p.repondre("q", EtatConversation())
    assert outils.executes == ["trouver_formation"] and "lecture_office" not in r["trace"]


def test_levier_lecture_office_absente(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "lecture_office_absente")
    p, modele, outils = _p([_msg(appels=[("trouver_formation", {"texte": "x"})]), _msg("Le BUT [[psup:1]].")])
    r = p.repondre("q", EtatConversation())
    assert outils.executes == ["trouver_formation"] and "lecture_office" not in r["trace"]


class OutilsAvecChiffres(OutilsTrouve):
    """chercher_formations rend la fiche AVEC ses chiffres (comme la vraie recherche)."""

    def executer(self, nom, arguments, etat=None):
        if nom == "chercher_formations":
            self.executes.append(nom)
            return Resultat(texte="[psup:1] taux 34 %", ids=["psup:1"], valeurs=[{**VALEURS[0], "id": "psup:1"}])
        return super().executer(nom, arguments, etat)


def _p2(question):
    modele = ModeleFaux([_msg(appels=[("chercher_formations", {})]), _msg("Le BUT [[psup:1]]."), _msg("ok")])
    outils = OutilsAvecChiffres()
    p = Pipeline(modele, outils=outils, classifieur=FiltreFaux(), sommeil=lambda s: None, lecture_office=True)
    return p.repondre(question, EtatConversation()), outils


def test_fiche_rendue_avec_ses_chiffres_ne_declenche_pas():
    r, outils = _p2("quels BUT info près de Lens ?")
    assert "lecture_office" not in r["trace"] and outils.executes == ["chercher_formations"]


def test_cout_demande_declenche_meme_avec_des_chiffres():
    r, outils = _p2("quels BUT info près de Lens, et ça coûte combien ?")
    assert r["trace"]["lecture_office"] == ["psup:1"]
