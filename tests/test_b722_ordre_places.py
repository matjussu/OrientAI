"""B722 (ordre 2026-11-29-1625, GO de Matteo 16077) : sans `tri` ni `pres_de`, la liste de `chercher_formations` sort
des formations aux places les plus nombreuses (session de l'appel, 2025 par défaut) aux plus petites, puis par id ; les
fiches sans chiffre de places publié à la fin ; l'en-tête le dit. Conception et mesures :
docs/couverture/b722/CONCEPTION.md (rejeu gratuit du 29/11 sur la base servie 6c6761484548 : fiche attendue visible dans
18 cas sur 18 contre 10 avec l'ordre des ids).

Levier ORIENTIA_SABOTAGE_V2=ordre_par_id : l'ordre d'avant (id, comparé en chaîne) et l'en-tête d'avant. Les tests sur la
base rougissent sous lui : c'est l'état de main (B732 : la licence au rang 23 pour une limite de 20 ; V3B-Q08 : Strate et
Camondo aux rangs 277 et suivants, mesures/1_rangs_actuels.txt).
"""
from __future__ import annotations

import os
import sqlite3
from pathlib import Path

import pytest

from src.base_c import outils as bc
from src.collect import graphe_debouches

RACINE = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("METIERS_BASE", RACINE / "data/processed/base_etape_c.sqlite"))
NOUVELLE = "formation absente des données Parcoursup 2025 : nouvelle au catalogue 2026, les chiffres de 2025 n'existent pas"


@pytest.fixture
def levier(monkeypatch):
    return lambda nom: monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", nom)


@pytest.fixture(autouse=True)
def sans_levier(monkeypatch):
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)


# ── Mini-base (sans données, tourne en CI) ─────────────────────────────────────────────────
# (id, places 2025 ou None, raison si None). « psup:10 » et « psup:3 » ex aequo : départagés par l'id en chaîne.
FICHES = [("psup:1", 10, None), ("psup:2", None, NOUVELLE), ("psup:3", 50, None), ("psup:10", 50, None),
          ("psup:4", None, "chiffres non publiés par Parcoursup pour cette formation")]


@pytest.fixture()
def base(tmp_path):
    p = tmp_path / "mini.sqlite"
    con = sqlite3.connect(p)
    graphe_debouches.base_vide(con)
    con.execute("INSERT INTO source VALUES ('s', 'source test', 'https://exemple.test', 'LO', '2026-09-23', NULL, NULL, "
                "'etat', 'ouverte', 1, 'test')")
    for champ in ("taux_acces", "places"):
        con.execute("INSERT INTO champ VALUES (?, 'psup', '', 'psup=2025', '', '%', 'nombre', 'formation', '', '', ?, "
                    "'', '', 'psup=1', '')", (champ, champ))
    con.execute("INSERT INTO commune VALUES ('99001', 'Référence', 'REFERENCE', '99', 'Région', 48.0, 2.0)")
    for k, (fid, places, raison) in enumerate(FICHES):
        con.execute("INSERT INTO formation (id, espace, identifiant_source, intitule, type, filiere, apprentissage, "
                    "domaine, derniere_session) VALUES (?, 'psup', ?, ?, 'licence', 'Lettres', 0, 'test', '2025')",
                    (fid, fid.split(":")[1], f"Formation {fid}"))
        con.execute("INSERT INTO lieu (id, rang, commune, code_insee, code_departement, region, lat, lon, precision_geo, "
                    "source_id) VALUES (?, 1, 'X', '99001', '99', 'Région', ?, 2.0, 'formation', 's')", (fid, 48.0 + k / 10))
        if places is None:
            con.execute("INSERT INTO valeur (id, champ, session, statut, raison, source_id, portee) VALUES "
                        "(?, 'places', '2025', 'non_disponible', ?, 's', 'formation')", (fid, raison))
        else:
            con.execute("INSERT INTO valeur (id, champ, session, valeur_num, statut, source_id, portee) VALUES "
                        "(?, 'places', '2025', ?, 'disponible', 's', 'formation')", (fid, places))
    con.commit()
    con.close()
    b = bc.Base.ouvrir(p)
    yield b
    b.fermer()


def _ids(res):
    return [r["id"] for r in res["resultats"]]


def test_places_decroissantes_puis_id_sans_chiffre_a_la_fin(base):
    res = bc.chercher_formations(base)
    assert _ids(res) == ["psup:10", "psup:3", "psup:1", "psup:2", "psup:4"]
    assert res["ordre"] == {"champ": "places", "session": "2025", "sans_chiffre": 2, "nouvelles_2026": 1}


def test_la_coupure_suit_l_ordre_et_le_compte_porte_sur_tout_l_ensemble(base):
    res = bc.chercher_formations(base, limite=2)
    assert _ids(res) == ["psup:10", "psup:3"] and res["tronque"]
    assert res["ordre"]["sans_chiffre"] == 2


def test_les_filtres_appliques_ne_changent_pas(base):
    assert "ordre" not in bc.chercher_formations(base)["filtres_appliques"]


def test_tri_et_pres_de_gardent_la_main(base):
    res = bc.chercher_formations(base, tri={"champ": "places", "sens": "asc"})
    assert _ids(res)[:2] == ["psup:1", "psup:10"] and "ordre" not in res
    res = bc.chercher_formations(base, pres_de={"code_insee": "99001", "rayon_km": 100})
    assert _ids(res) == [f for f, _, _ in FICHES] and "ordre" not in res      # du plus proche au plus loin


def test_levier_ordre_par_id_rend_l_ordre_d_avant(base, levier):
    levier("ordre_par_id")
    res = bc.chercher_formations(base)
    assert _ids(res) == ["psup:1", "psup:10", "psup:2", "psup:3", "psup:4"] and "ordre" not in res


def test_cles_ordre_les_memes_que_la_base(base):
    """La clé que la couche v2 applique à ses fusions (recherche par intitulé, B72) est celle de la base."""
    ids = [f for f, _, _ in FICHES]
    cles, resume = bc.ordre_places(base, ids, "2025")
    assert sorted(ids, key=cles.__getitem__) == _ids(bc.chercher_formations(base))
    assert resume == bc.chercher_formations(base)["ordre"]


def test_levier_enregistre():
    from src.v2 import outils as o
    assert "ordre_par_id" in o.SABOTAGES


# ── Sur la base servie (sautés sans elle) ──────────────────────────────────────────────────
sur_base = pytest.mark.skipif(not BASE.exists(), reason="base C absente (hors git)")
B732 = {"types": ["licence"], "intitule_contient": "LLCER anglais", "communes": ["Paris"], "limite": 20}
Q08 = {"limite": 20, "types": ["dn_made", "dna", "ecole_art"]}       # appel réel du banc V3B, 2026-11-2x


@pytest.fixture(scope="module")
def servis():
    from src.eval.couverture.acces import outils_servis
    os.environ.pop("ORIENTIA_SABOTAGE_V2", None)
    x = outils_servis(str(BASE))
    x.activer_memoire()
    x.activer_licence_pro()          # activation de la v2w servie (src/api/v2.py)
    return x


def _chercher(x, a):
    r = x.executer("chercher_formations", a)
    assert r.erreur is None, r.erreur
    return r


def _etablissements(x, ids):
    return [x.base.con.execute("SELECT etablissement FROM formation WHERE id = ?", (i,)).fetchone()[0] or "" for i in ids]


def _places(x, ids):
    cles, _ = bc.ordre_places(x.base, ids, "2025")
    return [None if cles[i][0] else -cles[i][1] for i in ids]


@sur_base
def test_b732_la_licence_d_anglais_est_dans_la_liste(servis, levier):
    assert "psup:9272" in _chercher(servis, B732).ids[:B732["limite"]]
    levier("ordre_par_id")
    assert "psup:9272" not in _chercher(servis, B732).ids[:B732["limite"]]   # rang 23 sur l'ordre des ids


@sur_base
def test_q08_strate_ou_camondo_dans_la_liste(servis, levier):
    def vues(r):
        # La liste seule : `r.ids` porte aussi les blocs d'école ajoutés après elle (part réservée de B589, où Camondo
        # figure déjà sous l'ordre d'avant). Même instrument qu'au temps 1 (mesures/mesurer.py, « montres »).
        return [e for e in _etablissements(servis, r.ids[:Q08["limite"]]) if "strate" in e.lower() or "camondo" in e.lower()]
    assert vues(_chercher(servis, Q08))
    levier("ordre_par_id")
    assert not vues(_chercher(servis, Q08))


@sur_base
@pytest.mark.parametrize("args", [B732, Q08, {"intitule_contient": "orthophonie", "limite": 20}])
def test_la_liste_montree_suit_les_places(servis, args):
    """Trois chemins : recherche par intitulé (B732), base directe (Q08), enrichissement B72 (orthophonie : les
    correspondances littérales d'abord, chaque bloc par places)."""
    r = _chercher(servis, args)
    ids = r.ids[:args["limite"]]
    vals = _places(servis, ids)
    connues = [v for v in vals if v is not None]
    assert len(connues) >= 5, vals                                   # une preuve sur zéro élément ne prouve rien
    if args.get("intitule_contient") == "orthophonie":
        return                                                       # deux blocs : vérifié par le test suivant
    assert connues == sorted(connues, reverse=True) and vals == connues + [None] * (len(vals) - len(connues))


@sur_base
def test_enrichissement_litteral_d_abord_puis_places_dans_chaque_bloc(servis):
    """Relevé du 29/11 (base servie) : 24 fiches, 1 littérale (psup:4591, licence « Etude et pratique du français ») puis
    23 certificats d'orthophoniste trouvés par leurs mots de discipline (« Orthophoniste » ne commence pas par
    « orthophonie »)."""
    from src.v2.outils import termes
    r = _chercher(servis, {"intitule_contient": "orthophonie", "limite": 50})
    ids = r.ids[:r.meta["nb_resultats"]]
    lit = [i for i in ids if servis._garde_intitule(i, termes("orthophonie"))]   # le prédicat littéral du code
    assert lit and ids[:len(lit)] == lit
    enrichies = [x for x in _places(servis, ids[len(lit):]) if x is not None]
    assert len(enrichies) >= 5 and enrichies == sorted(enrichies, reverse=True)


@sur_base
def test_l_en_tete_dit_l_ordre_et_invite_a_affiner(servis, levier):
    t = _chercher(servis, Q08).texte
    ligne = next(x for x in t.splitlines() if x.startswith("Ordre de la liste"))
    assert "places" in ligne and "pas un classement" in ligne and "affiner avec l'élève" in ligne
    assert "sans chiffre de places" in ligne
    assert "Ordre de la liste" not in _chercher(servis, {**Q08, "tri": {"champ": "taux_acces", "sens": "desc"}}).texte
    levier("ordre_par_id")
    assert "Ordre de la liste" not in _chercher(servis, Q08).texte


@sur_base
def test_masters_inchanges_ordre_des_ids(servis):
    """B740 : chercher_masters garde son ordre par défaut dans ce lot."""
    res = bc.chercher_masters(servis.base, mention_contient="informatique", limite=50)
    assert len(res["resultats"]) == 50 and _ids(res) == sorted(_ids(res)) and "ordre" not in res
