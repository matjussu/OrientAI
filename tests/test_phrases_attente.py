"""Garde des phrases d'attente (ordre 2026-12-02-1030, B810, src/v2/phrases.py).

1. Couverture : chaque outil du catalogue de prod (toutes les options de la v2x) a une famille de phrase ; chaque cas
   de `suites` a son début et sa fin. Témoin : le levier `catalogue_outil_sans_phrase` ajoute un outil au catalogue,
   et la même garde doit le nommer.
2. Rejeu des 728 appels RÉELS des traces de novembre et décembre (`src/eval/phrases_rejeu.py`) : chaque phrase sort de
   la table (`conforme`), aucun texte libre du modèle n'y entre, aucun mot interdit, rien sur une erreur. Témoin : le
   levier `phrase_avec_argument` remet un argument du modèle dans la phrase, et les deux contrôles doivent rougir.
"""
from __future__ import annotations

import re
import sqlite3
from functools import cache
from pathlib import Path

import pytest

from src.eval.phrases_rejeu import appels
from src.v2 import phrases as ph
from src.v2.outils import Resultat, catalogue

RACINE = Path(__file__).resolve().parents[1]
BASE = RACINE / "data" / "processed" / "base_etape_c.sqlite"
# Clés d'arguments à valeurs fermées (enum du schéma) : elles n'entrent dans une phrase que par une table du code.
CLES_FERMEES = {"types", "domaines", "theme", "action", "champ", "statut", "tri", "sens", "session", "famille",
                "secteurs", "regions", "regions_academiques"}
INTERDITS = re.compile(r"fiche|filtre|refus|ma_liste|encore|procédure|_", re.IGNORECASE)


def _catalogue_prod() -> list[str]:
    cat = catalogue(True, True, True, True, True, lot_v2=True, eco=True, compact=True, l4=True, memoire=True,
                    ma_liste=True, licence_pro=True)
    return [c["function"]["name"] for c in cat]


# ── 1. Couverture ──────────────────────────────────────────────────────────────────────────────────────────────────
def test_chaque_outil_du_catalogue_a_sa_phrase(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    noms = _catalogue_prod()
    assert len(noms) == 12 and ph.manquants(noms) == []


def test_temoin_outil_ajoute_sans_phrase(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "catalogue_outil_sans_phrase")
    assert ph.manquants(_catalogue_prod()) == ["outil_temoin_sans_phrase"]


@pytest.mark.parametrize("meta, debut, fin", [
    ({"nb": 41, "mentions_master": ["m"]}, "suites.licence", "41 masters possibles"),
    ({"nb": 6, "suites_site": True, "mentions_master": []}, "suites.licence", "6 poursuites d'études possibles"),
    ({"nb": 3, "prepa": "MP", "mentions_master": []}, "suites.prepa", "3 voies possibles en deuxième année"),
    ({"nb": 2, "prepa": "ECO", "mentions_master": []}, "suites.prepa", "J'ai trouvé les concours ouverts après ta prépa"),
    ({"nb": 0, "prepa": "CUPGE", "enregistrements": {"e": {}}}, "suites.prepa",
     "J'ai trouvé la suite prévue par l'établissement"),
    ({"nb": 1, "sante": ["pass"], "mentions_master": []}, "suites.sante", "J'ai trouvé les voies vers les études de santé"),
    ({"nb": 5, "poursuites_onisep": ["x"], "mentions_master": []}, "suites.diplome", "5 poursuites d'études possibles"),
    ({"nb": 3, "chaine_l4": "dcg", "mentions_master": []}, "suites.diplome", "J'ai trouvé la suite de ce parcours"),
    ({"nb": 0, "mentions_master": []}, "suites.formation", "Rien d'officiel sur la suite, je te le dirai"),
])
def test_chaque_cas_de_suites_a_debut_et_fin(monkeypatch, meta, debut, fin):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    e = ph.etape("suites", {"mention": "x"}, Resultat(texte="", meta=meta), ph.Affichage())
    assert (e.texte, e.fin) == (ph.TEXTES[debut], fin)


def test_les_validees_restent_mot_pour_mot():
    """Les phrases de Matteo (16278) : un test qui rougit si l'une d'elles est retouchée par erreur."""
    assert ph.VALIDEES["redaction"] == "Je mets tout ça au clair pour toi"
    assert ph.VALIDEES["fin.vide"] == "Rien de ce côté-là, je regarde autrement"
    assert ph.VALIDEES["lire.autres"][1] == "J'en regarde {n} autres"
    assert len({*ph.VALIDEES, *ph.PAR_ANALOGIE, *ph.A_VALIDER}) == len(ph.TEXTES)


# ── 2. Rejeu des appels réels ──────────────────────────────────────────────────────────────────────────────────────
@cache
def _communes() -> dict[str, str]:
    if not BASE.exists():
        return {}
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    return {cle: nom for cle, nom in con.execute("SELECT cle, nom FROM commune")}


def _commune_de(nom: str) -> str | None:
    from src.collect.communes import cle_nom
    return _communes().get(cle_nom(str(nom)))


def _est_commune(nom: str) -> bool:
    return nom in set(_communes().values())


def _libres(args, cle=None):
    """Valeurs texte écrites librement par le modèle (hors clés à valeurs fermées)."""
    if isinstance(args, dict):
        for k, v in args.items():
            if k not in CLES_FERMEES:
                yield from _libres(v, k)
    elif isinstance(args, list):
        for v in args:
            yield from _libres(v, cle)
    elif isinstance(args, str) and len(args.strip()) >= 4:
        yield cle, args.strip()


def _defauts(liste: list[dict]) -> dict[str, list]:
    d = {"non_conforme": [], "fuite": [], "interdit": [], "erreur_affichee": [], "licence_prepa": []}
    aff, tour = ph.Affichage(), None
    for a in liste:
        if a["tour"] != tour:
            aff, tour = ph.Affichage(), a["tour"]
        res = Resultat(texte="", ids=list(a["ids"]), meta=a["meta"], erreur=a["erreur"])
        e = ph.etape(a["nom"], a["arguments"], res, aff, commune_de=_commune_de)
        if a["erreur"]:
            if e is not None:
                d["erreur_affichee"].append(a)
            continue
        if e is None:
            continue
        for t in (e.texte, e.fin):
            if not ph.conforme(t, _est_commune):
                d["non_conforme"].append((a["nom"], t))
            if INTERDITS.search(t):
                d["interdit"].append((a["nom"], t))
            for cle, v in _libres(a["arguments"]):
                if v.casefold() in t.casefold() and not (cle in ("commune", "communes") and _commune_de(v)):
                    d["fuite"].append((a["nom"], cle, v, t))
            if (a["meta"] or {}).get("prepa") and "licence" in t.casefold():
                d["licence_prepa"].append((a["nom"], t))
    return d


@pytest.fixture(scope="module")
def reels():
    liste = appels(RACINE)
    if not liste:
        pytest.skip("traces de results/ absentes")
    return liste


def test_rejeu_des_appels_reels(monkeypatch, reels):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    # Compte mesuré le 02/12 : un changement des traces de results/ doit se voir, pas se diluer.
    assert len(reels) == 728 and sum(1 for a in reels if a["erreur"]) > 0
    d = _defauts(reels)
    assert d == {k: [] for k in d}


def test_temoin_argument_du_modele_dans_la_phrase(monkeypatch, reels):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "phrase_avec_argument")
    d = _defauts(reels)
    assert d["non_conforme"] and d["fuite"]
