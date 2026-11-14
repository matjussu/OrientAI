"""Lot M0 de la mémoire de l'élève (CONTRAT v1.4 ; PLAN-MOTEUR v1.1, section 10) : schéma `memoire`, validation par bloc,
motifs, part jamais coupée, interrupteur, journal des anomalies. Rejoue `docs/memoire/CONTRAT-memoire-vecteurs.json`.

Aucun test ici ne charge la base ni n'appelle un modèle."""
from __future__ import annotations

import hashlib
import json
import logging
import typing
from pathlib import Path

import pytest

from src.api import memoire
from src.v2 import profil as pm

RACINE = Path(__file__).resolve().parents[2]
V = json.loads((RACINE / "docs/memoire/CONTRAT-memoire-vecteurs.json").read_text(encoding="utf-8"))
FORME = {v["id"]: v for v in V["forme"]}


def _env(monkeypatch, env: dict) -> None:
    for nom in ("ORIENTIA_MEMOIRE", "ORIENTIA_RELECTURE", "ORIENTIA_SABOTAGE_MEMOIRE"):
        monkeypatch.delenv(nom, raising=False)
    for nom, val in env.items():
        monkeypatch.setenv(nom, val)


def _jouer(v: dict, monkeypatch):
    _env(monkeypatch, v["entree"]["env"])
    e = v["entree"]
    return memoire.lire(e["memoire"], classe=e["classe"], avec_billet=e["avec_billet"])


def _comparable(lecture) -> dict | None:
    if lecture is None:
        return None
    return {"lue": lecture.lue, "allumee": lecture.allumee,
            "blocs_ecartes": sorted(lecture.blocs_ecartes, key=lambda e: (e["bloc"], e["motif"])), "blocs_lus": lecture.blocs_lus}


# --- Fraîcheur du fichier de vecteurs ------------------------------------------------------------------------------

def test_vecteurs_a_jour_du_profil():
    """Un profil.py changé sans regénérer les vecteurs : rouge (le site rejouerait des bornes périmées)."""
    assert V["sources"]["profil_py"] == hashlib.sha256((RACINE / "src/v2/profil.py").read_bytes()).hexdigest()[:12]


def test_vecteurs_contrat_v15():
    assert V["contrat"] == "v1.5"


# --- 8.1 Forme -----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("vid", sorted(FORME))
def test_vecteur_forme(vid, monkeypatch):
    v = FORME[vid]
    lecture = _jouer(v, monkeypatch)
    a = v["attendu"]
    if not a["done_memoire"]:
        assert lecture is None
        return
    attendu = {k: a[k] for k in ("lue", "allumee", "blocs_ecartes", "blocs_lus")}
    assert _comparable(lecture) == attendu
    if "liste_lue" in a:
        assert lecture.liste == a["liste_lue"]
    if "envoi" in a:
        assert lecture.envoi_permis is a["envoi"]


def test_tailles_aux_bornes():
    assert FORME["M-F2"]["taille"] == memoire.BORNE == 6000
    assert FORME["M-F3"]["taille"] == 6001
    # M-F10 : la part jamais coupée, mesurée à 5 982 caractères dans le contrat (3.3) ; une forme qui grandit rougit ici.
    assert FORME["M-F10"]["taille"] == FORME["M-F10"]["mesure_contrat"] == 5982
    assert memoire.taille(FORME["M-F10"]["entree"]["memoire"]) == 5982


def test_m_f10_lue_entiere(monkeypatch):
    lecture = _jouer(FORME["M-F10"], monkeypatch)
    assert lecture.blocs_ecartes == [] and lecture.reprise is not None and len(lecture.reprise["profil"]["formations_citees"]) == 27
    assert len(lecture.reprise["propositions"]) == 3 and lecture.reponses is not None and lecture.liste_pleine is True


def test_m_f7_journal_sans_compte(monkeypatch, caplog):
    with caplog.at_level(logging.INFO, logger="src.api.memoire"):
        _jouer(FORME["M-F7"], monkeypatch)
    assert any("memoire_sans_compte" in r.getMessage() for r in caplog.records)


def test_journal_des_blocs_ecartes_sans_contenu(monkeypatch, caplog):
    """Un bloc écarté se journalise par son nom et son motif, jamais par sa valeur (pas de donnée d'élève au journal)."""
    with caplog.at_level(logging.WARNING, logger="src.api.memoire"):
        _jouer(FORME["M-F6"], monkeypatch)
    messages = " ".join(r.getMessage() for r in caplog.records)
    assert "profil.specialites" in messages and "latin" not in messages and "Lyon" not in messages


# --- Robustesse : jamais de 422 pour la mémoire seule (3.3) --------------------------------------------------------

@pytest.mark.parametrize("brut", ["une chaîne", 12, [1, 2], {"v": 2}, {"v": 1, "reprise": "x"}, {"v": 1, "allumee": True, "profil": []},
                                  {"v": 1, "allumee": True, "compte": {"classe": "CE2", "classe_le": "2026-09-03"}},
                                  {"v": 1, "reponses": {"tour_id": "court", "items": []}}])
def test_memoire_invalide_ne_bloque_jamais(brut, monkeypatch):
    _env(monkeypatch, {"ORIENTIA_MEMOIRE": "on", "ORIENTIA_RELECTURE": "comptage"})
    lecture = memoire.lire(brut, classe="gratuit", avec_billet=True)
    assert lecture is not None and lecture.blocs_ecartes


def test_requete_accepte_toute_memoire():
    from src.api.schemas import V2Request
    for brut in ("chaîne", 3, None, [1], {"v": 1}):
        r = V2Request(question="Quelles licences ?", conversation_id="conv-12345678", memoire=brut)
        assert r.memoire == brut


def test_requete_sans_memoire():
    from src.api.schemas import V2Request
    assert V2Request(question="Quelles licences ?", conversation_id="conv-12345678").memoire is None


# --- Interrupteur (PLAN-MOTEUR 7 ; CONTRAT 3.2) --------------------------------------------------------------------

@pytest.mark.parametrize("env, attendu", [
    ({}, {"etat": "off", "effectif": False, "anomalie": None}),
    ({"ORIENTIA_MEMOIRE": "off"}, {"etat": "off", "effectif": False, "anomalie": None}),
    ({"ORIENTIA_MEMOIRE": "on", "ORIENTIA_RELECTURE": "comptage"}, {"etat": "on", "effectif": True, "anomalie": None}),
    ({"ORIENTIA_MEMOIRE": "on", "ORIENTIA_RELECTURE": "copie"}, {"etat": "on", "effectif": True, "anomalie": None}),
])
def test_etat_memoire(env, attendu, monkeypatch):
    _env(monkeypatch, env)
    assert memoire.etat_memoire() == attendu


def test_etat_memoire_inconnu(monkeypatch):
    _env(monkeypatch, {"ORIENTIA_MEMOIRE": "oui"})
    e = memoire.etat_memoire()
    assert e["etat"] == "off" and not e["effectif"] and "ORIENTIA_MEMOIRE='oui'" in e["anomalie"]


@pytest.mark.parametrize("relecture", [None, "off", "inconnue"])
def test_memoire_exige_le_comptage(relecture, monkeypatch):
    _env(monkeypatch, {"ORIENTIA_MEMOIRE": "on", **({"ORIENTIA_RELECTURE": relecture} if relecture else {})})
    e = memoire.etat_memoire()
    assert e["etat"] == "on" and e["effectif"] is False and "comptage" in e["anomalie"]


# --- 4.4 Correspondance du compte (M-P4) ---------------------------------------------------------------------------

@pytest.mark.parametrize("ligne", V["correspondance"]["classes"], ids=lambda l: l["classe"])
def test_correspondance_classe(ligne):
    attendu = {k: v for k, v in (("niveau_actuel", ligne["niveau_actuel"]), ("statut", ligne["statut"])) if v is not None}
    assert memoire.depuis_compte({"classe": ligne["classe"]}) == attendu


@pytest.mark.parametrize("ligne", V["correspondance"]["voies"], ids=lambda l: l["voie"])
def test_correspondance_voie(ligne):
    d = memoire.depuis_compte({"classe": "Autre", "voie": ligne["voie"]})
    assert d == ({"voie_bac": ligne["voie_bac"]} if ligne["voie_bac"] else {})


def test_le_code_couvre_exactement_les_listes_du_site():
    """Le moteur accepte exactement les classes et voies de listes.ts (relevées par le générateur) : une valeur que le
    site ajoute sans regénérer rougit chez lui (M-P4), une valeur que le moteur garde en trop rougit ici."""
    assert set(memoire.CLASSES_COMPTE) == {l["classe"] for l in V["correspondance"]["classes"]}
    assert set(memoire.VOIES_COMPTE) == {l["voie"] for l in V["correspondance"]["voies"]}


# --- 8.6 Libellés ----------------------------------------------------------------------------------------------------

def test_libelles_couvrent_tous_les_codes():
    for champ, lit in (("statut", pm.Statut), ("niveau_actuel", pm.NiveauE5), ("voie_bac", pm.VoieBac), ("specialites", pm.Specialite)):
        assert set(V["libelles"][champ]) == set(typing.get_args(lit)), champ
    assert V["libelles"] == json.loads(json.dumps(_libelles_du_code()))


def _libelles_du_code() -> dict:
    sortie = {c: dict(d) for c, d in memoire.LIBELLES.items() if c != "pret_a_partir"}
    sortie["pret_a_partir"] = {"true": memoire.LIBELLES["pret_a_partir"][True], "false": memoire.LIBELLES["pret_a_partir"][False]}
    return sortie


def test_libelles_sans_tiret_long_ni_tutoiement():
    textes = [t for d in memoire.LIBELLES.values() for t in d.values()]
    assert not any(ch in t for t in textes for ch in "—–")
    assert not any(mot in t.lower().split() for t in textes for mot in ("tu", "ton", "ta", "tes", "vous", "votre", "vos"))


# --- Falsification (règle 9) -----------------------------------------------------------------------------------------

def test_levier_sans_compte_lu_rougit_m_f7(monkeypatch):
    """`sans_compte_lu` (PLAN-MOTEUR 7) lit la mémoire d'un visiteur : M-F7 doit alors échouer."""
    v = FORME["M-F7"]
    _env(monkeypatch, {**v["entree"]["env"], "ORIENTIA_SABOTAGE_MEMOIRE": "sans_compte_lu"})
    lecture = memoire.lire(v["entree"]["memoire"], classe="sans_compte", avec_billet=True)
    assert _comparable(lecture) != {k: v["attendu"][k] for k in ("lue", "allumee", "blocs_ecartes", "blocs_lus")}


def test_levier_borne_ignoree_rougit_m_f3(monkeypatch):
    """`borne_ignoree` (ajouté au lot M0) : la mémoire de 6 001 caractères est lue, M-F3 doit alors échouer."""
    v = FORME["M-F3"]
    _env(monkeypatch, {**v["entree"]["env"], "ORIENTIA_SABOTAGE_MEMOIRE": "borne_ignoree"})
    lecture = memoire.lire(v["entree"]["memoire"], classe="gratuit", avec_billet=True)
    assert lecture.lue is True


def test_levier_inconnu_ignore(monkeypatch):
    _env(monkeypatch, {"ORIENTIA_MEMOIRE": "on", "ORIENTIA_RELECTURE": "comptage", "ORIENTIA_SABOTAGE_MEMOIRE": "nimporte"})
    assert memoire._sabotage() is None
