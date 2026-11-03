"""Lanceur de l'éclaireur du prototype A (`src/un_coup/eclaireur.py`) : alternance, garde du plafond, contrôle
d'artefacts après le premier tour de chaque bras, journal pour le filtre B. Aucun appel d'API : client factice."""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from src.un_coup import eclaireur as ec
from src.un_coup.pipeline import PipelineUnCoup
from src.v2.pipeline import Pipeline
from tests.test_v2 import FiltreFaux, _msg
from tests.un_coup.test_pipeline_un_coup import PLAN, OutilsTrouve


class Releve:
    def __init__(self):
        self.fournisseurs, self.u = [], {"entree": 0, "sortie": 0}

    def par_modele(self):
        return {"glm-5.3": dict(self.u)} if self.fournisseurs else {}

    def cache_par_modele(self):
        return {}


class ClientFaux:
    """Rend une réponse de la file à chaque appel au cerveau et l'inscrit au journal, comme `ClientCerveau`."""

    def __init__(self, fabrique, premier_texte=True):
        self.fabrique, self.premier_texte, self.chat = fabrique, premier_texte, self
        self.releve = Releve()

    def nouveau_releve(self):
        self.releve, self.file = Releve(), None
        return self.releve

    def complete(self, **kw):
        if self.file is None:
            self.file = list(self.fabrique())
        r = self.file.pop(0)
        r.model = "glm-5.3"
        e = {"fournisseur": "scaleway", "secondes": 1.0, "entree": 1000, "sortie": 100, "premier_octet_s": 0.5}
        if self.premier_texte and (r.choices[0].message.content or ""):
            e["premier_texte_s"] = 0.8
        self.releve.fournisseurs.append(e)
        self.releve.u["entree"] += 1000
        self.releve.u["sortie"] += 100
        return r


def _bras(client):
    kw = dict(outils=OutilsTrouve(), classifieur=FiltreFaux(), sommeil=lambda s: None, modele="glm-5.3")
    base = Pipeline(client, **kw)
    return {"prod": base, "a1": PipelineUnCoup.depuis(base), "a2": PipelineUnCoup.depuis(base, effort_redaction="none")}


def _reponses():
    # Un tour de chaque bras : plan, rédaction ; la prod, qui ne lit pas la fiche, réécrit (34 % non adossé chez elle) et
    # consomme la troisième réponse, que les bras A ne demandent jamais.
    return [_msg(appels=PLAN), _msg("Le BUT info [[psup:7596]] a un taux d'accès de 34 %."),
            _msg("Le BUT info [[psup:7596]] est une bonne piste.")]


QS = [{"id": "V-X-01.0", "question": "le BUT info de Lens c'est jouable ?"},
      {"id": "V-X-02.0", "question": "et le BUT de Lens ça coûte combien ?"}]


def _lignes(dossier):
    return [json.loads(x) for x in (dossier / "tours.jsonl").read_text().splitlines()]


def test_ordre_tourne_d_un_cran():
    assert [ec.ordre(k) for k in range(4)] == [["prod", "a1", "a2"], ["a1", "a2", "prod"], ["a2", "prod", "a1"],
                                               ["prod", "a1", "a2"]]


def test_jouer_complet_journal_pour_le_filtre_b(tmp_path):
    c = ClientFaux(_reponses)
    bilan = ec.jouer(c, _bras(c), QS, tmp_path, log=lambda s: None)
    assert bilan["arret"] is None and bilan["tours_joues"] == 6
    tours = _lignes(tmp_path)
    assert [(t["id"], t["bras"]) for t in tours] == [("V-X-01.0", "prod"), ("V-X-01.0", "a1"), ("V-X-01.0", "a2"),
                                                     ("V-X-02.0", "a1"), ("V-X-02.0", "a2"), ("V-X-02.0", "prod")]
    for t in tours:
        assert ec.manques(t) == [], (t["bras"], ec.manques(t))
        assert "[[psup:7596]]" in t["reponse_designee"] and "[[" not in t["reponse"]
        assert t["ids_rendus"] == ["psup:7596", "psup:1"] and t["messages_eleve"] == [t["question"]]
        unite = (1000 * 1.80 * 1.1225 + 100 * 5.50 * 1.1225) / 1e6      # tarif plein glm-5.3 (config.PRICES)
        assert t["cout_facture_usd"] == pytest.approx(len(t["appels"]) * unite, rel=1e-3)
    assert len(tours[0]["appels"]) == 3 and all(len(t["appels"]) == 2 for t in tours if t["bras"] != "prod")
    assert all(t["valeurs"] for t in tours if t["bras"] != "prod")     # A lit la fiche d'office ; la prod, non
    prod, a1 = tours[0], tours[1]
    assert prod["premier_mot_s"] == prod["latence_s"]
    assert a1["premier_mot_s"] == round(a1["appels"][-1]["debut_s"] + 0.8, 2)
    assert [a["role"] for a in a1["appels"]] == ["plan", "redaction"]
    assert [a.get("effort") for a in tours[2]["appels"]] == [None, "none"]


def test_artefact_manquant_arrete_apres_le_premier_tour_du_bras(tmp_path):
    """Témoin de la règle 13779 : sans premier texte mesuré, le banc s'arrête au premier tour du bras a1 (2e tour)."""
    c = ClientFaux(_reponses, premier_texte=False)
    bilan = ec.jouer(c, _bras(c), QS, tmp_path, log=lambda s: None)
    assert bilan["tours_joues"] == 2 and "artefacts du 1er tour de a1" in bilan["arret"]


def test_plafond_arrete_avant_le_tour_qui_le_depasserait(tmp_path):
    c = ClientFaux(_reponses)
    assert ec.jouer(c, _bras(c), QS, tmp_path, plafond=0.3, log=lambda s: None)["tours_joues"] == 0
    g = ec.Garde(1.0, reserve=0.4)
    g.ajouter(0.6)
    assert g.raison() is not None                 # 0,6 + 0,6 (le tour le plus cher vu) > 1,0
    g2 = ec.Garde(1.0, reserve=0.4)
    g2.ajouter(0.3)
    assert g2.raison() is None                    # 0,3 + 0,4 <= 1,0


def test_reprise_saute_les_tours_faits(tmp_path):
    c = ClientFaux(_reponses)
    ec.jouer(c, _bras(c), QS[:1], tmp_path, log=lambda s: None)
    bilan = ec.jouer(c, _bras(c), QS, tmp_path, log=lambda s: None)
    assert bilan["tours_joues"] == 3 and len(_lignes(tmp_path)) == 6
    # La dépense déjà journalisée compte dans le plafond de la reprise, et le bilan la dit.
    assert bilan["tours_deja_faits"] == 3 and bilan["depense_avant_usd"] > 0
    assert bilan["depense_usd"] == pytest.approx(sum(t["cout_facture_usd"] for t in _lignes(tmp_path)), abs=1e-6)


def test_reprise_refuse_une_ligne_tronquee(tmp_path):
    """Un journal coupé en pleine ligne arrête la reprise avant tout appel, plutôt que de compter une dépense fausse."""
    (tmp_path / "tours.jsonl").write_text('{"id": "V-X-01.0", "bras": "pr')
    c = ClientFaux(_reponses)
    with pytest.raises(json.JSONDecodeError):
        ec.jouer(c, _bras(c), QS, tmp_path, log=lambda s: None)
    assert c.releve.fournisseurs == []


def test_reprise_plafond_compte_la_depense_deja_faite(tmp_path):
    (tmp_path / "tours.jsonl").write_text(json.dumps({"id": "V-X-01.0", "bras": "prod", "cout_facture_usd": 5.7}) + "\n")
    c = ClientFaux(_reponses)
    bilan = ec.jouer(c, _bras(c), QS, tmp_path, plafond=6.0, log=lambda s: None)
    assert bilan["tours_joues"] == 0 and "plafond" in bilan["arret"]


def test_panne_gardee_avec_son_cout(tmp_path):
    def casse():
        raise RuntimeError("réseau")

    class ClientCasse(ClientFaux):
        def complete(self, **kw):
            self.releve.fournisseurs.append({"fournisseur": "scaleway", "secondes": 1.0, "echec": "HTTP 500"})
            casse()

    c = ClientCasse(_reponses)
    bilan = ec.jouer(c, _bras(c), QS, tmp_path, log=lambda s: None)
    assert bilan["pannes"] == ec.PANNES_MAX or "artefacts" in bilan["arret"]
    assert _lignes(tmp_path)[0]["erreur"].startswith("PanneModele")


def test_construire_refuse_un_levier_de_test(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_UN_COUP", "lecture_office_absente")
    with pytest.raises(SystemExit, match="aucun levier"):
        ec.construire()


def test_questions_lues_dans_le_banc_vertical():
    if not ec.RACINE.joinpath("src/eval/multiversion/lanceur.py").exists():
        pytest.skip("lanceur absent")
    from src.eval.multiversion.lanceur import BANCS
    if not BANCS["vertical"].exists():
        pytest.skip("banc vertical absent de cette machine")
    qs = ec.questions()
    assert [q["id"] for q in qs] == ec.QUESTIONS and all(q["question"].strip() for q in qs)
    assert qs[0]["question"].startswith("salut, je suis en terminale spé maths NSI a Clermont")
