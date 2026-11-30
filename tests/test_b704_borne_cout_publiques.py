"""B704 (ordre 2026-11-30-0820) : la borne de coût de `chercher_formations` rend compte de toutes les formations de
l'ensemble : renseignées, privées sans coût, publiques sans coût, écoles sans prix annuel. Mesure d'origine (24/11, base
6c6761484548) : BTS SIO, 409 formations, la phrase disait 130 et 244, taisait 35 publiques. Base de travail par
`V3B_BASE_TRAVAIL` ; sauté sans elle. Levier `publiques_muettes` : la phrase d'avant, le compte ne tombe plus juste."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

import pytest

BASE = os.environ.get("V3B_BASE_TRAVAIL")
avec_base = pytest.mark.skipif(not BASE or not Path(BASE).is_file(), reason="V3B_BASE_TRAVAIL absente (aucune construction)")

CAS = {"bts_sio": {"types": ["bts"], "filieres": ["Services informatiques aux organisations"]},
       "licences_lyon": {"types": ["licence"], "communes": ["Lyon"]},
       "but_idf": {"types": ["but"], "regions": ["Île-de-France"]}}
# Recherche qui porte aussi des écoles sans prix annuel (banc Q08 du 24/11) : aucune fiche comptée deux fois.
AVEC_ECOLES = {"limite": 20, "types": ["dn_made", "dna", "ecole_art"]}


@pytest.fixture(scope="module")
def outils():
    from src.eval.couverture.acces import outils_servis
    return outils_servis(BASE)


def comptes(o, args) -> tuple[int, dict]:
    from src.v2.pipeline import EtatConversation
    t = o.executer("chercher_formations", json.dumps(args, ensure_ascii=False), EtatConversation()).texte
    total = int(re.search(r"Sur les (\d+) formations de cette recherche", t).group(1))
    # La parenthèse du compte en contient une autre (« (fourchette du cursus ou non publié) ») : elle se ferme avant le
    # morceau suivant ou la fin de la phrase.
    seg = re.search(r"coût annuel .*?\((\d+) renseignées(.*?)\)(?= ; |\. Une fourchette)", t)
    assert seg, "pas de borne de coût"
    c = {"renseignees": int(seg.group(1))}
    for cle, motif in (("ecoles", r"(\d+) écoles? sans prix annuel"), ("privees", r"(\d+) formations? privées? sans coût"),
                       ("publiques", r"(\d+) formations? publiques? sans coût")):
        m = re.search(motif, seg.group(2))
        c[cle] = int(m.group(1)) if m else 0
    return total, c


@avec_base
@pytest.mark.parametrize("nom", sorted(CAS))
def test_le_compte_de_la_borne_tombe_juste(outils, monkeypatch, nom):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    total, c = comptes(outils, CAS[nom])
    assert c["publiques"] > 0 and sum(c.values()) == total, (total, c)
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "publiques_muettes")
    total_l, c_l = comptes(outils, CAS[nom])
    assert c_l["publiques"] == 0 and sum(c_l.values()) < total_l


@avec_base
def test_bts_sio_les_chiffres_de_la_mesure(outils, monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    assert comptes(outils, CAS["bts_sio"]) == (409, {"renseignees": 130, "ecoles": 0, "privees": 244, "publiques": 35})


@avec_base
def test_une_ecole_sans_prix_n_est_pas_comptee_deux_fois(outils, monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    total, c = comptes(outils, AVEC_ECOLES)
    assert c["ecoles"] > 0 and c["privees"] > 0 and c["publiques"] > 0
    assert sum(c.values()) == total, (total, c)
    # Levier : le compte des privées d'avant, qui reprenait les écoles déjà dites (30/11 : 428 pour 423).
    monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", "ecoles_comptees_deux_fois")
    total_l, c_l = comptes(outils, AVEC_ECOLES)
    assert sum(c_l.values()) == total_l + c["ecoles"]
