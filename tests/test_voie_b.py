"""Branchement de la voie (b) (`src/v2/pipeline.py`, `_poser_jetons` ; version jouée `versions/v2rb.py` ;
`docs/chiffres/REGLE-eclaireur-voie-b.md`, section 2). Tous les tests passent par la classe réellement jouée, `V2RB` :
son `ask`, son `_fil` et le pipeline réel en prompt v8 (règle de Matteo 13779), avec des doublures pour le modèle, les
outils et l'appel qui pose les jetons. Aucun appel d'API, aucune base.

Garanties, avec leur levier (`ORIENTIA_SABOTAGE_V2`, règle 9) :
- V1 : les nombres de la rédaction v8 sont rendus par le code depuis les jetons posés ; l'appel est compté au budget ;
- V2 : toute panne de l'appel sert la réponse v8 (levier `pose_repli_absent` : la panne remonte) ;
- V3 : sans appel fait avec l'effort « low » envoyé, le banc s'arrête après la 1re conversation (levier
  `pose_jetons_coupee`) ;
- V4 : un chiffre ne déclenche plus la réécriture (témoin : la même rédaction, en v2r, la déclenche) ;
- V5 : un nombre discordant n'est jamais servi ; un mot changé par l'appel n'est jamais servi.
"""
from __future__ import annotations

import threading
from types import SimpleNamespace

import httpx
import pytest

from src.eval.multiversion import comptage
from src.eval.multiversion.lanceur import _jouer_conversation
from src.eval.multiversion.versions import v2rb
from src.v2 import chiffres as ch
from src.v2.conversations import Memoire
from src.v2.pipeline import Pipeline
from tests.test_chiffres_designes import SC, FiltreFaux, ModeleFaux, OutilsFaux, _msg

V8 = "Saint-Charles [[psup:39214]] : 60 places, et une proposition à 44 % des candidats."
JETONS = ("Saint-Charles [[psup:39214]] : [[psup:39214#Places]], et une proposition à [[psup:39214#Taux d'accès]] "
          "des candidats.")


@pytest.fixture(autouse=True)
def propre(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)


class Cerveau(ModeleFaux):
    """Le client du fil : réponses du modèle, et le relevé du tour que `V2I.ask` lit."""

    def nouveau_releve(self):
        self.releve = comptage.Releve()
        self.releve.fournisseurs = []
        return self.releve


class Pose:
    """Doublure de l'appel qui pose les jetons : `transforme(réponse) -> sortie`, ou une exception."""

    def __init__(self, transforme):
        self.transforme, self.chat, self.dernier_corps, self.appels = transforme, self, None, 0

    def complete(self, model, messages, timeout_ms=60_000, **reglages):
        self.dernier_corps = {"model": model, **reglages}
        self.appels += 1
        if isinstance(self.transforme, Exception):
            raise self.transforme
        reponse = messages[1]["content"].split("Réponse à recopier :\n", 1)[1]
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=self.transforme(reponse)))],
                               usage=SimpleNamespace(prompt_tokens=3000, completion_tokens=800,
                                                     completion_tokens_details={"reasoning_tokens": 300}))


def jouer(monkeypatch, redaction, transforme=lambda r: r.replace(V8, JETONS), reponses=None):
    """Une conversation d'un tour, jouée par le lanceur sur `V2RB` : (enregistrement, modèle, appel qui pose)."""
    cerveau = Cerveau(reponses or [_msg(appels=[("lire_fiche", {"ids": [SC]})]), _msg(redaction)])
    pose = Pose(transforme)
    monkeypatch.setattr(v2rb, "ClientEffort", lambda cle: pose)
    v = v2rb.V2RB.__new__(v2rb.V2RB)
    v.modele, v._local, v._cle = "zai-glm-5-3", threading.local(), "x"
    pipeline = Pipeline(cerveau, outils=OutilsFaux(), classifieur=FiltreFaux(), sommeil=lambda s: None, prompt="v8")
    v.service = SimpleNamespace(memoire=Memoire(), fabriquer=lambda: (cerveau, pipeline))
    (tour,) = _jouer_conversation(v, {"id": "Q1", "persona": "p", "turns": ["Une licence info à Marseille ?"]}, "banc")
    return tour, cerveau, pose


# ─────────────────────────── V1 : jetons posés, rendus par le code, appel compté ───────────────────────────

def test_v1_nombres_rendus_par_le_code_et_appel_compte(monkeypatch):
    tour, cerveau, pose = jouer(monkeypatch, V8)
    t = tour["trace"]["pose_jetons"]
    assert t["appel"] and t["ok"] and t["poses"] == 2 and t["effort_envoye"] == "low" and pose.appels == 1
    assert "60 places" in tour["answer"] and "44 %" in tour["answer"] and "[[psup:39214#" not in tour["answer"]
    assert tour["trace"]["chiffres_designes"]["ecrits"] == 2 and tour["trace"]["garantie_adosses"]
    assert tour["usage"]["glm-5.3"] == {"appels": 1, "entree": 3000, "sortie": 800, "non_mesures": 0}
    assert any(a.get("role") == "pose_jetons" for a in tour["appels_cerveau"])
    assert v2rb.V2RB.arret([tour]) is None
    assert t["texte_v8"] == V8 and t["sortie_modele"] == JETONS and t["texte_jetons"] == JETONS


def test_v1_modele_et_reglages_de_l_appel():
    """L'effort passe en HTTP brut (B296), et l'instrument est celui de la règle."""
    assert v2rb.REGLAGES_POSE == {"reasoning_effort": "low", "max_tokens": 4000} and v2rb.MODELE_POSE == "glm-5.3"
    assert v2rb.sha_instrument() == v2rb.INSTRUMENT_SHA == "10888abf3ac5"


# ─────────────────────────── V2 : repli vers la prod ───────────────────────────

def test_v2_panne_de_l_appel_sert_la_v8_et_compte_sa_borne(monkeypatch):
    tour, _, _ = jouer(monkeypatch, V8, transforme=httpx.ReadTimeout("lent"))
    t = tour["trace"]["pose_jetons"]
    assert t["repli"] and t["erreur"].startswith("ReadTimeout") and not tour["error"]
    assert "60 places" in tour["answer"] and "44 %" in tour["answer"]
    assert tour["usage"]["glm-5.3"]["sortie"] == 4000 and t["cout_borne"]        # coût inconnu : à sa borne
    assert v2rb.V2RB.arret([tour]) is None


def test_v2_falsification_pose_repli_absent(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "pose_repli_absent")
    tour, _, _ = jouer(monkeypatch, V8, transforme=httpx.ReadTimeout("lent"))
    assert tour["error"] and tour["error"].startswith("ReadTimeout")


def test_v2_echeance_proche_appel_saute(monkeypatch):
    monkeypatch.setattr("src.v2.pipeline.POSE_MIN_S", 10_000.0)
    tour, _, pose = jouer(monkeypatch, V8)
    assert pose.appels == 0 and "échéance proche" in tour["trace"]["pose_jetons"]["motif"]
    assert "44 %" in tour["answer"]


# ─────────────────────────── V3 : contrôle d'artefacts ───────────────────────────

def test_v3_falsification_appel_coupe_arrete_le_banc(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "pose_jetons_coupee")
    tour, _, pose = jouer(monkeypatch, V8)
    assert pose.appels == 0 and "levier" in v2rb.V2RB.arret([tour])


def test_v3_appel_saute_a_juste_titre_n_arrete_pas_le_banc(monkeypatch):
    """Éclaireur du 29/10, V-SAN-04 : l'appel sauté (échéance proche) arrêtait le banc ; c'est légitime."""
    monkeypatch.setattr("src.v2.pipeline.POSE_MIN_S", 10_000.0)
    tour, _, pose = jouer(monkeypatch, V8)
    sans_pose = {**tour, "turn": 1, "trace": {k: v for k, v in tour["trace"].items() if k != "pose_jetons"}}
    assert pose.appels == 0 and v2rb.V2RB.arret([tour, sans_pose]) is None


def test_v3_conversation_coupee_avant_redaction_n_arrete_pas_le_banc(monkeypatch):
    """Éclaireur du 29/10, V-SAN-12.0 : échéance avant la rédaction, aucun bloc pose_jetons ; légitime. Le branchement se
    juge sur la 1re conversation du banc (`garde_pose.py`, témoin ci-dessous)."""
    tour, _, _ = jouer(monkeypatch, V8)
    tour["trace"].pop("pose_jetons")
    assert v2rb.V2RB.arret([tour]) is None


def test_v3_garde_de_la_premiere_conversation(monkeypatch, tmp_path):
    import json
    import subprocess
    import sys
    from pathlib import Path
    garde = Path(__file__).resolve().parents[1] / "results/multiversion/2026-10-29_eclaireur_voie_b/garde_pose.py"
    tour, _, _ = jouer(monkeypatch, V8)
    f = tmp_path / "v2rb.jsonl"
    f.write_text(json.dumps(tour, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    assert subprocess.run([sys.executable, str(garde), str(f), "Q1"]).returncode == 0
    tour["trace"].pop("pose_jetons")
    f.write_text(json.dumps(tour, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    assert subprocess.run([sys.executable, str(garde), str(f), "Q1"], capture_output=True).returncode == 1


def test_v3_effort_non_envoye_arrete_le_banc(monkeypatch):
    tour, _, _ = jouer(monkeypatch, V8)
    tour["trace"]["pose_jetons"]["effort_envoye"] = None            # ce que le SDK aurait fait (B296)
    assert "sans reasoning_effort" in v2rb.V2RB.arret([tour])


def test_v3_temoin_du_corps_refuse_le_sdk():
    from mistralai.client import Mistral

    class ParLeSdk:
        def __init__(self, cle, transport):
            self.chat = Mistral(api_key=cle, server_url=v2rb.SERVEUR, client=httpx.Client(transport=transport)).chat

        def complete(self, model, messages, **kw):
            return self.chat.complete(model=model, messages=messages, **kw)
    v2rb.temoin_corps()                                              # le client de la version : vert
    with pytest.raises(SystemExit, match="reasoning_effort"):
        v2rb.temoin_corps(lambda cle, transport: ParLeSdk(cle, transport))


# ─────────────────────────── V4 : les chiffres sortent de la réécriture ───────────────────────────

FAUX = "Saint-Charles [[psup:39214]] a un taux d'accès de 99 %. Bon courage."


def test_v4_chiffre_non_adosse_retire_sans_reecriture(monkeypatch):
    tour, cerveau, pose = jouer(monkeypatch, FAUX)
    assert len(cerveau.recus) == 2 and pose.appels == 0          # aucune réécriture, rien à désigner
    assert "99" not in tour["answer"] and "Bon courage." in tour["answer"]


def test_v4_temoin_la_meme_redaction_en_v2r_declenche_la_reecriture():
    cerveau = Cerveau([_msg(appels=[("lire_fiche", {"ids": [SC]})]), _msg(FAUX), _msg("Bon courage.")])
    cerveau.nouveau_releve()
    from src.v2.pipeline import EtatConversation
    Pipeline(cerveau, outils=OutilsFaux(), classifieur=FiltreFaux(), sommeil=lambda s: None,
             prompt="v8").repondre("Une licence info à Marseille ?", EtatConversation())
    assert len(cerveau.recus) == 3


# ─────────────────────────── V5 : discordance et mot changé jamais servis ───────────────────────────

def test_v5_nombre_discordant_jamais_servi(monkeypatch):
    redaction = "Saint-Charles [[psup:39214]] a fait une proposition à 47 % des candidats."
    tour, _, _ = jouer(monkeypatch, redaction, transforme=lambda r: r.replace("47 %", "[[psup:39214#Taux d'accès]]"))
    assert tour["trace"]["pose_jetons"]["discordants"] and "47" not in tour["answer"] and ch.FICHE in tour["answer"]


def test_v5_mot_change_par_l_appel_jamais_servi(monkeypatch):
    tour, _, _ = jouer(monkeypatch, V8, transforme=lambda r: r.replace(V8, JETONS.replace("une proposition",
                                                                                           "une réponse positive")))
    t = tour["trace"]["pose_jetons"]
    assert not t["ok"] and t["repli"] and "une proposition" in tour["answer"] and "réponse positive" not in tour["answer"]


# ─────────────────────────── V6 : la phrase relevée seule est retirée ───────────────────────────

DEUX = ("Saint-Charles [[psup:39214]] est une petite promotion de 60 places, plus sélective qu'ailleurs.\n"
        "- 60 places, chiffre stable depuis 2024.")


def _deux(r):
    return r.replace("de 60 places", "de [[psup:39214#Places]]").replace("- 60 places", "- [[psup:39214#Places]]")


def test_v6_seule_la_phrase_relevee_est_retiree(monkeypatch):
    """Éclaireur du 29/10, V-MAT-02.1 : le même jeton dans deux phrases ; seule celle dont l'année est contredite part."""
    tour, _, _ = jouer(monkeypatch, DEUX, transforme=_deux)
    t = tour["trace"]["pose_jetons"]
    assert len(t["phrases_retirees"]) == 1 and "depuis 2024" in t["phrases_retirees"][0]
    assert "petite promotion de 60 places" in tour["answer"]


def test_v6_falsification_retrait_par_jeton(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "retrait_par_jeton")
    tour, _, _ = jouer(monkeypatch, DEUX, transforme=_deux)
    assert len(tour["trace"]["pose_jetons"]["phrases_retirees"]) == 2       # le défaut du 29/10 revient


# ─────────────────────────── B305 : garde de temps de la réécriture (commune aux versions) ───────────────────────────

def _v8_reecriture(apres_redaction):
    """Le tour démarre à 0 ; une fois la 1re rédaction rendue (2 appels au modèle), l'horloge vaut `apres_redaction`."""
    from src.v2.pipeline import EtatConversation
    cerveau = Cerveau([_msg(appels=[("lire_fiche", {"ids": [SC]})]), _msg(FAUX), _msg("Bon courage.")])
    cerveau.nouveau_releve()
    p = Pipeline(cerveau, outils=OutilsFaux(), classifieur=FiltreFaux(), sommeil=lambda s: None, prompt="v8",
                 horloge=lambda: apres_redaction if len(cerveau.recus) >= 2 else 0.0)
    r = p.repondre("Une licence info à Marseille ?", EtatConversation())
    return cerveau, r


def test_b305_reecriture_sautee_pres_de_l_echeance():
    """Il reste 10 s au tour après la 1re rédaction (110 s consommées) : la réécriture n'est pas tentée, le brouillon est
    servi nettoyé, comme par le secours d'une échéance, et le chiffre non adossé ne part pas."""
    cerveau, r = _v8_reecriture(110.0)
    assert len(cerveau.recus) == 2
    assert r["trace"]["reecriture_sautee"].startswith("échéance proche")
    assert "99" not in r["reponse"] and not r["trace"].get("echeance")


def test_b305_falsification_sans_garde_la_reecriture_part(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "reecriture_sans_garde")
    cerveau, r = _v8_reecriture(110.0)
    assert len(cerveau.recus) == 3 and "reecriture_sautee" not in r["trace"]


def test_b305_temoin_avec_du_temps_la_reecriture_part():
    cerveau, r = _v8_reecriture(1.0)
    assert len(cerveau.recus) == 3 and "reecriture_sautee" not in r["trace"]
