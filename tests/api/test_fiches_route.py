"""Route de lecture `GET /v2/fiches` (lot du panneau, docs/panneau/CONTRAT-panneau.md v1.0, sections 3 et 7).

Garanties G-P1 à G-P4, et G-C5-2 qui remplace G-P5 depuis C5-bis (insertion de l'établissement, décision de Matteo
12803), chacune avec son levier `ORIENTIA_SABOTAGE_PROD` (règle 9) : le contrôle qui la vérifie doit
rendre une liste vide sur le code, et non vide sous le levier. Les contrôles recalculent depuis la base miniature,
sans passer par `src/api/fiches.py`.

Base miniature au schéma de la base C (colonnes utiles seulement) : aucun appel au modèle, et les tests tournent
sans la vraie base (CI).
"""
from __future__ import annotations

import json
import sqlite3

import pytest
from fastapi.testclient import TestClient

from src.api import server
from src.api import v2 as sv2
from src.v2.conversations import Memoire

URL_PSUP = "https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=101"
FORMATIONS = [
    # id, espace, identifiant_source, intitule, specialite, etablissement, uai, apprentissage, lien_officiel, statut,
    # type, type_libelle, domaine, commune
    ("psup:101", "psup", "101", "BUT - Informatique", None, "IUT de Rodez", "0120001A", 0, URL_PSUP, "Public",
     "but", "BUT (bachelor universitaire de technologie)", "informatique", "Rodez"),
    ("psup_app:103", "psup_app", "103", "BTS - Services informatiques aux organisations", "Option SLAM", "CFA de Rodez",
     "0120002B", 1, None, "Prive", "bts", "BTS (brevet de technicien superieur)", "informatique", "Rodez"),
    ("mm:0900828A12M7", "mm", "0900828A12M7", "MASTER INFORMATIQUE", "Parcours MIAGE", "Universite Paris Cite",
     "0931238R", 0, None, None, "master", "Master", "informatique", "Paris"),
]
SOURCES = [("parcoursup_2025", "MESR (SIES), session 2025", "https://data.enseignementsup-recherche.gouv.fr/psup2025"),
           ("parcoursup_2024", "MESR (SIES), session 2024", "https://data.enseignementsup-recherche.gouv.fr/psup2024"),
           ("page_publique_parcoursup", "Fiches publiques Parcoursup", "https://dossierappel.parcoursup.fr"),
           ("page_publique_monmaster", "Fiches publiques MonMaster", "https://monmaster.gouv.fr"),
           ("tableau_droits_2026_2027", "Tableau ministeriel des droits 2026-2027", None),
           ("service_public_f36520", "Service-Public F36520", "https://www.service-public.fr/particuliers/vosdroits/F36520"),
           ("code_travail_l6211_1", "Code du travail L6211-1", None),
           ("insersup", "InserSup (MESR)", None)]
CHAMPS = [  # champ, libelle, montre_au_modele (règle de concordance, comme la table `champ` de la base C)
    ("taux_acces", "Taux d'acces", "1"),
    ("places", "Places", "psup=2023,2024,2025|psup_app=1"),     # 2026 non montré : témoin du filtre
    ("capacite_accueil", "Capacite d'accueil", "mm=1"),
    ("candidats_ont_postule", "Candidats ayant postule", "psup=1"),
    ("candidatures_campagne_precedente", "Candidatures", "mm=1"),
    ("voeux_toutes_phases_bilan_final", "Candidats (voeux)", "psup=0|psup_app=1"),
    *[(f"part_mention_{m}", f"Part mention {m}", "1") for m in ("tbf", "tb", "b", "ab", "sans_mention")],
    *[(f"repartition_admis_bac_{b}", f"Repartition des admis, bac {b}", "psup=1") for b in ("general", "techno", "pro")],
    ("cout.droits_inscription_eur", "Droits d'inscription annuels", "1"),
    ("cout.cvec_eur", "CVEC", "1"),
    ("cout.gratuit_pour_l_apprenti", "Gratuit pour l'apprenti", "1"),
    ("insertion", "Insertion", "1"),
    ("part_boursiers", "Part de boursiers", "psup=1"),
    ("part_meme_academie", "Part d'admis de la même académie", "psup=1"),
    ("insertion_nationale_taux_emploi_12m", "Taux d'emploi national de la mention", "1"),
]
VALEURS = [  # id, champ, session, valeur_num, valeur_texte, unite, statut, raison, source_id
    ("psup:101", "taux_acces", "2025", 49, None, "%", "disponible", None, "parcoursup_2025"),
    ("psup:101", "taux_acces", "2024", 44, None, "%", "disponible", None, "parcoursup_2024"),
    ("psup:101", "places", "2025", 52, None, "places", "disponible", None, "parcoursup_2025"),
    ("psup:101", "places", "2025@page", 52, None, "places", "disponible", None, "page_publique_parcoursup"),
    ("psup:101", "places", "2026", 999, None, "places", "disponible", None, "page_publique_parcoursup"),
    ("psup:101", "candidats_ont_postule", "2025", 976, None, "candidats", "disponible", None, "page_publique_parcoursup"),
    *[("psup:101", f"part_mention_{m}", "2025", v, None, "%", "disponible", None, "parcoursup_2025")
      for m, v in (("tbf", 1), ("tb", 10), ("b", 34), ("ab", 44), ("sans_mention", 11))],
    *[("psup:101", f"repartition_admis_bac_{b}", "2025", v, None, "%", "disponible", None, "page_publique_parcoursup")
      for b, v in (("general", 61), ("techno", 39), ("pro", 0))],
    ("psup:101", "cout.droits_inscription_eur", "-", 178, None, "EUR", "disponible", None, "tableau_droits_2026_2027"),
    ("psup:101", "cout.cvec_eur", "-", 105, None, "EUR", "disponible", None, "service_public_f36520"),
    ("psup:101", "insertion", "-", 2, None, "details", "disponible", None, "insersup"),
    ("psup:101", "part_boursiers", "2024", 19, None, "%", "disponible", None, "parcoursup_2024"),
    ("psup:101", "part_boursiers", "2025", 23, None, "%", "disponible", None, "parcoursup_2025"),
    ("psup:101", "part_meme_academie", "2025", 75, None, "%", "disponible", None, "parcoursup_2025"),
    # Chiffre national de la mention : dans la base, jamais dans la fiche (G-C5-2) ; le levier le fait entrer.
    ("psup:101", "insertion_nationale_taux_emploi_12m", "-", 58, None, "%", "disponible", None, "insersup"),
    ("psup_app:103", "places", "2025", 16, None, "places", "disponible", None, "parcoursup_2025"),
    ("psup_app:103", "voeux_toutes_phases_bilan_final", "2025", 40, None, "candidats", "disponible", None,
     "parcoursup_2025"),
    ("psup_app:103", "cout.gratuit_pour_l_apprenti", "-", 1, None, "0/1", "disponible", None, "code_travail_l6211_1"),
    ("mm:0900828A12M7", "capacite_accueil", "2026", 40, None, "places", "disponible", None, "page_publique_monmaster"),
    ("mm:0900828A12M7", "candidatures_campagne_precedente", "2025", 812, None, "candidatures", "disponible", None,
     "page_publique_monmaster"),
    ("mm:0900828A12M7", "taux_acces", "2025", None, None, "%", "non_disponible",
     "taux d'acces non affiche pour un master en alternance (regle de la page)", None),
]
IDS = "psup:101,mm:0900828A12M7,psup:999999,psup_app:103"
# C5 (selectivite, filiere) et lieu (code, département, lat, lon, précision) ; le master n'a ni l'un ni l'autre.
C5_FORMATION = {"psup:101": ("formation sélective", "Informatique"),
                "psup_app:103": ("formation non sélective", "Formation d'ingénieur Bac + 5")}
C5_LIEU = {"psup:101": ("12", "Aveyron", 44.35, 2.57, "formation")}


def base_miniature() -> sqlite3.Connection:
    con = sqlite3.connect(":memory:", check_same_thread=False)
    con.execute("CREATE TABLE formation (id, espace, identifiant_source, intitule, specialite, etablissement, uai, "
                "apprentissage, lien_officiel, statut, type, type_libelle, domaine, selectivite, filiere)")
    con.execute("CREATE TABLE lieu (id, rang, commune, code_departement, departement, lat, lon, precision_geo)")
    con.execute("CREATE TABLE source (source_id, libelle, url)")
    con.execute("CREATE TABLE champ (champ, libelle, montre_au_modele)")
    con.execute("CREATE TABLE valeur (id, champ, session, valeur_num, valeur_texte, unite, statut, raison, source_id)")
    # Vues de lecture de la vraie base (socle débouchés) : la miniature les tient par une vue et une table du même nom.
    con.execute("CREATE VIEW valeur_lue AS SELECT * FROM valeur")
    con.execute("CREATE TABLE insertion_lue (id, rang, dispositif, promotion, regime, granularite, etablissement, diplome, "
                "effectif_sortants, effectif_poursuivants, taux_emploi_12m, taux_poursuite_etudes, "
                "taux_emploi_salarie_fr_12m, source_id, perimetre_json)")
    # Domaines (marche M2) : la vue `rangement_lu` et les attributs des noeuds, tenus par des tables du même nom.
    con.execute("CREATE TABLE rangement_lu (id, role, ordre, cle, libelle, rang)")
    con.execute("CREATE TABLE noeud (noeud_id, attributs_json)")
    con.executemany("INSERT INTO rangement_lu VALUES (?,?,?,?,?,?)",
                    [("psup:101", "principal", 1, "maths", "Maths", 2),
                     ("psup:101", "secondaire", 1, "info", "Informatique", 1)])
    for f in FORMATIONS:
        con.execute("INSERT INTO formation VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (*f[:13], *C5_FORMATION.get(f[0], (None, None))))
        con.execute("INSERT INTO lieu VALUES (?,?,?,?,?,?,?,?)", (f[0], 1, f[13], *C5_LIEU.get(f[0], (None,) * 5)))
    # Nom du département : le plus fréquent de la base pour ce code (« Aveyron » deux fois contre « aveyron » une).
    con.executemany("INSERT INTO lieu VALUES (?,?,?,?,?,?,?,?)",
                    [("autre:1", 1, "Millau", "12", "Aveyron", 44.1, 3.08, "formation"),
                     ("autre:2", 1, "Espalion", "12", "aveyron", 44.5, 2.77, "formation")])
    con.executemany("INSERT INTO source VALUES (?,?,?)", SOURCES)
    con.executemany("INSERT INTO champ VALUES (?,?,?)", CHAMPS)
    # Deux lignes « places 2025 » de sources différentes (open data et fiche publique) : la clé primaire réelle est
    # (id, champ, session), la miniature les distingue par un suffixe retiré ici.
    con.executemany("INSERT INTO valeur VALUES (?,?,?,?,?,?,?,?,?)",
                    [(v[0], v[1], v[2].split("@")[0], *v[3:]) for v in VALEURS])
    con.execute("INSERT INTO insertion_lue VALUES ('psup:101', 1, 'InserSup', '2024', 'ensemble', 'diplome_etablissement', "
                "'Universite de Toulouse', 'INFORMATIQUE', 21, 41, NULL, NULL, 33.33, 'insersup', NULL)")
    return con


class OutilsMiniature:
    def __init__(self, con):
        self._con = con

    @property
    def base(self):
        from types import SimpleNamespace
        return SimpleNamespace(con=self._con)


@pytest.fixture
def con():
    return base_miniature()


@pytest.fixture
def appels():
    return {"fabriquer": 0}


@pytest.fixture
def client(monkeypatch, con, appels):
    monkeypatch.delenv("ORIENTIA_API_KEY", raising=False)
    monkeypatch.delenv("ORIENTIA_SABOTAGE_PROD", raising=False)
    server._rate_buckets.clear()

    def fabriquer():
        appels["fabriquer"] += 1
        raise AssertionError("la route des fiches ne doit jamais fabriquer de client du modèle")

    s = sv2.ServiceV2(outils=OutilsMiniature(con), fabriquer=fabriquer, memoire=Memoire(),
                      empreinte={"base_sha_fichier": "2472b5f03105"})
    monkeypatch.setattr(server, "_v2", s)
    return TestClient(server.app, raise_server_exceptions=False)


def get(client, ids=IDS):
    return client.get("/v2/fiches", params={"ids": ids})


# ───────────────────────────── contrôles indépendants ─────────────────────────────

def chiffres_de(fiche: dict) -> list[dict]:
    out = []
    for r in fiche["rubriques"].values():
        out += r if isinstance(r, list) else [r]
    return out


def ecarts_chiffres(con, corps: dict) -> list[str]:
    """G-P2 : chaque chiffre est une valeur disponible de la base pour cet id, ce champ et cette session, avec la
    source de cette ligne. Zéro chiffre contrôlé est un écart (forme dégénérée interdite)."""
    out, n = [], 0
    for f in corps["fiches"]:
        for c in chiffres_de(f):
            n += 1
            lignes = con.execute("SELECT valeur_num, valeur_texte, source_id FROM valeur WHERE id = ? AND champ = ? "
                                 "AND session = ? AND statut = 'disponible'",
                                 (f["id"], c["champ"], c["session"] or "-")).fetchall()
            if not any((num if num is not None else txt) == c["valeur"] and sid == c["source"]["id"]
                       for num, txt, sid in lignes):
                out.append(f"{f['id']} {c['champ']}@{c['session']} = {c['valeur']} absent de la base")
    return out + ([] if n else ["aucun chiffre contrôlé"])


def lien_attendu(con, id_: str) -> str | None:
    espace, ifc, uai, lien = con.execute("SELECT espace, identifiant_source, uai, lien_officiel FROM formation "
                                         "WHERE id = ?", (id_,)).fetchone()
    if espace == "mm":
        return f"https://monmaster.gouv.fr/formation/{uai}/{ifc}/detail" if uai and ifc else None
    return lien or None


# ───────────────────────────── lecture ─────────────────────────────

def test_lecture_ordre_inconnus_et_rubriques(client):
    r = get(client)
    assert r.status_code == 200 and r.headers["cache-control"] == "no-store"
    corps = r.json()
    assert [f["id"] for f in corps["fiches"]] == ["psup:101", "mm:0900828A12M7", "psup_app:103"]
    assert corps["inconnus"] == ["psup:999999"] and corps["base_sha_fichier"] == "2472b5f03105"
    f = corps["fiches"][0]
    assert (f["type"], f["domaine"], f["statut"], f["lien"]) == ("but", "informatique", "Public", URL_PSUP)
    rub = f["rubriques"]
    assert (rub["taux_acces"]["valeur"], rub["taux_acces"]["session"]) == (49, "2025")       # la plus récente
    # Places : 2026 écartée par la règle de concordance ; à égalité de session, la fiche publique.
    assert (rub["places"]["valeur"], rub["places"]["session"], rub["places"]["source"]["id"]) == \
        (52, "2025", "page_publique_parcoursup")
    assert [c["champ"] for c in rub["mentions_admis"]] == [f"part_mention_{m}" for m in ("tbf", "tb", "b", "ab", "sans_mention")]
    assert [c["valeur"] for c in rub["bac_admis"]] == [61, 39, 0]
    assert {c["champ"] for c in rub["cout"]} == {"cout.droits_inscription_eur", "cout.cvec_eur"}
    assert f["absences"] == []


def test_bloc_domaines_seulement_quand_un_principal_est_relu(client):
    # Marche M2 (trame v1.3) : psup:101 a un principal et un secondaire relus ; les autres fiches n'ont pas de bloc,
    # le front garde alors le champ `domaine`.
    fiches = {f["id"]: f for f in get(client).json()["fiches"]}
    assert fiches["psup:101"]["domaines"] == {"principaux": [{"cle": "maths", "libelle": "Maths"}],
                                              "secondaires": [{"cle": "info", "libelle": "Informatique"}],
                                              "double_diplome": False}
    assert "domaines" not in fiches["mm:0900828A12M7"] and "domaines" not in fiches["psup_app:103"]


def test_absences_avec_la_raison_de_la_base(client):
    mm = get(client).json()["fiches"][1]
    assert mm["nom"] == "Master informatique" and mm["statut"] is None
    assert mm["lien"] == "https://monmaster.gouv.fr/formation/0931238R/0900828A12M7/detail"
    assert {"rubrique": "taux_acces", "raison": "taux d'acces non affiche pour un master en alternance (regle de la page)"} \
        in mm["absences"]
    assert {a["rubrique"] for a in mm["absences"]} == {"taux_acces", "mentions_admis", "bac_admis", "cout"}
    app = get(client).json()["fiches"][2]
    assert app["apprentissage"] is True and app["rubriques"]["candidats"]["valeur"] == 40
    assert {a["rubrique"] for a in app["absences"]} == {"taux_acces", "mentions_admis", "bac_admis"}


def test_503_sans_v2_et_bearer(client, monkeypatch):
    monkeypatch.setenv("ORIENTIA_API_KEY", "cle-de-test")
    assert get(client).status_code == 401
    assert client.get("/v2/fiches", params={"ids": "psup:101"},
                      headers={"authorization": "Bearer cle-de-test"}).status_code == 200
    monkeypatch.setattr(server, "_v2", None)
    assert client.get("/v2/fiches", params={"ids": "psup:101"},
                      headers={"authorization": "Bearer cle-de-test"}).status_code == 503


def test_quota_des_fiches_separe_de_celui_de_la_conversation(client):
    for _ in range(server._RATE_LIMIT_MAX + 5):
        assert get(client, "psup:101").status_code == 200
    assert all(not k.startswith("fiches:") or len(v) == server._RATE_LIMIT_MAX + 5
               for k, v in server._rate_buckets.items())
    assert not [k for k in server._rate_buckets if not k.startswith("fiches:")]


# ───────────────────────────── G-P1 : aucun modèle ─────────────────────────────

def test_gp1_aucun_appel_au_modele(client, appels, monkeypatch):
    import mistralai.client
    construits = []
    monkeypatch.setattr(mistralai.client, "Mistral", lambda *a, **k: construits.append(1))
    assert get(client).status_code == 200
    assert appels["fabriquer"] == 0 and construits == []


def test_gp1_levier_fiches_appel_modele_fait_rougir(client, appels, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "fiches_appel_modele")
    get(client)
    assert appels["fabriquer"] == 1


# ───────────────────────────── G-P2 : chiffres de la base ─────────────────────────────

def test_gp2_chaque_chiffre_vient_de_la_base(client, con):
    assert ecarts_chiffres(con, get(client).json()) == []


def test_gp2_levier_chiffre_invente_fait_rougir(client, con, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "fiche_chiffre_invente")
    assert len(ecarts_chiffres(con, get(client).json())) >= 10


def test_gp2_zero_chiffre_est_un_ecart(con):
    assert ecarts_chiffres(con, {"fiches": [{"id": "psup:101", "rubriques": {}}]}) == ["aucun chiffre contrôlé"]


# ───────────────────────────── G-P3 : validation des ids ─────────────────────────────

CAS_REFUSES = ["", "psup:101,../etc", "psup:101;DROP", "inconnu:1", ",".join(f"psup:{i}" for i in range(51))]


def ecarts_validation(client) -> list[str]:
    out = [f"accepté : {c[:40]!r}" for c in CAS_REFUSES if get(client, c).status_code != 400]
    r = get(client, "psup:101,psup:101,psup:999999")
    if r.status_code != 200 or [f["id"] for f in r.json()["fiches"]] != ["psup:101"] or r.json()["inconnus"] != ["psup:999999"]:
        out.append("dédoublonnage ou comptage des inconnus faux")
    return out


def test_gp3_ids_valides_et_inconnus_comptes(client):
    assert ecarts_validation(client) == []
    assert get(client, ",".join(f"psup:{i}" for i in range(50))).status_code == 200


def test_gp3_levier_sans_validation_fait_rougir(client, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "fiches_sans_validation")
    assert len(ecarts_validation(client)) >= 4


# ───────────────────────────── G-P4 : liens ─────────────────────────────

def ecarts_liens(con, corps) -> list[str]:
    return [f"{f['id']} : {f['lien']}" for f in corps["fiches"] if f["lien"] != lien_attendu(con, f["id"])]


def test_gp4_liens_de_la_base(client, con):
    assert ecarts_liens(con, get(client).json()) == []


def test_gp4_levier_lien_invente_fait_rougir(client, con, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "lien_invente")
    assert len(ecarts_liens(con, get(client).json())) == 3


# ───────────────────────────── C5 : ajouts de la fiche ─────────────────────────────

def test_c5_ajouts_lus_dans_la_base(client):
    f = {x["id"]: x for x in get(client).json()["fiches"]}
    but, bts, master = f["psup:101"], f["psup_app:103"], f["mm:0900828A12M7"]
    assert but["selectivite"] == "selective" and bts["selectivite"] == "non_selective" and "selectivite" not in master
    assert bts["prepa_integree"] is True and "prepa_integree" not in but
    # Département : le nom le plus fréquent de la base pour le code 12 (« Aveyron » deux fois, « aveyron » une).
    assert but["lieu"] == {"commune": "Rodez", "code_departement": "12", "lat": 44.35, "lon": 2.57,
                           "precision": "formation", "departement": "Aveyron"}
    assert "lieu" not in master                                  # aucune coordonnée : clé absente
    assert [c["session"] for c in but["rubriques"]["taux_acces_serie"]] == ["2024", "2025"]
    assert but["rubriques"]["boursiers"]["session"] == "2025" and but["rubriques"]["boursiers"]["valeur"] == 23
    assert but["rubriques"]["academie"]["valeur"] == 75
    assert not {"taux_acces_serie", "boursiers", "academie"} & set(bts["rubriques"])   # rien dans la base


# ───────────────────────────── G-C5-2 : jamais le national (remplace G-P5) ─────────────────────────────

def ecarts_insertion(con, corps: dict) -> list[str]:
    """L'insertion rendue est la ligne de rang 1 de `insertion_lue`, au niveau de l'établissement, chiffre par chiffre ;
    aucun champ `insertion_nationale_*` n'apparaît nulle part. Zéro insertion contrôlée est un écart."""
    out, n = [], 0
    texte = json.dumps(corps)
    if "insertion_nationale" in texte:
        out.append("un champ insertion_nationale_* est rendu")
    for f in corps["fiches"]:
        ins = f.get("insertion")
        if not ins:
            continue
        n += 1
        cur = con.execute("SELECT * FROM insertion_lue WHERE id = ? AND rang = 1", (f["id"],))
        li = dict(zip([d[0] for d in cur.description], cur.fetchone()))
        if li["granularite"] != "diplome_etablissement":
            out.append(f"{f['id']} : granularité {li['granularite']}")
        for c in ins["chiffres"]:
            if li.get(c["champ"]) != c["valeur"]:
                out.append(f"{f['id']} {c['champ']} = {c['valeur']} absent de la ligne de rang 1")
    return out + ([] if n else ["aucune insertion contrôlée"])


def test_gc5_2_insertion_de_l_etablissement_seulement(client, con):
    # Témoin : le national de la mention est bien dans la base, sinon l'absence ne prouverait rien.
    assert con.execute("SELECT count(*) FROM valeur WHERE id = 'psup:101' AND champ LIKE 'insertion_nationale%'").fetchone()[0] == 1
    corps = get(client).json()
    assert ecarts_insertion(con, corps) == []
    ins = {x["id"]: x for x in corps["fiches"]}["psup:101"]["insertion"]
    assert ins["promotion"] == "2024" and ins["etablissement"] == "Universite de Toulouse"


def test_gc5_2_levier_insertion_nationale_fait_rougir(client, con, monkeypatch):
    monkeypatch.setenv("ORIENTIA_SABOTAGE_PROD", "fiches_insertion_nationale")
    assert ecarts_insertion(con, get(client).json()) != []


def test_reponse_est_du_json_sans_nan(client):
    assert json.loads(get(client).text)          # pas de NaN ni d'objet non sérialisable
