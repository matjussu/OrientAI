"""Lot Dauphine : construction côté données (src/collect/sites_universite.py), hors ligne et sans base.

Le graphe de départ est un graphe minimal (fiches présentes, postes de domaine, métiers relus) : le module ne lit que les
fichiers versionnés de docs/universites/dauphine/ et l'extrait InserSup figé ici. Les contrôles bloquants se jouent sur
une base miniature au VRAI schéma et aux VRAIES vues (graphe_debouches.base_vide), chacun sous son levier.
"""

from __future__ import annotations

import csv
import json
import re
import sqlite3
from pathlib import Path

import pytest

from src.collect import graphe_debouches, sites_universite as su
from src.collect.base_etape_c import RACINE, TABLE_INCLUSION, lire_csv
from src.collect.inclusion import Inclusion

ICI = Path(__file__).parent
DOSSIER = su.DOSSIER
FORMAT_ID = re.compile(r"^(psup|psup_app|mm|univ):[A-Za-z0-9]{1,24}$")   # src/api/fiches.py, élargi à univ


def _insersup() -> list[dict]:
    lignes = (ICI / "insersup_dauphine_extrait.csv").read_text(encoding="utf-8").splitlines()
    return list(csv.DictReader([l for l in lignes if not l.startswith("#")], delimiter=";"))


def _depart():
    """Graphe et fiches de départ : les fiches présentes au rattachement, chacune rangée à un poste fictif, et les
    postes SISE de l'extrait InserSup. Aucun métier : le module n'en lit ni n'en écrit (conception A)."""
    g = graphe_debouches.Graphe()
    formations = []
    inv = json.loads((DOSSIER / "inventaire_dauphine.json").read_text(encoding="utf-8"))["formations"]
    for f in inv:
        if f["statut_base"] != "presente":
            continue
        for i in f["identifiants"]["base"]:
            if i in g.noeud:
                continue
            formations.append({"id": i, "domaine": "droit" if "Droit" in f["intitule"] else "informatique"})
            g.ajouter_noeud(i, "formation", f["intitule"], "formation_de_la_base", formation_id=i)
            g.ajouter_noeud(f"dom:test:{i}", "domaine", "poste", "test")
            g.ajouter_lien(i, f"dom:test:{i}", "test", "t", nature="rangee_dans", ordre=1)
            g.lien[(i, f"dom:test:{i}", "rangee_dans")]["role"] = "principal"
    for r in _insersup():
        g.ajouter_noeud(f"dom:sise:sect:{r['sectdis']}", "domaine", r["sectdis_lib"], "test")
    return g, formations


def _construire(monkeypatch, levier: str | None = None):
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_DAUPHINE", levier)
    else:
        monkeypatch.delenv("ORIENTIA_SABOTAGE_DAUPHINE", raising=False)
    g, formations = _depart()
    lieux, valeurs = [], []
    affichage = {(r["niveau"], r["code"]): r["affichage"]
                 for r in lire_csv(RACINE / "data/reference/domaines/affiche_comme.csv") if r["nomenclature"] == "sise"}
    s = su.SiteUniversite(g, formations, lieux, valeurs, {"75056": {"centre": {"coordinates": [2.347, 48.8589]}}},
                          _insersup(), affichage, Inclusion.charger(TABLE_INCLUSION))
    s.construire()
    return s, g, formations, lieux, valeurs


@pytest.fixture(scope="module")
def honnete():
    mp = pytest.MonkeyPatch()
    try:
        yield _construire(mp)
    finally:
        mp.undo()


def test_fiches_neuves_130_toutes_avec_cle_hors_perimetres_nationaux(honnete):
    """Conceptions B et C (Jarvis, 30/10) : domaine propre, AUCUN rangement national, et la clé vise un nœud de
    diplôme (jamais une formation)."""
    s, g, formations, lieux, _ = honnete
    neuves = [f for f in formations if f.get("espace") == "univ"]
    assert len(neuves) == 130
    assert s.comptes["fiches_neuves:insersup"] == 117 and s.comptes["fiches_neuves:m1_de_la_mention"] == 13
    assert "domaine_de_la_cle:non_calcule" not in s.comptes
    for f in neuves:
        assert FORMAT_ID.match(f["id"]), f["id"]
        assert f["domaine"] == su.DOMAINE and f["domaine_regle"].startswith("SITE:")
        assert f["lien_officiel"].startswith("https://dauphine.psl.eu/")
        cles = [i for i in g.identifiant.values() if i["noeud_id"] == f["id"] and i["systeme"] in su.CLES]
        assert cles and all(i["source_id"].startswith("site:") for i in cles), f["id"]
        assert not [l for l in g.lien.values() if l["de"] == f["id"] and l["nature"] == "releve_de"], f["id"]
        rangements = [l for l in g.lien.values() if l["de"] == f["id"] and l["nature"] == "rangee_dans"]
        assert [(l["vers"], l["role"], l["statut"]) for l in rangements] == [(su.POSTE_SITE, "principal", "exact_code")]
    # Aucun nœud de diplôme pour le site (T-COHERENCE : type réservé au rattachement InserSup).
    assert not [n for n in g.noeud.values() if n["cree_par_regle"] == su.REGLE
                and n["type_noeud"] == "diplome_etablissement"]
    assert g.lien[(su.POSTE_SITE, su.AFF_SITE, "affiche_comme")]["statut"] == "propose"
    assert json.loads(g.noeud[su.AFF_SITE]["attributs_json"])["statut"] == "a_relire"
    assert {l["id"] for l in lieux} == {f["id"] for f in neuves}
    assert sum(l["commune"] == "Tunis" and l["lat"] is None for l in lieux) == 2


def test_les_12_dehors_sans_noeud_ni_lien(honnete):
    """U2 lu en (a) (Jarvis, 30/10) : les formations sans clé n'ont ni fiche, ni nœud, ni lien vers elles."""
    s, g, formations, _, _ = honnete
    dehors = {su.norm_url(x["url"]) for x in json.loads((DOSSIER / "lot/fiches_neuves.json").read_text(
        encoding="utf-8"))["sans_cle"]}
    assert len(dehors) == 12
    assert not [f for f in formations if f.get("lien_officiel") in dehors]
    assert not [n for n in g.noeud.values() if json.loads(n["attributs_json"] or "{}").get("url") in dehors]
    assert s.comptes["poursuites_vers_formation_dehors"] > 0


def test_type_suit_le_precedent_de_la_base(honnete):
    """La L1 « valant grade de licence » est `autre` dans la base (psup:25821) : ses L2 et L3 aussi."""
    _, _, formations, _, _ = honnete
    neuves = {f["intitule"]: f for f in formations if f.get("espace") == "univ"}
    assert neuves["Mathématiques-Informatique - 2e année de Licence"]["type"] == "autre"
    assert sum(f["type"] == "master" for f in neuves.values()) == 31


def test_temoin_l1_mido_poursuites_l2_puis_l3(honnete):
    """Témoin corrigé par Matteo (13835) : après la L1 MIDO, les deux L2, puis les trois L3, sous leurs intitulés."""
    _, g, formations, _, _ = honnete
    noms = {f["id"]: f.get("intitule") for f in formations}
    l2 = {(noms[l["vers"]], l["ordre"]) for l in g.lien.values()
          if l["de"] == "psup:25821" and l["nature"] == "poursuite_site"}
    assert l2 == {("Mathématiques-Informatique - 2e année de Licence", 2), ("Mathématiques-Économie - 2e année de Licence", 2)}
    l2_ids = {l["vers"] for l in g.lien.values() if l["de"] == "psup:25821" and l["nature"] == "poursuite_site"}
    l3 = {noms[l["vers"]] for l in g.lien.values() if l["de"] in l2_ids and l["nature"] == "poursuite_site"
          and l["ordre"] == 3}
    assert {x.split(" - ")[0] for x in l3} == {"Informatique et Mathématiques pour la Décision et les Données", "MIAGE",
                                                "Mathématiques appliquées"}


def test_site_ne_remplace_jamais_le_national(honnete):
    _, _, _, _, valeurs = honnete
    miage = {v["champ"]: v for v in valeurs if v["id"] == "mm:2500012P38ZU"}
    assert miage["site_capacite"]["valeur_num"] == 80 and miage["site_capacite"]["portee"] == "universite"
    assert all(v["champ"].startswith("site_") for v in valeurs)
    # Trois majeures, une ligne MonMaster : aucune valeur du site plutôt qu'une choisie.
    assert not [v for v in valeurs if v["id"] == "mm:1900199SKANG"]


def test_valeurs_du_site_portent_l_unite_de_la_table_et_le_verificateur_les_voit(honnete):
    """D-R1-1 (recette v2t, R1 du 30/10) : sans unité, `_valeurs_structurees` écartait les capacités du site et le
    vérificateur retirait chaque phrase qui les citait. La MIAGE M1 porte ses 80 places en valeur vérifiable."""
    from src.v2.outils import _valeurs_structurees
    _, _, _, _, valeurs = honnete
    table = {r["champ"]: r["unite"] for r in lire_csv(RACINE / "data/reference/champs_etape_c.csv")
             if r["champ"].startswith("site_")}
    assert {"site_capacite": "places", "site_ects": "ECTS"}.items() <= table.items()
    assert valeurs and all(v["unite"] == (table[v["champ"]] or None) for v in valeurs)
    cap = next(v for v in valeurs if v["id"] == "mm:2500012P38ZU" and v["champ"] == "site_capacite")
    vues = _valeurs_structurees(cap["id"], {"site_capacite": {"valeur": cap["valeur_num"], "unite": cap["unite"],
                                                              "statut": cap["statut"], "source_id": cap["source_id"]}})
    assert [(v["valeur"], v["unite"]) for v in vues] == [(80.0, "places")]


def test_chaque_valeur_et_chaque_lien_ont_leur_page(honnete):
    s, g, _, _, valeurs = honnete
    ids = {x["source_id"] for x in s.sources({"niveau": "etablissement", "licence_statut": "ouverte_info_publique",
                                               "licence_etablie": "0", "motif": "m"})}
    assert len(ids) == s.meta()["pages_sources"] > 0
    assert {v["source_id"] for v in valeurs} <= ids
    for l in g.lien.values():
        if l["regle_id"] == su.REGLE and l["nature"] == "poursuite_site":
            assert l["source_id"] in ids


def test_metiers_en_valeurs_jamais_en_noeuds(honnete):
    """Conception A (Jarvis, 30/10) : aucun nœud ni lien métier ; des valeurs, seulement là où la page de la
    formation cite des métiers. Le témoin L1 MIDO n'en porte aucune (B325 ne se rouvre pas par la donnée)."""
    s, g, _, _, valeurs = honnete
    assert not [n for n in g.noeud.values() if n["type_noeud"] == "metier"]
    assert not [l for l in g.lien.values() if l["regle_id"] == su.REGLE and l["nature"] in ("accessible_avec", "rncp_vise")]
    par_id = {}
    for v in valeurs:
        par_id.setdefault(v["id"], {})[v["champ"]] = v
    avec = [i for i, c in par_id.items() if "site_metiers" in c]
    assert avec and all(c["site_metiers"]["source_id"].startswith("site:") for c in par_id.values() if "site_metiers" in c)
    assert "site_metiers" not in par_id.get("psup:25821", {})
    # « Demand planner », relu vers la fiche Onisep « demand planner (prévisionniste des ventes) ».
    assert any("demand planner (prévisionniste des ventes)" in c.get("site_metiers_onisep", {}).get("valeur_texte", "")
               for c in par_id.values())


# ── contrôles bloquants sur une base miniature au vrai schéma, chacun sous son levier (règle 9)

def _base(s, g, formations, lieux, valeurs) -> sqlite3.Connection:
    con = sqlite3.connect(":memory:")
    graphe_debouches.base_vide(con)
    sources = s.sources({"niveau": "etablissement", "licence_statut": "ouverte_info_publique", "licence_etablie": "0",
                         "motif": "m"})
    con.executemany("INSERT INTO source VALUES (:source_id, :libelle, :url, :licence, :collecte, :sha256, :lignes, "
                    ":niveau, :licence_statut, :licence_etablie, :licence_motif)", sources)
    for f in formations:
        if f.get("espace") == "univ":
            con.execute("INSERT INTO formation (id, espace, identifiant_source, intitule, etablissement, uai, statut, type, "
                        "type_libelle, apprentissage, domaine, domaine_regle, lien_officiel, derniere_session) "
                        "VALUES (?, 'univ', ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?, '-')",
                        (f["id"], f["identifiant_source"], f["intitule"], f["etablissement"], f["uai"], f["statut"],
                         f["type"], f["type_libelle"], f["domaine"], f["domaine_regle"], f["lien_officiel"]))
    con.executemany("INSERT INTO valeur VALUES (:id, :champ, :session, :valeur_num, :valeur_texte, :unite, :statut, "
                    ":raison, :source_id, :millesime, :identifiant_source, :rattachement, :portee)", valeurs)
    con.executemany("INSERT INTO noeud VALUES (:noeud_id, :type_noeud, :libelle, :type_formation, :formation_id, "
                    ":cree_par_regle, :attributs_json)", g.noeud.values())
    con.executemany("INSERT INTO lien VALUES (:de, :vers, :nature, :statut, :regle_id, :regle_version, :relu_par, "
                    ":relu_le, :preuve, :motif, :ordre, :raison_affichee, :role, :source_id)", g.lien.values())
    con.executemany("INSERT INTO identifiant VALUES (:noeud_id, :systeme, :valeur, :source_id)", g.identifiant.values())
    con.executemany("INSERT INTO lieu VALUES (:id, :rang, :libelle, :commune, :code_insee, :arrondissement, "
                    ":code_departement, :departement, :region, :academie, :lat, :lon, :precision_geo, :source_id)", lieux)
    champs = [r for r in lire_csv(RACINE / "data/reference/champs_etape_c.csv") if r["champ"].startswith("site_")]
    con.executemany(f"INSERT INTO champ VALUES ({', '.join(':' + k for k in champs[0])})", champs)
    return con


def test_controles_verts_sur_la_construction_honnete(honnete):
    assert su.controler(_base(*honnete)) == {}


@pytest.mark.parametrize("levier, controle", [
    ("source_nationale", "T-UNIV-URL"),
    ("ecrase_national", "T-UNIV-NATIONAL"),
    ("fiche_sans_cle", "T-UNIV-CLE"),
    ("univ_dans_etapes", "T-UNIV-ETAPES"),
    ("unite_absente", "T-UNIV-UNITE"),
])
def test_chaque_controle_rougit_sous_son_levier(monkeypatch, levier, controle):
    s, g, formations, lieux, valeurs = _construire(monkeypatch, levier)
    fautes = su.controler(_base(s, g, formations, lieux, valeurs))
    assert controle in fautes, fautes


def test_valeur_sans_source_refusee_par_le_schema(honnete):
    """Garantie STRUCTURELLE (règle 9) : le schéma refuse une valeur disponible sans source ; vérifiée ici par
    l'insertion directe, puisqu'aucun levier ne peut la casser sans réécrire le schéma."""
    con = _base(*honnete)
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("INSERT INTO valeur VALUES ('mm:2500012P38ZU', 'site_langue', 'x', NULL, 'Français', NULL, "
                    "'disponible', NULL, NULL, NULL, NULL, NULL, 'universite')")


def test_levier_inconnu_refuse(monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_DAUPHINE", "nimporte")
    with pytest.raises(ValueError):
        su.sabotage()


def test_branche_dom_site_passe_les_controles_du_domaine_et_reste_hors_rangement_lu(honnete):
    """Accord de Jarvis (30/10, après T-PRINCIPAL) : rangement propre, sans exception dans un contrôle. Les contrôles du
    domaine se jouent ici sur les lignes du site seulement (le graphe de départ des tests a des postes fictifs)."""
    from src.collect import graphe_domaines
    con = _base(*honnete)
    site = lambda x: any(str(v).startswith(("univ:", "dom:site:", "dom:aff:site")) for v in x)  # noqa: E731
    fautes = {k: [x for x in v if site(x)] for k, v in graphe_domaines.controler(con).items()}
    assert not {k: v for k, v in fautes.items() if v}, fautes
    assert con.execute("SELECT count(*) FROM rangement_lu WHERE id LIKE 'univ:%'").fetchone()[0] == 0
    # Témoin positif dans la même base : un affichage valide fait entrer la fiche dans la vue.
    con.execute("UPDATE lien SET statut = 'exact_code' WHERE nature = 'affiche_comme' AND de = ?", (su.POSTE_SITE,))
    con.execute("UPDATE noeud SET attributs_json = json_set(attributs_json, '$.statut', 'valide') WHERE noeud_id = ?",
                (su.AFF_SITE,))
    assert con.execute("SELECT count(*) FROM rangement_lu WHERE id LIKE 'univ:%'").fetchone()[0] == 130


def test_alias_mido_consigne_comme_jugement(honnete):
    """B332 (a), Jarvis 30/10 : 3 alias relus, chacun avec sa page de preuve, sur les fiches Mathématiques-Informatique."""
    s, g, _, _, _ = honnete
    alias = sorted((i["noeud_id"], i["valeur"]) for i in g.identifiant.values() if i["systeme"] == "alias_recherche_site")
    assert alias == [("psup:25821", "MIDO"), ("psup:25822", "MIDO"), ("univ:df136697919", "MIDO")]
    assert all(i["source_id"].startswith("site:") for i in g.identifiant.values() if i["systeme"] == "alias_recherche_site")



# ── F1 (CONCEPTION-F1.md) : désignation, trame et panneau d'une fiche univ:, chacun sous son levier

L2 = "univ:df136697919"


@pytest.mark.parametrize("levier", [None, "marqueur_univ_brut"])
def test_f1_marqueur_univ_designe_et_rendu_par_son_nom(monkeypatch, levier):
    from src.v2 import designation
    monkeypatch.delenv("ORIENTIA_SABOTAGE_V2", raising=False)
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_V2", levier)
    texte = f"Après la L1, la [[{L2}]] te spécialise."
    rendu = designation.retirer(texte, {L2: "Mathématiques-Informatique - 2e année de Licence"})
    brut = "[[univ:" in rendu
    assert brut == bool(levier), rendu
    assert (designation.designer(texte, {L2})["valides"] == [L2]) != bool(levier)


@pytest.mark.parametrize("levier", [None, "univ_en_parcoursup"])
def test_f1_trame_bloc_universite(monkeypatch, honnete, levier):
    from src.api import forme
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", levier)
    t = forme.formations({"designees": [L2]}, _base(*honnete))
    (bloc,) = t["blocs"]
    assert (bloc["plateforme"] == "universite") != bool(levier)
    (f,) = bloc["formations"]
    assert f["lien"].startswith("https://dauphine.psl.eu/") and f["annee"] == "L2" and f["domaine"] is None


@pytest.mark.parametrize("levier", [None, "selon_absent_panneau"])
def test_f1_panneau_selon_universite_avec_ses_sources(monkeypatch, honnete, levier):
    from src.api import fiches
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    if levier:
        monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", levier)
    assert fiches.FORMAT_ID.match(L2)
    r = fiches.lire(_base(*honnete), [L2])
    (f,) = r["fiches"]
    assert f["plateforme"] == "universite" and f["rubriques"] == {}
    assert all(a["raison"] == fiches.RAISON_UNIV for a in f["absences"])
    selon = f["selon_universite"]
    assert {x["champ"] for x in selon} >= {"site_programme_ue", "site_prerequis"}
    sources_ok = all(x["source"] and x["source"]["url"].startswith("https://dauphine.psl.eu/") for x in selon)
    assert sources_ok != bool(levier)


def test_f1_domaine_de_la_cle_en_identifiant(honnete):
    s, g, formations, _, _ = honnete
    doms = {i["noeud_id"]: i["valeur"] for i in g.identifiant.values() if i["systeme"] == "domaine_cle_site"}
    neuves = {f["id"] for f in formations if f.get("espace") == "univ"}
    assert set(doms) == neuves
    assert doms["univ:df136697919"] == "informatique"
