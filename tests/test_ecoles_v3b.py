"""V3b couche 1, C2 hors branchement : `src/collect/ecoles_v3b.py` construit la couche 1 sur les tables gelées, et ses
leviers `ORIENTIA_SABOTAGE_C` cassent la propriété DANS la construction (règle 9) : le contrôle de
`controles_v3b.LEVIERS` correspondant doit rougir. Base minimale en mémoire (aucune base servie lue) : les fiches
Parcoursup rattachées existent, comme dans la vraie construction ; la couche 1 y est ajoutée, puis contrôlée.
"""
from __future__ import annotations

import json
import sqlite3

import pytest

from src.collect import controles_v3b as C
from src.collect import ecoles_v3b as E

T = C.tables()


def formations_existantes() -> list[dict]:
    """Les fiches Parcoursup que la table relue rattache (et celle d'Orléans, pour le levier du lieu)."""
    ids = {}
    for cle, r in T["rattachements"].items():
        for f in r["fiches"].split():
            ids[f] = T["actions"][cle]["uai"]
    ids.setdefault("psup:32466", "0451493D")
    return [{"id": i, "espace": i.split(":")[0], "uai": u, "domaine": "eco_gestion"} for i, u in sorted(ids.items())]


def construire(monkeypatch, levier: str | None = None):
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_C", levier)
    else:
        monkeypatch.delenv("ORIENTIA_SABOTAGE_C", raising=False)
    formations, lieux, valeurs = formations_existantes(), [], []
    e = E.EcolesV3b(formations, lieux, valeurs, T)
    e.construire()
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE valeur (id TEXT, champ TEXT, session TEXT, valeur_num NUMERIC, valeur_texte TEXT)")
    con.executemany("INSERT INTO valeur VALUES (?, ?, ?, ?, ?)",
                    [(v["id"], v["champ"], v["session"], v["valeur_num"], v["valeur_texte"]) for v in valeurs])
    return e, con


def test_construction_passe_les_controles(monkeypatch):
    e, con = construire(monkeypatch)
    assert C.controler(con, T) == {}
    b = e.bilan()
    assert b["comptes"]["fiches_neuves"] == 154          # 144 entrées en cours d'études + 10 sans fiche
    assert b["comptes"]["lignes_ecrites"] == 170 + 154   # 170 lignes rattachées (232 fiches) + 154 neuves


def test_chiffres_des_cas_de_la_conception(monkeypatch):
    e, con = construire(monkeypatch)
    v = {(i, c): (n, t) for i, c, _, n, t in con.execute("SELECT * FROM valeur")}
    # Cas 1, bachelor de l'ESSEC (psup:26156) : prix moyen, grade de licence, places Sésame, emploi tous campus.
    assert v[("psup:26156", "ecole_prix")][0] == 18000
    assert "même valeur qu'une licence" in v[("psup:26156", "ecole_valeur_diplome")][1]
    assert any(p["nombre"] == 620 and p["libelle"] == "SESAME"
               for p in json.loads(v[("psup:26156", "ecole_places_2026")][1]))
    d = json.loads(v[("psup:26156", "ecole_devenir_12m")][1])
    assert (round(d["part_emploi_sal_fr"]), round(d["part_poursuite"]), d["diplomes"]) == (8, 64, 596)
    assert d["mention"] == C.MENTION_TOUS_CAMPUS
    # Cas 2, programme grande école de l'ESSEC (fiche neuve, entrée après prépa) : emploi par la table des 144.
    pge = e.ids_par_cle["AF.29836|0951266K"][0]
    d = json.loads(v[(pge, "ecole_devenir_12m")][1])
    assert (d["diplomes"], round(d["part_emploi_sal_fr"]), round(d["part_poursuite"]), round(d["part_autre"])) == \
        (867, 56, 6, 38)
    assert d["salaire_median_12"] == {"valeur": 3450.0, "promo": "2022"} and d["mention"] == C.MENTION_TOUS_CAMPUS
    # Cas 4, EST Troyes : visé sans grade (D3), prix 8 300 (le « par an » partiel n'est pas pris).
    assert v[("psup:29429", "ecole_prix")][0] == 8300
    assert "validation de ses études" in v[("psup:29429", "ecole_valeur_diplome")][1]
    # Cas 5, Sports Management School : fiche neuve, délivrée par l'EDC, ni places de l'EDC (D5) ni emploi (D6).
    sms = e.ids_par_cle["AF.57525|0756500H"][0]
    assert "EDC Paris Business School" in v[(sms, "ecole_delivre_par")][1]
    assert (sms, "ecole_places_2026") not in v and (sms, "ecole_devenir_12m") not in v


LEVIERS_BASE = sorted(v for k, v in C.LEVIERS.items() if k in C.CONTROLES)


@pytest.mark.parametrize("levier", LEVIERS_BASE)
def test_chaque_levier_de_construction_rougit_son_controle(monkeypatch, levier):
    controle = next(k for k, v in C.LEVIERS.items() if v == levier)
    _, con = construire(monkeypatch, levier)
    out = C.controler(con, T)
    assert controle in out, (levier, out.keys())


def test_construction_a_blanc_rougit_la_presence(monkeypatch):
    e, con = construire(monkeypatch, "construction_a_blanc")
    out = C.controler(con, T)
    assert "T-V3B-PRESENCE" in out and e.bilan()["valeurs"] == 0
