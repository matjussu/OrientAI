"""Lot vitesse (ordre 2026-10-26-1425, version v2o) : liste d'outils compactée (L2) et plafond de sortie par appel avec
repli (L3).

Chaque garantie a son test de falsification (règle 9, levier ORIENTIA_SABOTAGE_V2) : `catalogue_non_compacte` (L2),
`plafond_sans_repli` et `coupure_fin_seule` (L3). Aucun test ne charge le .env ni n'appelle d'API ; le temps est une
horloge factice.
"""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from src.v2.outils import catalogue, compacter
from src.v2.pipeline import PLAFOND_SORTIE, REPLI_EFFORT, REPLI_SORTIE, SECOURS_TETE, EtatConversation
from tests.test_v2_lotC import _pipeline

PARAMS_V2L = dict(connaissance=True, conversation=True, fil=True, metiers=True, metiers_v06=True, lot_v2=True)


@pytest.fixture(autouse=True)
def _sans_sabotage(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)


# ── L2 : liste d'outils compactée ──────────────────────────────────────────────────────────
def _gabarit(x) -> list[str]:
    """Ce que la compaction retire, partout où il reste : titres, alternative null, additionalProperties."""
    trouve = []
    if isinstance(x, dict):
        for k, v in x.items():
            if k in ("title", "additionalProperties"):
                trouve.append(k)
            if k == "anyOf" and {"type": "null"} in v:
                trouve.append("anyOf null")
            trouve += _gabarit(v)
    elif isinstance(x, list):
        for v in x:
            trouve += _gabarit(v)
    return trouve


def _textes(x) -> list[str]:
    """Toutes les descriptions, énumérations et noms de champs d'un schéma, espaces ramenés à une seule."""
    out = []
    if isinstance(x, dict):
        for k, v in x.items():
            if k == "description":
                out.append(" ".join(v.split()))
            elif k == "enum":
                out.append(json.dumps(v, ensure_ascii=False))
            elif k == "properties":
                out += sorted(v)
            if k != "title":
                out += _textes(v)
    elif isinstance(x, list):
        for v in x:
            out += _textes(v)
    return out


def _compacte(cat: list[dict]) -> bool:
    """La garantie de L2 : aucun gabarit pydantic dans ce qui part au modèle, et aucune description recopiée."""
    return not _gabarit(cat) and not any("description" in o["function"]["parameters"] for o in cat)


def test_catalogue_v2o_compacte_garde_chaque_texte():
    complet, compact = catalogue(**PARAMS_V2L), catalogue(**PARAMS_V2L, compact=True)
    assert _compacte(compact) and not _compacte(complet)               # témoin : le complet porte le gabarit
    assert [o["function"]["name"] for o in compact] == [o["function"]["name"] for o in complet]
    for c, k in zip(complet, compact):
        fc, fk = c["function"], k["function"]
        assert fk["description"] == " ".join(fc["description"].split())
        pc, pk = fc["parameters"], fk["parameters"]
        assert pk.get("required") == pc.get("required")
        assert set(pk["properties"]) == set(pc["properties"])
        # Mêmes descriptions de champs, énumérations et noms, sans la description de l'outil recopiée.
        assert _textes(pk) == [t for t in _textes({k2: v for k2, v in pc.items() if k2 != "description"})]


def test_compaction_mesuree_le_26_10():
    """Mesure du 26/10 (`_orientai-ref/vitesse-cout-2026-10-26/RAPPORT.md`, section 3 ; sondes/catalogue_compact.json) :
    22 754 caractères ramenés à 14 125, soit 7 014 jetons à 4 357 chez Scaleway."""
    complet, compact = catalogue(**PARAMS_V2L), catalogue(**PARAMS_V2L, compact=True)
    # Train P1 (B180, mesuré le 27/10) : l'énumération des domaines passe de 12 à 17 clés (+196 caractères, deux
    # outils) ; remise aux 12 clés d'avant, chaque catalogue redonne sa taille du 26/10.
    from typing import get_args

    from src.v2.outils import DomaineCle
    avant = ["arts", "droit", "eco_gestion", "info", "ingenieur", "lettres_com", "maths", "physique_chimie", "sante",
             "sciences_humaines", "sport", "vie"]
    neuves = sorted(get_args(DomaineCle))

    def douze(x):
        if isinstance(x, dict):
            return {k: douze(v) for k, v in x.items()}
        if isinstance(x, list):
            return avant if x == neuves else [douze(v) for v in x]
        return x
    assert len(json.dumps(douze(complet), ensure_ascii=False)) == 22754
    assert len(json.dumps(douze(compact), ensure_ascii=False)) == 14125
    assert len(json.dumps(complet, ensure_ascii=False)) == 22950
    assert len(json.dumps(compact, ensure_ascii=False)) == 14321


def test_defaut_non_nul_garde_et_champ_facultatif_accepte_omis():
    from src.v2.outils import TOUS_SCHEMAS
    compact = {o["function"]["name"]: o["function"]["parameters"] for o in catalogue(**PARAMS_V2L, compact=True)}
    # Un défaut non nul reste dit au modèle (ex. `detail` de lire_fiche) ; un défaut null disparaît.
    vus = 0
    for nom, m in TOUS_SCHEMAS.items():
        if nom not in compact:
            continue
        for champ, info in m.model_fields.items():
            if info.default not in (None, ...) and not callable(info.default_factory):
                if isinstance(info.default, (bool, int, float, str)):
                    assert compact[nom]["properties"][champ].get("default") == info.default, (nom, champ)
                    vus += 1
        # Un appel qui omet tous les champs facultatifs reste valide pour pydantic (absent de `required`).
        requis = compact[nom].get("required", [])
        assert set(requis) == {c for c, i in m.model_fields.items() if i.is_required()}, nom
    assert vus >= 4          # une preuve sur zéro défaut ne prouve rien (session, limite x2, detail le 26/10)


def test_versions_anterieures_gardent_leur_catalogue_a_l_octet():
    assert catalogue(**PARAMS_V2L) == catalogue(**PARAMS_V2L, compact=False)
    assert not _compacte(catalogue(**PARAMS_V2L))


def test_compacter_ne_modifie_pas_son_entree():
    complet = catalogue(**PARAMS_V2L)
    avant = json.dumps(complet, ensure_ascii=False)
    compacter(complet)
    assert json.dumps(complet, ensure_ascii=False) == avant


def test_sabotage_catalogue_non_compacte_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "catalogue_non_compacte")
    assert not _compacte(catalogue(**PARAMS_V2L, compact=True))


# ── Fabrique de la v2o ─────────────────────────────────────────────────────────────────────
class _OutilsLot:
    conversation = fil = metiers_actif = metiers_v06 = lot_v2 = memoire = True


def test_fabrique_v2o_compacte_sans_plafond_et_v2l_non(monkeypatch):
    """L3 éteint depuis le banc vertical du 26/10 (D8 manqué) : la v2o compacte et ne plafonne pas ; le drapeau rallumé,
    elle plafonne à 12 000."""
    from src.api import v2 as sv2
    from src.v2 import pipeline as pl
    monkeypatch.setenv("MISTRAL_API_KEY", "test")
    monkeypatch.setattr(sv2, "VERSION", "v2o")
    p = sv2.fabrique_mistral(_OutilsLot())()[1]
    assert pl.PLAFOND_ACTIF is False and _compacte(p.catalogue) and p.plafond_sortie is None
    monkeypatch.setattr(pl, "PLAFOND_ACTIF", True)
    assert sv2.fabrique_mistral(_OutilsLot())()[1].plafond_sortie == PLAFOND_SORTIE == 12_000
    monkeypatch.setattr(sv2, "VERSION", "v2l")
    p = sv2.fabrique_mistral(_OutilsLot())()[1]
    assert not _compacte(p.catalogue) and p.plafond_sortie is None


# ── L3 : plafond par appel et repli ────────────────────────────────────────────────────────
def _rep(texte="", appels=(), fin="stop", sortie=None):
    calls = [SimpleNamespace(id=f"c{i}", function=SimpleNamespace(name=n, arguments=json.dumps(a)))
             for i, (n, a) in enumerate(appels)]
    return SimpleNamespace(model="zai-glm-5-3", usage=SimpleNamespace(completion_tokens=sortie),
                           choices=[SimpleNamespace(message=SimpleNamespace(content=texte, tool_calls=calls or None),
                                                    finish_reason=fin)])


LIRE = [("lire_fiche", {"id": "psup:36433"})]
REPONSE = "Le PASS de Lille [[psup:36433]] a un taux d'accès de 6 %."


def _coupe_puis_repli(fin="length", sortie=PLAFOND_SORTIE):
    """Une lecture, puis une rédaction coupée par le plafond, puis le repli qui rédige."""
    p, modele, outils, _ = _pipeline([_rep(appels=LIRE, sortie=300), _rep("", fin=fin, sortie=sortie),
                                      _rep(REPONSE, sortie=800)], plafond_sortie=PLAFOND_SORTIE)
    return modele, p.repondre("Le PASS de Lille ?", EtatConversation())


def _repli_joue(modele, r) -> bool:
    """La garantie de L3 : l'appel coupé est rejoué une fois, en `low`, au plafond du repli, sans outils après une
    recherche, et la réponse est celle du repli (pas un secours)."""
    if len(modele.recus) != 3:
        return False
    repli = modele.recus[2]
    return (repli.get("reasoning_effort") == REPLI_EFFORT and repli.get("max_tokens") == REPLI_SORTIE
            and "tools" not in repli and r["trace"].get("secours") is None and "6 %" in r["reponse"]
            and len(r["trace"].get("replis") or []) == 1)


def test_chaque_appel_porte_le_plafond():
    modele, r = _coupe_puis_repli()
    assert [x.get("max_tokens") for x in modele.recus] == [PLAFOND_SORTIE, PLAFOND_SORTIE, REPLI_SORTIE]
    assert "reasoning_effort" not in modele.recus[0] and "tools" in modele.recus[1]


def test_coupure_par_length_donne_un_repli_sans_outils():
    modele, r = _coupe_puis_repli()
    assert _repli_joue(modele, r)
    am = r["trace"]["appels_modele"]
    assert am[1]["coupe_par_plafond"] is True and am[2]["repli"] is True and not am[2].get("coupe_par_plafond")
    assert r["trace"]["replis"] == [{"sortie_coupee": PLAFOND_SORTIE, "outils": False}]


def test_sortie_egale_au_plafond_avec_stop_compte_comme_coupure():
    """Q5 du 26/10 : 6 000 jetons pile rendus avec la raison « stop »."""
    modele, r = _coupe_puis_repli(fin="stop", sortie=PLAFOND_SORTIE)
    assert _repli_joue(modele, r)


def test_sabotage_plafond_sans_repli_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "plafond_sans_repli")
    # Sans repli, le texte vide de l'appel coupé passe : le 3e appel est la relance d'une réponse vide, sans `low`.
    assert not _repli_joue(*_coupe_puis_repli())


def test_sabotage_plafond_sans_repli_rend_le_texte_coupe(monkeypatch):
    """Même levier, scénario où le modèle a encore une réponse : le texte coupé passe et aucun repli n'est joué."""
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "plafond_sans_repli")
    p, modele, _, _ = _pipeline([_rep(appels=LIRE, sortie=300), _rep("Le PASS de Lil", fin="length",
                                                                       sortie=PLAFOND_SORTIE)],
                                plafond_sortie=PLAFOND_SORTIE)
    r = p.repondre("Le PASS de Lille ?", EtatConversation())
    assert not _repli_joue(modele, r) and "replis" not in r["trace"]


def test_sabotage_coupure_fin_seule_fait_rougir(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "coupure_fin_seule")
    p, modele, _, _ = _pipeline([_rep(appels=LIRE, sortie=300), _rep(REPONSE, fin="stop", sortie=PLAFOND_SORTIE)],
                                plafond_sortie=PLAFOND_SORTIE)
    r = p.repondre("Le PASS de Lille ?", EtatConversation())
    assert not _repli_joue(modele, r)


def test_sous_le_plafond_aucun_repli():
    p, modele, _, _ = _pipeline([_rep(appels=LIRE, sortie=300), _rep(REPONSE, sortie=PLAFOND_SORTIE - 1)],
                                plafond_sortie=PLAFOND_SORTIE)
    r = p.repondre("Le PASS de Lille ?", EtatConversation())
    assert len(modele.recus) == 2 and "replis" not in r["trace"] and "6 %" in r["reponse"]
    assert not any(a.get("coupe_par_plafond") for a in r["trace"]["appels_modele"])


def test_coupure_avant_toute_recherche_garde_les_outils():
    """Au 20/10, `low` partout sautait toutes les recherches : avant la première, le repli garde les outils."""
    p, modele, outils, _ = _pipeline([_rep("", fin="length", sortie=PLAFOND_SORTIE), _rep(appels=LIRE, sortie=200),
                                      _rep(REPONSE, sortie=800)], plafond_sortie=PLAFOND_SORTIE)
    r = p.repondre("Le PASS de Lille ?", EtatConversation())
    assert "tools" in modele.recus[1] and modele.recus[1]["reasoning_effort"] == REPLI_EFFORT
    assert outils.executes == ["lire_fiche"] and modele.recus[2]["max_tokens"] == PLAFOND_SORTIE
    assert r["trace"]["replis"] == [{"sortie_coupee": PLAFOND_SORTIE, "outils": True}] and "6 %" in r["reponse"]


def test_profil_seul_ne_compte_pas_comme_recherche():
    p, modele, _, _ = _pipeline([_rep(appels=[("mettre_a_jour_profil", {"moyenne": 15})], sortie=100),
                                 _rep("", fin="length", sortie=PLAFOND_SORTIE), _rep(REPONSE, sortie=800)],
                                plafond_sortie=PLAFOND_SORTIE)
    p.repondre("J'ai 15 de moyenne, le PASS de Lille ?", EtatConversation())
    assert "tools" in modele.recus[2]


def test_repli_coupe_donne_le_secours_sans_troisieme_appel():
    p, modele, _, _ = _pipeline([_rep(appels=LIRE, sortie=300), _rep("", fin="length", sortie=PLAFOND_SORTIE),
                                 _rep("", fin="length", sortie=REPLI_SORTIE)], plafond_sortie=PLAFOND_SORTIE)
    r = p.repondre("Le PASS de Lille ?", EtatConversation())
    t = r["trace"]
    assert len(modele.recus) == 3 and t["repli_coupe"] is True and t["secours"] == "fiches"
    assert t["echeance"]["motif"].startswith("repli coupé") and r["reponse"].startswith(SECOURS_TETE)
    assert t["garantie_adosses"] is True


def test_sans_plafond_aucun_max_tokens_comme_la_v2l():
    p, modele, _, _ = _pipeline([_rep(appels=LIRE, sortie=300), _rep(REPONSE, fin="length", sortie=50_000)])
    r = p.repondre("Le PASS de Lille ?", EtatConversation())
    assert all("max_tokens" not in x for x in modele.recus) and "replis" not in r["trace"]
    assert not any("plafond" in a for a in r["trace"]["appels_modele"])


def test_sans_usage_la_raison_de_fin_suffit():
    """Une réponse sans `usage` (client qui ne le rend pas) : la coupure se lit encore à « length »."""
    rep = _rep("", fin="length")
    rep.usage = None
    p, modele, _, _ = _pipeline([_rep(appels=LIRE, sortie=300), rep, _rep(REPONSE, sortie=800)],
                                plafond_sortie=PLAFOND_SORTIE)
    r = p.repondre("Le PASS de Lille ?", EtatConversation())
    assert len(r["trace"]["replis"]) == 1 and r["trace"]["replis"][0]["sortie_coupee"] is None
