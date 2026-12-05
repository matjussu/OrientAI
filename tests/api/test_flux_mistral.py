"""B685 (ordre 2026-11-24-1805) : le cerveau chez Mistral en flux, un Mistral muet ou lent bascule chez Scaleway, une
longue réflexion n'est pas coupée (`src/api/flux_mistral.py`, `src/api/cerveau.py`).

Garanties, avec leur levier (`ORIENTIA_SABOTAGE_CERVEAU`, règle 9) :
- M1 : le SDK lit, depuis le flux de Mistral rassemblé, la même forme qu'un appel sans flux (corps réels de la sonde du
  24/11, `tests/fixtures/b685_sonde_mistral/`). Témoin de discrimination : le rassemblement de Scaleway, qui ne lit pas
  les listes de Mistral, donne une autre forme ;
- M2 : seul le cerveau passe en flux, sans `stream_options` ; le filtre et l'embedding passent tels quels. Structurelle
  (choix par le nom du modèle), vérifiée par les requêtes relevées ;
- M3 : aucun octet de Mistral pendant le délai de silence lève `FournisseurMuet` (levier `silence_mistral_ignore`) ;
- M4 : un flux sous le débit minimal sur une fenêtre entière lève `FournisseurLent`, qui bascule (levier
  `lenteur_ignoree`) ; témoin de la marge (demande de Jarvis) : un flux juste au-dessus du seuil n'est PAS coupé ; et
  un flux rapide jusqu'à l'échéance reste un dépassement de temps, sans bascule (P1) ;
- M8 (ordre 2026-12-05-1203, seuil abaissé de 20 à 10 jetons par seconde) : un appel qui écrit à 12,6 à 19,9 jetons
  par seconde, les débits des 4 lenteurs relâchées du rapport `docs/fiabilite/lenteur-mistral/RAPPORT.md`, ne bascule
  plus, ni un creux de 20 s dans un appel rapide ; sous 10, il bascule toujours (levier `seuil_d_avant` : le seuil de 20
  revient, les premiers rougissent ; levier `lenteur_ignoree` : les derniers rougissent) ;
- M5 : bascule collante, les appels suivants du même tour vont directement chez Scaleway, le tour suivant repart chez
  Mistral, et un 429 ne colle pas (levier `bascule_non_collante`) ;
- M6 : le journal porte le premier octet, le silence et la plus petite fenêtre de l'appel à Mistral ;
- M7 : la fabrique pose le transport sous le SDK de Mistral seulement sous Mistral principal avec Scaleway en secours.
Horloge factice pour le débit (aucune attente réelle), vrai serveur local pour le silence. Aucun appel d'API.
"""
from __future__ import annotations

import json
import pathlib
import time
from types import SimpleNamespace

import httpx
import pytest
from mistralai.client import Mistral

from src.api import cerveau
from src.api.flux_mistral import (CARACTERES_MIN, FENETRE_S, FournisseurLent, TransportFluxMistral, caracteres,
                                  rassembler_mistral)
from src.api.flux_scaleway import FournisseurMuet, _rassembler
from src.v2.pipeline import MODELE, SERVEUR
from tests.api.test_cerveau import MESSAGES, SdkFaux, http, reponse
from tests.api.test_flux_scaleway import Faux, Horloge, serveur, silencieux  # noqa: F401 (fixture `serveur`)

SONDE = pathlib.Path(__file__).resolve().parents[1] / "fixtures" / "b685_sonde_mistral"
USAGE = {"prompt_tokens": 9300, "completion_tokens": 1486, "total_tokens": 10786,
         "prompt_tokens_details": {"cached_tokens": 0}, "completion_tokens_details": {"reasoning_tokens": 1300}}


@pytest.fixture(autouse=True)
def propre(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_CERVEAU", raising=False)


def morceaux_sse(texte: str) -> list[dict]:
    return [json.loads(ligne[5:]) for ligne in texte.splitlines()
            if ligne.startswith("data:") and ligne[5:].strip() != "[DONE]"]


def forme(o):
    if isinstance(o, dict):
        return {k: forme(v) for k, v in o.items()}
    if isinstance(o, list):
        return [forme(x) for x in o]
    return type(o).__name__


def par_sdk(corps: dict | bytes):
    contenu = corps if isinstance(corps, bytes) else json.dumps(corps).encode()
    t = httpx.MockTransport(lambda req: httpx.Response(200, headers={"content-type": "application/json"},
                                                       content=contenu))
    return Mistral(api_key="cle-factice", server_url=SERVEUR, client=httpx.Client(transport=t)).chat.complete(
        model=MODELE, messages=MESSAGES)


def sdk_mistral(transport, timeout_ms=210_000):
    return Mistral(api_key="cle-factice", server_url=SERVEUR, timeout_ms=timeout_ms,
                   client=httpx.Client(follow_redirects=True, transport=transport))


class HorlogeFlux:
    """Horloge factice que le flux factice fait avancer, morceau par morceau."""

    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def morceau_mistral(texte: str = "", pense: str = "", fin=None, usage=None) -> dict:
    delta = {"index": 0, "content": [{"type": "thinking", "thinking": [{"type": "text", "text": pense}],
                                      "closed": True}] if pense else texte}
    m = {"id": "x", "object": "chat.completion.chunk", "created": 1, "model": MODELE,
         "choices": [{"index": 0, "delta": delta, "finish_reason": fin}]}
    if usage is not None:
        m["usage"] = usage
    return m


def flux_cadence(horloge: HorlogeFlux, jetons_s: float, duree_s: float, pas_s: float = 0.5):
    """Flux de raisonnement à débit constant (3,87 caractères par jeton, `flux_mistral.CARACTERES_PAR_JETON`) pendant
    `duree_s`, puis la fin et l'usage. Chaque morceau fait avancer l'horloge de `pas_s`."""
    car = round(jetons_s * pas_s * 3.87)

    def gen():
        for _ in range(int(duree_s / pas_s)):
            horloge.t += pas_s
            yield f"data: {json.dumps(morceau_mistral(pense='a' * car))}\n\n".encode()
        horloge.t += pas_s
        yield f"data: {json.dumps(morceau_mistral(texte='Fin.', fin='stop', usage=USAGE))}\n\ndata: [DONE]\n\n".encode()
    return gen()


# ─────────────────────────── M1 : même forme lue par le SDK, sur les corps réels de la sonde ───────────────────────────

@pytest.mark.parametrize("cas", ["outil", "texte"])
def test_m1_flux_rassemble_meme_forme_que_sans_flux(cas):
    sans = par_sdk((SONDE / f"{cas}_sans_flux.json").read_bytes())
    morceaux = morceaux_sse((SONDE / f"{cas}_flux.sse").read_text())
    avec = par_sdk(rassembler_mistral(morceaux))
    assert forme(avec.model_dump()) == forme(sans.model_dump())
    assert [type(p).__name__ for p in avec.choices[0].message.content] == \
        [type(p).__name__ for p in sans.choices[0].message.content] == \
        (["ThinkChunk"] if cas == "outil" else ["ThinkChunk", "TextChunk"])
    assert avec.choices[0].finish_reason == sans.choices[0].finish_reason
    from src.eval.multiversion.comptage import detail_appel
    da, dv = detail_appel(sans), detail_appel(avec)
    assert da.keys() == dv.keys() and all(v is not None for v in dv.values())
    if cas == "outil":
        assert [(t.function.name, t.function.arguments) for t in avec.choices[0].message.tool_calls] == \
            [(t.function.name, t.function.arguments) for t in sans.choices[0].message.tool_calls] == \
            [("multiplier", '{"a": 17, "b": 23}')]


@pytest.mark.parametrize("cas", ["outil", "texte"])
def test_m1_temoin_le_rassemblement_de_scaleway_donne_une_autre_forme(cas):
    """Le test M1 sait rougir : le rassemblement de Scaleway (B172) ne lit pas les listes de Mistral."""
    sans = par_sdk((SONDE / f"{cas}_sans_flux.json").read_bytes())
    faux = par_sdk(_rassembler(morceaux_sse((SONDE / f"{cas}_flux.sse").read_text())))
    assert forme(faux.model_dump()) != forme(sans.model_dump())


def test_m1_caracteres_comptent_raisonnement_texte_et_arguments():
    morceaux = morceaux_sse((SONDE / "outil_flux.sse").read_text())
    r = rassembler_mistral(morceaux)
    m = r["choices"][0]["message"]
    attendu = len(m["content"][0]["thinking"][0]["text"]) + len(m["tool_calls"][0]["function"]["arguments"])
    assert sum(caracteres(x) for x in morceaux) == attendu > 0


# ─────────────────────────── M2 : seul le cerveau passe en flux, sans stream_options ───────────────────────────

def test_m2_cerveau_en_flux_sans_stream_options():
    faux = Faux((SONDE / "texte_flux.sse").read_bytes())
    r = sdk_mistral(TransportFluxMistral(faux)).chat.complete(model=MODELE, messages=MESSAGES, temperature=0.3)
    corps = json.loads(faux.recues[0].content)
    assert corps["stream"] is True and "stream_options" not in corps and corps["model"] == MODELE
    assert faux.recues[0].headers["accept"] == "text/event-stream"
    assert r.choices[0].finish_reason == "stop" and r.usage.completion_tokens == 430


def test_m2_filtre_et_embedding_passent_tels_quels():
    faux = Faux(httpx.Response(200, json=json.loads((SONDE / "texte_sans_flux.json").read_text())),
                httpx.Response(200, json={"data": []}))
    t = TransportFluxMistral(faux)
    sdk_mistral(t).chat.complete(model="mistral-small-2603", messages=MESSAGES)
    httpx.Client(transport=t).post(f"{SERVEUR}/v1/embeddings", json={"model": "mistral-embed", "input": ["x"]})
    assert "stream" not in json.loads(faux.recues[0].content) or json.loads(faux.recues[0].content)["stream"] is False
    assert faux.recues[1].url.path == "/v1/embeddings" and t.mesure is None


# ─────────────────────────── M3 : Mistral muet ───────────────────────────

def test_m3_aucun_octet_est_un_fournisseur_muet():
    t = TransportFluxMistral(Faux(httpx.ReadTimeout("rien")), horloge=Horloge(0.0, 15.0))
    with pytest.raises(FournisseurMuet, match="Mistral") as e:
        sdk_mistral(t).chat.complete(model=MODELE, messages=MESSAGES)
    assert cerveau.doit_basculer(e.value) and cerveau.collante(e.value)


@pytest.mark.parametrize("levier", [None, "silence_mistral_ignore"])
def test_m3_serveur_muet_bascule_vite(serveur, monkeypatch, levier):  # noqa: F811
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", levier)
    chat = Mistral(api_key="cle-factice", server_url=serveur(silencieux), timeout_ms=2_000,
                   client=httpx.Client(transport=TransportFluxMistral(silence_s=0.5))).chat
    t0 = time.monotonic()
    with pytest.raises(httpx.TimeoutException if levier else FournisseurMuet) as e:
        chat.complete(model=MODELE, messages=MESSAGES)
    ecoule = time.monotonic() - t0
    if levier is None:
        assert ecoule < 1.5 and cerveau.doit_basculer(e.value)
    else:
        # Le levier posé, le défaut du 24/11 revient : l'appel attend son échéance, et rien ne bascule.
        assert ecoule >= 1.9 and not cerveau.doit_basculer(e.value)


# ─────────────────────────── M4 : Mistral lent, et la marge ───────────────────────────

def test_m4_flux_a_8_7_jetons_par_seconde_bascule_apres_une_fenetre():
    """Le témoin de midi du 24/11 : 8,7 jetons par seconde. Coupé une fenêtre après le premier octet, pas à 171 s."""
    h = HorlogeFlux()
    t = TransportFluxMistral(Faux(flux_cadence(h, 8.7, 171.0)), horloge=h)
    with pytest.raises(FournisseurLent) as e:
        sdk_mistral(t).chat.complete(model=MODELE, messages=MESSAGES)
    assert FENETRE_S <= h.t <= FENETRE_S + 1.0
    assert cerveau.doit_basculer(e.value) and cerveau.collante(e.value)
    assert t.mesure["fenetre_min_car"] < CARACTERES_MIN and t.mesure["premier_octet_s"] == 0.5


def test_m4_levier_lenteur_ignoree_attend_jusqu_au_bout(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", "lenteur_ignoree")
    h = HorlogeFlux()
    r = sdk_mistral(TransportFluxMistral(Faux(flux_cadence(h, 8.7, 171.0)), horloge=h)).chat.complete(
        model=MODELE, messages=MESSAGES)
    assert h.t > 171.0 and r.choices[0].finish_reason == "stop"


def test_m4_temoin_de_marge_12_jetons_par_seconde_n_est_pas_coupe():
    """Demande de Jarvis : un faux flux lent, juste au-dessus du seuil (12 jetons par seconde depuis le seuil à 10 du
    05/12 ; 25 au seuil de 20), ne bascule pas, même sur une réflexion de 150 s."""
    h = HorlogeFlux()
    t = TransportFluxMistral(Faux(flux_cadence(h, 12.0, 150.0)), horloge=h)
    r = sdk_mistral(t).chat.complete(model=MODELE, messages=MESSAGES)
    assert h.t > 150.0 and r.choices[0].finish_reason == "stop"
    assert CARACTERES_MIN <= t.mesure["fenetre_min_car"]


def test_m4_longue_reflexion_rapide_jusqu_a_l_echeance_reste_un_depassement():
    """P1 : un flux à 190 jetons par seconde (4e témoin du 24/11) qui écrit encore à l'échéance n'est ni lent ni muet :
    dépassement de temps, sans bascule."""
    h = HorlogeFlux()
    t = TransportFluxMistral(Faux(flux_cadence(h, 190.0, 300.0)), horloge=h)
    with pytest.raises(httpx.ReadTimeout) as e:
        sdk_mistral(t, timeout_ms=210_000).chat.complete(model=MODELE, messages=MESSAGES)
    assert not cerveau.doit_basculer(e.value) and 210.0 < h.t <= 211.0


def test_m4_lenteur_au_milieu_d_un_appel_rapide_bascule():
    """Fenêtre glissante : 30 s à 190 jetons par seconde, puis 8,7 ; coupé une fenêtre après le ralentissement."""
    h = HorlogeFlux()
    rapide, lent = flux_cadence(h, 190.0, 30.0), flux_cadence(h, 8.7, 100.0)

    def gen():
        for i, o in enumerate(rapide):
            if b"[DONE]" not in o:
                yield o
        yield from lent
    with pytest.raises(FournisseurLent):
        sdk_mistral(TransportFluxMistral(Faux(gen()), horloge=h)).chat.complete(model=MODELE, messages=MESSAGES)
    assert 30.0 + FENETRE_S * 0.5 < h.t <= 30.0 + FENETRE_S + 1.5


# ───────────────── M8 : seuil à 10 jetons par seconde (ordre 2026-12-05-1203) ─────────────────

# Débits au jugement des 7 lenteurs de prod du rapport (`mesure_lenteur_sortie.txt`, section 2), en jetons par seconde :
# 4 que le seuil à 10 laisse écrire, 3 qu'il bascule toujours. Le n°14 du 01/12 était à 19,9 (1 538 caractères) : 19,3
# ici, parce que `flux_cadence` arrondit chaque paquet au caractère et que la fenêtre de 20 s actives compte ses deux
# bornes, 41 paquets de 0,5 s (mesuré : 19,8 donne 38 caractères par paquet, 1 558 sur la fenêtre, au-dessus de
# l'ancien seuil, et le témoin `seuil_d_avant` ne rougissait pas ; 19,3 en donne 37, 1 517).
RELACHEES = (12.6, 14.7, 15.4, 19.3)
GARDEES = (2.7, 2.9, 6.0)


@pytest.mark.parametrize("levier", [None, "seuil_d_avant"])
@pytest.mark.parametrize("jetons_s", RELACHEES)
def test_m8_un_appel_a_12_a_20_jetons_par_seconde_ne_bascule_plus(monkeypatch, levier, jetons_s):
    """Une réflexion de 150 s au débit de chacune des 4 lenteurs relâchées va au bout. Levier `seuil_d_avant` : le
    seuil de 20 revient, elle bascule une fenêtre après le premier octet, comme en prod jusqu'au 05/12."""
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", levier)
    h = HorlogeFlux()
    t = TransportFluxMistral(Faux(flux_cadence(h, jetons_s, 150.0)), horloge=h)
    if levier:
        with pytest.raises(FournisseurLent):
            sdk_mistral(t).chat.complete(model=MODELE, messages=MESSAGES)
        assert FENETRE_S <= h.t <= FENETRE_S + 1.0
    else:
        r = sdk_mistral(t).chat.complete(model=MODELE, messages=MESSAGES)
        assert h.t > 150.0 and r.choices[0].finish_reason == "stop"
        assert CARACTERES_MIN <= t.mesure["fenetre_min_car"] < 1548


@pytest.mark.parametrize("levier", [None, "lenteur_ignoree"])
@pytest.mark.parametrize("jetons_s", GARDEES + (9.0,))
def test_m8_sous_10_jetons_par_seconde_bascule_toujours(monkeypatch, levier, jetons_s):
    """Les 3 lenteurs gardées du rapport, et 9 jetons par seconde, juste sous le seuil : bascule une fenêtre après le
    premier octet. Levier `lenteur_ignoree` : l'appel va au bout."""
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", levier)
    h = HorlogeFlux()
    t = TransportFluxMistral(Faux(flux_cadence(h, jetons_s, 100.0)), horloge=h)
    if levier:
        r = sdk_mistral(t).chat.complete(model=MODELE, messages=MESSAGES)
        assert h.t > 100.0 and r.choices[0].finish_reason == "stop"
    else:
        with pytest.raises(FournisseurLent) as e:
            sdk_mistral(t).chat.complete(model=MODELE, messages=MESSAGES)
        assert FENETRE_S <= h.t <= FENETRE_S + 1.0 and cerveau.doit_basculer(e.value)


@pytest.mark.parametrize("levier", [None, "seuil_d_avant"])
def test_m8_creux_de_20_s_dans_un_appel_rapide_ne_bascule_plus(monkeypatch, levier):
    """La forme vue le 01/12 (n°69 du rapport : 67 jetons par seconde au plus bas sur 60 s réelles, 12,6 sur 20 s
    actives) : 40 s à 100 jetons par seconde, puis 30 s à 12,6, puis la reprise à 100. Le plancher réel ne coupe pas
    non plus (plus de 2 322 caractères sur toute minute). Levier `seuil_d_avant` : bascule dans le creux."""
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", levier)
    h = HorlogeFlux()
    morceaux = [flux_cadence(h, 100.0, 40.0), flux_cadence(h, 12.6, 30.0), flux_cadence(h, 100.0, 40.0)]

    def gen():
        for k, m in enumerate(morceaux):
            for o in m:
                if b"[DONE]" in o and k < len(morceaux) - 1:
                    break
                yield o
    t = TransportFluxMistral(Faux(gen()), horloge=h)
    if levier:
        with pytest.raises(FournisseurLent):
            sdk_mistral(t).chat.complete(model=MODELE, messages=MESSAGES)
        assert 40.0 < h.t <= 40.0 + FENETRE_S + 1.0
    else:
        r = sdk_mistral(t).chat.complete(model=MODELE, messages=MESSAGES)
        assert r.choices[0].finish_reason == "stop" and h.t > 110.0
        assert CARACTERES_MIN <= t.mesure["fenetre_min_car"] < 1548
        assert t.mesure["fenetre_reelle_min_car"] >= 2322


# ─────────────────────────── M5 : bascule collante dans le tour ───────────────────────────

def client_inverse(issues_mistral, issues_scaleway, horloge):
    t = TransportFluxMistral(Faux(*issues_mistral), horloge=horloge)
    scw = SdkFaux(*issues_scaleway)
    c = cerveau.ClientCerveau(sdk_mistral(t), scw, horloge=horloge, principal="mistral", flux_mistral=t)
    return c, t, scw


def test_m5_lent_bascule_avec_le_reste_du_delai_puis_colle():
    h = HorlogeFlux()
    rapide = (SONDE / "texte_flux.sse").read_bytes()
    c, t, scw = client_inverse([flux_cadence(h, 8.7, 171.0), rapide],
                               [reponse("glm-5.3"), reponse("glm-5.3")], h)
    r = c.chat.complete(model=MODELE, messages=MESSAGES, timeout_ms=210_000)
    assert r.model == MODELE and len(t._interne.recues) == 1
    assert 185_000 <= scw.recus[0]["timeout_ms"] <= 190_000           # 210 s moins la fenêtre et son premier octet
    c.chat.complete(model=MODELE, messages=MESSAGES, timeout_ms=150_000)
    assert len(t._interne.recues) == 1 and len(scw.recus) == 2       # le 2e appel n'a pas réessayé Mistral
    assert scw.recus[1]["timeout_ms"] == 150_000
    lent, sec1, sec2 = c.releve.fournisseurs
    assert lent["fournisseur"] == "mistral" and lent["echec"] == "FournisseurLent"
    assert lent["fenetre_min_car"] < CARACTERES_MIN and lent["premier_octet_s"] == 0.5
    assert sec1["fournisseur"] == "scaleway" and sec1["motif"] == "FournisseurLent"
    assert sec2["fournisseur"] == "scaleway" and sec2["motif"] == "collant : FournisseurLent"
    c.nouveau_releve()                                               # tour suivant : Mistral à nouveau
    c.chat.complete(model=MODELE, messages=MESSAGES, timeout_ms=210_000)
    assert len(t._interne.recues) == 2 and c.releve.fournisseurs[0]["fournisseur"] == "mistral"


def test_m5_levier_bascule_non_collante_reessaie_mistral(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", "bascule_non_collante")
    h = HorlogeFlux()
    c, t, scw = client_inverse([flux_cadence(h, 8.7, 171.0), (SONDE / "texte_flux.sse").read_bytes()],
                               [reponse("glm-5.3")], h)
    c.chat.complete(model=MODELE, messages=MESSAGES, timeout_ms=210_000)
    c.chat.complete(model=MODELE, messages=MESSAGES, timeout_ms=150_000)
    assert len(t._interne.recues) == 2 and len(scw.recus) == 1


def test_m5_un_429_bascule_sans_coller():
    mis = SdkFaux(http(429), reponse(MODELE))
    scw = SdkFaux(reponse("glm-5.3"))
    c = cerveau.ClientCerveau(mis, scw, principal="mistral")
    c.chat.complete(model=MODELE, messages=MESSAGES, timeout_ms=210_000)
    c.chat.complete(model=MODELE, messages=MESSAGES, timeout_ms=210_000)
    assert len(mis.recus) == 2 and len(scw.recus) == 1 and c.collant is None


# ─────────────────────────── M6 : journal de l'appel abouti ───────────────────────────

def test_m6_appel_abouti_chez_mistral_porte_sa_mesure_de_flux():
    h = HorlogeFlux()
    c, t, _ = client_inverse([flux_cadence(h, 190.0, 30.0)], [], h)
    c.chat.complete(model=MODELE, messages=MESSAGES, timeout_ms=210_000)
    e = c.releve.fournisseurs[0]
    assert e["fournisseur"] == "mistral" and "echec" not in e and e["sortie"] == 1486
    assert e["premier_octet_s"] == 0.5 and e["silence_max_s"] == 0.5 and e["fenetre_min_car"] >= CARACTERES_MIN
    assert t.mesure is None


@pytest.mark.parametrize("duree_s, fini", [(150.0, True), (300.0, False)])
def test_m8_le_journal_dit_si_un_appel_reste_entre_10_et_20_a_fini(duree_s, fini):
    """Le suivi de B855 (`docs/fiabilite/lenteur-mistral/suivi_seuil.py`) : un appel resté chez Mistral à 15 jetons par
    seconde porte au journal sa plus petite fenêtre (entre le seuil et 1 548, l'ancien) et, s'il finit, sa durée sans
    échec ; s'il atteint l'échéance, `ReadTimeout`, sans bascule (P1). De quoi compter « resté, a fini en N s » ou
    « resté, pas fini » après coup, sans rien d'autre que le journal."""
    h = HorlogeFlux()
    c, t, scw = client_inverse([flux_cadence(h, 15.0, duree_s)], [], h)
    if fini:
        c.chat.complete(model=MODELE, messages=MESSAGES, timeout_ms=210_000)
    else:
        with pytest.raises(httpx.ReadTimeout):
            c.chat.complete(model=MODELE, messages=MESSAGES, timeout_ms=210_000)
    (e,) = c.releve.fournisseurs
    assert e["fournisseur"] == "mistral" and CARACTERES_MIN <= e["fenetre_min_car"] < 1548
    assert e["fenetre_reelle_min_car"] >= 2322 and scw.recus == []
    if fini:
        assert "echec" not in e and 150.0 <= e["secondes"] <= 152.0
    else:
        assert e["echec"] == "ReadTimeout" and 210.0 <= e["secondes"] <= 211.0


# ─────────────────────────── M7 : la fabrique ───────────────────────────

@pytest.mark.parametrize("choix,attendu", [
    ({"demande": "mistral", "actif": "mistral", "secours": "scaleway", "anomalie": None}, True),
    ({"demande": "scaleway", "actif": "scaleway", "secours": "mistral", "anomalie": None}, False),
])
def test_m7_fabrique_pose_le_transport_sous_mistral_principal_seulement(monkeypatch, choix, attendu):
    from src.api import v2 as sv2
    from src.v2 import pipeline
    monkeypatch.setattr(pipeline, "Pipeline", lambda client, **kw: None)
    monkeypatch.setenv("MISTRAL_API_KEY", "cle-factice")
    monkeypatch.setenv("SCALEWAY_API_KEY", "cle-factice")
    client, _ = sv2.fabrique_mistral(SimpleNamespace(), choix)()
    transport = client.mistral._client.sdk_configuration.client._transport
    if attendu:
        assert isinstance(client.flux_mistral, TransportFluxMistral) and transport is client.flux_mistral
    else:
        assert client.flux_mistral is None and not isinstance(transport, TransportFluxMistral)


# ─────────────── Relecture indépendante du 24/11 (Jarvis), points 1 à 4 et tests manquants ───────────────

def flux_avec_pause(horloge: HorlogeFlux, jetons_s: float, avant_s: float, pause_s: float, apres_s: float):
    """Raisonnement à `jetons_s` pendant `avant_s`, une pause de `pause_s` (fin du raisonnement, puis appel d'outil),
    puis la reprise au même débit pendant `apres_s`, puis la fin."""
    avant, apres = flux_cadence(horloge, jetons_s, avant_s), flux_cadence(horloge, jetons_s, apres_s)

    def gen():
        for o in avant:
            if b"[DONE]" in o:
                break
            yield o
        horloge.t += pause_s
        yield from apres
    return gen()


@pytest.mark.parametrize("jetons_s, levier", [(38.2, None), (20.0, None), (20.0, "pause_comptee")])
def test_r1_pause_de_12_s_ne_bascule_pas(monkeypatch, levier, jetons_s):
    """Point 1 : 25 s à `jetons_s`, 12 s de pause, puis la reprise. Un trou relève du silence (15 s) ; le débit ne juge
    que le temps actif. 38,2 : le débit normal le plus bas du 20/10 ; 20 : un débit que le seuil à 10 du 05/12 laisse
    écrire. Levier `pause_comptee` : la pause compte entière, et l'appel bascule à tort (le défaut relevé par la
    relecture). Au seuil de 10, ce témoin ne rougit plus à 38,2 (environ 1 264 caractères sur 20 s, au-dessus de 774) :
    il rougit à 20 (environ 620 caractères)."""
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", levier)
    h = HorlogeFlux()
    t = TransportFluxMistral(Faux(flux_avec_pause(h, jetons_s, 25.0, 12.0, 30.0)), horloge=h)
    if levier:
        with pytest.raises(FournisseurLent):
            sdk_mistral(t).chat.complete(model=MODELE, messages=MESSAGES)
        assert 37.0 <= h.t <= 38.0                                  # au premier paquet après la pause
    else:
        r = sdk_mistral(t).chat.complete(model=MODELE, messages=MESSAGES)
        assert r.choices[0].finish_reason == "stop" and t.mesure["fenetre_min_car"] >= CARACTERES_MIN


def test_r1_un_flux_lent_par_paquets_espaces_reste_vu():
    """La borne basse du trou : un paquet de 40 caractères toutes les 3 s (environ 3,4 jetons par seconde) compte 40
    caractères pour 2 s actives, toujours sous le seuil : bascule."""
    h = HorlogeFlux()

    def gen():
        for _ in range(40):
            h.t += 3.0
            yield f"data: {json.dumps(morceau_mistral(pense='a' * 40))}\n\n".encode()
    with pytest.raises(FournisseurLent):
        sdk_mistral(TransportFluxMistral(Faux(gen()), horloge=h)).chat.complete(model=MODELE, messages=MESSAGES)


@pytest.mark.parametrize("levier", [None, "controle_apres_fin"])
def test_r2_la_raison_de_fin_arrete_le_controle(monkeypatch, levier):
    """Point 2 : le dernier morceau (raison de fin) arrive après une pause ; la réponse est finie, rien ne la juge plus.
    Fenêtre de 1 s et seuil inatteignable pour isoler la règle. Levier `controle_apres_fin` : la réponse finie est jetée
    (et serait payée deux fois)."""
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", levier)
    h = HorlogeFlux()

    def gen():
        h.t += 0.5
        yield f"data: {json.dumps(morceau_mistral(pense='Je réfléchis.'))}\n\n".encode()
        h.t += 2.5
        yield f"data: {json.dumps(morceau_mistral(texte='Fin.', fin='stop', usage=USAGE))}\n\n".encode()
        h.t += 0.1
        yield b"data: [DONE]\n\n"           # paquet à part : la fin a été lue avant lui
    t = TransportFluxMistral(Faux(gen()), horloge=h, fenetre_s=1.0, caracteres_min=10 ** 6)
    if levier:
        with pytest.raises(FournisseurLent):
            sdk_mistral(t).chat.complete(model=MODELE, messages=MESSAGES)
    else:
        assert sdk_mistral(t).chat.complete(model=MODELE, messages=MESSAGES).choices[0].finish_reason == "stop"


def test_r2_scaleway_usage_apres_la_fin_n_est_pas_juge():
    """Même règle sous le transport de Scaleway, dont l'usage arrive dans un morceau à part après la fin."""
    from tests.api.test_flux_scaleway import FLUX_TEXTE, sdk as sdk_scaleway
    from src.api.flux_scaleway import TransportFlux

    class Compte(TransportFlux):
        controles = 0

        def _controle(self, maintenant, nouveaux, mesure):
            Compte.controles += 1
    sdk_scaleway(Compte(Faux([o + b"\n" for o in FLUX_TEXTE.split(b"\n") if o]))).chat.complete(
        model="glm-5.3", messages=MESSAGES)
    assert Compte.controles == 3          # les 3 morceaux avant `finish_reason`, aucun après


@pytest.mark.parametrize("fournisseur", ["mistral", "scaleway"])
def test_r4_battement_vide_ignore(fournisseur):
    """Point 4, choix : une ligne `data:` vide est un battement (SSE le permet), ignoré ; des octets arrivent, rien à
    lire."""
    from src.api.flux_scaleway import TransportFlux
    from tests.api.test_flux_scaleway import FLUX_TEXTE, sdk as sdk_scaleway
    if fournisseur == "mistral":
        corps = (SONDE / "texte_flux.sse").read_bytes().replace(b"\n\n", b"\n\ndata:\n\n", 5)
        r = sdk_mistral(TransportFluxMistral(Faux(corps))).chat.complete(model=MODELE, messages=MESSAGES)
    else:
        r = sdk_scaleway(TransportFlux(Faux(b"data:\n\n" + FLUX_TEXTE))).chat.complete(model="glm-5.3",
                                                                                    messages=MESSAGES)
    assert r.choices[0].finish_reason == "stop"


@pytest.mark.parametrize("ligne", [b"data: {pas du json\n\n", b"data: 42\n\n", b'data: ["liste"]\n\n'])
@pytest.mark.parametrize("fournisseur", ["mistral", "scaleway"])
def test_r4_morceau_illisible_est_une_panne_du_transport_qui_bascule(ligne, fournisseur):
    """Point 4, choix : un morceau qui n'est pas un objet JSON lève `RemoteProtocolError` (erreur de transport), qui
    bascule ; avant, `ValueError` ou `AttributeError` remontaient et coupaient le tour sans bascule."""
    from src.api.flux_scaleway import TransportFlux
    from tests.api.test_flux_scaleway import sdk as sdk_scaleway
    debut = f"data: {json.dumps(morceau_mistral(pense='x'))}\n\n".encode()
    with pytest.raises(httpx.RemoteProtocolError) as e:
        if fournisseur == "mistral":
            sdk_mistral(TransportFluxMistral(Faux(debut + ligne))).chat.complete(model=MODELE, messages=MESSAGES)
        else:
            sdk_scaleway(TransportFlux(Faux(debut + ligne))).chat.complete(model="glm-5.3", messages=MESSAGES)
    assert cerveau.doit_basculer(e.value) and not cerveau.collante(e.value)


@pytest.mark.parametrize("levier", [None, "collant_garde_apres_echec"])
def test_r3_un_secours_qui_echoue_rend_le_tour_au_principal(monkeypatch, levier):
    """Point 3 : Mistral lent une fois, puis Scaleway en 503 : l'appel échoue, et le nouvel essai du pipeline retente
    Mistral au lieu de rester chez un secours en panne. Levier `collant_garde_apres_echec` : il reste chez Scaleway."""
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", levier)
    h = HorlogeFlux()
    c, t, scw = client_inverse([flux_cadence(h, 8.7, 171.0), (SONDE / "texte_flux.sse").read_bytes()],
                               [http(503), reponse("glm-5.3")], h)
    with pytest.raises(Exception) as e:
        c.chat.complete(model=MODELE, messages=MESSAGES, timeout_ms=210_000)
    assert getattr(e.value, "status_code", None) == 503
    c.chat.complete(model=MODELE, messages=MESSAGES, timeout_ms=150_000)        # le nouvel essai du pipeline
    if levier:
        assert len(t._interne.recues) == 1 and len(scw.recus) == 2
    else:
        assert c.collant is None and len(t._interne.recues) == 2 and len(scw.recus) == 1


def ferme_en_cours(conn):
    """Serveur qui envoie deux morceaux puis ferme la connexion, sans fin de flux."""
    conn.sendall(b"HTTP/1.1 200 OK\r\ncontent-type: text/event-stream\r\ntransfer-encoding: chunked\r\n\r\n")
    for _ in range(2):
        d = f"data: {json.dumps(morceau_mistral(pense='a'))}\n\n".encode()
        conn.sendall(f"{len(d):x}\r\n".encode() + d + b"\r\n")


def test_connexion_fermee_en_cours_de_flux_bascule(serveur):  # noqa: F811
    chat = Mistral(api_key="cle-factice", server_url=serveur(ferme_en_cours), timeout_ms=5_000,
                   client=httpx.Client(transport=TransportFluxMistral(silence_s=2.0))).chat
    with pytest.raises(httpx.TransportError) as e:
        chat.complete(model=MODELE, messages=MESSAGES)
    assert cerveau.doit_basculer(e.value) and not isinstance(e.value, httpx.TimeoutException)


def test_m7_sans_variable_de_secours_client_d_avant(monkeypatch):
    from src.api import v2 as sv2
    from src.eval.multiversion.comptage import ClientCompte
    from src.v2 import pipeline
    monkeypatch.setattr(pipeline, "Pipeline", lambda client, **kw: None)
    monkeypatch.setenv("MISTRAL_API_KEY", "cle-factice")
    client, _ = sv2.fabrique_mistral(SimpleNamespace(), {"demande": "mistral", "actif": "mistral", "secours": None,
                                                        "anomalie": None})()
    assert type(client) is ClientCompte
    assert not isinstance(client._client.sdk_configuration.client._transport, TransportFluxMistral)


# ─────────────── Contre-relecture du 24/11 : rafales espacées, plancher en temps réel ───────────────

def rafales(horloge: HorlogeFlux, caracteres_par_rafale: int, pas_s: float, duree_s: float):
    """Flux lent qui regroupe ses envois : une rafale de raisonnement tous les `pas_s`, puis la fin."""
    def gen():
        for _ in range(int(duree_s / pas_s)):
            horloge.t += pas_s
            yield f"data: {json.dumps(morceau_mistral(pense='a' * caracteres_par_rafale))}\n\n".encode()
        horloge.t += pas_s
        yield f"data: {json.dumps(morceau_mistral(texte='Fin.', fin='stop', usage=USAGE))}\n\ndata: [DONE]\n\n".encode()
    return gen()


@pytest.mark.parametrize("levier", [None, "plancher_reel_ignore"])
def test_c1_rafales_de_160_caracteres_toutes_les_5_s_basculent(monkeypatch, levier):
    """La brèche du temps actif (contre-relecture) : 160 caractères toutes les 5 s (environ 8,3 jetons par seconde) tiennent
    11 fois dans 20 s actives (1 760 > 1 548) ; le plancher en temps réel les coupe, 60 s après le premier octet. Levier
    `plancher_reel_ignore` : la brèche revient, l'appel va au bout de ses 200 s."""
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_CERVEAU", levier)
    from src.api.flux_mistral import CARACTERES_MIN_REEL, FENETRE_REELLE_S
    h = HorlogeFlux()
    t = TransportFluxMistral(Faux(rafales(h, 160, 5.0, 200.0)), horloge=h)
    if levier:
        r = sdk_mistral(t).chat.complete(model=MODELE, messages=MESSAGES)
        assert r.choices[0].finish_reason == "stop" and h.t > 200.0
    else:
        with pytest.raises(FournisseurLent, match="réelles") as e:
            sdk_mistral(t).chat.complete(model=MODELE, messages=MESSAGES)
        assert FENETRE_REELLE_S <= h.t - 5.0 <= FENETRE_REELLE_S + 5.0        # premier octet à 5 s
        assert t.mesure["fenetre_reelle_min_car"] < CARACTERES_MIN_REEL and cerveau.collante(e.value)


def test_c1_rafales_de_160_caracteres_toutes_les_14_s_basculent():
    """160 caractères toutes les 14 s (environ 3 jetons par seconde), sous le silence de 15 s : coupé à 60 s réelles,
    pas à l'échéance."""
    h = HorlogeFlux()
    with pytest.raises(FournisseurLent):
        sdk_mistral(TransportFluxMistral(Faux(rafales(h, 160, 14.0, 300.0)), horloge=h)).chat.complete(
            model=MODELE, messages=MESSAGES)
    assert h.t <= 14.0 + 60.0 + 14.0


def test_c1_longue_reflexion_normale_avec_pauses_de_14_s_ne_bascule_pas():
    """Le plancher réel ne coupe pas une réflexion normale : 38,2 jetons par seconde, avec une pause de 14 s toutes les
    20 s (bien plus que la mesure n'en a jamais vu), pendant environ 175 s."""
    h = HorlogeFlux()

    def gen():
        for _ in range(5):
            for o in flux_cadence(h, 38.2, 20.0):
                if b"[DONE]" in o:
                    break
                yield o
            h.t += 14.0
        yield from flux_cadence(h, 38.2, 5.0)
    r = sdk_mistral(TransportFluxMistral(Faux(gen()), horloge=h)).chat.complete(model=MODELE, messages=MESSAGES)
    assert r.choices[0].finish_reason == "stop" and h.t > 170.0


class FluxFermable(httpx.SyncByteStream):
    """Corps de réponse qui relève sa fermeture : c'est le transport, pas le SDK, qui doit le fermer à la bascule."""

    def __init__(self, morceaux):
        self.morceaux, self.ferme = morceaux, False

    def __iter__(self):
        yield from self.morceaux

    def close(self):
        self.ferme = True


def test_notre_transport_ferme_la_connexion_a_la_bascule():
    h = HorlogeFlux()
    corps = FluxFermable(flux_cadence(h, 8.7, 171.0))

    class Interne(httpx.BaseTransport):
        def handle_request(self, request):
            return httpx.Response(200, headers={"content-type": "text/event-stream"}, stream=corps)
    with pytest.raises(FournisseurLent):
        sdk_mistral(TransportFluxMistral(Interne(), horloge=h)).chat.complete(model=MODELE, messages=MESSAGES)
    assert corps.ferme and h.t < 30.0      # fermé par TransportFlux (finally), au moment de la bascule
