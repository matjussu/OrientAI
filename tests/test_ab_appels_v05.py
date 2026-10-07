"""Chemin complet de la mesure A/B (`results/demo/2026-10-06-metiers-v05/ab_appels.py`), hors ligne (condition de Jarvis
du 06/10 après l'incident) : `main()` de bout en bout, avec le service du serveur remplacé par le vrai pipeline candidat,
le vrai compteur (`ClientCompte`) et un client Mistral simulé. Vérifie :
- un tour réel (appel d'outil, brouillon, réécriture) écrit au journal son coût, ses appels par motif et ses relevés ;
- si la mise en forme lève une exception, le coût est QUAND MÊME écrit (c'est ce qui a manqué le 06/10) ;
- la garde refuse un tour qui pourrait passer le plafond, sans aucun appel au modèle.
"""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path
from types import SimpleNamespace

import pytest

RACINE = Path(__file__).resolve().parents[1]
# AB_SCRIPT : rejouer ces tests sur une autre version du script (témoin : la version fautive du 06/10 doit rougir).
SCRIPT = Path(os.environ.get("AB_SCRIPT") or RACINE / "results/demo/2026-10-06-metiers-v05/ab_appels.py")
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
pytestmark = pytest.mark.skipif(not BASE.exists(), reason="base métiers absente (METIERS_BASE)")


class FauxMistral:
    """Client Mistral simulé : un appel d'outil `metiers`, puis un brouillon avec une formulation interdite par R2
    (réécriture C5 ; une source omise n'en déclenche plus depuis le 06/10), puis une réponse. Chaque réponse porte un `usage` comme l'API."""

    def __init__(self):
        self.recus = []
        sorties = [("", [("metiers", {"metier": "actuaire"})], "tool_calls"), ("Actuaire, c'est un débouché possible.", [], "stop"),
                   ("Selon l'Onisep, actuaire est accessible avec ce diplôme, formation minimale.", [], "stop")]
        self.sorties = [self._msg(*s, i) for i, s in enumerate(sorties)]
        self.chat = SimpleNamespace(complete=self._complete)
        self.embeddings = SimpleNamespace(create=lambda **kw: SimpleNamespace(data=[], usage=None))

    @staticmethod
    def _msg(texte, appels, fin, i):
        calls = [SimpleNamespace(id=f"c{i}{k}", function=SimpleNamespace(name=n, arguments=json.dumps(a)))
                 for k, (n, a) in enumerate(appels)]
        usage = SimpleNamespace(prompt_tokens=1000 + 100 * i, completion_tokens=200 + 10 * i,
                                model_dump=lambda i=i: {"prompt_tokens": 1000 + 100 * i, "completion_tokens": 200 + 10 * i})
        # Contenu en parts, raisonnement compris, comme l'API GLM : `raisonnement` devient une longueur NON NULLE. Sans
        # elle, la version fautive du 06/10 (`len(raisonnement or "")`) passait ce test : 0 or "" ne plante pas.
        contenu = [{"type": "thinking", "thinking": f"je réfléchis {i}"}, {"type": "text", "text": texte}]
        return SimpleNamespace(model="zai-glm-5-3", usage=usage, choices=[SimpleNamespace(
            message=SimpleNamespace(content=contenu, tool_calls=calls or None), finish_reason=fin)])

    def _complete(self, **kw):
        self.recus.append(kw)
        return self.sorties.pop(0)


@pytest.fixture
def ab(monkeypatch, tmp_path):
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
    faux = FauxMistral()
    client = ClientCompte(faux)
    pipeline = Pipeline(client, outils=outils, classifieur=Filtre(), echeance_s=None, prompt="v4", conversation=True,
                        fil=True, metiers=True)
    service = SimpleNamespace(outils=outils, memoire=Memoire(), empreinte={"src_v2_sha": sv2.sha_src_v2()},
                              fil=lambda: (client, pipeline))
    monkeypatch.setattr(sv2, "demarrer", lambda: service)
    monkeypatch.setenv("MISTRAL_API_KEY", "fausse-pour-le-test")
    journal = tmp_path / "ab.jsonl"
    monkeypatch.setenv("AB_JOURNAL", str(journal))
    spec = importlib.util.spec_from_file_location("ab_appels", SCRIPT)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m, journal, faux


def _lancer(m, monkeypatch, tour="Q2.1"):
    monkeypatch.setattr("sys.argv", ["ab_appels.py", "--code", "test", "--tour", tour])
    return m.main()


def test_tour_complet_journalise(ab, monkeypatch):
    m, journal, faux = ab
    assert _lancer(m, monkeypatch) == 0
    lignes = [json.loads(l) for l in journal.read_text().splitlines()]
    assert len(lignes) == 1 and lignes[0]["cout_usd"] and lignes[0]["cout_usd"] > 0
    x = lignes[0]
    assert [a["motif"] for a in x["appels"]] == ["outil", "réponse", "réécriture"]
    assert [a["entree"] for a in x["appels"]] == [1000, 1100, 1200] and x["brouillons"] == [
        len("Actuaire, c'est un débouché possible."), len("Selon l'Onisep, actuaire est accessible avec ce diplôme, formation minimale.")]
    assert "formulations_interdites" in x["releves_brouillon1"] and x["outils"][0]["nom"] == "metiers"
    assert len(x["usage_brut"]) == 3 and not faux.sorties
    assert all(a["car_raisonnement"] > 0 for a in x["appels"])


def test_cout_ecrit_meme_si_la_mise_en_forme_echoue(ab, monkeypatch):
    m, journal, _ = ab

    def casse(*a, **k):
        raise TypeError("object of type 'int' has no len()")          # l'exception réelle du 06/10
    monkeypatch.setattr(m, "assembler", casse)
    assert _lancer(m, monkeypatch) == 0
    x = json.loads(journal.read_text().splitlines()[0])
    assert x["cout_usd"] and x["cout_usd"] > 0 and x["erreur"].startswith("assemblage : TypeError")


def test_garde_refuse_sans_appel(ab, monkeypatch):
    m, journal, faux = ab
    journal.write_text(json.dumps({"code": "x", "tour": "Q1.2", "cout_usd": m.PLAFOND_USD - 0.1}) + "\n")
    assert _lancer(m, monkeypatch) == 2
    assert len(journal.read_text().splitlines()) == 1 and not faux.recus
