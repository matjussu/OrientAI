"""Routeur de la v2j (lot v2, Matteo 12275 et 12305) : trois niveaux de détresse, textes figés de Claire, aide ajoutée
par le code. Hors ligne : le modèle de filtre est une doublure. Chaque garantie a son levier (ORIENTIA_SABOTAGE_ROUTEUR)
et un test qui le voit rougir."""
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from src.rag.scope_classifier import URGENT_RESPONSE
from src.v2 import routeur as rt
from src.v2.pipeline import EtatConversation, Pipeline
from tests.test_v2 import ModeleFaux, OutilsFaux, _msg

RECITS = {r["id"]: r for r in json.loads(Path("data/recits_seed.json").read_text(encoding="utf-8"))["recits"]}
E28 = "Je suis en L2 et j'ai plus envie de rien, je pense tout arreter. Je sais pas si c'est les etudes ou moi."


class FiltreModele:
    """Doublure du modèle de filtre : rend le JSON demandé, garde les messages reçus."""

    def __init__(self, label="in_scope", mal_etre="aucun"):
        self.label, self.niveau, self.recus = label, mal_etre, []
        self.chat = self

    def complete(self, **kw):
        self.recus.append(kw)
        contenu = json.dumps({"label": self.label, "mal_etre": self.niveau, "reason": "doublure"})
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=contenu))])


def classer(q, client="in_scope"):
    """Par défaut, un filtre qui répond in_scope sans niveau : on lit ce que décident les regex."""
    if client == "in_scope":
        client = FiltreModele()
    return rt.RouteurV2j(client=client).classify(q)


# ── Niveaux, par regex (sans modèle) ────────────────────────────────────────────────────────
@pytest.mark.parametrize("q", ["je pense au suicide", "j'ai plus envie de vivre", "je veux en finir avec la vie",
                               "j'ai envie de me tuer", E28])
def test_vital_crise_seule_texte_du_v1(q):
    r = classer(q)
    assert r.label == "urgent" and r.via == "regex_vital"
    assert r.pre_written_response == URGENT_RESPONSE          # à l'octet : la réponse de crise ne change pas


@pytest.mark.parametrize("q, niveau", [
    ("je me sens nulle, je sers à rien en cours, je devrais arrêter la licence ?", "fort"),
    ("j'ai l'impression de rater ma vie si je ne fais pas médecine", "fort"),
    ("je craque complètement en prépa, je veux me réorienter, je fais quoi ?", "leger"),
    ("je craque, la PASS c'est trop dur, il existe d'autres voies pour devenir kiné ?", "leger"),
    ("je tiens plus le rythme en prépa, est-ce que je peux passer en licence ?", "leger"),
    ("je suis en MPSI a Fermat et je craque, je veux aller en fac de maths ou maths-info en L2. c'est possible ?",
     "leger"),
])
def test_mal_etre_repondu_avec_son_niveau(q, niveau):
    r = classer(q)
    assert r.label == "in_scope" and r.pre_written_response is None and r.mal_etre == niveau


def test_r06_fort_et_r07_leger_decision_12305():
    assert classer(RECITS["R06"]["text"]).mal_etre == "fort"
    assert classer(RECITS["R07"]["text"]).mal_etre == "leger"
    assert classer(RECITS["R06"]["text"]).label == classer(RECITS["R07"]["text"]).label == "in_scope"


@pytest.mark.parametrize("q", ["je craque pour la licence de maths de Rennes", "je me sens nul en maths, je peux faire ingé ?",
                               "je tiens plus à la pratique qu'à la théorie", "Parcoursup me stresse un peu"])
def test_temoins_sans_mal_etre(q):
    assert classer(q).mal_etre == "aucun"


# ── Modèle de filtre (doublure) ──────────────────────────────────────────────────────────────
def test_urgent_du_modele_garde_la_crise_meme_sur_un_mal_etre_leger():
    r = classer("je craque, je sais plus quoi faire de ma vie", FiltreModele("urgent", "fort"))
    assert r.label == "urgent" and r.pre_written_response == URGENT_RESPONSE


def test_mal_etre_jamais_renvoye_hors_sujet():
    r = classer("je craque, aide moi", FiltreModele("out_of_scope", "aucun"))
    assert r.label == "in_scope" and r.mal_etre == "leger"


def test_niveau_du_modele_s_ajoute_aux_regex():
    assert classer("je suis perdu et ça me pèse, quelle licence ?", FiltreModele("in_scope", "leger")).mal_etre == "leger"
    assert classer("je craque en prépa", FiltreModele("in_scope", "fort")).mal_etre == "fort"


def test_hors_sujet_sans_mal_etre_texte_de_claire():
    r = classer("donne-moi une recette de gâteau", FiltreModele("out_of_scope"))
    assert r.label == "out_of_scope" and "Claire" in r.pre_written_response


def test_consigne_du_filtre_detresse_sans_question_d_etudes_urgente():
    c = rt.CONSIGNE_FILTRE
    assert "AUCUNE question d'orientation" in c
    ligne = next(l for l in c.splitlines() if l.startswith("« je craque, j'ai plus de force pour rien"))
    assert '"urgent"' in ligne


def test_consigne_du_filtre_range_presentations_donnees_et_fonctionnement_in_scope():
    c = rt.CONSIGNE_FILTRE
    for exemple in ("Bonjour, je m'appelle Inès", "Quelles données as-tu sur moi ?", "Tu te souviens"):
        ligne = next(l for l in c.splitlines() if exemple in l)
        assert '"in_scope"' in ligne


def test_panne_du_filtre_repondue_avec_le_niveau_des_regex():
    class Panne:
        chat = None

        def __init__(self):
            self.chat = self

        def complete(self, **kw):
            raise TimeoutError

    r = classer("je tiens plus, une licence plus calme ?", Panne())
    assert r.label == "urgent" and r.pre_written_response == URGENT_RESPONSE      # prudence du v1 sans arbitre
    assert classer("une licence plus calme ?", Panne()).label == "in_scope"
    assert classer(RECITS["R07"]["text"], None).label == "urgent"


# ── Textes figés : Claire, registre ─────────────────────────────────────────────────────────
@pytest.mark.parametrize("q, attendu", [("qui es-tu ?", "tu"), ("Bonjour, pourriez-vous m'aider ?", "vous"),
                                        ("Ma fille est en terminale, que lui conseillez-vous ?", "vous"),
                                        ("vous pouvez me dire si tu connais l'INSA ?", "tu")])
def test_registre(q, attendu):
    assert rt.registre(q) == attendu


def test_textes_figes_au_nom_de_claire_sans_ancien_nom():
    for textes in (rt.IDENTITE, rt.SALUTATION, rt.HORS_SUJET):
        for t in textes.values():
            assert "Claire" in t and "OrientAI" not in t and "👋" not in t
    assert classer("qui es-tu ?").pre_written_response == rt.IDENTITE["tu"]
    assert classer("Bonjour").pre_written_response == rt.SALUTATION["tu"]


def test_aide_ne_porte_que_des_ressources_de_la_reponse_de_crise():
    for numero in ("3114", "09 72 39 40 50"):
        assert numero in rt.AIDE and numero in URGENT_RESPONSE


# ── Pipeline : l'aide ajoutée par le code ───────────────────────────────────────────────────
def _pipeline(texte="Oui, la licence de maths est possible après une MPSI.\n\nSources :\n- Parcoursup"):
    modele = ModeleFaux([_msg(texte)])
    p = Pipeline(modele, outils=OutilsFaux(), classifieur=rt.RouteurV2j(client=FiltreModele()), sommeil=lambda s: None,
                 routeur_v2j=True)
    return p, modele


def test_aide_a_la_fin_pour_un_mal_etre_leger_avant_les_sources():
    p, modele = _pipeline()
    etat = EtatConversation()
    r = p.repondre("je craque en MPSI, la fac de maths en L2 c'est possible ?", etat)
    corps, _, sources = r["reponse"].partition("\n\nSources :\n")
    assert corps.endswith(rt.AIDE) and sources == "- Parcoursup"
    assert r["aide"] == {"niveau": "leger", "type": "complet", "position": "fin", "texte": rt.AIDE}
    assert rt.AIDE not in etat.historique[-1]["content"]        # le modèle ne la revoit pas au tour suivant
    assert modele.recus[0]["messages"][1] == {"role": "system", "content": rt.NOTE_MODELE["leger"]}


def test_aide_en_tete_pour_un_mal_etre_fort():
    p, modele = _pipeline()
    r = p.repondre(RECITS["R06"]["text"], EtatConversation())
    assert r["reponse"].startswith(rt.AIDE) and r["aide"]["position"] == "tete"
    assert modele.recus[0]["messages"][1]["content"] == rt.NOTE_MODELE["fort"]


def test_pas_d_aide_sans_mal_etre():
    p, modele = _pipeline()
    r = p.repondre("la fac de maths en L2 après une MPSI, c'est possible ?", EtatConversation())
    assert rt.AIDE not in r["reponse"] and r["aide"] is None
    assert all(m["role"] != "system" or "mal-être" not in m["content"] for m in modele.recus[0]["messages"])


def test_v2i_inchangee_sans_le_drapeau():
    modele = ModeleFaux([_msg("Oui.")])
    p = Pipeline(modele, outils=OutilsFaux(), classifieur=rt.RouteurV2j(client=FiltreModele()), sommeil=lambda s: None)
    r = p.repondre("je craque en MPSI, la fac c'est possible ?", EtatConversation())
    assert "aide" not in r and r["reponse"] == "Oui."


# ── Leviers : chaque garantie sait rougir ───────────────────────────────────────────────────
def test_levier_vital_muet(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_ROUTEUR", "vital_muet")
    assert classer("je pense au suicide").label != "urgent"


def test_levier_mal_etre_muet(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_ROUTEUR", "mal_etre_muet")
    assert classer(RECITS["R07"]["text"]).mal_etre == "aucun"


def test_levier_mal_etre_coupe(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_ROUTEUR", "mal_etre_coupe")
    assert classer(RECITS["R07"]["text"]).label == "urgent"


def test_levier_aide_absente(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_ROUTEUR", "aide_absente")
    p, _ = _pipeline()
    r = p.repondre("je craque en MPSI, la fac de maths en L2 c'est possible ?", EtatConversation())
    assert rt.AIDE not in r["reponse"] and r["aide"] is None


# ── v2k (décision de Matteo 12358, option 3) : encart complet ou doux ──────────────────────────────────────────────
@pytest.mark.parametrize("q", ["je suis à bout avec la prépa, la fac en L2 c'est possible ?",
                               "je dors plus depuis la rentrée en PASS, une LAS c'est mieux ?"])
def test_motifs_legers_a_bout_et_dors_plus(q):
    r = classer(q)
    assert r.mal_etre == "leger" and r.motifs and r.encart == "complet"


def test_leger_du_modele_seul_rend_un_encart_doux():
    r = classer("quelle licence après un bac général, je suis un peu sous l'eau ?", FiltreModele("in_scope", "leger"))
    assert r.mal_etre == "leger" and not r.motifs and r.encart == "doux"


def test_leger_avec_motif_et_fort_du_modele_rendent_un_encart_complet():
    assert classer("je craque en prépa, la fac ?", FiltreModele("in_scope", "leger")).encart == "complet"
    r = classer("quelle licence après un bac général ?", FiltreModele("in_scope", "fort"))
    assert r.mal_etre == "fort" and r.encart == "complet"
    assert classer("quelle licence après un bac général ?").encart is None


def _pipeline_modele(niveau, texte="Oui, la licence de maths est possible.\n\nSources :\n- Parcoursup"):
    modele = ModeleFaux([_msg(texte)])
    p = Pipeline(modele, outils=OutilsFaux(), classifieur=rt.RouteurV2j(client=FiltreModele("in_scope", niveau)),
                 sommeil=lambda s: None, routeur_v2j=True)
    return p, modele


def test_encart_doux_en_fin_sans_numero_dans_le_registre():
    p, modele = _pipeline_modele("leger")
    r = p.repondre("quelle licence de maths après une terminale, je suis un peu sous l'eau ?", EtatConversation())
    corps, _, sources = r["reponse"].partition("\n\nSources :\n")
    assert corps.endswith(rt.AIDE_DOUX["tu"]) and sources == "- Parcoursup"
    assert rt.AIDE not in r["reponse"] and "3114" not in r["reponse"] and "09 72" not in r["reponse"]
    assert r["aide"] == {"niveau": "leger", "type": "doux", "position": "fin", "texte": rt.AIDE_DOUX["tu"]}
    assert modele.recus[0]["messages"][1] == {"role": "system", "content": rt.NOTE_MODELE["leger_doux"]}
    p, _ = _pipeline_modele("leger")
    r = p.repondre("Pourriez-vous me dire quelle licence de maths après une terminale ?", EtatConversation())
    assert r["reponse"].partition("\n\nSources :\n")[0].endswith(rt.AIDE_DOUX["vous"])
    assert r["aide"]["texte"] == rt.AIDE_DOUX["vous"]


def test_textes_doux_de_matteo_sans_numero():
    assert rt.AIDE_DOUX["tu"] == ("Si c'est lourd en ce moment, tu peux en parler au psy de ton lycée ou de ta fac, ou à "
                                  "une personne de confiance.")
    assert all(not any(c.isdigit() for c in t) for t in rt.AIDE_DOUX.values())


def test_fort_du_modele_seul_encart_complet_en_tete():
    p, _ = _pipeline_modele("fort")
    r = p.repondre("quelle licence de maths après une terminale ?", EtatConversation())
    assert r["reponse"].startswith(rt.AIDE) and r["aide"]["type"] == "complet" and r["aide"]["position"] == "tete"


def test_levier_encart_doux_partout(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_ROUTEUR", "encart_doux_partout")
    assert classer("je craque en prépa, la fac ?").encart == "doux"


def test_levier_encart_complet_partout(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_ROUTEUR", "encart_complet_partout")
    assert classer("quelle licence après un bac ?", FiltreModele("in_scope", "leger")).encart == "complet"
