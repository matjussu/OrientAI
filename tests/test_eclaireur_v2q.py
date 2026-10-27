"""Passage à blanc de l'éclaireur v2q chez Scaleway (`results/multiversion/2026-10-27_eclaireur_v2q/REGLE.md`, section
6), hors ligne, sans clé ni réseau.

Le lanceur multiversion n'a jamais tourné chez Scaleway (bancs v2l à v2p joués chez Mistral). Ce test joue la v2q par
`lanceur.jouer`, sur la vraie base de la v2p et le vrai pipeline, avec un SDK Scaleway factice : le registre doit compter
le coût facturé de `glm-5.3`, le premier appel porter « none », et le comptage de l'éclaireur lire la sortie. Puis la
garde de budget : elle coupe avant un tour qui passerait le plafond, et une marge sous le coût d'un tour laisse passer
(témoin rouge). Sautés si la base locale n'est pas celle de la v2p ou si le banc vertical est absent (CI).
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from src.eval.battery.config import PRICES
from src.eval.multiversion import lanceur

RACINE = Path(__file__).resolve().parents[1]
ICI = RACINE / "results/multiversion/2026-10-27_eclaireur_v2q"
BASE = RACINE / "data/processed/base_etape_c.sqlite"
PLAFOND, MARGE = 3.00, 0.30          # REGLE, section 3


def _module(nom: str):
    spec = importlib.util.spec_from_file_location(nom, ICI / f"{nom}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _reponse(texte: str, entree: int, sortie: int, raisonnement: int):
    return SimpleNamespace(
        model="glm-5.3",
        usage=SimpleNamespace(prompt_tokens=entree, completion_tokens=sortie,
                              prompt_tokens_details=SimpleNamespace(cached_tokens=0),
                              completion_tokens_details=SimpleNamespace(reasoning_tokens=raisonnement)),
        choices=[SimpleNamespace(message=SimpleNamespace(content=texte, tool_calls=None), finish_reason="stop")])


class _Scaleway:
    def __init__(self, reponses):
        self.reponses, self.recus = list(reponses), []

    def complete(self, **kw):
        self.recus.append(kw)
        return self.reponses.pop(0)


class _MistralInterdit:
    def complete(self, **kw):
        raise AssertionError(f"appel chez Mistral inattendu : {kw.get('model')}")


@pytest.fixture
def v2q(monkeypatch, tmp_path):
    from src.api import v2 as sv2
    if not lanceur.BANCS["vertical"].exists():
        pytest.skip("banc vertical absent (hors dépôt)")
    if not BASE.exists() or sv2._sha256_fichier(BASE) != sv2.ATTENDU_V2Q["base_sha256"]:
        pytest.skip("la base locale n'est pas celle de la v2p")
    for k in ("ORIENTIA_SABOTAGE_PROD", "ORIENTIA_SABOTAGE_V2", "ORIENTIA_SABOTAGE_CERVEAU", "ORIENTIA_SABOTAGE_LANCEUR",
              "ORIENTIA_SABOTAGE_ROUTEUR", "ORIENTIA_BASE_C_PATH"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("MISTRAL_API_KEY", "cle-factice-jamais-appelee")
    monkeypatch.setenv("SCALEWAY_API_KEY", "cle-factice-jamais-appelee")
    monkeypatch.setenv("ORIENTIA_CERVEAU", "scaleway")
    monkeypatch.setenv("ORIENTIA_DATE_FIGEE", "2026-10-27")
    monkeypatch.setattr(sv2, "VERSION", "v2q")
    monkeypatch.setattr(lanceur, "RESULTATS", tmp_path)
    from src.eval.multiversion.versions.v2q import V2Q
    from tests.test_v2_lotC import FiltreFaux
    v = V2Q()
    scaleway = _Scaleway([_reponse("Dis-m'en un peu plus sur ce que tu aimes en informatique.", 9000, 400, 0)])
    fabrique = v.service.fabriquer

    def fabriquer():
        client, p = fabrique()
        client.scaleway.chat._chat, client.mistral.chat._chat = scaleway, _MistralInterdit()
        p.classifieur = FiltreFaux()           # le filtre (mistral-small) ne fait pas partie du passage à blanc
        return client, p
    v.service.fabriquer = fabriquer
    return v, scaleway, tmp_path


def test_lanceur_joue_la_v2q_chez_scaleway_a_blanc(v2q):
    v, scaleway, resultats = v2q
    stats = lanceur.jouer(v, "vertical", "t", limite=["V-INF-17"], log=lambda *_: None,
                          plafonds={**lanceur.PLAFONDS_USD, "mistral": PLAFOND}, reserves={"mistral": MARGE})
    assert stats["tours_joues"] == 1 and stats["erreurs"] == 0 and stats["arret"] is None
    assert [k.get("reasoning_effort") for k in scaleway.recus] == ["none"]
    assert v.service.cerveau["actif"] == "scaleway"
    rec = json.loads((resultats / "t/v2q__vertical.jsonl").read_text().splitlines()[0])
    pin, pout = PRICES["glm-5.3"]
    attendu = round((9000 * pin + 400 * pout) / 1e6, 6)
    assert rec["cout_facture_usd"] == attendu and set(rec["usage"]) == {"glm-5.3"}
    budget = json.loads((resultats / "t/budget.json").read_text())
    assert budget["depense_usd"] == {"mistral": attendu}            # le registre de la garde compte le facturé
    # Le comptage de l'éclaireur lit cette sortie : témoin de la variable vert.
    c = _module("compter_eclaireur").main(resultats / "t")
    assert c["v2q"]["effort_premier_appel"] == ["none"] and c["v2q"]["premier_appel_raisonnement"] == [0]
    assert c["v2q"]["pannes_b153"] == [] and c["v2q"]["servis_en_partie_par_mistral"] == []
    assert c["recompte_usd"] == attendu and c["apparie"] == {"paires": 0}


def _rejouer(marge: float, couts: list[float], tmp_path: Path) -> float:
    b = lanceur.Budget(tmp_path / f"g{marge}", {"mistral": PLAFOND}, {"mistral": marge})
    for c in couts:
        if b.peut_jouer({"mistral"}):
            break
        b.ajouter_conversation({"mistral": c}, 0)
    return b.etat["depense_usd"].get("mistral", 0.0)


def test_garde_coupe_avant_le_plafond_et_temoin_rouge(tmp_path):
    """14 tours à 0,20 puis un à 0,29 (sous la marge) : la marge de la REGLE coupe avant le 15e (2,80 + 0,30 > 3,00) ; une
    marge de 0,10 laisse la réserve au plus cher vu (0,20), joue le 15e et passe le plafond (incident de l'éclaireur éco
    du 22/10 : marge sous le coût du tour suivant). La réserve est max(plus cher vu, marge) : `Budget._reserve`."""
    couts = [0.20] * 14 + [0.29]
    assert _rejouer(MARGE, couts, tmp_path) <= PLAFOND
    assert _rejouer(0.10, couts, tmp_path) > PLAFOND


def test_marge_borne_le_tour_le_plus_cher_estime():
    if not lanceur.BANCS["vertical"].exists():
        pytest.skip("banc vertical absent (hors dépôt)")
    _, stats = _module("choisir_questions").choisir()
    assert MARGE >= stats["max_36_usd"] >= stats["max_selection_usd"]
    assert stats["estime_deux_versions_usd"] <= PLAFOND
