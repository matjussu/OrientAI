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


def avec_incoherent(t: dict, n: int = 237) -> dict:
    """Copie des tables où la ligne de places n est marquée incohérente : TÉMOIN SYNTHÉTIQUE du contrôle
    T-V3B-INCOHERENT, qui n'a aucun cas réel depuis le 18/11 (RUBIKA retirée, en-tête lu). Une preuve sur zéro élément
    ne prouve rien : le levier se joue sur ce témoin."""
    import copy
    t2 = copy.deepcopy(t)
    for x in t2["places"][n]:
        x["incoherent"] = "témoin synthétique"
    return t2


def formations_existantes() -> list[dict]:
    """Les fiches Parcoursup que la table relue rattache (et celle d'Orléans, pour le levier du lieu)."""
    ids = {}
    for cle, r in T["rattachements"].items():
        for f in r["fiches"].split():
            ids[f] = T["actions"][cle]["uai"]
    ids.setdefault("psup:32466", "0451493D")
    return [{"id": i, "espace": i.split(":")[0], "uai": u, "domaine": "eco_gestion"} for i, u in sorted(ids.items())]


def construire(monkeypatch, levier: str | None = None, t: dict | None = None):
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_C", levier)
    else:
        monkeypatch.delenv("ORIENTIA_SABOTAGE_C", raising=False)
    formations, lieux, valeurs = formations_existantes(), [], []
    e = E.EcolesV3b(formations, lieux, valeurs, t or T)
    e.construire()
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE valeur (id TEXT, champ TEXT, session TEXT, valeur_num NUMERIC, valeur_texte TEXT)")
    con.execute("CREATE TABLE noeud (noeud_id TEXT, type_noeud TEXT, libelle TEXT, type_formation TEXT, "
                "formation_id TEXT, cree_par_regle TEXT, attributs_json TEXT)")
    con.executemany("INSERT INTO noeud VALUES (?, ?, ?, ?, ?, ?, ?)", [tuple(n.values()) for n in e.concours_noeuds])
    con.executemany("INSERT INTO valeur VALUES (?, ?, ?, ?, ?)",
                    [(v["id"], v["champ"], v["session"], v["valeur_num"], v["valeur_texte"]) for v in valeurs])
    return e, con


def test_construction_passe_les_controles(monkeypatch):
    e, con = construire(monkeypatch)
    assert C.controler(con, T) == {}
    b = e.bilan()
    assert b["comptes"]["fiches_neuves"] == 154          # 144 entrées en cours d'études + 10 sans fiche
    assert b["comptes"]["lignes_ecrites"] == 170 + 154   # 170 lignes rattachées (225 fiches) + 154 neuves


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
    t = avec_incoherent(T) if levier == "incoherent_affiche" else T
    _, con = construire(monkeypatch, levier, t)
    out = C.controler(con, t)
    assert controle in out, (levier, out.keys())


def test_construction_a_blanc_rougit_la_presence(monkeypatch):
    e, con = construire(monkeypatch, "construction_a_blanc")
    out = C.controler(con, T)
    assert "T-V3B-PRESENCE" in out and e.bilan()["valeurs"] == 0


def test_garde_de_licence_fait_echouer_la_construction(monkeypatch):
    """Une source du lot hors LICENCES_EXPOSEES ne doit pas disparaître de l'affichage sans bruit : la construction
    échoue (levier `source_non_exposee`, qui déclare la source des places « non établie »)."""
    with pytest.raises(ValueError, match="T-V3B-LICENCE"):
        construire(monkeypatch, "source_non_exposee")


BASE_SERVIE = __import__("pathlib").Path.home() / "projets/_orientai-ref/train1-2026-11-17-d/base_etape_c.sqlite"


@pytest.mark.skipif(not BASE_SERVIE.exists(), reason="base servie absente : la règle du même UAI lit ses vrais domaines")
def test_domaines_des_fiches_neuves(monkeypatch):
    """Arbitrage de Jarvis (18/11) : 19 fiches rangées par la NSF RNCP ; Polytechnique à HEC, IFM créateur et ESMOD
    restent en non_precise. Les fiches Parcoursup portent leurs vrais domaines (base servie, immuable) : la règle du même
    UAI passe avant la NSF, comme dans la construction."""
    monkeypatch.delenv("ORIENTIA_SABOTAGE_C", raising=False)
    con = sqlite3.connect(f"file:{BASE_SERVIE}?immutable=1", uri=True)
    formations = [{"id": i, "espace": e_, "uai": u, "domaine": d}
                  for i, e_, u, d in con.execute("SELECT id, espace, uai, domaine FROM formation WHERE espace IN ('psup', 'psup_app')")]
    e = E.EcolesV3b(formations, [], [], T)
    e.construire()
    par_cle = {f["identifiant_source"]: f for f in e.formations if f["id"].startswith("univ:e")}
    assert par_cle["AF.107753|0694081L"]["domaine"] == "arts"                  # Brassart Lyon
    for cle in ("AF.43242|0783054W", "AF.74074|0754566F", "AF.79545|0754107G"):
        assert par_cle[cle]["domaine"] == "non_precise"
    assert e.bilan()["comptes"]["domaine_par_nsf"] == 19


def test_prix_de_la_premiere_annee(monkeypatch):
    """Revue des 20 fiches (18/11) : « 4 500 euros la 1re année, gratuit en apprentissage la 2e et 3e années » se dit tel
    quel, sans total ni moyenne ; le levier `prix_premiere_annee_moyenne` (la lecture d'avant) fait rougir T-V3B-PRIX."""
    e, con = construire(monkeypatch)
    v = {(i, c): (n, t) for i, c, _, n, t in con.execute("SELECT * FROM valeur")}
    esta = e.ids_par_cle["AF.133371|0900362E"][0]
    assert v[(esta, "ecole_prix")][0] == 4500 and "1re année" in v[(esta, "ecole_prix")][1]
    assert (esta, "ecole_prix_total") not in v
    _, con = construire(monkeypatch, "prix_premiere_annee_moyenne")
    assert "T-V3B-PRIX" in C.controler(con, T)


def test_incoherent_temoin_sans_nombre(monkeypatch):
    """Sur le témoin synthétique, la fiche n'a aucun nombre de la ligne et le contrôle est vert."""
    t = avec_incoherent(T)
    e, con = construire(monkeypatch, None, t)
    assert "T-V3B-INCOHERENT" not in C.controler(con, t)
    txt = [x for (x,) in con.execute("SELECT valeur_texte FROM valeur WHERE champ = 'ecole_places_2026'")]
    assert any('"incoherent": true' in x for x in txt)
