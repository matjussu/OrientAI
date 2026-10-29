"""Texte du raisonnement du cerveau dans la trace, sous un drapeau de banc (ordre 2026-10-28-0840, point 1, décision de
Jarvis du 29/10 ; `docs/chiffres/PROPOSITION-voie-designation.md`, section 1).

`src/api/flux_scaleway.py` est le filet B172 de la prod. Garanties, avec leur levier (`ORIENTIA_SABOTAGE_CERVEAU`,
règle 9) :
- R1 : drapeau absent, le transport se comporte comme celui de `main` à l'octet : même requête envoyée, même réponse
  rendue au SDK (statut, en-têtes, corps), même exception, même `mesure`. Le témoin est une copie figée du fichier de
  `main` (`temoins/flux_scaleway_main_02b8580a.py`, blob git `02b8580a`, dernier commit f34df6d3, en prod par la fusion
  de #294 `fd84ccac`), dont le blob est contrôlé ici. Levier `raisonnement_hors_banc` : le texte est gardé sans le
  drapeau, et R1 rougit ;
- R2 : drapeau posé, le texte du raisonnement reçu est gardé dans `mesure`, y compris celui d'un appel coupé par
  l'échéance, et `ClientCerveau` le recopie dans l'entrée de l'appel (journal du tour, champ `appels`). Levier
  `raisonnement_partiel_perdu` : le texte d'un appel coupé est jeté, et R2 rougit ;
- R3 : drapeau posé, la réponse rendue au SDK reste identique à l'octet (la capture ne change rien à ce que lit le
  pipeline) ;
- R4 : drapeau posé, `/health` le montre (`cerveau.banc_raisonnement`) et le canary rougit ; absent, le bloc est celui
  d'avant.
Aucun appel d'API, aucune base lue.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
from pathlib import Path

import httpx
import pytest

from src.api import cerveau
from src.api import flux_scaleway
from src.api.flux_scaleway import FournisseurMuet, TransportFlux
from tests.api.test_cerveau import MESSAGES, SdkFaux, reponse
from tests.api.test_flux_scaleway import FLUX_OUTIL, FLUX_TEXTE, Faux, Horloge, morceau, sdk, sse

TEMOIN = Path(__file__).parent / "temoins" / "flux_scaleway_main_02b8580a.py"
BLOB_MAIN = "02b8580a0734786cf2eed2cafc72055db9a7abe4"
DRAPEAU = flux_scaleway.DRAPEAU_RAISONNEMENT


@pytest.fixture(autouse=True)
def propre(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_CERVEAU", raising=False)
    monkeypatch.delenv(DRAPEAU, raising=False)


def _main():
    spec = importlib.util.spec_from_file_location("flux_scaleway_main", TEMOIN)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_r1_le_temoin_est_le_fichier_de_main():
    blob = subprocess.run(["git", "hash-object", str(TEMOIN)], capture_output=True, text=True, check=True).stdout.strip()
    assert blob == BLOB_MAIN


# Un flux qui raisonne, écrit, puis dépasse l'échéance : quatre morceaux, l'horloge passe 120 s au quatrième.
FLUX_COUPE = [sse(morceau({"role": "assistant", "content": ""}), morceau({"reasoning_content": "Je compare "}), fin=False),
              sse(morceau({"reasoning_content": "Aix et "}), fin=False),
              sse(morceau({"reasoning_content": "Saint-Charles."}), fin=False),
              sse(morceau({"content": "Voici"}), fin=False)]
REQUETE = httpx.Request("POST", "https://api.scaleway.ai/v1/chat/completions",
                        json={"model": "glm-5.3", "messages": MESSAGES, "temperature": 0.3},
                        extensions={"timeout": {"connect": 120.0, "read": 120.0, "write": 120.0, "pool": 120.0}})

# (nom, fabrique de l'issue rendue par le faux transport interne, instants de l'horloge, requête). Une fabrique : une
# réponse déjà lue par le premier jeu ne doit pas servir au second.
SCENARIOS = [
    ("outil", lambda: FLUX_OUTIL, (0.0, 1.0, 2.0), REQUETE),
    ("texte", lambda: FLUX_TEXTE, (0.0, 1.0, 2.0), REQUETE),
    ("coupe_a_l_echeance", lambda: list(FLUX_COUPE), (0.0, 1.0, 50.0, 100.0, 121.0, 121.5), REQUETE),
    ("muet", lambda: httpx.ReadTimeout("rien"), (0.0, 15.0), REQUETE),
    ("interrompu", lambda: sse(morceau({"reasoning_content": "Je "}), morceau({"content": "Voi"}), fin=False),
     (0.0, 1.0, 2.0), REQUETE),
    ("http_503", lambda: httpx.Response(503, json={"message": "indisponible"}), (0.0, 1.0), REQUETE),
    ("erreur_dans_le_flux",
     lambda: sse(morceau({"reasoning_content": "Je "}), {"error": {"code": 429, "message": "trop"}}), (0.0, 1.0, 2.0),
     REQUETE),
    ("hors_chat", lambda: httpx.Response(200, json={"data": []}), (0.0,),
     httpx.Request("GET", "https://api.scaleway.ai/v1/models")),
]


def jouer(module, issue, instants, requete) -> dict:
    """Ce que voit le SDK, ce qui part chez Scaleway, et la mesure : à comparer à l'octet."""
    faux = Faux(issue() if callable(issue) else issue)
    t = module.TransportFlux(faux, horloge=Horloge(*instants))
    r = {"mesure": None}
    try:
        rep = t.handle_request(requete)
        r["rendu"] = (rep.status_code, rep.headers.multi_items(), rep.read())
    except Exception as e:  # noqa: BLE001 - l'exception fait partie de ce qui est comparé
        r["rendu"] = (type(e).__name__, str(e))
    r["mesure"] = t.mesure
    r["envoye"] = [(q.method, str(q.url), q.headers.multi_items(), q.content, q.extensions.get("timeout"))
                   for q in faux.recues]
    return r


def ecarts_a_main() -> list[str]:
    main = _main()
    e = []
    for nom, issue, instants, requete in SCENARIOS:
        a, b = jouer(main, issue, instants, requete), jouer(flux_scaleway, issue, instants, requete)
        e += [f"{nom} : {k} diffère" for k in ("rendu", "mesure", "envoye") if a[k] != b[k]]
    return e


def test_r1_drapeau_absent_identique_a_main():
    assert ecarts_a_main() == []


@pytest.mark.parametrize("valeur", ["0", "", "oui"])
def test_r1_seule_la_valeur_1_pose_le_drapeau(monkeypatch, valeur):
    monkeypatch.setenv(DRAPEAU, valeur)
    assert ecarts_a_main() == []


def test_r1_falsification_raisonnement_hors_banc(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", "raisonnement_hors_banc")
    e = ecarts_a_main()
    # Seule la mesure change (le texte y est gardé sans le drapeau) : la réponse et la requête restent celles de main.
    assert e and all(x.endswith("mesure diffère") for x in e)


# ─────────────────────────── R2 et R3 : drapeau posé ───────────────────────────

def test_r2_r3_appel_abouti_garde_le_texte_et_rend_la_meme_reponse(monkeypatch):
    sans = jouer(flux_scaleway, FLUX_OUTIL, (0.0, 1.0, 2.0), REQUETE)
    monkeypatch.setenv(DRAPEAU, "1")
    avec = jouer(flux_scaleway, FLUX_OUTIL, (0.0, 1.0, 2.0), REQUETE)
    assert avec["rendu"] == sans["rendu"] and avec["envoye"] == sans["envoye"]
    assert avec["mesure"] == {**sans["mesure"], "raisonnement_texte": "Je dois lire la fiche."}


def test_r2_sans_raisonnement_texte_vide(monkeypatch):
    monkeypatch.setenv(DRAPEAU, "1")
    assert jouer(flux_scaleway, FLUX_TEXTE, (0.0, 1.0, 2.0), REQUETE)["mesure"]["raisonnement_texte"] == ""


def _coupe_par_le_client(monkeypatch) -> dict:
    """Appel coupé à l'échéance, de bout en bout par `ClientCerveau` : l'entrée de l'appel dans le relevé."""
    monkeypatch.setenv(DRAPEAU, "1")
    flux = TransportFlux(Faux(FLUX_COUPE), horloge=Horloge(0.0, 1.0, 50.0, 100.0, 121.0, 121.5))
    c = cerveau.ClientCerveau(SdkFaux(), sdk(flux), horloge=Horloge(0.0, 121.5), flux=flux)
    with pytest.raises(httpx.ReadTimeout) as e:
        c.chat.complete(model=cerveau.MODELE_SCALEWAY, messages=MESSAGES, timeout_ms=120_000)
    assert not isinstance(e.value, FournisseurMuet)
    (entree,) = c.releve.fournisseurs
    assert entree["echec"] == "ReadTimeout" and flux.mesure is None
    return entree


def test_r2_appel_coupe_garde_le_texte_partiel(monkeypatch):
    assert _coupe_par_le_client(monkeypatch)["raisonnement_texte"] == "Je compare Aix et Saint-Charles."


def test_r2_falsification_raisonnement_partiel_perdu(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", "raisonnement_partiel_perdu")
    assert _coupe_par_le_client(monkeypatch)["raisonnement_texte"] != "Je compare Aix et Saint-Charles."


def test_r2_fournisseur_muet_texte_vide_et_bascule(monkeypatch):
    monkeypatch.setenv(DRAPEAU, "1")
    flux = TransportFlux(Faux(httpx.ReadTimeout("rien")), horloge=Horloge(0.0, 15.0))
    c = cerveau.ClientCerveau(SdkFaux(reponse("zai-glm-5-3")), sdk(flux), flux=flux)
    c.chat.complete(model=cerveau.MODELE_SCALEWAY, messages=MESSAGES, timeout_ms=120_000)
    scw, sec = c.releve.fournisseurs
    assert scw["echec"] == "FournisseurMuet" and scw["raisonnement_texte"] == "" and sec["secours"] is True


def test_r2_drapeau_absent_aucune_entree_ne_porte_le_texte():
    flux = TransportFlux(Faux(FLUX_OUTIL))
    c = cerveau.ClientCerveau(SdkFaux(), sdk(flux), flux=flux)
    c.chat.complete(model=cerveau.MODELE_SCALEWAY, messages=MESSAGES, timeout_ms=120_000)
    assert "raisonnement_texte" not in c.releve.fournisseurs[0]


def test_r2_le_journal_du_tour_le_recopie(monkeypatch, caplog):
    from tests.api.test_journal_par_appel import journaliser
    monkeypatch.setenv(DRAPEAU, "1")
    flux = TransportFlux(Faux(FLUX_OUTIL))
    c = cerveau.ClientCerveau(SdkFaux(), sdk(flux), flux=flux)
    c.chat.complete(model=cerveau.MODELE_SCALEWAY, messages=MESSAGES, timeout_ms=120_000)
    ligne = journaliser(caplog, c.releve)
    assert ligne["appels"][0]["raisonnement_texte"] == "Je dois lire la fiche."
    assert "raisonnement_texte" not in ligne["cerveau"][0]       # forme d'avant du champ `cerveau` gardée


# ─────────────────────────── R4 : /health et canary ───────────────────────────

CHOIX = {"demande": "scaleway", "actif": "scaleway", "anomalie": None}


def test_r4_drapeau_absent_bloc_de_sante_d_avant():
    assert "banc_raisonnement" not in cerveau.sante(CHOIX)


def test_r4_drapeau_pose_vu_par_la_sante_et_le_canary(monkeypatch):
    from scripts.prod.canary_health import ATTENDU, ecarts_cerveau
    permis = json.loads(ATTENDU.read_text(encoding="utf-8"))["cerveaux_permis"]
    assert ecarts_cerveau(cerveau.sante(CHOIX), permis) == []
    monkeypatch.setenv(DRAPEAU, "1")
    sante = cerveau.sante(CHOIX)
    assert sante["banc_raisonnement"] is True
    assert ecarts_cerveau(sante, permis) == [f"drapeau de banc posé : {DRAPEAU}=1"]


# ─────────────────────────── l'enregistrement du banc le recopie ───────────────────────────

def _versions_du_lanceur_servies_par_client_cerveau() -> list[str]:
    """Toutes les versions du lanceur qui descendent de `V2I` (servies par `src.api.v2.demarrer()`, donc par
    `ClientCerveau` chez Scaleway). Le 29/10, le test ne passait que par `V2I` : `V2J`, dont héritent `v2r` et `v2r9`,
    redéfinit `ask` sans la recopie, et le rejeu payant du raisonnement n'a rien enregistré (0,99 USD,
    `results/multiversion/2026-10-29_rejeu_raisonnement/`). Lister les classes jouées, pas une classe de base."""
    import importlib
    import pkgutil
    from src.eval.multiversion import versions
    from src.eval.multiversion.versions.v2i import V2I
    noms = []
    for m in pkgutil.iter_modules(versions.__path__):
        v = getattr(importlib.import_module(f"src.eval.multiversion.versions.{m.name}"), "VERSION", None)
        if isinstance(v, type) and issubclass(v, V2I):
            noms.append(m.name)
    assert {"v2i", "v2j", "v2r", "v2r9"} <= set(noms), noms       # une liste vide ne prouverait rien
    return sorted(noms)


@pytest.mark.parametrize("module", _versions_du_lanceur_servies_par_client_cerveau())
def test_banc_l_appel_coupe_et_son_texte_arrivent_dans_l_enregistrement(monkeypatch, module):
    """`appels` du banc ne garde que les appels aboutis : l'appel coupé et son texte doivent venir de `appels_cerveau`
    (`versions/v2i._appels_cerveau`, recopié par le lanceur), sur le tour en erreur comme sur le tour abouti, pour
    chaque version réellement jouée."""
    import importlib
    import threading
    from types import SimpleNamespace
    from src.eval.multiversion.lanceur import _jouer_conversation
    from src.v2.conversations import Memoire

    classe = importlib.import_module(f"src.eval.multiversion.versions.{module}").VERSION
    monkeypatch.setenv(DRAPEAU, "1")
    flux = TransportFlux(Faux(list(FLUX_COUPE), FLUX_TEXTE),
                         horloge=Horloge(0.0, 1.0, 50.0, 100.0, 121.0, 121.5, 0.0, 1.0, 2.0, 3.0))
    c = cerveau.ClientCerveau(SdkFaux(), sdk(flux), horloge=Horloge(0.0, 121.5, 0.0, 3.0), flux=flux)

    class Pipeline:
        def repondre(self, question, etat):
            c.chat.complete(model=cerveau.MODELE_SCALEWAY, messages=MESSAGES, timeout_ms=120_000)
            return {"reponse": "R.", "sources": [], "trace": {}}

    v = classe.__new__(classe)
    v.modele, v._local = "glm-5.3", threading.local()
    v.service = SimpleNamespace(memoire=Memoire(), fabriquer=lambda: (c, Pipeline()))
    coupe, abouti = _jouer_conversation(v, {"id": "Q1", "persona": "p", "turns": ["q1", "q2"]}, "banc")
    assert coupe["error"].startswith("ReadTimeout") and coupe["appels"] == []
    assert [(a["echec"], a["raisonnement_texte"]) for a in coupe["appels_cerveau"] or []] == \
        [("ReadTimeout", "Je compare Aix et Saint-Charles.")]
    assert [a["raisonnement_texte"] for a in abouti["appels_cerveau"] or []] == [""] and len(abouti["appels"]) == 1
