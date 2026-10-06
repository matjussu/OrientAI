"""Chemin complet du joueur du banc final (`results/demo/2026-10-06-metiers-v05/jouer.py`), hors ligne, avant tout appel
payant (même exigence que pour la mesure A/B après l'incident du 06/10) : `main()` de bout en bout, service du serveur
remplacé par le vrai pipeline, le vrai compteur (cache compté) et un client simulé. Vérifie les deux coûts, l'écriture
après chaque tour, la pause après le 1er tour et la garde sur le facturé."""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
from types import SimpleNamespace

import pytest

from tests.test_ab_appels_v05 import FauxMistral

RACINE = Path(__file__).resolve().parents[1]
SCRIPT = Path(os.environ.get("JOUER_SCRIPT") or RACINE / "results/demo/2026-10-06-metiers-v05/jouer.py")
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
pytestmark = pytest.mark.skipif(not BASE.exists(), reason="base métiers absente (METIERS_BASE)")


class FauxAvecCache(FauxMistral):
    """Comme le client de l'A/B, avec des tokens en cache dans `usage` (comme l'API GLM)."""

    @staticmethod
    def _msg(texte, appels, fin, i):
        r = FauxMistral._msg(texte, appels, fin, i)
        r.usage.prompt_tokens_details = SimpleNamespace(cached_tokens=800)
        return r


@pytest.fixture
def jouer(monkeypatch, tmp_path):
    from src.api import v2 as sv2
    from src.eval.multiversion.comptage import ClientCompte
    from src.v2.conversations import Memoire
    from src.v2.outils import Outils
    from src.v2.pipeline import Pipeline

    class Filtre:
        def classify(self, message, history=None):
            return SimpleNamespace(label="in_scope", via="faux", reason="test", pre_written_response=None)

    outils = Outils(chemin_base=str(BASE), conversation=True, fil=True)
    outils.activer_metiers()
    faux = FauxAvecCache()

    def fil():
        client = ClientCompte(faux)
        return client, Pipeline(client, outils=outils, classifieur=Filtre(), echeance_s=None, prompt="v4",
                                conversation=True, fil=True, metiers=True)
    service = SimpleNamespace(outils=outils, memoire=Memoire(), fil=fil,
                              empreinte={"src_v2_sha": sv2.sha_src_v2(), "base_sha_fichier": "c44cb994d85e"})
    monkeypatch.setattr(sv2, "demarrer", lambda: service)
    monkeypatch.setenv("MISTRAL_API_KEY", "fausse-pour-le-test")
    monkeypatch.setenv("JOUER_SORTIE", str(tmp_path))
    spec = importlib.util.spec_from_file_location("jouer_v05", SCRIPT)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    monkeypatch.setattr(m, "PLAN", [("Q1", ["Et concrètement pour devenir actuaire ?"])])
    return m, tmp_path, faux


def _lancer(m, monkeypatch, *args):
    monkeypatch.setattr("sys.argv", ["jouer.py", "--passes", "1", *args])
    return m.main()


def test_tour_journalise_avec_les_deux_couts(jouer, monkeypatch):
    m, dossier, _ = jouer
    assert _lancer(m, monkeypatch) == 0
    d = json.loads((dossier / "reponses_final_passe1.json").read_text())
    t = d["conversations"][0]["tours"][0]
    assert t["cout_usd"] > t["cout_facture_usd"] > 0
    assert d["cout_total_facture_usd"] == pytest.approx(t["cout_facture_usd"])
    assert all(a["cache"] == 800 for a in t["releve_appels"] if a["type"] == "complete")
    assert len(t["brouillons"]) == 2 and t["verifications"] and t["outils"][0]["nom"] == "metiers"


def test_pause_continuer_et_arreter(jouer, monkeypatch):
    m, dossier, _ = jouer
    (dossier / "arreter").write_text("")
    assert _lancer(m, monkeypatch, "--pause-apres-premier") == 2
    d = json.loads((dossier / "reponses_final_passe1.json").read_text())
    assert d["arret"].startswith("arrêt demandé") and len(d["conversations"][0]["tours"]) == 1


def test_garde_sur_le_facture_refuse_sans_appel(jouer, monkeypatch):
    m, dossier, faux = jouer
    monkeypatch.setattr(m, "ARRET_TOTAL_USD", 0.0)
    assert _lancer(m, monkeypatch) == 2 and not faux.recus


def test_garde_compte_le_deja_facture(jouer, monkeypatch):
    """Relance sous le même go (06/10, 0,066 USD déjà facturés au banc arrêté) : la garde du total part de ce montant."""
    m, dossier, faux = jouer
    monkeypatch.setattr(m, "ARRET_TOTAL_USD", 0.5)
    assert _lancer(m, monkeypatch, "--deja-facture", "0.5") == 2 and not faux.recus
    d = json.loads((dossier / "reponses_final_passe1.json").read_text())
    assert d["gardes"]["deja_facture_usd"] == 0.5
