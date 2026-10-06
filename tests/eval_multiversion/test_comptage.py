"""Enveloppe de comptage du client Mistral (src/eval/multiversion/comptage.py), sur un faux client sans réseau.

Falsification : un flux dont l'usage n'arrive qu'APRÈS la balise de fin (cas réel du générateur) doit être compté
grâce à la lecture de fermeture ; sans elle (levier : on coupe la lecture), l'appel doit sortir « non mesuré »,
jamais zéro.
"""
import asyncio
from types import SimpleNamespace as NS

import pytest

from src.eval.multiversion import comptage
from src.eval.multiversion.comptage import ClientCompte


def _chunk(texte=None, usage=None):
    return NS(data=NS(choices=[NS(delta=NS(content=texte))], usage=usage))


class FauxFlux:
    def __init__(self, events):
        self.events, self.ferme = list(events), False

    async def __aenter__(self):
        return self

    def __aiter__(self):
        return self

    async def __anext__(self):
        if not self.events:
            raise StopAsyncIteration
        return self.events.pop(0)

    async def __aexit__(self, *a):
        self.ferme = True


class FauxChat:
    def __init__(self, events):
        self.events = events

    def complete(self, **kw):
        return NS(usage=NS(prompt_tokens=100, completion_tokens=20))

    async def stream_async(self, **kw):
        self.flux = FauxFlux(self.events)
        return self.flux


def _client(events):
    return NS(chat=FauxChat(events), embeddings=NS(create=lambda **kw: NS(usage=NS(prompt_tokens=7))))


EVENTS = [_chunk("<reponse_finale>Bonjour"), _chunk("</reponse_finale>"), _chunk(None, NS(prompt_tokens=900,
                                                                                            completion_tokens=50))]


async def _generateur(client):
    # Comme src/rag/generator.py : quitte la boucle à la balise de fin, sans lire le bloc d'usage.
    async with await client.chat.stream_async(model="mistral-medium-2604", messages=[]) as flux:
        async for ev in flux:
            if "</reponse_finale>" in (ev.data.choices[0].delta.content or ""):
                return


def test_stream_quitte_avant_usage_est_quand_meme_compte():
    c = ClientCompte(_client(list(EVENTS)))
    asyncio.run(_generateur(c))
    assert c.releve.par_modele() == {"mistral-medium-2604": {"appels": 1, "entree": 900, "sortie": 50,
                                                             "non_mesures": 0}}
    assert c.releve.appels[0].drain_s is not None


def test_sans_lecture_de_fermeture_l_appel_est_non_mesure(monkeypatch):
    async def sans_lecture(self, exc_type, exc, tb):
        self._compteur.releve.ajouter(comptage.Appel(self._modele, "stream", self._entree, self._sortie))
        return await self._flux.__aexit__(exc_type, exc, tb)
    monkeypatch.setattr(comptage._FluxCompte, "__aexit__", sans_lecture)
    c = ClientCompte(_client(list(EVENTS)))
    asyncio.run(_generateur(c))
    assert c.releve.par_modele()["mistral-medium-2604"]["non_mesures"] == 1


def test_complete_et_embed_comptes():
    c = ClientCompte(_client([]))
    c.chat.complete(model="mistral-small-2603", messages=[])
    c.embeddings.create(model="mistral-embed-2312", inputs=["x"])
    assert c.releve.par_modele() == {
        "mistral-small-2603": {"appels": 1, "entree": 100, "sortie": 20, "non_mesures": 0},
        "mistral-embed-2312": {"appels": 1, "entree": 7, "sortie": 0, "non_mesures": 0}}


def test_appel_non_enveloppe_leve_au_lieu_de_passer_sans_compte():
    c = ClientCompte(_client([]))
    with pytest.raises(AttributeError):
        c.chat.complete_async
    with pytest.raises(AttributeError):
        c.fim


# ── Coût facturé : l'entrée servie en cache au tarif cache (décision de Jarvis du 06/10) ──────────────────────────
def test_cache_lu_dans_usage():
    from types import SimpleNamespace

    from src.eval.multiversion.comptage import _cache
    assert _cache(SimpleNamespace(usage=SimpleNamespace(prompt_tokens_details=SimpleNamespace(cached_tokens=9152)))) == 9152
    assert _cache(SimpleNamespace(usage=SimpleNamespace(prompt_tokens_details={"cached_tokens": 7}))) == 7
    assert _cache(SimpleNamespace(usage=SimpleNamespace(prompt_tokens_details=None))) is None
    assert _cache(SimpleNamespace(usage=None)) is None


def test_cout_facture_sans_cache_egal_au_tarif_plein():
    from src.eval.battery.config import PRICES
    from src.eval.multiversion.comptage import Appel, Releve, cout_facture
    r = Releve([Appel("zai-glm-5-3", "complete", 10_000, 2_000), Appel("mistral-small-2603", "complete", 3_000, 30)])
    plein = sum((u["entree"] * PRICES[m][0] + u["sortie"] * PRICES[m][1]) / 1e6 for m, u in r.par_modele().items())
    assert cout_facture(r) == round(plein, 6)


def test_cout_facture_retombe_sur_le_calcul_a_la_main_de_l_ab():
    """Témoin demandé par Jarvis : sur la mesure A/B archivée (usage brut de chaque appel), le coût recalculé retombe sur
    le calcul à la main ; 83 % de l'entrée GLM y est servie en cache (mesuré le 06/10)."""
    import json
    from pathlib import Path

    from src.eval.multiversion.comptage import Appel, Releve, cout_facture
    journal = Path(__file__).resolve().parents[2] / "results/demo/2026-10-06-metiers-v05/ab_appels.jsonl"
    tours = [json.loads(l) for l in journal.read_text(encoding="utf-8").splitlines() if l.strip()]
    tours = [x for x in tours if "usage_brut" in x]
    assert len(tours) == 7
    total_glm = cache_glm = 0
    for x in tours:
        completes = [a for a in x["releve"] if a["type"] == "complete"]
        assert len(completes) == len(x["usage_brut"])
        appels, main = [], 0.0
        for a, u in zip(completes, x["usage_brut"]):
            c = (u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
            appels.append(Appel(a["modele"], "complete", u["prompt_tokens"], u["completion_tokens"], cache=c))
            pin, pout, pc = {"zai-glm-5-3": (1.4, 4.4, 0.14), "mistral-small-2603": (0.15, 0.6, 0.15)}[a["modele"]]
            main += ((u["prompt_tokens"] - c) * pin + c * pc + u["completion_tokens"] * pout) / 1e6
            if a["modele"] == "zai-glm-5-3":
                total_glm, cache_glm = total_glm + u["prompt_tokens"], cache_glm + c
        for a in x["releve"]:
            if a["type"] == "embed":
                appels.append(Appel(a["modele"], "embed", a["entree"], 0))
                main += a["entree"] * 0.1 / 1e6
        f = cout_facture(Releve(appels))
        assert abs(f - main) < 1e-6 and f < x["cout_usd"], x["tour"]
    assert (total_glm, cache_glm) == (314910, 262592) and round(cache_glm / total_glm, 2) == 0.83
