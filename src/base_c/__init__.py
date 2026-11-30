"""Base structurée de l'étape C : schéma, distance et normalisations partagés.

Contrat : `results/donnee_etape_c/CONTRACT.md` (v1.1). La base est construite par
`src.collect.base_etape_c`, interrogée par `src.base_c.outils`, auditée par
`src.eval.audit_base_c`.
"""
from __future__ import annotations

import math
import re

# Rayon terrestre moyen utilisé par la distance haversine (contrat §5).
RAYON_TERRE_KM = 6371.0

# Espaces d'identifiants convenus avec Jarvis (message gate-format-fige du 23/09/2026). `univ` : fiche née d'un site
# d'université (lot Dauphine, U2 = C, schéma accordé par Jarvis le 30/10 ; contrat
# docs/universites/dauphine/lot/CONTRAT-lot-dauphine.md, section 2).
ESPACES = ("psup", "psup_app", "mm", "univ")

# Session d'une valeur qui n'est pas une observation Parcoursup ou MonMaster (coût, santé...).
SANS_SESSION = "-"

# Noms officiels des régions par code INSEE (Code officiel géographique 2025, liste des
# 18 régions). Recopiés ici parce que le COG verrouillé ne porte que les codes ; l'audit
# vérifie qu'ils concordent avec le libellé Parcoursup de chaque fiche.
REGIONS = {
    "01": "Guadeloupe", "02": "Martinique", "03": "Guyane", "04": "La Réunion", "06": "Mayotte",
    "11": "Île-de-France", "24": "Centre-Val de Loire", "27": "Bourgogne-Franche-Comté",
    "28": "Normandie", "32": "Hauts-de-France", "44": "Grand Est", "52": "Pays de la Loire",
    "53": "Bretagne", "75": "Nouvelle-Aquitaine", "76": "Occitanie",
    "84": "Auvergne-Rhône-Alpes", "93": "Provence-Alpes-Côte d'Azur", "94": "Corse",
}
# Variantes de libellés de région trouvées dans le corpus B-2 (mesure du 23/09/2026 : 291
# « Ile-de-France », 87 « Pays-de-la-Loire », 64 « Nouvelle Aquitaine », 43 « Grand-Est »,
# 24 « Centre », 23 « Réunion »). Servent seulement quand la commune n'a pas de code INSEE.
ALIAS_REGIONS = {
    "Ile-de-France": "Île-de-France", "Pays-de-la-Loire": "Pays de la Loire",
    "Nouvelle Aquitaine": "Nouvelle-Aquitaine", "Grand-Est": "Grand Est",
    "Centre": "Centre-Val de Loire", "Réunion": "La Réunion",
}

SCHEMA = """
CREATE TABLE source (
    source_id TEXT PRIMARY KEY,
    libelle TEXT NOT NULL,
    url TEXT,
    licence TEXT,
    collecte TEXT,
    sha256 TEXT,
    lignes INTEGER,
    niveau TEXT NOT NULL CHECK (niveau IN ('etat', 'organisme', 'etablissement')),
    licence_statut TEXT NOT NULL CHECK (licence_statut IN ('ouverte', 'ouverte_info_publique', 'accord_ecrit',
        'non_etablie', 'interdite')),
    licence_etablie INTEGER NOT NULL CHECK (licence_etablie IN (0, 1)),
    licence_motif TEXT NOT NULL
);
CREATE TABLE champ (
    champ TEXT PRIMARY KEY,
    espaces TEXT NOT NULL,
    types TEXT NOT NULL,
    sessions TEXT NOT NULL,
    parent TEXT NOT NULL,
    unite TEXT NOT NULL,
    type_valeur TEXT NOT NULL,
    portee TEXT NOT NULL,
    nom_officiel TEXT NOT NULL,
    chemin_corpus TEXT NOT NULL,
    libelle TEXT NOT NULL,
    definition TEXT NOT NULL,
    ne_dit_pas TEXT NOT NULL,
    montre_au_modele TEXT NOT NULL,
    libelle_page TEXT NOT NULL
);
CREATE TABLE formation (
    id TEXT PRIMARY KEY,
    espace TEXT NOT NULL CHECK (espace IN ('psup', 'psup_app', 'mm', 'univ')),
    identifiant_source TEXT NOT NULL,
    intitule TEXT NOT NULL,
    etablissement TEXT,
    uai TEXT,
    statut TEXT,
    statut_detaille TEXT,
    type TEXT NOT NULL,
    type_libelle TEXT,
    filiere TEXT,
    specialite TEXT,
    apprentissage INTEGER NOT NULL CHECK (apprentissage IN (0, 1)),
    selectivite TEXT,
    domaine TEXT NOT NULL,
    domaine_regle TEXT,
    region_academique TEXT,
    lien_officiel TEXT,
    derniere_session TEXT NOT NULL,
    etablissement_parcoursup TEXT,
    intitule_parcoursup TEXT
);
CREATE TABLE lieu (
    id TEXT NOT NULL REFERENCES formation(id),
    rang INTEGER NOT NULL,
    libelle TEXT,
    commune TEXT,
    code_insee TEXT,
    arrondissement TEXT,
    code_departement TEXT,
    departement TEXT,
    region TEXT,
    academie TEXT,
    lat REAL,
    lon REAL,
    precision_geo TEXT NOT NULL CHECK (precision_geo IN ('formation', 'commune', 'non_disponible', 'a_verifier')),
    source_id TEXT REFERENCES source(source_id),
    PRIMARY KEY (id, rang),
    CHECK ((precision_geo = 'non_disponible') = (lat IS NULL)),
    CHECK ((lat IS NULL) = (lon IS NULL))
);
CREATE TABLE valeur (
    id TEXT NOT NULL REFERENCES formation(id),
    champ TEXT NOT NULL REFERENCES champ(champ),
    session TEXT NOT NULL,
    valeur_num NUMERIC,
    valeur_texte TEXT,
    unite TEXT,
    statut TEXT NOT NULL CHECK (statut IN ('disponible', 'non_disponible')),
    raison TEXT,
    source_id TEXT REFERENCES source(source_id),
    millesime TEXT,
    identifiant_source TEXT,
    rattachement TEXT,
    portee TEXT NOT NULL CHECK (portee IN ('formation', 'etablissement', 'universite', 'nationale', 'regionale')),
    PRIMARY KEY (id, champ, session),
    CHECK ((statut = 'disponible') = (valeur_num IS NOT NULL OR valeur_texte IS NOT NULL)),
    CHECK (statut = 'disponible' OR (raison IS NOT NULL AND raison <> '')),
    CHECK (statut = 'non_disponible' OR source_id IS NOT NULL),
    CHECK (source_id IS NOT NULL OR identifiant_source IS NULL)
);
CREATE TABLE alternance_lien (
    id TEXT NOT NULL REFERENCES formation(id),
    id_apprentissage TEXT NOT NULL,
    etablissement TEXT,
    commune TEXT,
    capacite NUMERIC,
    cfa_partenaire TEXT,
    precision TEXT,
    rattachee_par TEXT,
    PRIMARY KEY (id, id_apprentissage)
);
CREATE TABLE concept (
    concept_id TEXT PRIMARY KEY,
    titre TEXT NOT NULL,
    texte TEXT NOT NULL,
    statut_reglementaire TEXT,
    verifie_le TEXT,
    sources_json TEXT NOT NULL
);
CREATE TABLE commune (
    code_insee TEXT PRIMARY KEY,
    nom TEXT NOT NULL,
    cle TEXT NOT NULL,
    code_departement TEXT,
    region TEXT,
    lat REAL,
    lon REAL
);
CREATE TABLE meta (cle TEXT PRIMARY KEY, valeur TEXT NOT NULL);
CREATE INDEX valeur_champ ON valeur(champ, session);
CREATE INDEX lieu_insee ON lieu(code_insee);
CREATE INDEX commune_cle ON commune(cle);
"""

# Tables du graphe des débouchés (contrat docs/debouches/CONTRAT-donnees-debouches.md v1.1, section 2), construites
# par `src.collect.graphe_debouches` ; les vues de lecture (`valeur_lue`, `insertion_lue`) sont écrites par ce module.
SCHEMA_GRAPHE = """
CREATE TABLE noeud (
    noeud_id TEXT PRIMARY KEY,
    type_noeud TEXT NOT NULL CHECK (type_noeud IN ('formation', 'etablissement', 'diplome_etablissement',
        'diplome_national', 'filiere', 'groupe', 'classe_seconde_annee', 'cible', 'national', 'domaine',
        'metier', 'etape')),
    libelle TEXT NOT NULL,
    type_formation TEXT,
    formation_id TEXT REFERENCES formation(id),
    cree_par_regle TEXT NOT NULL,
    attributs_json TEXT,
    CHECK ((type_noeud = 'formation') = (formation_id IS NOT NULL))
);
CREATE TABLE identifiant (
    noeud_id TEXT NOT NULL REFERENCES noeud(noeud_id),
    systeme TEXT NOT NULL,
    valeur TEXT NOT NULL,
    source_id TEXT REFERENCES source(source_id),
    PRIMARY KEY (noeud_id, systeme, valeur)
);
CREATE TABLE indicateur (
    indicateur TEXT PRIMARY KEY,
    famille TEXT NOT NULL CHECK (famille IN ('poursuite', 'insertion', 'reussite', 'capacite', 'contexte')),
    unite TEXT NOT NULL,
    type_portee TEXT NOT NULL,
    definition TEXT NOT NULL,
    ne_dit_pas TEXT NOT NULL
);
CREATE TABLE regle (
    regle_id TEXT PRIMARY KEY,
    version TEXT NOT NULL,
    nomenclature TEXT NOT NULL CHECK (nomenclature <> ''),
    description TEXT NOT NULL
);
CREATE TABLE fait (
    fait_id TEXT PRIMARY KEY,
    portee TEXT NOT NULL REFERENCES noeud(noeud_id),
    indicateur TEXT NOT NULL REFERENCES indicateur(indicateur),
    famille TEXT NOT NULL,
    valeur_num NUMERIC,
    valeur_texte TEXT,
    unite TEXT,
    horizon_mois INTEGER,
    population TEXT,
    denominateur_type TEXT CHECK (denominateur_type IN ('effectif_classe', 'candidats', 'repondants', 'sortants',
        'inscrits', 'inconnu')),
    effectif NUMERIC,
    millesime TEXT,
    methode_code TEXT,
    methode_texte TEXT,
    source_id TEXT REFERENCES source(source_id),
    cible TEXT REFERENCES noeud(noeud_id),
    origine TEXT,
    date_releve TEXT,
    derive_de TEXT,
    formule TEXT,
    statistique TEXT CHECK (statistique IN ('mediane', 'moyenne', 'q1', 'q3', 'taux', 'effectif', 'nombre', 'texte')),
    primes TEXT CHECK (primes IN ('avec', 'sans', 'non_dit')),
    domaine_portee TEXT,
    comparateur TEXT NOT NULL DEFAULT '=' CHECK (comparateur IN ('=', '>=', '<=', 'environ')),
    periode_debut TEXT,
    periode_fin TEXT,
    voie_admission TEXT,
    ligne_regroupement INTEGER NOT NULL DEFAULT 0,
    groupe_parent TEXT,
    double_comptage_possible INTEGER NOT NULL DEFAULT 0,
    denombre_par_nous INTEGER NOT NULL DEFAULT 0,
    non_diffuse INTEGER NOT NULL DEFAULT 0 CHECK (non_diffuse IN (0, 1)),
    fin_observation INTEGER,
    courant INTEGER NOT NULL CHECK (courant IN (0, 1)),
    CHECK (non_diffuse = 1 OR valeur_num IS NOT NULL OR valeur_texte IS NOT NULL),
    CHECK (non_diffuse = 0 OR (valeur_num IS NULL AND valeur_texte IS NULL))
);
CREATE TABLE lien (
    de TEXT NOT NULL REFERENCES noeud(noeud_id),
    vers TEXT NOT NULL REFERENCES noeud(noeud_id),
    nature TEXT NOT NULL CHECK (nature IN ('releve_de', 'mene_a_observe', 'mene_a_reglementaire',
        'compatible_reglementaire', 'alimente', 'sous_domaine_de', 'affiche_comme', 'rangee_dans',
        'accessible_avec', 'rncp_vise', 'poursuite_possible', 'poursuite_site', 'poursuite_onisep')),
    statut TEXT NOT NULL CHECK (statut IN ('exact_code', 'propose', 'valide', 'rejete')),
    regle_id TEXT NOT NULL REFERENCES regle(regle_id),
    regle_version TEXT NOT NULL,
    relu_par TEXT,
    relu_le TEXT,
    preuve TEXT,
    motif TEXT,
    ordre INTEGER,
    raison_affichee TEXT,
    -- Domaines (contrat v1.3, 2.5 et 16) : le rôle d'un rangement, et seulement d'un rangement.
    role TEXT CHECK (role IN ('principal', 'secondaire')),
    -- Fil des maths (contrat v1.5, 2.2) : la source dont le lien est lu, quand le lien est lui-même l'information
    -- (compatibilité d'un texte officiel, mention d'une fiche) ; nulle pour un lien qui ne fait que porter des faits.
    source_id TEXT REFERENCES source(source_id),
    PRIMARY KEY (de, vers, nature),
    CHECK ((nature = 'rangee_dans') = (role IS NOT NULL))
);
CREATE TABLE compatibilite (
    indicateur TEXT NOT NULL REFERENCES indicateur(indicateur),
    type_source TEXT NOT NULL,
    type_formation TEXT NOT NULL,
    espace TEXT NOT NULL,
    autorise INTEGER NOT NULL CHECK (autorise = 1),
    PRIMARY KEY (indicateur, type_source, type_formation, espace)
);
CREATE TABLE compatibilite_domaine (
    systeme TEXT NOT NULL,
    discipline TEXT NOT NULL,
    domaine TEXT NOT NULL,
    statut TEXT NOT NULL CHECK (statut IN ('concorde', 'suppose')),
    note TEXT,
    PRIMARY KEY (systeme, discipline, domaine)
);
CREATE TABLE projection_lecture (
    indicateur TEXT NOT NULL REFERENCES indicateur(indicateur),
    horizon_mois INTEGER,
    cible TEXT NOT NULL CHECK (cible IN ('valeur', 'insertion')),
    colonne TEXT NOT NULL,
    ordre INTEGER NOT NULL,
    PRIMARY KEY (indicateur, horizon_mois, cible)
);
CREATE INDEX lien_de ON lien(de);
CREATE INDEX fait_portee ON fait(portee);
"""

# Clés primaires des tables du graphe : ordre d'écriture et empreinte canonique (src.base_c.CLES).
CLES_GRAPHE = {
    "noeud": ("noeud_id",), "identifiant": ("noeud_id", "systeme", "valeur"), "indicateur": ("indicateur",),
    "regle": ("regle_id",), "fait": ("fait_id",), "lien": ("de", "vers", "nature"),
    "compatibilite": ("indicateur", "type_source", "type_formation", "espace"),
    "compatibilite_domaine": ("systeme", "discipline", "domaine"),
    "projection_lecture": ("indicateur", "horizon_mois", "cible"),
}

# Clés primaires par table : ordre d'insertion et empreinte canonique.
CLES = {
    "source": ("source_id",), "champ": ("champ",), "formation": ("id",), "lieu": ("id", "rang"),
    "valeur": ("id", "champ", "session"),
    "alternance_lien": ("id", "id_apprentissage"), "concept": ("concept_id",),
    "commune": ("code_insee",), "meta": ("cle",),
}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Distance à vol d'oiseau entre deux points, en kilomètres (sphère de rayon 6 371 km)."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * RAYON_TERRE_KM * math.asin(math.sqrt(min(1.0, h)))


_DEP_TROIS_CHIFFRES = re.compile(r"0(\d\d|2[AB])")


def normaliser_departement(code: str | None) -> str | None:
    """Code département au format du COG : « 044 » -> « 44 », « 1 » -> « 01 », « 974 » inchangé.

    Le jeu Parcoursup apprentissage écrit la métropole sur trois chiffres (mesure du 23/09/2026 :
    442 fiches d'apprentissage sur 526 sans code INSEE à cause de cette forme).
    """
    if code is None:
        return None
    d = str(code).strip()
    if _DEP_TROIS_CHIFFRES.fullmatch(d):
        return d[1:]
    if d.isdigit() and len(d) == 1:
        return d.zfill(2)
    return d or None


def _par_espace(texte: str) -> dict[str, str]:
    if not texte:
        return {}
    if "=" not in texte.split(" ", 1)[0]:
        return {"*": texte}
    return dict(part.split("=", 1) for part in texte.split("|"))


def montre_au_modele(regle: str, espace: str, session: str) -> bool:
    """Un chiffre sort-il vers le modèle (et donc l'élève) ? Règle de la table `champ` (concordance du 25/09,
    results/concordance/CONTRAT.md) : par espace, « 1 » (toutes sessions), « 0 » (jamais) ou une liste de sessions
    (« 2023,2024 »). Un espace absent de la règle n'est pas montré : un oubli cache au lieu d'exposer un doublon."""
    r = _par_espace(regle)
    v = r.get(espace, r.get("*"))
    if v is None or v == "0":
        return False
    return v == "1" or session in v.split(",")


def libelle_page(texte: str, espace: str) -> str:
    """Libellé exact de la page publique pour cet espace (vide si le chiffre vient de l'open data)."""
    r = _par_espace(texte)
    return r.get(espace, r.get("*", ""))
