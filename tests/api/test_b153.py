"""B153 : la bascule vers Mistral ne rejoue pas `reasoning_effort: "none"`, que Mistral refuse (`src/api/cerveau.py`).

Repris de feat/vitesse-lot2 (ef4408ae, tests `test_b153_*` de `tests/test_vitesse_lot2.py`) pour l'ordre
2026-11-02-1500 (prototype A, rédaction sans réflexion). Mesure : sonde du 26/10 (BACKLOG B148), Mistral refuse « none »
sur zai-glm-5-3 (400) et accepte `low`. Levier de falsification : `ORIENTIA_SABOTAGE_CERVEAU=secours_rejoue_effort`.
"""
from __future__ import annotations

import pytest

from tests.api.test_cerveau import DEMANDE, SdkFaux, client, http, reponse


class _MistralRefuseNone(SdkFaux):
    def complete(self, **kw):
        if kw.get("reasoning_effort") == "none":
            self.recus.append(kw)
            raise http(400)
        return super().complete(**kw)


@pytest.fixture(autouse=True)
def _sans_levier_cerveau(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_CERVEAU", raising=False)


def _bascule(effort, *issues_mistral):
    from src.v2.pipeline import MODELE
    scw, mis = SdkFaux(http(503)), _MistralRefuseNone(*(issues_mistral or (reponse(MODELE, sortie=30),)))
    c = client(scw, mis)                       # horloge figée : le délai restant rejoué est celui de la demande
    return c, scw, mis, {**DEMANDE, "reasoning_effort": effort}


def test_b153_secours_retire_none():
    from src.api import cerveau
    from src.v2.pipeline import MODELE
    c, scw, mis, demande = _bascule("none")
    r = c.chat.complete(**demande)
    assert scw.recus[0]["reasoning_effort"] == "none"                      # Scaleway a bien reçu « none »
    attendu = {k: v for k, v in demande.items() if k != "reasoning_effort"}
    assert mis.recus == [{**attendu, "model": MODELE}]                     # le reste de la demande, tel quel
    assert r.model == cerveau.MODELE_SCALEWAY
    f = c.releve.fournisseurs
    assert [x["fournisseur"] for x in f] == ["scaleway", "mistral"] and f[1]["effort_retire"] == "none"


def test_b153_secours_garde_un_effort_admis():
    """Seul « none » est refusé par Mistral : `low` passe tel quel, et rien n'est relevé comme retiré."""
    c, _, mis, demande = _bascule("low")
    c.chat.complete(**demande)
    assert mis.recus[0]["reasoning_effort"] == "low" and "effort_retire" not in c.releve.fournisseurs[1]


def test_b153_falsification_secours_rejoue_effort(monkeypatch):
    """Levier `secours_rejoue_effort` : l'ancien rejeu tel quel ; Mistral refuse, les deux fournisseurs ont échoué."""
    from mistralai.client import errors
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", "secours_rejoue_effort")
    c, _, mis, demande = _bascule("none")
    with pytest.raises(errors.SDKError):
        c.chat.complete(**demande)
    assert mis.recus[0]["reasoning_effort"] == "none" and c.releve.fournisseurs[1]["echec"] == "HTTP 400"
