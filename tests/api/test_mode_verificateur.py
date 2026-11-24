"""Interrupteur du vérificateur (ordre 2026-11-02-1515, décision de Matteo 14020 et 14022) : `ORIENTIA_VERIFICATEUR`
lu au démarrage (`src/api/mode_verificateur.py`), passé au pipeline, montré dans `/health`, vérifié par le canary,
résumé dans le journal du tour. Conception : docs/verificateur/CONCEPTION-observation.md."""
from __future__ import annotations

import json
import logging
from pathlib import Path

import pytest

from scripts.prod.canary_health import ecarts, ecarts_verificateur
from src.api import mode_verificateur as mv
from src.api import v2 as sv2

RACINE = Path(__file__).resolve().parents[2]
ATT = json.loads((RACINE / "docs/prod/empreintes_attendues.json").read_text(encoding="utf-8"))


def test_actif_par_defaut(monkeypatch):
    monkeypatch.delenv(mv.VARIABLE, raising=False)
    assert mv.choix() == {"demande": "actif", "mode": "actif", "anomalie": None}


@pytest.mark.parametrize("valeur", ["actif", "observation", " observation "])
def test_modes_connus(monkeypatch, valeur):
    monkeypatch.setenv(mv.VARIABLE, valeur)
    c = mv.choix()
    assert c["mode"] == valeur.strip() and c["anomalie"] is None


def test_valeur_inconnue_sert_actif_et_le_dit(monkeypatch):
    monkeypatch.setenv(mv.VARIABLE, "eteint")
    c = mv.choix()
    assert c["mode"] == "actif" and c["demande"] == "eteint" and "inconnue" in c["anomalie"]


def _service(choix):
    from src.v2.conversations import Memoire
    return sv2.ServiceV2(outils=None, fabriquer=lambda: None, memoire=Memoire(), empreinte={"src_v2_sha": "x"},
                         verificateur=choix)


def test_sante_dit_le_mode_en_dernier():
    s = _service(mv.choix() | {"mode": "observation", "demande": "observation"}).sante()
    assert list(s)[0] == "ok" and list(s)[-2] == "verificateur"
    assert s["verificateur"] == {"mode": "observation", "demande": "observation", "anomalie": None}


def test_fabrique_passe_le_mode_au_pipeline(monkeypatch):
    class OutilsFil:          # doublure de tests/test_metiers.py (test_api_v2h_fabrique_metiers_et_garde_ses_empreintes)
        conversation, fil, metiers_actif = True, True, True

    monkeypatch.setenv("MISTRAL_API_KEY", "factice")
    monkeypatch.setattr(sv2, "VERSION", "v2g")       # version sans métiers : les doublures d'outils suffisent
    _, pipeline = sv2.fabrique_mistral(OutilsFil(), {"actif": "mistral"}, "observation")()
    assert pipeline.verificateur == "observation"
    _, pipeline = sv2.fabrique_mistral(OutilsFil(), {"actif": "mistral"})()
    assert pipeline.verificateur == "actif"


def _sain(mode="actif"):
    from src.api import cerveau
    return {"ok": True, "signalements_ecriture": {"ok": True},
            "v2": {**ATT["v2"], "cerveau": cerveau.sante({"demande": "mistral", "actif": "mistral", "secours": "scaleway",
                                                              "anomalie": None}),
                   "verificateur": mv.sante({"demande": mode, "mode": mode, "anomalie": None}),
                   "limite_tour": {"echeance_s": 120.0, "route_s": 150.0, "demande": None, "anomalie": None}}}


def test_canary_accepte_les_deux_modes():
    assert ATT["verificateurs_permis"] == ["actif", "observation"]
    assert ecarts(_sain("actif"), ATT) == [] and ecarts(_sain("observation"), ATT) == []


def test_canary_rougit_sur_chaque_ecart(monkeypatch):
    permis = ATT["verificateurs_permis"]
    monkeypatch.setenv(mv.VARIABLE, "eteint")
    assert ecarts_verificateur(mv.sante(mv.choix()), permis)          # valeur inconnue : anomalie
    assert ecarts_verificateur(None, permis)                          # bloc absent
    assert ecarts_verificateur({"mode": "eteint", "anomalie": None}, permis)
    sain = _sain()
    del sain["v2"]["verificateur"]
    assert ecarts(sain, ATT)


def test_journal_porte_le_resume_du_verificateur(caplog):
    trace = {"verificateur": {"mode": "observation", "motifs": ["chiffres_non_adosses"], "reecriture": True,
                              "consigne": "Ces chiffres ne sont dans aucun résultat : 80 %.", "lecture_office": [],
                              "phrases_a_retirer": ["Tes chances sont de 80 %."]},
             "verification_finale": {"citations_invalides": []}}
    with caplog.at_level(logging.INFO, logger="orientia.api.v2"):
        sv2._journal("rid", "conversation-1", 0.0, r={"trace": trace}, usage={})
        sv2._journal("rid", "conversation-1", 0.0, erreur="MODELE_EN_PANNE")
    lignes = [json.loads(r.getMessage()) for r in caplog.records]
    assert lignes[0]["verificateur"] == {"mode": "observation", "reecriture": True, "motifs": ["chiffres_non_adosses"],
                                         "retraits": 1, "lecture_office": 0, "citation_invalide_servie": 0}
    assert lignes[1]["verificateur"] is None
    # Jamais de texte de la réponse dans le journal (CONTRAT-interface-v2, section 6).
    assert "80 %" not in caplog.text and "Tes chances" not in caplog.text


def test_fumee_lit_les_garanties_selon_le_mode():
    """Une garantie fausse rougit la fumée en actif ; en observation c'est une mesure (`scripts/prod/fumee_v2.py`)."""
    from scripts.prod.fumee_v2 import verdict_tour

    def res(mode):
        fin = {"type": "done", "garanties": {"adosses": False, "citations": True}, "verificateur": {"mode": mode}}
        return {"statut": 200, "latence_s": 1.0, "evenements": [{"type": "sources"}, {"type": "token"}, fin]}
    assert any("garantie rouge" in e for e in verdict_tour({}, res("actif"), []))
    assert verdict_tour({}, res("observation"), []) == []
