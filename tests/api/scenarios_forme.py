"""Scénarios des vecteurs V12 à V15 (CONTRAT-forme-lotB v1.0, section 3.4) : une base C miniature et des tours rejoués
par une doublure du pipeline. Partagés par `tests/api/test_forme_route.py` et par le générateur
`docs/forme/mesures/vecteurs_lotB.py`, pour que le vecteur publié et le test parlent du même tour.

Textes en ASCII, comme les vecteurs V1 à V11.
"""
from __future__ import annotations

import sqlite3
from types import SimpleNamespace

CID = "0b6f4c1e-5d2a-4e7b-9f3c-2a1d8e6b7c{:02d}"

FORMATIONS = [
    # id, espace, identifiant_source, intitule, specialite, etablissement, uai, apprentissage, lien_officiel, commune,
    # type, type_libelle, domaine (v1.2, lot du panneau)
    ("psup:101", "psup", "101", "BUT - Informatique", None, "IUT de Rodez", "0120001A", 0,
     "https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=101", "Rodez",
     "but", "BUT (bachelor universitaire de technologie)", "informatique"),
    ("psup:102", "psup", "102", "Licence - Informatique", "Parcours informatique", "Universite de Toulouse", "0310001A", 0,
     "https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=102", "Toulouse",
     "licence", "Licence", "informatique"),
    ("psup_app:103", "psup_app", "103", "BTS - Services informatiques aux organisations", "Option SLAM",
     "CFA de Rodez", "0120002B", 1, None, "Rodez", "bts", "BTS (brevet de technicien superieur)", "informatique"),
] + [
    (f"psup:2{i:02d}", "psup", f"2{i:02d}", "BUT - Informatique", None, f"IUT numero {i}", f"03100{i:02d}C", 0,
     f"https://dossierappel.parcoursup.fr/Candidats/public/fiches/afficherFicheFormation?g_ta_cod=2{i:02d}", f"Ville {i}",
     "but", "BUT (bachelor universitaire de technologie)", "informatique")
    for i in range(1, 8)
] + [
    ("mm:0900828A12M7", "mm", "0900828A12M7", "MASTER INFORMATIQUE", "Parcours MIAGE", "Universite Paris Cite",
     "0931238R", 0, None, "Paris", "master", "Master", "informatique"),
    ("mm:0900830CUA2R", "mm", "0900830CUA2R", "MASTER MIAGE", None, "Universite Paris Nanterre", "0931238R", 0, None,
     "Nanterre", "master", "Master", "informatique"),
]
SOURCES = [("parcoursup_2025", "Parcoursup 2025, open data MESR", "https://data.enseignementsup-recherche.gouv.fr/psup2025"),
           ("page_publique_parcoursup", "Fiches publiques Parcoursup", "https://dossierappel.parcoursup.fr"),
           ("page_publique_monmaster", "Fiches publiques MonMaster", "https://monmaster.gouv.fr")]


def base_miniature() -> sqlite3.Connection:
    con = sqlite3.connect(":memory:", check_same_thread=False)
    con.execute("CREATE TABLE formation (id, espace, identifiant_source, intitule, specialite, etablissement, uai, "
                "apprentissage, lien_officiel, type, type_libelle, domaine, selectivite, filiere, statut)")
    con.execute("CREATE TABLE lieu (id, rang, commune, code_departement, departement, lat, lon, precision_geo)")
    con.execute("CREATE TABLE source (source_id, libelle, url)")
    # C5 (Q16) : chaque formation est sélective, et la première a un coût ; les ajouts de la trame sont donc calculés
    # sur chaque vecteur, et le retrait des clés de C5 doit redonner le vecteur d'avant à l'octet.
    con.execute("CREATE TABLE champ (champ, libelle, montre_au_modele)")
    con.execute("CREATE TABLE valeur (id, champ, session, valeur_num, valeur_texte, unite, statut, raison, source_id)")
    con.execute("CREATE VIEW valeur_lue AS SELECT * FROM valeur")
    con.execute("CREATE TABLE insertion_lue (id, rang, granularite)")
    con.execute("INSERT INTO champ VALUES ('cout.droits_inscription_eur', 'Droits d''inscription annuels', '1')")
    for f in FORMATIONS:
        con.execute("INSERT INTO formation VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    f[:9] + f[10:13] + ("formation sélective", None, None))
        con.execute("INSERT INTO lieu VALUES (?,?,?,?,?,?,?,?)", (f[0], 0, f[9], None, None, None, None, None))
    con.execute("INSERT INTO valeur VALUES (?,?,?,?,?,?,?,?,?)",
                (FORMATIONS[0][0], "cout.droits_inscription_eur", "-", 178, None, "EUR", "disponible", None,
                 "tableau_droits_2026_2027"))
    con.executemany("INSERT INTO source VALUES (?,?,?)", SOURCES)
    # Domaines (marche M2) : vue et attributs tenus par des tables du même nom, vides. Sans rangement relu, la trame
    # n'a pas de bloc `domaines` : les vecteurs du lot B restent rejoués octet pour octet.
    con.execute("CREATE TABLE rangement_lu (id, role, ordre, cle, libelle, rang)")
    con.execute("CREATE TABLE noeud (noeud_id, attributs_json)")
    return con


class OutilsMiniature:
    """Doublure d'`Outils` avec une base : `base` est une propriété, comme dans `src/v2/outils.py`."""

    def __init__(self, con: sqlite3.Connection):
        self._con = con
        self.par_id = {f[0]: {"intitule": f[3], "etablissement": f[5], "commune": f[9]} for f in FORMATIONS}

    @property
    def base(self):
        return SimpleNamespace(con=self._con)


def v(id_, cle, valeur, unite, source_id, libelle):
    return {"valeur": float(valeur), "unite": unite, "id": id_, "cle": cle, "source_id": source_id,
            "portee": "formation", "libelle": libelle}


def _taux_places(id_, taux, places):
    return [v(id_, "taux_acces@2025", taux, "pct", "parcoursup_2025", "Taux d'acces"),
            v(id_, "places@2025", places, "places", "page_publique_parcoursup", "Places")]


def _adosse(valeur, unite, id_, cle, source_id):
    return {"valeur": float(valeur), "unite": unite, "ligne": "", "porteurs": [
        {"id": id_, "cle": cle, "source_id": source_id, "valeur": float(valeur)}], "ambigu": False}


def scenario_v12() -> dict:
    valeurs = (_taux_places("psup:101", 49, 52) + _taux_places("psup:102", 61, 120)
               + [v("psup_app:103", "capacite_accueil@2025", 16, "places", "parcoursup_2025", "Places en apprentissage")]
               + [v("psup:101", "candidats_ont_postule@2025", 976, "effectif", "page_publique_parcoursup",
                    "Candidats ayant postule"),
                  v("psup:101", "repartition_admis_bac_general@2025", 40, "pct", "page_publique_parcoursup",
                    "Repartition des admis, bac general")])
    etapes = [
        {"moment": "debut", "n": 1, "outil": "chercher_formations", "texte": "je cherche les formations BUT Informatique pres de Rodez (80 km)"},
        {"moment": "fin", "n": 1, "trouve": 3, "erreur": None, "texte": "3 formations trouvees"},
        {"moment": "debut", "n": 2, "outil": "lire_fiche", "texte": "je lis 3 fiches"},
        {"moment": "fin", "n": 2, "trouve": 3, "erreur": None, "texte": "3 fiches lues"},
    ]
    return {
        "etapes": etapes,
        "reponse": "Pres de Rodez, trois formations : le BUT Informatique de l'IUT de Rodez (taux d'acces 49 %), la "
                   "licence Informatique de Toulouse et le BTS SIO en apprentissage au CFA de Rodez.",
        "sources": [{"id": "psup:101", "source_id": "parcoursup_2025"}, {"id": "psup:101", "source_id": "page_publique_parcoursup"},
                    {"id": "psup:102", "source_id": "parcoursup_2025"}],
        "trace": {"designees": ["psup:101", "psup:102", "psup_app:103"], "valeurs_designees": valeurs,
                  "tableaux_designes": [], "designees_par": "modele",
                  "etapes_detail": _detail(etapes),
                  "verification_finale": {"adosses": [_adosse(49, "pct", "psup:101", "taux_acces@2025", "parcoursup_2025")]}},
    }


def _detail(etapes):
    out, courant = [], {}
    for e in etapes:
        if e["moment"] == "debut":
            courant = {"n": e["n"], "outil": e["outil"], "texte": e["texte"]}
        else:
            out.append(courant | {"trouve": e["trouve"], "erreur": e["erreur"], "texte_fin": e["texte"]})
    return out


def scenario_v13() -> dict:
    psup = [f"psup:2{i:02d}" for i in range(1, 8)]
    mm = ["mm:0900828A12M7", "mm:0900830CUA2R"]
    valeurs = [x for k, i in enumerate(psup) for x in _taux_places(i, 30 + 5 * k, 50 + 10 * k)]
    valeurs += [v(mm[0], "capacite_accueil@2026", 40, "places", "page_publique_monmaster", "Capacite d'accueil"),
                v(mm[1], "capacite_accueil@2026", 28, "places", "page_publique_monmaster", "Capacite d'accueil")]
    etapes = [
        {"moment": "debut", "n": 1, "outil": "chercher_formations", "texte": "je cherche les formations BUT Informatique"},
        {"moment": "fin", "n": 1, "trouve": 7, "erreur": None, "texte": "7 formations trouvees"},
        {"moment": "debut", "n": 2, "outil": "chercher_masters", "texte": "je cherche les masters MIAGE"},
        {"moment": "fin", "n": 2, "trouve": 2, "erreur": None, "texte": "2 formations trouvees"},
    ]
    tableau = "\n".join(["| Formation | Taux d'acces |", "|---|---|"] + [f"| BUT IUT numero {k + 1} | {30 + 5 * k} % |"
                                                                        for k in range(7)])
    return {
        "etapes": etapes,
        "reponse": f"Voici les BUT informatique et deux masters MIAGE.\n\n{tableau}\n\nLes deux masters sont a Paris "
                   "et Nanterre.",
        "sources": [{"id": i, "source_id": "parcoursup_2025"} for i in psup],
        "trace": {"designees": psup + mm, "valeurs_designees": valeurs, "tableaux_designes": [0],
                  "designees_par": "modele", "etapes_detail": _detail(etapes),
                  "verification_finale": {"adosses": [_adosse(30 + 5 * k, "pct", i, "taux_acces@2025", "parcoursup_2025")
                                                      for k, i in enumerate(psup)]}},
    }


def scenario_v14() -> dict:
    etapes = [
        {"moment": "debut", "n": 1, "outil": "chercher_formations", "texte": "je cherche les formations IFSI pres de Rodez (30 km)"},
        {"moment": "fin", "n": 1, "trouve": None, "erreur": "filtre_invalide", "texte": "recherche refusee, je la reformule"},
        {"moment": "debut", "n": 2, "outil": "chercher_formations", "texte": "je cherche les formations IFSI dans le departement 12"},
        {"moment": "fin", "n": 2, "trouve": 0, "erreur": None, "texte": "aucune formation ne passe ces filtres"},
    ]
    return {
        "etapes": etapes,
        "reponse": "Aucune formation ne correspond a ta recherche dans l'Aveyron. Tu peux elargir la zone.",
        "sources": [],
        "trace": {"designees": [], "valeurs_designees": [], "tableaux_designes": [], "designees_par": "modele",
                  "etapes_detail": _detail(etapes), "verification_finale": {"adosses": []}},
    }


SCENARIOS = {"V12": (scenario_v12, "Quels BUT informatique pres de Rodez ?", 12),
             "V13": (scenario_v13, "BUT informatique et masters MIAGE ?", 13),
             "V14": (scenario_v14, "Des IFSI pres de Rodez ?", 14)}
