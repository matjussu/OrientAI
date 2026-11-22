"""Route de recherche `GET /v2/recherche` de la console d'administration (src/api/recherche.py).

Deux parties :
- sans base (CI) : des outils dont les corps de `trouver_formation` et `chercher_formations` sont des doublures, mais
  dont la validation est le vrai `Outils.executer` (src/v2/outils.py), appelé tel quel. Aiguillage, conversion des
  paramètres de requête, 400, 401, 503, quota séparé, et la garantie « aucun modèle » avec son levier
  `recherche_appel_modele` (règle 9) ;
- sur la base servie (ignorée si absente, avec sa raison) : le service démarré par `service_v2.demarrer()` comme en
  prod, la route rend exactement ce que l'outil rend au modèle, et le schéma lu par la route est celui du catalogue que
  voit le modèle. Base : `ORIENTIA_BASE_C_PATH`, sinon `data/processed/base_etape_c.sqlite` ; elle doit être celle
  qu'attend la version servie (empreinte `base_sha256`), sinon les tests sont ignorés.
"""
from __future__ import annotations

import dataclasses
import os
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi.encoders import jsonable_encoder
from fastapi.testclient import TestClient

from src.api import recherche, server
from src.api import v2 as sv2
from src.v2 import outils as ov
from src.v2.conversations import Memoire
from tests.api.test_fiches_route import base_miniature

RACINE = Path(__file__).resolve().parents[2]


class OutilsSansBase:
    """Drapeaux de la version servie par défaut (v2v : fil, métiers v0.6, lot v2, périmètre, L4) ; validation par le
    vrai `Outils.executer` ; corps des deux outils remplacés par un écho des paramètres validés."""
    executer = ov.Outils.executer
    # Point 7 de la relecture V3b (18/11) : `executer` normalise les tirets longs puis délègue à `_executer`.
    _executer = ov.Outils._executer
    conversation = True

    def __init__(self, l4: bool = True, perimetre: bool = True):
        self.fil = self.metiers_actif = self.metiers_v06 = self.lot_v2 = True
        self.l4 = l4
        self.perimetre = object() if perimetre else None
        self.appels: list[tuple[str, dict]] = []
        self._con = base_miniature()

    @property
    def base(self):          # pour /v2/fiches (témoin du quota séparé) : la base miniature des tests des fiches
        return SimpleNamespace(con=self._con)

    def _note_perimetre(self, nom, params):
        return None

    def _echo(self, nom, p):
        self.appels.append((nom, p.model_dump(exclude_none=True)))
        return ov.Resultat(texte=f"{nom} : écho", ids=["psup:101"], meta={"ensemble": {"a"}, "params": p.model_dump()})

    def trouver_formation(self, p, etat=None):
        return self._echo("trouver_formation", p)

    def chercher_formations(self, p, etat=None):
        return self._echo("chercher_formations", p)


@pytest.fixture
def appels():
    return {"fabriquer": 0}


def _service(outils, appels, empreinte=None):
    def fabriquer():
        # Compte sans lever : sous le levier, la route va au bout et c'est le compte qui rougit, pas un 500.
        appels["fabriquer"] += 1
        return None, None
    return sv2.ServiceV2(outils=outils, fabriquer=fabriquer, memoire=Memoire(),
                         empreinte=empreinte or {"base_sha_fichier": "2472b5f03105"})


@pytest.fixture
def outils():
    return OutilsSansBase()


@pytest.fixture
def client(monkeypatch, outils, appels):
    # ORIENTIA_SABOTAGE_PROD n'est pas retirée ici : posée de l'extérieur à `recherche_appel_modele`, elle doit faire
    # rougir test_aucun_appel_au_modele (témoin de la règle 9, joué à la main).
    monkeypatch.delenv("ORIENTIA_API_KEY", raising=False)
    server._rate_buckets.clear()
    monkeypatch.setattr(server, "_v2", _service(outils, appels))
    return TestClient(server.app, raise_server_exceptions=False)


def get(client, params=None, **kw):
    return client.get("/v2/recherche", params=params, **kw)


# ───────────────────────────── aiguillage et paramètres ─────────────────────────────

def test_texte_appelle_trouver_formation(client, outils):
    r = get(client, {"texte": "BUT informatique", "commune": "Lens", "types": "but,bts"})
    assert r.status_code == 200 and r.headers["cache-control"] == "no-store"
    corps = r.json()
    assert corps["outil"] == "trouver_formation" and corps["base_sha_fichier"] == "2472b5f03105"
    assert corps["arguments"] == {"texte": "BUT informatique", "commune": "Lens", "types": ["but", "bts"]}
    assert outils.appels == [("trouver_formation", {"texte": "BUT informatique", "commune": "Lens", "types": ["but", "bts"]})]
    assert {k: corps[k] for k in ("texte", "ids", "valeurs", "erreur")} == \
        {"texte": "trouver_formation : écho", "ids": ["psup:101"], "valeurs": [], "erreur": None}
    assert corps["meta"]["ensemble"] == ["a"]          # un ensemble sérialisé en liste, jamais un 500


def test_filtres_sans_texte_appellent_chercher_formations(client, outils):
    r = get(client, [("types", "but"), ("filieres", "Informatique"), ("departements", "62"), ("departements", "59"),
                     ("apprentissage", "true"), ("statut", "public"), ("limite", "5")])
    assert r.status_code == 200 and r.json()["outil"] == "chercher_formations"
    nom, p = outils.appels[0]
    assert nom == "chercher_formations"
    assert (p["types"], p["filieres"], p["departements"], p["apprentissage"], p["statut"], p["limite"]) == \
        (["but"], ["Informatique"], ["62", "59"], True, "public", 5)


def test_objet_en_json_comme_un_appel_du_modele(client, outils):
    r = get(client, {"filieres": "Informatique", "pres_de": '{"commune": "Lens", "rayon_km": 30}'})
    assert r.status_code == 200
    assert outils.appels[0][1]["pres_de"] == {"commune": "Lens", "rayon_km": 30.0}


@pytest.mark.parametrize("params", [None, {"limite": "5"}, {"session": "2024", "tri": '{"champ": "places"}'}])
def test_ni_texte_ni_filtre_400(client, outils, params):
    r = get(client, params)
    assert r.status_code == 400 and r.json()["code"] == "RECHERCHE_INVALIDE"
    assert outils.appels == []


@pytest.mark.parametrize("params,attendu", [
    ({"texte": "x"}, "at least 2 characters"),
    ({"texte": "a" * 201}, "at most 200 characters"),
    ({"texte": "BUT info", "types": "buut"}, "valeurs proches"),
    ({"texte": "BUT info", "filieres": "Informatique"}, "paramètre inconnu"),
    ({"filieres": "Informatique", "commune": "Lens"}, "paramètre inconnu"),
    ({"filieres": "Informatique", "apprentissage": "peut-etre"}, "apprentissage"),
    ({"filieres": "Informatique", "limite": "500"}, "limite"),
])
def test_parametre_invalide_400_avec_le_message_de_validation(client, outils, params, attendu):
    r = get(client, params)
    assert r.status_code == 400, r.text
    assert r.json()["code"] == "PARAMETRES_INVALIDES" and attendu in r.json()["error"]
    assert outils.appels == []


def test_parametre_simple_repete_400(client):
    r = get(client, [("texte", "BUT"), ("texte", "BTS")])
    assert r.status_code == 400 and r.json()["code"] == "RECHERCHE_INVALIDE"


def test_schemas_de_la_version_servie():
    """La route suit la version servie : un type du lot L4 est admis des outils L4 (v2s et après), refusé d'outils
    d'avant L4, par le schéma qu'`executer` applique."""
    assert recherche.schema_servi(OutilsSansBase(), "trouver_formation") is ov.TrouverFormationL4
    assert recherche.schema_servi(OutilsSansBase(), "chercher_formations") is ov.ChercherFormationsL4
    assert recherche.schema_servi(OutilsSansBase(l4=False), "trouver_formation") is ov.TrouverFormationEco
    assert recherche.schema_servi(OutilsSansBase(perimetre=False), "trouver_formation") is ov.TrouverFormationCs


@pytest.mark.parametrize("l4,statut", [(True, 200), (False, 400)])
def test_type_l4_suit_la_version(monkeypatch, appels, l4, statut):
    monkeypatch.delenv("ORIENTIA_API_KEY", raising=False)
    server._rate_buckets.clear()
    monkeypatch.setattr(server, "_v2", _service(OutilsSansBase(l4=l4), appels))
    c = TestClient(server.app, raise_server_exceptions=False)
    assert get(c, {"texte": "école d'art", "types": "dna"}).status_code == statut


# ───────────────────────────── bearer, v2 absent ─────────────────────────────

def test_401_sans_bearer_quand_la_cle_est_posee(client, monkeypatch, outils):
    monkeypatch.setenv("ORIENTIA_API_KEY", "cle-de-test")
    assert get(client, {"texte": "BUT info"}).status_code == 401
    assert get(client, {"texte": "BUT info"}, headers={"authorization": "Bearer autre"}).status_code == 401
    assert outils.appels == []
    assert get(client, {"texte": "BUT info"}, headers={"authorization": "Bearer cle-de-test"}).status_code == 200


def test_503_sans_v2(client, monkeypatch):
    monkeypatch.setattr(server, "_v2", None)
    r = get(client, {"texte": "BUT info"})
    assert r.status_code == 503 and r.json()["code"] == "V2_INDISPONIBLE"


# ───────────────────────────── quota ─────────────────────────────

def test_quota_de_la_recherche_n_entame_pas_celui_des_fiches(client):
    for _ in range(server._RECHERCHE_RATE_MAX):
        assert get(client, {"texte": "BUT info"}).status_code == 200
    assert get(client, {"texte": "BUT info"}).status_code == 429
    assert [k for k in server._rate_buckets if k.startswith("recherche:")] and \
        not [k for k in server._rate_buckets if k.startswith("fiches:")]
    r = client.get("/v2/fiches", params={"ids": "psup:101"})
    assert r.status_code == 200 and [f["id"] for f in r.json()["fiches"]] == ["psup:101"]


# ───────────────────────────── aucun modèle (règle 9) ─────────────────────────────

def modeles_appeles(client, appels, monkeypatch) -> int:
    """Le contrôle : clients du modèle fabriqués par le service, plus clients Mistral construits, pendant deux
    recherches (une par outil) servies en 200. Zéro requête servie est un écart (forme dégénérée interdite)."""
    import mistralai.client
    construits = []
    monkeypatch.setattr(mistralai.client, "Mistral", lambda *a, **k: construits.append(1))
    statuts = [get(client, {"texte": "BUT info"}).status_code, get(client, {"filieres": "Informatique"}).status_code]
    assert statuts == [200, 200], statuts
    return appels["fabriquer"] + len(construits)


def test_aucun_appel_au_modele(client, appels, monkeypatch):
    assert modeles_appeles(client, appels, monkeypatch) == 0


def test_levier_recherche_appel_modele_fait_rougir(client, appels, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "recherche_appel_modele")
    assert get(client, {"texte": "BUT info"}).status_code == 200
    assert appels["fabriquer"] == 1


# ───────────────────────────── sur la base servie ─────────────────────────────

BASE = Path(os.environ.get("ORIENTIA_BASE_C_PATH") or RACINE / "data/processed/base_etape_c.sqlite")


@pytest.fixture(scope="module")
def service_reel():
    if not BASE.exists():
        pytest.skip(f"base C absente : {BASE} (ORIENTIA_BASE_C_PATH)")
    attendue = sv2.attendu()["base_sha256"]
    if sv2._sha256_fichier(BASE) != attendue:
        pytest.skip(f"base {BASE} : ce n'est pas celle de la version servie {sv2.VERSION} ({attendue[:12]})")
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("ORIENTIA_BASE_C_PATH", str(BASE))
        mp.setenv("MISTRAL_API_KEY", os.environ.get("MISTRAL_API_KEY") or "factice")
        for v in ("ORIENTIA_SABOTAGE_V2", "ORIENTIA_SABOTAGE_ROUTEUR", "ORIENTIA_SABOTAGE_PROD"):
            mp.delenv(v, raising=False)
        service = sv2.demarrer()
    return service


@pytest.fixture
def client_reel(monkeypatch, service_reel, appels):
    monkeypatch.delenv("ORIENTIA_API_KEY", raising=False)
    server._rate_buckets.clear()
    # Même outils et même empreinte que le service démarré ; `fabriquer` compté (garantie « aucun modèle »).
    monkeypatch.setattr(server, "_v2", _service(service_reel.outils, appels, service_reel.empreinte))
    return TestClient(server.app, raise_server_exceptions=False)


CAS_REELS = [  # (paramètres de requête, appel tel que le modèle le ferait)
    ({"texte": "BUT informatique Lens"}, ("trouver_formation", {"texte": "BUT informatique Lens"})),
    ({"texte": "BUT informatique", "commune": "Lens", "types": "but"},
     ("trouver_formation", {"texte": "BUT informatique", "commune": "Lens", "types": ["but"]})),
    ({"types": "but", "filieres": "Informatique", "departements": "62"},
     ("chercher_formations", {"types": ["but"], "filieres": ["Informatique"], "departements": ["62"]})),
    ({"types": "bts", "apprentissage": "true", "departements": "62,59", "limite": "5"},
     ("chercher_formations", {"types": ["bts"], "apprentissage": True, "departements": ["62", "59"], "limite": 5})),
]


@pytest.mark.parametrize("params,appel", CAS_REELS)
def test_reel_la_route_rend_ce_que_l_outil_rend_au_modele(client_reel, service_reel, params, appel):
    r = get(client_reel, params)
    assert r.status_code == 200, r.text
    corps = r.json()
    attendu = jsonable_encoder(dataclasses.asdict(service_reel.outils.executer(*appel)))
    assert corps["outil"] == appel[0] and {k: corps[k] for k in attendu} == attendu
    assert corps["ids"], "aucune formation rendue : le cas ne prouve rien"
    assert corps["base_sha_fichier"] == service_reel.empreinte["base_sha_fichier"] == sv2.attendu()["base_sha256"][:12]


def test_reel_but_informatique_nomme(client_reel):
    corps = get(client_reel, {"texte": "BUT informatique Lens"}).json()
    assert corps["ids"][0] == "psup:7520" and "I.U.T. de Lens" in corps["texte"]


def test_reel_recherche_par_filtres(client_reel):
    corps = get(client_reel, {"types": "but", "filieres": "Informatique", "departements": "62"}).json()
    assert sorted(corps["ids"]) == ["psup:7467", "psup:7520"] and corps["meta"]["nb_resultats"] == 2


@pytest.mark.parametrize("params,code", [({"texte": "x"}, "PARAMETRES_INVALIDES"),
                                         ({"filieres": "Informatiqeu"}, "FILTRE_INVALIDE"),
                                         ({"texte": "BUT info", "commune": "Ville-qui-n-existe-pas"}, "FILTRE_INVALIDE")])
def test_reel_parametre_invalide_400(client_reel, params, code):
    r = get(client_reel, params)
    assert r.status_code == 400 and r.json()["code"] == code, r.text


def test_reel_aucun_appel_au_modele(client_reel, appels, monkeypatch):
    assert modeles_appeles(client_reel, appels, monkeypatch) == 0


def test_reel_schema_lu_par_la_route_est_celui_du_catalogue_du_modele(service_reel):
    """Le schéma recopié dans `recherche.schema_servi` décrit, à l'octet, les deux outils du catalogue envoyé au modèle
    par le pipeline du service servi. Le pipeline est fabriqué par `fabriquer` (clients construits, aucun appel)."""
    _, pipeline = service_reel.fabriquer()
    catalogue = {o["function"]["name"]: o for o in pipeline.catalogue}
    for nom in (recherche.OUTIL_TEXTE, recherche.OUTIL_FILTRES):
        m = recherche.schema_servi(service_reel.outils, nom)
        entree = {"type": "function", "function": {"name": nom, "description": (m.__doc__ or "").strip(),
                                                   "parameters": m.model_json_schema()}}
        assert (ov.compacter([entree])[0] if sv2.avec_vitesse() else entree) == catalogue[nom], nom
