"""B172 (ordre 2026-10-27-1515) : l'appel à Scaleway en flux, un fournisseur muet bascule chez Mistral, un modèle qui
écrit n'est pas coupé (`src/api/flux_scaleway.py`).

Garanties, avec leur levier (`ORIENTIA_SABOTAGE_CERVEAU`, règle 9) :
- F1 : le SDK lit, depuis le flux, la même réponse qu'un appel sans flux (texte, appels d'outils, raison de fin, usage
  avec cache et raisonnement). Structurelle côté code ; la forme réelle des morceaux de Scaleway est celle de la sonde
  `docs/fiabilite/b172/` ;
- F2 : aucun octet pendant le délai de silence lève `FournisseurMuet`, qui bascule chez Mistral (levier
  `silence_ignoree` : l'appel attend l'échéance, sans bascule, le défaut du 27/10) ;
- F3 : un flux qui écrit n'est pas coupé par le délai de silence, et l'échéance du pipeline reste un dépassement de
  temps sans bascule (P1) ;
- F4 : une erreur HTTP, avant ou dans le flux, remonte avec son statut.
Les tests du silence tournent sur un vrai serveur local (sockets, délais de httpcore) ; les autres sur un faux
transport. Aucun appel d'API.
"""
from __future__ import annotations

import json
import socket
import threading
import time
from types import SimpleNamespace

import httpx
import pytest
from mistralai.client import Mistral, errors

from src.api import cerveau
from src.api.flux_scaleway import FournisseurMuet, TransportFlux
from src.eval.multiversion import comptage
from tests.api.test_cerveau import MESSAGES, SdkFaux, reponse

OUTIL = [{"type": "function", "function": {"name": "lire_fiche", "description": "Lit une fiche.",
                                           "parameters": {"type": "object", "properties": {"id": {"type": "string"}}}}}]


@pytest.fixture(autouse=True)
def propre(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_CERVEAU", raising=False)


def sse(*morceaux, fin=True) -> bytes:
    lignes = [f"data: {json.dumps(m)}\n\n" for m in morceaux] + (["data: [DONE]\n\n"] if fin else [])
    return "".join(lignes).encode()


def morceau(delta=None, fin=None, usage=None):
    m = {"id": "chatcmpl-1", "object": "chat.completion.chunk", "created": 1, "model": "glm-5.3",
         "choices": [{"index": 0, "delta": delta or {}, "finish_reason": fin}]}
    if usage is not None:
        m["choices"], m["usage"] = [], usage
    return m


USAGE = {"prompt_tokens": 1200, "completion_tokens": 300, "total_tokens": 1500,
         "prompt_tokens_details": {"cached_tokens": 1024, "created_cache_tokens": 128},
         "completion_tokens_details": {"reasoning_tokens": 250}}
FLUX_OUTIL = sse(morceau({"role": "assistant", "content": ""}), morceau({"reasoning_content": "Je dois lire "}),
                 morceau({"reasoning_content": "la fiche."}),
                 morceau({"tool_calls": [{"index": 0, "id": "appel-1", "type": "function",
                                          "function": {"name": "lire_fiche", "arguments": "{\"id\": "}}]}),
                 morceau({"tool_calls": [{"index": 0, "function": {"arguments": "\"psup:12345\"}"}}]}),
                 morceau(fin="tool_calls"), morceau(usage=USAGE))
FLUX_TEXTE = sse(morceau({"role": "assistant", "content": ""}), morceau({"content": "Voici "}),
                 morceau({"content": "la réponse."}), morceau(fin="stop"), morceau(usage=USAGE))


class Faux(httpx.BaseTransport):
    """Transport interne : rend les issues dans l'ordre, relève chaque requête."""

    def __init__(self, *issues):
        self.issues, self.recues = list(issues), []

    def handle_request(self, request):
        self.recues.append(request)
        issue = self.issues.pop(0)
        if isinstance(issue, Exception):
            raise issue
        if isinstance(issue, httpx.Response):
            return issue
        # Une liste : un morceau du flux par élément, lus l'un après l'autre.
        return httpx.Response(200, headers={"content-type": "text/event-stream"},
                              content=iter(issue) if isinstance(issue, list) else issue)


def sdk(transport, timeout_ms=120_000):
    return Mistral(api_key="cle-factice", server_url=cerveau.SERVEUR_SCALEWAY, timeout_ms=timeout_ms,
                   client=httpx.Client(follow_redirects=True, transport=transport))


# ─────────────────────────── F1 : la même réponse, rassemblée depuis le flux ───────────────────────────

def test_f1_appel_d_outil_rassemble():
    faux = Faux(FLUX_OUTIL)
    t = TransportFlux(faux)
    r = sdk(t).chat.complete(model="glm-5.3", messages=MESSAGES, temperature=0.3, tools=OUTIL, tool_choice="auto")
    corps = json.loads(faux.recues[0].content)
    assert corps["stream"] is True and corps["stream_options"] == {"include_usage": True}
    assert corps["model"] == "glm-5.3" and corps["tools"][0]["function"]["name"] == "lire_fiche"
    assert faux.recues[0].headers["accept"] == "text/event-stream"
    m = r.choices[0].message
    assert r.model == "glm-5.3" and r.choices[0].finish_reason == "tool_calls" and m.content is None
    assert [(tc.id, tc.function.name, tc.function.arguments) for tc in m.tool_calls] == \
        [("appel-1", "lire_fiche", '{"id": "psup:12345"}')]
    assert comptage.detail_appel(r) == {"entree": 1200, "cache": 1024, "sortie": 300, "raisonnement": 250,
                                        "fin": "tool_calls", "cache_cree": 128}
    assert t.mesure["premier_octet_s"] is not None and t.mesure["silence_max_s"] is not None


def test_f1_texte_rassemble_sans_le_raisonnement():
    r = sdk(TransportFlux(Faux(FLUX_TEXTE))).chat.complete(model="glm-5.3", messages=MESSAGES)
    assert r.choices[0].message.content == "Voici la réponse." and r.choices[0].message.tool_calls is None
    assert r.choices[0].finish_reason == "stop" and r.usage.completion_tokens == 300


def test_f1_hors_chat_passe_tel_quel():
    faux = Faux(httpx.Response(200, json={"data": []}))
    r = httpx.Client(transport=TransportFlux(faux)).get("https://api.scaleway.ai/v1/models")
    assert r.json() == {"data": []} and faux.recues[0].url.path == "/v1/models"


# ─────────────────────────── F4 : erreurs avec leur statut ───────────────────────────

@pytest.mark.parametrize("issue,statut", [
    (httpx.Response(503, text="indisponible"), 503),
    (httpx.Response(429, text="trop"), 429),
    (sse({"error": {"message": "surcharge", "code": 503}}), 503),
    (sse({"error": {"message": "inconnue"}}), 502),
])
def test_f4_erreur_http_remonte_avec_son_statut(issue, statut):
    with pytest.raises(errors.SDKError) as e:
        sdk(TransportFlux(Faux(issue))).chat.complete(model="glm-5.3", messages=MESSAGES)
    assert e.value.status_code == statut and cerveau.doit_basculer(e.value)


def test_f4_flux_interrompu_bascule():
    with pytest.raises(httpx.RemoteProtocolError) as e:
        sdk(TransportFlux(Faux(sse(morceau({"content": "Voi"}), fin=False)))).chat.complete(model="glm-5.3",
                                                                                           messages=MESSAGES)
    assert cerveau.doit_basculer(e.value)


# ─────────────────────────── F2 et F3 sur un faux transport ───────────────────────────

class Horloge:
    def __init__(self, *instants):
        self.instants = list(instants)

    def __call__(self):
        return self.instants.pop(0) if len(self.instants) > 1 else self.instants[0]


def test_f2_aucun_octet_avant_l_echeance_est_un_fournisseur_muet():
    t = TransportFlux(Faux(httpx.ReadTimeout("rien")), horloge=Horloge(0.0, 15.0))
    with pytest.raises(FournisseurMuet) as e:
        sdk(t).chat.complete(model="glm-5.3", messages=MESSAGES)
    assert cerveau.doit_basculer(e.value)


def test_f2_connexion_qui_pend_est_un_fournisseur_muet():
    t = TransportFlux(Faux(httpx.ConnectTimeout("rien")), horloge=Horloge(0.0, 15.0))
    with pytest.raises(FournisseurMuet):
        sdk(t).chat.complete(model="glm-5.3", messages=MESSAGES)


def test_f3_silence_au_terme_de_l_echeance_reste_un_depassement():
    """Quand il reste moins que le délai de silence, le silence est l'échéance du pipeline : P1, pas de bascule."""
    t = TransportFlux(Faux(httpx.ReadTimeout("rien")), horloge=Horloge(0.0, 8.0))
    with pytest.raises(httpx.ReadTimeout) as e:
        sdk(t, timeout_ms=8_000).chat.complete(model="glm-5.3", messages=MESSAGES)
    assert not isinstance(e.value, FournisseurMuet) and not cerveau.doit_basculer(e.value)
    assert t._interne.recues[0].extensions["timeout"]["read"] == 8.0


def test_f3_flux_qui_ecrit_au_dela_de_l_echeance_reste_un_depassement():
    t = TransportFlux(Faux([FLUX_TEXTE[:80], FLUX_TEXTE[80:200], FLUX_TEXTE[200:]]),
                      horloge=Horloge(0.0, 1.0, 50.0, 121.0))
    with pytest.raises(httpx.ReadTimeout) as e:
        sdk(t).chat.complete(model="glm-5.3", messages=MESSAGES)
    assert not cerveau.doit_basculer(e.value)


def test_f2_delai_de_silence_pose_sur_la_requete():
    faux = Faux(FLUX_TEXTE)
    sdk(TransportFlux(faux)).chat.complete(model="glm-5.3", messages=MESSAGES)
    assert faux.recues[0].extensions["timeout"]["read"] == 15.0
    assert faux.recues[0].extensions["timeout"]["connect"] <= 15.0


# ─────────────────────────── F2 et F3 sur un vrai serveur local ───────────────────────────

class Serveur:
    """Serveur HTTP minimal : lit la requête, puis joue un scénario (silence, ou morceaux espacés)."""

    def __init__(self, scenario):
        self.scenario, self.sock = scenario, socket.socket()
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            self.sock.bind(("127.0.0.1", 0))
        except OSError as e:          # réseau coupé (`unshare -rn`) : boucle locale absente
            pytest.skip(f"boucle locale indisponible : {e}")
        self.sock.listen(1)
        self.url = f"http://127.0.0.1:{self.sock.getsockname()[1]}"
        self.fil = threading.Thread(target=self._servir, daemon=True)
        self.fil.start()

    def _servir(self):
        try:
            conn, _ = self.sock.accept()
        except OSError:
            return
        with conn:
            conn.settimeout(10)
            recu = b""
            while b"\r\n\r\n" not in recu:
                recu += conn.recv(65536)
            tete, _, corps = recu.partition(b"\r\n\r\n")
            longueur = int(next(l.split(b":")[1] for l in tete.split(b"\r\n") if l.lower().startswith(b"content-length")))
            while len(corps) < longueur:
                corps += conn.recv(65536)
            try:
                self.scenario(conn)
            except OSError:
                pass

    def fermer(self):
        self.sock.close()


def silencieux(conn):
    time.sleep(3.0)


def ecrit_lentement(conn):
    conn.sendall(b"HTTP/1.1 200 OK\r\ncontent-type: text/event-stream\r\ntransfer-encoding: chunked\r\n\r\n")
    morceaux = [morceau({"content": f"m{i} "}) for i in range(6)] + [morceau(fin="stop"), morceau(usage=USAGE)]
    for m in morceaux:
        time.sleep(0.3)
        d = f"data: {json.dumps(m)}\n\n".encode()
        conn.sendall(f"{len(d):x}\r\n".encode() + d + b"\r\n")
    d = b"data: [DONE]\n\n"
    conn.sendall(f"{len(d):x}\r\n".encode() + d + b"\r\n0\r\n\r\n")


@pytest.fixture
def serveur():
    ouverts = []

    def lancer(scenario):
        s = Serveur(scenario)
        ouverts.append(s)
        return s.url
    yield lancer
    for s in ouverts:
        s.fermer()


def sdk_local(url, silence_s, timeout_ms):
    return Mistral(api_key="cle-factice", server_url=url, timeout_ms=timeout_ms,
                   client=httpx.Client(transport=TransportFlux(silence_s=silence_s))).chat


@pytest.mark.parametrize("levier", [None, "silence_ignoree"])
def test_f2_serveur_muet_bascule_vite(serveur, monkeypatch, levier):
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", levier)
    chat = sdk_local(serveur(silencieux), silence_s=0.5, timeout_ms=2_000)
    t0 = time.monotonic()
    with pytest.raises(httpx.TimeoutException if levier else FournisseurMuet) as e:
        chat.complete(model="glm-5.3", messages=MESSAGES)
    ecoule = time.monotonic() - t0
    if levier is None:
        assert ecoule < 1.5 and cerveau.doit_basculer(e.value)
    else:
        # Le levier posé, le défaut du 27/10 revient : l'appel attend son échéance, et rien ne bascule.
        assert ecoule >= 1.9 and not isinstance(e.value, FournisseurMuet) and not cerveau.doit_basculer(e.value)


def test_f3_serveur_qui_ecrit_lentement_n_est_pas_coupe(serveur):
    """Morceaux toutes les 0,3 s pendant 2,4 s, délai de silence de 1 s : l'appel dure plus que le délai de silence et
    aboutit."""
    t0 = time.monotonic()
    r = sdk_local(serveur(ecrit_lentement), silence_s=1.0, timeout_ms=10_000).complete(model="glm-5.3",
                                                                                       messages=MESSAGES)
    assert time.monotonic() - t0 > 2.0
    assert r.choices[0].message.content == "m0 m1 m2 m3 m4 m5 " and r.choices[0].finish_reason == "stop"


# ─────────────────────────── bout en bout : ClientCerveau ───────────────────────────

def test_bout_en_bout_muet_bascule_et_journalise():
    flux = TransportFlux(Faux(httpx.ReadTimeout("rien")), horloge=Horloge(0.0, 15.0))
    mis = SdkFaux(reponse("zai-glm-5-3"))
    c = cerveau.ClientCerveau(mis, sdk(flux), flux=flux)
    r = c.chat.complete(model=cerveau.MODELE_SCALEWAY, messages=MESSAGES, temperature=0.3, timeout_ms=120_000)
    assert r.model == cerveau.MODELE_SCALEWAY and len(mis.recus) == 1
    scw, sec = c.releve.fournisseurs
    assert scw["fournisseur"] == "scaleway" and scw["echec"] == "FournisseurMuet" and scw["premier_octet_s"] is None
    assert sec["fournisseur"] == "mistral" and sec["secours"] is True and sec["motif"] == "FournisseurMuet"


def test_bout_en_bout_abouti_porte_premier_octet():
    flux = TransportFlux(Faux(FLUX_TEXTE))
    c = cerveau.ClientCerveau(SdkFaux(), sdk(flux), flux=flux)
    c.chat.complete(model=cerveau.MODELE_SCALEWAY, messages=MESSAGES, timeout_ms=120_000)
    e = c.releve.fournisseurs[0]
    assert e["fournisseur"] == "scaleway" and "echec" not in e
    assert isinstance(e["premier_octet_s"], float) and isinstance(e["silence_max_s"], float)
    assert flux.mesure is None          # remise à zéro : l'appel suivant n'en hérite pas


def test_fabrique_pose_le_transport_sous_scaleway(monkeypatch):
    from src.api import v2 as sv2
    from src.v2 import pipeline
    monkeypatch.setattr(pipeline, "Pipeline", lambda client, **kw: None)     # seul le client est regardé ici
    monkeypatch.setenv("MISTRAL_API_KEY", "cle-factice")
    monkeypatch.setenv("SCALEWAY_API_KEY", "cle-factice")
    client, _ = sv2.fabrique_mistral(SimpleNamespace(), {"demande": "scaleway", "actif": "scaleway",
                                                        "anomalie": None})()
    assert isinstance(client.flux, TransportFlux)
    assert client.scaleway._client.sdk_configuration.client._transport is client.flux


# ─────────── Inversion (ordre 2026-11-24-0720) : Scaleway en SECOURS, muet, sur un vrai serveur local ───────────

@pytest.mark.parametrize("levier", [None, "silence_ignoree"])
def test_inv_secours_scaleway_muet_echoue_vite_et_journalise(serveur, monkeypatch, levier):
    """Mistral principal refuse (503), Scaleway en secours ne rend aucun octet : le silence est vu sous le SDK de
    Scaleway aussi quand il est le secours, l'appel échoue vite (le pipeline décide ensuite), et le journal porte les
    deux échecs. Levier `silence_ignoree` : le secours attend l'échéance (défaut du 27/10, dans l'autre sens)."""
    from tests.api.test_cerveau import http
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", levier)
    flux = TransportFlux(silence_s=0.5)
    scw = Mistral(api_key="cle-factice", server_url=serveur(silencieux), timeout_ms=2_000,
                  client=httpx.Client(transport=flux))
    mis = SdkFaux(http(503))
    c = cerveau.ClientCerveau(mis, scw, flux=flux, principal="mistral")
    t0 = time.monotonic()
    with pytest.raises(httpx.TimeoutException if levier else FournisseurMuet) as e:
        c.chat.complete(model="zai-glm-5-3", messages=MESSAGES, timeout_ms=2_000)
    ecoule = time.monotonic() - t0
    principal, secours = c.releve.fournisseurs
    assert principal == {"fournisseur": "mistral", "secondes": principal["secondes"], "echec": "HTTP 503"}
    assert secours["fournisseur"] == "scaleway" and secours["secours"] is True
    assert e.value.__cause__.status_code == 503           # l'erreur de Mistral reste attachée
    if levier is None:
        assert ecoule < 1.5 and secours["echec"] == "FournisseurMuet" and secours["premier_octet_s"] is None
    else:
        assert ecoule >= 1.5 and secours["echec"] != "FournisseurMuet"
