"""V3b couche 1, commit C2 : diplômes visés et à grade des écoles privées dans la base (CONCEPTION-couche-1.md ;
PLAN-construction-couche1.md, section 1).

ÉCRIT ET TESTÉ HORS BRANCHEMENT (arbitrage de Jarvis du 18/11) : `base_etape_c.py` ne l'appelle pas encore. Il lit les
seules tables relues et gelées de `data/reference/` (C1) et écrit, sur le modèle du lot Dauphine
(`sites_universite.py`), dans les listes de la construction (`formations`, `lieux`, `valeurs`) :
- l'**enrichissement** des fiches Parcoursup rattachées par la table relue (`rattache_nomme`, `rattache_probable`) ;
- les **fiches neuves** `univ:e…`, une par porte d'entrée (D8), pour les entrées en cours d'études et les lignes
  `aucune_fiche` ; jamais pour une ligne `hors_base`, `meme_action` ou `non_departage` ;
- les **noms de recherche** (alias : intitulé Onisep, titre RNCP, sigle), lus par l'index des outils (B517) ;
- les champs `ecole_*` du contrat de `controles_v3b.py`, déclarés dans `CHAMPS`, et leurs sources dans `SOURCES`.

Leviers (règle 9) : `ORIENTIA_SABOTAGE_C=<nom>` casse la propriété DANS la construction ; le contrôle de
`controles_v3b.LEVIERS` correspondant doit rougir (`tests/test_ecoles_v3b.py`).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from collections import Counter, defaultdict

from src.collect import controles_v3b as C
from src.collect.communes import cle_nom

S_ONISEP = "onisep_ideo_actions_es_20261020"
S_RNCP = "rncp_export_2026_11_17"
S_PLACES = "mesr_places_concours_2026"
S_INSERSUP = "insersup_vises_2026_11_18"
NEUVES = {"aucune_fiche", "entree_en_cours_d_etudes"}
INCOHERENT = ("Le document officiel des places 2026 donne des chiffres qui se contredisent pour ce programme : "
              "à vérifier auprès de l'école.")
ENTREE = {"L1": "après le bac", "L2": "après un bac+1", "L3": "après une prépa ou un bac+2", "M1": "après un bac+3",
          "M2": "après un bac+4"}
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre",
        "décembre"]

SOURCES = [
    {"source_id": S_ONISEP, "libelle": "Onisep, Idéo-Actions de formation initiale, enseignement supérieur (version du "
     "20/10/2026)", "url": "https://www.onisep.fr", "licence": "ODbL", "collecte": "2026-11-17", "sha256": None,
     "lignes": None, "niveau": "etat", "licence_statut": "ouverte", "licence_etablie": 1,
     "licence_motif": "ODbL, comme les autres jeux Idéo de la base"},
    {"source_id": S_RNCP, "libelle": "France compétences, export du Répertoire national des certifications "
     "professionnelles (RNCP) du 17/11/2026", "url": "https://www.data.gouv.fr", "licence": "Licence ouverte",
     "collecte": "2026-11-17", "sha256": None, "lignes": None, "niveau": "etat", "licence_statut": "ouverte",
     "licence_etablie": 1, "licence_motif": "même jeu que la source rncp_export_2026_10 de la base"},
    {"source_id": S_PLACES, "libelle": "Ministère de l'Enseignement supérieur, nombre de places offertes au titre de la "
     "session de concours 2026 par les établissements techniques privés et consulaires (PDF du 20/02/2026)",
     "url": "https://www.enseignementsup-recherche.gouv.fr/sites/default/files/2026-02/nombre-de-places-aux-concours-"
            "2026-offertes-par-les-tablissements-d-enseignement-sup-rieures-techniques-priv-es-et-consulaires-2026--"
            "39467.pdf",
     "licence": "etalab-2.0", "collecte": "2026-11-17",
     "sha256": "0a542fe190aa177ccb9118130b18da96d9a0a99f787c051d4af484ff9b509dde", "lignes": None, "niveau": "etat",
     "licence_statut": "ouverte", "licence_etablie": 1,
     "licence_motif": "etalab-2.0 par défaut : pied de page du site (« Sauf mention contraire, tous les contenus de ce "
                      "site sont sous licence etalab-2.0 ») et mentions légales publiées le 01/07/2026 (« Les données "
                      "publiques détenues ou produites par le ministère [...] sont mis à disposition par défaut selon les "
                      "termes de la licence ouverte » ; exceptions écrites : visuels crédités, marques et logos) ; le PDF "
                      "(texte et métadonnées) ne porte aucune mention contraire ; fichier servi par le site identique à "
                      "la copie lue (sha256 vérifié le 18/11/2026). Même raisonnement que annexe_compat_licence_master_2026"},
    {"source_id": S_INSERSUP, "libelle": "Ministère de l'Enseignement supérieur, InserSup, diplômes visés et à grade des "
     "écoles (export du 18/11/2026)", "url": "https://data.enseignementsup-recherche.gouv.fr", "licence": "Licence ouverte",
     "collecte": "2026-11-18", "sha256": None, "lignes": None, "niveau": "etat", "licence_statut": "ouverte",
     "licence_etablie": 1, "licence_motif": "même producteur et même licence que la source insersup de la base"},
]


def _champ(champ, unite, type_valeur, libelle, definition, ne_dit_pas, espaces="psup,univ"):
    return {"champ": champ, "espaces": espaces, "types": "", "sessions": "-", "parent": "", "unite": unite,
            "type_valeur": type_valeur, "portee": "formation", "nom_officiel": "", "chemin_corpus": "",
            "libelle": libelle, "definition": definition, "ne_dit_pas": ne_dit_pas, "montre_au_modele": "1",
            "libelle_page": ""}


# Une seule définition par champ ; la phrase propre à la fiche vit dans la valeur (sonde du 18/11).
CHAMPS = [
    _champ("ecole_cle", "", "texte", "Clé V3b", "Identifiant de l'action de formation Onisep et de son lieu.", "Rien d'affichable."),
    _champ("ecole_porte", "", "texte", "Porte d'entrée", "Année d'entrée dans le cursus (L1 à M2).", "Le niveau de sortie.",
           espaces="univ"),
    _champ("ecole_entree", "", "texte", "Entrée et durée", "Après quoi on y entre, pour combien d'années, à quel niveau "
           "on en sort (Onisep).", "Les conditions d'admission ; les épreuves."),
    _champ("ecole_rncp", "", "texte", "Code RNCP", "Code de la fiche RNCP du diplôme.", "Une note de qualité."),
    _champ("ecole_rncp_type", "", "texte", "Type RNCP", "Diplôme visé, avec ou sans grade, ou conférant un grade.",
           "Un classement de l'école."),
    _champ("ecole_rncp_fin", "", "texte", "Fin de l'enregistrement RNCP", "Date de fin de la fiche RNCP (visa ou grade).",
           "Une date à annoncer : à donner seulement si l'élève la demande (D2)."),
    _champ("ecole_valeur_diplome", "", "texte", "Ce que vaut le diplôme", "Ce que le contrôle de l'État donne ou non "
           "(même valeur qu'une licence ou qu'un master, ou validation des études).", "Que l'école est « reconnue »."),
    _champ("ecole_prix_total", "eur", "nombre", "Prix du cursus", "Total publié par l'Onisep pour le cursus.",
           "Le logement, le matériel ; un prix en apprentissage."),
    _champ("ecole_prix", "eur", "nombre", "Prix moyen par an", "Total de l'Onisep divisé par la durée, arrondi.",
           "Le prix d'une année donnée."),
    _champ("ecole_places_2026", "places", "texte", "Places 2026 par porte d'entrée", "Places de la session de concours "
           "2026 par voie, d'après le document du ministère (programme et école, sans campus).",
           "Les épreuves, les dates ; les places d'un vœu Parcoursup."),
    _champ("ecole_delivre_par", "", "texte", "Délivré par", "École qui délivre le diplôme préparé dans ce lieu.",
           "Que le lieu délivre le diplôme."),
    _champ("ecole_devenir_12m", "", "texte", "Que deviennent les diplômés", "InserSup, 12 mois après : emploi salarié en "
           "France, poursuite d'études, autre situation, en parts des diplômés.", "Un taux d'emploi brut ; l'emploi à "
           "l'étranger ou à son compte."),
]


def sabotage() -> str | None:
    return os.environ.get("ORIENTIA_SABOTAGE_C") or None


# Leviers de la construction (ORIENTIA_SABOTAGE_C), ajoutés à `base_etape_c.SABOTAGES` au branchement (sans quoi
# `main` refuse le levier). Le contrôle qui doit rougir est dans `controles_v3b.LEVIERS` ; `tests/test_ecoles_v3b.py`
# vérifie que chaque levier lu par ce module et par `concours_v3b` figure ici. `lieu_incoherent_ignore` (M16) est déjà
# un levier de la base : ce module le lit aussi, pour ses fiches neuves.
SABOTAGES = {
    "reco_sans_rncp": "V3b T-V3B-RECO : valeur du diplôme posée sans code RNCP",
    "echeance_affichee": "V3b T-V3B-ECHEANCE : date de fin du RNCP écrite dans la phrase de valeur",
    "mot_reconnue": "V3b T-V3B-MOTS : « reconnue par l'État » dans la phrase de valeur",
    "rattache_par_lieu": "V3b T-V3B-RATTACHE : fiche Parcoursup rattachée par le lieu seul",
    "doublon_neuve": "V3b T-V3B-DOUBLON : fiche neuve pour une ligne hors base",
    "prix_incoherent_garde": "V3b T-V3B-PRIX : prix incohérent gardé",
    "prix_un_an_moyenne": "V3b A4 (19/11) : prix d'un cursus d'un an divisé par 1 et arrondi, comme avant",
    "prix_premiere_annee_moyenne": "V3b T-V3B-PRIX : prix de première année pris pour la moyenne annuelle",
    "places_autre_ecole": "V3b T-V3B-PLACES : places d'une autre école prêtées au lieu",
    "places_autre_campus": "V3b T-V3B-CAMPUS : places d'un campus nommé données à un autre campus",
    "total_et_parties": "V3b T-V3B-TOTAL : un total et ses parties rendus comme portes distinctes",
    "incoherent_affiche": "V3b T-V3B-INCOHERENT : nombres d'une ligne qui se contredit affichés",
    "places_portee_tue": "V3b T-V3B-PORTEE : places pour toute l'école sans le dire",
    "entree_absente": "V3b T-V3B-ENTREE : fiche sans « après quoi on y entre »",
    "devenir_soeur_ignore": "B647 : fiche sans ligne relue laissée sans le devenir de ses sœurs du même RNCP (comme avant)",
    "concours_compte_large": "V3b T-V3B-CONCOURS : porte comptée dans la banque sans la nommer",
    "tiers_par_siren": "V3b T-V3B-TIERS : « délivré par » tiré du SIREN",
    "taux_brut_seul": "V3b T-V3B-EMPLOI : taux d'emploi brut seul",
    "construction_a_blanc": "V3b T-V3B-CANONIQUE : couche 1 non construite (témoin canonique)",
    "source_non_exposee": "V3b T-V3B-LICENCE : source du lot hors des licences exposées (la construction échoue)",
    "programme_debut_porte": "V3b T-V3B-ANNEE : début du programme pris à l'entrée de la fiche",
    "prix_couverture_ignoree": "V3b T-V3B-PRIX : total qui ne couvre pas le cursus divisé par la durée",
    "alias_sans_lieu": "V3b T-V3B-ALIAS : le nom du lieu Onisep absent des noms de recherche",
}


def _date_longue(fin: str) -> str:
    j, m, a = fin.split("/")
    return f"{'1er' if j == '01' else int(j)} {MOIS[int(m) - 1]} {a}"


def _euros(n: float) -> str:
    return f"{int(n):,}".replace(",", " ")


def phrase_valeur(a: dict, sab: str | None = None) -> str:
    """D3, D4 et D2 (CONCEPTION, sections 6 et 9) : ce que vaut le diplôme, puis le mot officiel et la date, à ne
    donner que si l'élève le demande."""
    t, n, fin = a["rncp_type"], a["sortie_bac_plus"], _date_longue(a["rncp_fin"])
    if "licence" in t.lower():
        quoi = ("il est contrôlé par l'État et il a la même valeur qu'une licence. Avec lui, on peut candidater en "
                "master, à l'université comme en école")
    elif "master" in t.lower():
        quoi = "il est contrôlé par l'État et il a la même valeur qu'un master"
    elif n >= 5:
        quoi = ("il est contrôlé par l'État, au niveau bac+5, mais il n'a pas la valeur d'un master. Pour reprendre des "
                "études à l'université, il faut demander une validation de ses études : l'université examine le dossier, "
                "parfois avec un entretien, et décide (Code de l'éducation, D. 613-38 à D. 613-45)")
    else:
        quoi = (f"il est contrôlé par l'État, au niveau bac+{n}, mais il n'a pas la valeur d'une licence. Pour entrer en "
                "master à l'université, il faut demander une validation de ses études : l'université examine le dossier, "
                "parfois avec un entretien, et décide (Code de l'éducation, D. 613-38 à D. 613-45)")
    mot = {"Diplôme visé grade de licence": "diplôme visé, conférant le grade de licence, visa et grade accordés",
           "Diplôme visé grade de master": "diplôme visé, conférant le grade de master, visa et grade accordés",
           "Diplôme visé": "diplôme visé, sans grade,",
           "Diplôme conférant le grade de Licence": "diplôme conférant le grade de licence,",
           "Diplôme conférant le grade de Master": "diplôme conférant le grade de master,"}[t]
    if sab == "mot_reconnue":
        quoi = "c'est une école reconnue par l'État ; " + quoi
    if sab == "echeance_affichee":
        quoi += f", jusqu'au {fin}"
    return (f"{quoi[0].upper()}{quoi[1:]} ({a['rncp']}). Mot officiel et date, {C.MARQUE_DEMANDE} : {mot} "
            f"jusqu'au {fin}.")


class EcolesV3b:
    """Ajoute la couche 1 aux listes de la construction. `g` (graphe) facultatif : sans lui, les alias sont gardés dans
    `self.alias` (base de travail, tests)."""

    def __init__(self, formations: list[dict], lieux: list[dict], valeurs: list[dict], t: dict | None = None, g=None,
                 communes: list[dict] | None = None, centres: dict[str, dict] | None = None):
        """`communes` : lignes de la table `commune` de la construction (code_insee, nom, code_departement) ; la recherche
        par ville et par département lit `lieu.code_insee` et `lieu.code_departement` (outils.py) : sans eux, une fiche
        neuve ne sortirait d'aucune recherche par lieu.
        `centres` : communes de geo.api.gouv.fr par code INSEE (Constructeur.centres), pour la règle M16 de la PR B
        (`base_etape_c.lieu_a_verifier`) : elle n'est appliquée qu'aux lieux Parcoursup, à leur création ; une fiche
        neuve de la couche 1 la passe ici. Sans `centres` (base de travail, tests), aucun lieu n'est marqué."""
        self.formations, self.lieux, self.valeurs, self.g = formations, lieux, valeurs, g
        self.centres = centres or {}
        self.communes = {(cle_nom(c["nom"]), c["code_departement"]): c for c in (communes or [])}
        self.t = t or C.tables()
        self.par_id = {f["id"]: f for f in formations}
        self.sabotage = sabotage()
        self.comptes: Counter = Counter()
        self.alias: list[tuple[str, str, str]] = []
        self.cles: list[tuple[str, str, str]] = []
        self.nouvelles: list[dict] = []                 # fiches neuves, à ranger par graphe_domaines
        # Nœud de chaque fiche neuve (le moteur ne charge les fiches `univ` que par `JOIN noeud`, mesure du 18/11 dans
        # `outils.py`) : écrit dans le graphe de la construction, et gardé ici pour la base de travail.
        self.noeuds: list[dict] = []
        self.concours_noeuds: list[dict] = []
        self.concours_ids: list[dict] = []
        self.ids_par_cle: dict[str, list[str]] = {}

    # ── fiches et valeurs
    def _valeur(self, id_, champ, num=None, texte=None, unite=None, source=S_ONISEP, ident=None, selon=None,
                raison=None):
        dispo = num is not None or texte is not None
        self.valeurs.append({"id": id_, "champ": champ, "session": "-", "valeur_num": num, "valeur_texte": texte,
                             "unite": unite, "statut": "disponible" if dispo else "non_disponible",
                             "raison": None if dispo else raison, "source_id": source if dispo else None,
                             "millesime": None, "identifiant_source": ident if dispo else None,
                             "rattachement": selon, "portee": "formation"})

    # Rangement des fiches neuves (refus du 18/11 par T-PRINCIPAL, arbitrage de Jarvis du 18/11) : le domaine donne un
    # code de règle `V3B-NSF-<groupe>` que `graphe_domaines.Rangement` range par `regles_par_type.csv`, comme toute fiche
    # « autre » ; `V3B-AUCUN` porte la marque domaine_non_precise (B263). Le motif lisible va dans les attributs du noeud.
    REGLE_AUCUN = "V3B-AUCUN"

    def _groupe_uai(self, uai: str) -> str | None:
        """Groupe NSF du rangement principal des fiches Parcoursup du même UAI, s'il est unique (graphe déjà rangé)."""
        if self.g is None:
            return None
        if not hasattr(self, "_principaux"):
            self._principaux: dict[str, set] = defaultdict(set)
            for (de, vers, nature), r in self.g.lien.items():
                if nature == "rangee_dans" and r.get("role") == "principal" and r.get("statut") != "rejete":
                    self._principaux[de].add(vers)
        postes = set().union(*[self._principaux.get(f["id"], set()) for f in self.formations
                               if f.get("uai") == uai and f["espace"] == "psup"])
        if len(postes) == 1 and next(iter(postes)).startswith("dom:nsf:grp:"):
            return next(iter(postes)).rsplit(":", 1)[1]
        return None

    def _domaine(self, a: dict) -> tuple[str, str, str]:
        """(domaine, code de règle, motif)."""
        if a["famille_onisep"] == "école de commerce":
            return "eco_gestion", "V3B-NSF-310", "école de commerce (Onisep) : groupe 310, celui de la règle EG-ECOLE"
        doms = Counter(f["domaine"] for f in self.formations if f.get("uai") == a["uai"] and f["espace"] == "psup")
        if len(doms) == 1:
            d = next(iter(doms))
            grp = self._groupe_uai(a["uai"])
            if self.g is not None and grp is None:
                raise ValueError(f"{a['cle']} : domaine {d} tiré du même UAI, sans groupe NSF unique pour le ranger")
            return d, f"V3B-NSF-{grp}" if grp else self.REGLE_AUCUN, \
                f"domaine et groupe NSF des fiches Parcoursup du même UAI ({d}, {grp})"
        dec = self.t["domaines_neuves"].get(f"{a['AF']}|{a['uai']}")
        if dec and dec["domaine"] != "non_precise":
            self.comptes["domaine_par_nsf"] += 1
            m = re.search(r"\((\d{3})", dec["motif"])
            if not m:
                raise ValueError(f"{a['cle']} : motif de v3b_domaines_neuves.csv sans groupe NSF : {dec['motif']!r}")
            return dec["domaine"], f"V3B-NSF-{m.group(1)}", f"{dec['motif'][:120]} (table relue, arbitrage de Jarvis du 18/11)"
        self.comptes["domaine_non_calcule"] += 1
        return "non_precise", self.REGLE_AUCUN, "domaine non calculé (" + (dec["motif"][:120] if dec else "aucune règle") + ")"

    def _commune(self, a: dict) -> dict | None:
        """Commune du lieu Onisep : nom et département tiré du code postal (97x, 98x sur trois chiffres ; Corse 2A ou
        2B). Introuvable : None, compté, jamais deviné."""
        cp = (a["geo"]["code_postal"] or "").strip()
        deps = [cp[:3]] if cp[:2] in ("97", "98") else ["2A", "2B"] if cp[:2] == "20" else [cp[:2]]
        for d in deps:
            c = self.communes.get((cle_nom(a["commune"]), d))
            if c:
                return c
        self.comptes["commune_non_resolue"] += 1
        return None

    def _neuve(self, cle: str, a: dict) -> str:
        porte = a["porte"]
        id_ = "univ:e" + hashlib.sha1(f"{a['AF']}|{a['uai']}|{a['rncp']}|{porte}".encode()).hexdigest()[:10]
        dom, regle, motif = self._domaine(a)
        commerce = a["famille_onisep"] == "école de commerce"
        tl = (f"École de commerce, admission {ENTREE[porte]}" if commerce else
              "École spécialisée, diplôme à grade" if "grade" in a["rncp_type"].lower() else
              "École spécialisée, diplôme visé")
        statut = "Public" if a["statut_lieu"] == "public" else "Privé"
        self.formations.append({
            # Nom de l'école d'abord (retour de Matteo 15742, décision de Jarvis du 18/11) : la ligne de recherche et la
            # fiche commencent par l'école.
            "id": id_, "espace": "univ", "identifiant_source": cle, "intitule": f"{a['lieu']} : {a['intitule_onisep']}, "
            f"entrée {ENTREE[porte]}", "etablissement": a["lieu"], "uai": a["uai"], "statut": statut,
            "statut_detaille": a["statut_lieu"], "type": "autre", "type_libelle": tl, "filiere": None,
            "specialite": None, "apprentissage": 0, "selectivite": None, "domaine": dom, "domaine_regle": regle,
            "region_academique": None, "lien_officiel": a["page_onisep_formation"], "derniere_session": "-"})
        self.par_id[id_] = self.formations[-1]
        self.nouvelles.append(self.formations[-1])
        attributs = {"nature": "ecole", "annee": porte, "selon": "selon l'Onisep et le RNCP", "cle": cle,
                     "domaine_motif": motif}
        self.noeuds.append({"noeud_id": id_, "type_noeud": "formation", "libelle": self.formations[-1]["intitule"],
                            "type_formation": "autre", "formation_id": id_, "cree_par_regle": "V3B_COUCHE1",
                            "attributs_json": json.dumps(attributs, ensure_ascii=False, sort_keys=True)})
        if self.g is not None:
            self.g.ajouter_noeud(id_, "formation", self.formations[-1]["intitule"], "V3B_COUCHE1", type_formation="autre",
                                 formation_id=id_, attributs=attributs)
        # T-UNIV-CLE (refus du 18/11, arbitrage de Jarvis) : une fiche `univ` porte sa clé ; celle d'une école est la
        # ligne de la table relue et sa porte. Levier `v3b_ecole_sans_cle` (controles_v3b.SABOTAGES_CONTROLE).
        self.cles.append((id_, "cle_ecole_v3b", f"{a['AF']}|{a['uai']}|{a['rncp']}|{porte}"))
        if self.g is not None:
            self.g.ajouter_identifiant(id_, "cle_ecole_v3b", self.cles[-1][2], S_ONISEP)
        geo, com = a["geo"], self._commune(a)
        precision = "formation" if geo["lat"] is not None else "non_disponible"
        if precision == "formation" and com and self.sabotage != "lieu_incoherent_ignore":
            from src.collect.base_etape_c import PRECISION_A_VERIFIER, lieu_a_verifier     # M16 (PR B), seuil 30 km
            if lieu_a_verifier(geo["lat"], geo["lon"], self.centres.get(com["code_insee"]), com["code_departement"]):
                precision = PRECISION_A_VERIFIER
                self.comptes["lieux_point_loin_de_la_commune"] += 1
        self.lieux.append({"id": id_, "rang": 1, "libelle": a["lieu"], "commune": a["commune"],
                           "code_insee": com and com["code_insee"], "arrondissement": None,
                           "code_departement": com and com["code_departement"], "departement": geo["departement"],
                           "region": geo["region"], "academie": geo["academie"], "lat": geo["lat"], "lon": geo["lon"],
                           "precision_geo": precision, "source_id": S_ONISEP})
        self._valeur(id_, "ecole_porte", texte=porte, ident=a["AF"], selon="selon l'Onisep")
        self.comptes["fiches_neuves"] += 1
        return id_

    def communes_de_ligne(self, n: int, ec: dict) -> set[str]:
        """Communes des lieux de la couche 1 qui reçoivent la ligne de places n (même diplôme, école de la ligne)."""
        if not hasattr(self, "_communes_ligne"):
            self._communes_ligne = {}
        if n not in self._communes_ligne:
            rncp = self.t["places"][n][0]["rncp"]
            self._communes_ligne[n] = {a["commune"] for a in self.t["actions"].values() if a["rncp"] == rncp
                                       and re.search(ec["motif_lieu"], a["lieu"])
                                       and (not ec["motif_commune"] or re.match(ec["motif_commune"], a["commune"]))}
        return self._communes_ligne[n]

    def programme(self, n: int, ec: dict) -> tuple[int | None, int | None]:
        """(début, sortie) du programme de la ligne de places n, en années après le bac. Relecture d'affichage du 18/11
        (E-03) : le document numérote les admissions sur titres par année DU PROGRAMME. Annexe 2 (programmes grande
        école, voie des prépas) : l'année 1 suit une prépa, début à bac+2. Annexes 3 à 5 : la plus petite entrée des
        actions de la couche 1 qui reçoivent la ligne (même diplôme, école de la ligne). Mesure du 18/11 sur la base
        79210ffe1ff4 : 21 libellés du document qui écrivent « Bac+N » sur 21 retombent sur début + année - 1 (4 faux
        avec la plus petite entrée seule, tous à l'annexe 2). Levier `programme_debut_porte` : l'entrée de la fiche."""
        actions = [x for x in self.t["actions"].values() if x["rncp"] == self.t["places"][n][0]["rncp"]
                   and re.search(ec["motif_lieu"], x["lieu"])
                   and (not ec["motif_commune"] or re.match(ec["motif_commune"], x["commune"]))]
        entrees = [x["entree_bac_plus"] for x in actions if x.get("entree_bac_plus") is not None]
        sorties = [x["sortie_bac_plus"] for x in actions if x.get("sortie_bac_plus") is not None]
        debut = 2 if int(self.t["places"][n][0]["annexe"]) == 2 else (min(entrees) if entrees else None)
        return debut, (max(sorties) if sorties else None)

    def _places(self, a: dict) -> list[dict]:
        out = []
        for n, ec in self.t["places_ecoles"].items():
            lignes = self.t["places"][n]
            incoherent = lignes[0].get("incoherent") and self.sabotage != "incoherent_affiche"
            if lignes[0]["statut"] != "lie" or lignes[0]["rncp"] != a["rncp"]:
                continue
            if self.sabotage != "places_autre_ecole" and not (
                    re.search(ec["motif_lieu"], a["lieu"])
                    and (not ec["motif_commune"] or re.match(ec["motif_commune"], a["commune"]))):
                continue
            if incoherent:
                # Décision de Jarvis (18/11) : le document officiel se contredit pour ce programme (une partie dépasse le
                # nombre déclaré) ; aucun de ses nombres n'est affiché, la fiche renvoie à l'école.
                out.append({"n": n, "page": int(lignes[0]["page"]), "incoherent": True, "texte": INCOHERENT})
                continue
            for x in lignes:
                # B528 : une porte qui nomme un campus ne va qu'à la fiche de ce campus (levier `places_autre_campus`).
                if x.get("campus") and not C.meme_campus(x["campus"], a["commune"]) \
                        and self.sabotage != "places_autre_campus":
                    continue
                if x["nombre"]:
                    debut, sortie = ((a.get("entree_bac_plus"), a.get("sortie_bac_plus"))
                                     if self.sabotage == "programme_debut_porte" else self.programme(n, ec))
                    out.append({"n": n, "page": int(x["page"]), "colonne": x["porte_colonne"],
                                "libelle": x["porte_libelle"], "nombre": int(x["nombre"]), "annexe": int(x["annexe"]),
                                "debut_programme": debut, "sortie_programme": sortie})
                    # Revue des 20 fiches (Jarvis, 18/11) : une ligne qui va à plusieurs lieux de l'école sans nommer de
                    # campus donne les places du programme pour toute l'école ; la fiche le dit (levier
                    # `places_portee_tue`).
                    if (not x.get("campus") and len(self.communes_de_ligne(n, ec)) > 1
                            and self.sabotage != "places_portee_tue"):
                        out[-1]["toute_ecole"] = True
                    # Total et répartition (relecture indépendante du 18/11, règle de Jarvis) : le rôle suit la porte,
                    # jamais un total et ses parties présentés comme des portes distinctes (levier `total_et_parties`).
                    if x.get("role") and self.sabotage != "total_et_parties":
                        out[-1]["role"] = x["role"]
                    if x.get("campus"):
                        out[-1]["campus"] = x["campus"]
                elif x["porte_libelle"].startswith("non communiqué"):
                    # « NC » du document : l'école ne communique pas ce chiffre ; ni zéro ni blanc (Jarvis, 18/11).
                    out.append({"n": n, "page": int(x["page"]), "colonne": x["porte_colonne"],
                                "libelle": x["porte_libelle"], "nombre": None, "non_communique": True})
        return out

    def _devenir(self, cle: str, a: dict) -> dict | None:
        c, v = C.couple_insersup(self.t, cle), self.t["tiers"].get(cle)
        provenance = None
        if c is None and self.sabotage != "devenir_soeur_ignore":
            # B647 (ordre 2026-11-30-2035) : sans ligne relue pour la fiche, la ligne unique de ses sœurs du même RNCP
            # (controles_v3b.couple_soeur, qui écarte D6 et les sœurs à lignes différentes). Levier `devenir_soeur_ignore`.
            s = C.couple_soeur(self.t, cle)
            if s is not None:
                c, provenance = s[:3], {"rncp": a["rncp"], "cle": s[3]}
        if c is None or (v and v["verdict"] == "autre_ecole"):
            return None                       # pas de ligne relue ; ou une autre école délivre (D6)
        e = self.t["insersup"][f"{c[1]}|{c[2]}"]
        if e["statut"] != "publie":
            return None
        if self.sabotage == "taux_brut_seul":
            return {"taux_brut_sortants": e["taux_brut_sortants"], "uai": e["uai"], "diplome": e["diplome"]}
        d = {k: e[k] for k in ("part_emploi_sal_fr", "part_poursuite", "part_autre", "diplomes", "promo")}
        d.update({"uai": e["uai"], "diplome": e["diplome"]})
        if "salaire_median_12" in e:
            d["salaire_median_12"] = e["salaire_median_12"]
        if e["uai"] != a["uai"]:
            d["mention"] = C.MENTION_TOUS_CAMPUS        # B523, Matteo 15724, option A
        if provenance:
            d["provenance"] = provenance
        return d

    def _ecrire(self, id_: str, cle: str, a: dict) -> None:
        sab = self.sabotage
        rncp = "RNCP00000" if sab == "reco_sans_rncp" else a["rncp"]
        self._valeur(id_, "ecole_cle", texte=cle, ident=a["AF"], selon="selon l'Onisep")
        # Retour de Matteo (15742) : la durée manquait à la revue ; la fiche type dit d'abord « on y entre après le bac,
        # pour 4 ans ». Levier `entree_absente` (T-V3B-ENTREE).
        if sab != "entree_absente":
            an = "an" if a["duree_ans"] == 1 else "ans"
            self._valeur(id_, "ecole_entree", ident=a["AF"], selon="selon l'Onisep",
                         texte=f"On y entre {ENTREE[a['porte']]}, pour {a['duree_ans']} {an} ; on en sort à "
                               f"bac+{a['sortie_bac_plus']}.")
        self._valeur(id_, "ecole_rncp", texte=rncp, source=S_RNCP, ident=a["rncp"], selon="selon le RNCP")
        self._valeur(id_, "ecole_rncp_type", texte=a["rncp_type"], source=S_RNCP, ident=a["rncp"], selon="selon le RNCP")
        self._valeur(id_, "ecole_rncp_fin", texte=a["rncp_fin"], source=S_RNCP, ident=a["rncp"], selon="selon le RNCP")
        self._valeur(id_, "ecole_valeur_diplome", texte=phrase_valeur(a, sab), source=S_RNCP, ident=a["rncp"],
                     selon="selon le RNCP")
        p = a["prix"]
        cv = C.couverture(p, a.get("duree_ans")) if sab != "prix_couverture_ignoree" else None
        if cv:
            # C2 (relecture d'affichage du 18/11) : le total publié ne couvre que k années ; le montant annuel publié est
            # le prix, le total est dit pour ce qu'il couvre, et aucun « prix du cursus » n'est posé.
            k, x = cv
            self._valeur(id_, "ecole_prix", num=x, unite="eur", ident=a["AF"], selon="selon l'Onisep",
                         texte=C.phrase_couverture(p, a["duree_ans"], k, x))
            self.comptes["prix_total_partiel"] += 1
        elif p["statut"] == "total" and p["duree"] == 1 and sab != "prix_un_an_moyenne":
            # A4 de la vérification bornée du 19/11 : sur un cursus d'un an, pas de moyenne ; le prix publié tel quel, sans
            # arrondi ni division (« 12 500 euros pour les 1 an […] soit environ 13 000 euros par an en moyenne », 8 fiches
            # de la base 4e7f5b8c6378, depuis C2, 60edef25). Levier `prix_un_an_moyenne` : la phrase d'avant.
            self._valeur(id_, "ecole_prix", num=p["total"], unite="eur", ident=a["AF"], selon="selon l'Onisep",
                         texte=f"{_euros(p['total'])} euros pour 1 an (selon l'Onisep, tarif {p['annee_tarif']})")
            self.comptes["prix_un_an"] += 1
        elif p["statut"] == "total":
            moyen = p["moyen_an"]
            if sab == "prix_incoherent_garde" and p.get("par_an_partiel_ignore"):
                m = re.search(r"(\d[\d ]*) euros par an", p["texte_source"])
                moyen = int(m.group(1).replace(" ", "")) if m else moyen
            an = "an" if p["duree"] == 1 else "ans"
            self._valeur(id_, "ecole_prix_total", num=p["total"], unite="eur", ident=a["AF"], selon="selon l'Onisep")
            self._valeur(id_, "ecole_prix", num=moyen, unite="eur", ident=a["AF"], selon="selon l'Onisep",
                         texte=f"{_euros(p['total'])} euros pour les {p['duree']} {an} (selon l'Onisep, tarif "
                               f"{p['annee_tarif']}), soit environ {_euros(moyen)} euros par an en moyenne (le total "
                               f"divisé par {p['duree']})")
        elif p["statut"] == "premiere_annee":
            if sab == "prix_premiere_annee_moyenne":
                # Levier : la lecture d'avant, le prix de la 1re année pris pour le total du cursus.
                self._valeur(id_, "ecole_prix_total", num=p["premiere_annee"], unite="eur", ident=a["AF"])
                self._valeur(id_, "ecole_prix", num=round(p["premiere_annee"] / p["duree"]), unite="eur", ident=a["AF"])
            else:
                self._valeur(id_, "ecole_prix", num=p["premiere_annee"], unite="eur", ident=a["AF"],
                             selon="selon l'Onisep", texte=f"{_euros(p['premiere_annee'])} euros la 1re année ; "
                             f"{p['suite']} (selon l'Onisep, tarif {p['annee_tarif']})")
        elif p["statut"] == "fourchette":
            self._valeur(id_, "ecole_prix", unite="eur", ident=a["AF"], selon="selon l'Onisep",
                         texte=f"entre {_euros(p['min'])} et {_euros(p['max'])} euros pour le cursus, selon le parcours "
                               f"(selon l'Onisep, tarif {p['annee_tarif']})")
        else:
            self._valeur(id_, "ecole_prix", raison="Prix : non publié par l'Onisep pour ce lieu")
        places = self._places(a)
        if places:
            self._valeur(id_, "ecole_places_2026", texte=json.dumps(places, ensure_ascii=False), unite="places",
                         source=S_PLACES, ident=",".join(sorted({str(x["n"]) for x in places})),
                         selon="selon le document du ministère des places 2026")
        v = self.t["tiers"].get(cle)
        if (v and v["verdict"] == "autre_ecole") or (sab == "tiers_par_siren" and v and v["siren"] == "non"):
            qui = v["delivre_par"] or v["certificateurs"].split(" | ")[0]
            self._valeur(id_, "ecole_delivre_par", texte=f"Le diplôme est délivré par {qui} ; la formation a lieu à "
                         f"{a['lieu']}.", source=S_RNCP, ident=a["rncp"], selon="selon le RNCP")
        d = self._devenir(cle, a)
        if d:
            self._valeur(id_, "ecole_devenir_12m", texte=json.dumps(d, ensure_ascii=False), source=S_INSERSUP,
                         ident=f"{d['uai']}|{d['diplome']}", selon="selon InserSup")
        # Noms de recherche (B517 ; retour de Matteo 15742) : intitulé Onisep, titre RNCP, sigle du diplôme, sigle de
        # l'établissement, sous-domaines et métiers liés de l'Onisep (gelés par `geler.py`, aucun mot tapé).
        noms = {a["intitule_onisep"], a["rncp_intitule"], a["sigle_onisep"]}
        # Domaines et métiers liés de l'Onisep, à part (système `alias_metier_ecole`, arbitrage de Jarvis du 18/11) : ils
        # servent à trouver une école par des mots d'élève (trouver_formation, B517, retour de Matteo 15742), jamais au
        # filtre de discipline des recherches. Mesure du 18/11 sur 79210ffe1ff4 : « informatique » rendait 3 programmes
        # d'écoles de commerce (« informatique (généralités) ») et 9 écoles neuves (« gestionnaire de contrats
        # informatiques ») ; test B72 test_faux_voisins_inchanges[informatique] rouge (1 200 contre 1 197).
        metiers = {*a.get("domaines_onisep", []), *a.get("metiers_onisep", [])}
        # Noms DE L'ÉTABLISSEMENT, à part (système `alias_nom_ecole`) : le nom du lieu Onisep (D, relecture d'affichage du
        # 18/11, S-37 : une fiche Parcoursup enrichie garde son nom Parcoursup, « ISG Paris » ; 11 noms d'établissement
        # sur 105 introuvables le 18/11) et le sigle de l'établissement. Seuls ces noms départagent une égalité par
        # l'expression entière (outils.trouver_formation) : mesure du 18/11, les métiers liés de l'Onisep mettaient EDHEC
        # en tête de « Génie mécanique » à Villeneuve-d'Ascq (« chargé d'affaires en génie mécanique »). Levier
        # `alias_sans_lieu` : le nom du lieu n'est pas posé.
        noms_ecole = {a.get("sigle_etablissement", "")} | ({a["lieu"]} if sab != "alias_sans_lieu" else set())
        for systeme, ensemble in (("alias_recherche_ecole", noms), ("alias_nom_ecole", noms_ecole),
                                  ("alias_metier_ecole", metiers)):
            for nom in sorted(ensemble - {""}):
                self.alias.append((id_, systeme, nom))
                if self.g is not None:
                    self.g.ajouter_identifiant(id_, systeme, nom, S_ONISEP)

    def construire(self) -> None:
        if self.sabotage == "construction_a_blanc":
            return
        # Fiches des concours communs (décision 14 de Matteo, option B) : nœuds `concours:*` et leurs noms de recherche.
        from src.collect import concours_v3b as K
        table = [x for lignes in self.t["places"].values() for x in lignes]
        self.concours_noeuds, self.concours_ids = K.lignes_sqlite(K.construire(table, sabotage=self.sabotage or ""))
        if self.g is not None:
            for n in self.concours_noeuds:
                self.g.ajouter_noeud(n["noeud_id"], "etape", n["libelle"], "V3B_CONCOURS",
                                     attributs=json.loads(n["attributs_json"]))
            for i in self.concours_ids:
                self.g.ajouter_identifiant(i["noeud_id"], i["systeme"], i["valeur"], i["source_id"])
        rat = self.t["rattachements"]
        for cle, a in self.t["actions"].items():
            r = rat.get(cle)
            if r and r["statut"] in C.RATTACHE:
                ids = r["fiches"].split()
            elif self.sabotage == "rattache_par_lieu" and r and r["statut"] == "aucune_fiche":
                # Rattachement par le lieu et le niveau seuls : la fiche Parcoursup du lieu, quelle qu'elle soit.
                ids = [f["id"] for f in self.formations if f.get("uai") == a["uai"] and f["espace"] == "psup"][:1]
            elif a["rattachement"] in NEUVES or (self.sabotage == "doublon_neuve" and a["rattachement"] == "hors_base"):
                ids = [self._neuve(cle, a)]
            else:
                self.comptes[f"sans_fiche:{a['rattachement']}"] += 1
                continue
            for id_ in ids:
                if id_ not in self.par_id:
                    raise ValueError(f"{cle} : fiche {id_} rattachée mais absente de la construction")
                self._ecrire(id_, cle, a)
            self.ids_par_cle[cle] = ids
            self.comptes["lignes_ecrites"] += 1
        self.garde_licences()

    def garde_licences(self) -> None:
        """Garde bruyante (Jarvis, 18/11) : le moteur n'expose que les sources de `LICENCES_EXPOSEES` ; une valeur du lot
        sous une autre source disparaîtrait sans bruit de l'affichage. La construction échoue à la place."""
        from src.collect.graphe_debouches import LICENCES_EXPOSEES
        sources = {s["source_id"]: dict(s) for s in SOURCES}
        if self.sabotage == "source_non_exposee":
            sources[S_PLACES]["licence_statut"] = "non_etablie"
        utilisees = {v["source_id"] for v in self.valeurs if v["champ"].startswith("ecole_") and v["source_id"]}
        utilisees |= {l["source_id"] for l in self.lieux if l["id"].startswith("univ:e") and l["source_id"]}
        fautes = sorted(s for s in utilisees if s not in sources or sources[s]["licence_statut"] not in LICENCES_EXPOSEES)
        if fautes:
            raise ValueError(f"T-V3B-LICENCE : sources du lot non exposées par le moteur (filtrées sans bruit) : {fautes}")

    def bilan(self) -> dict:
        return {"comptes": dict(self.comptes), "valeurs": len([v for v in self.valeurs if v["champ"].startswith("ecole_")]),
                "alias": len(self.alias), "sabotage": self.sabotage}


def appliquer_sqlite(con, ecoles: "EcolesV3b", nouvelles_formations: list[dict], nouveaux_lieux: list[dict]) -> None:
    """Base de TRAVAIL seulement (copie de la base servie, jamais la base servie) : écrit sources, champs, fiches,
    lieux et valeurs de la couche 1. La vraie construction (C2 branché) passera par `base_etape_c`."""
    def inserer(table, lignes):
        if lignes:
            cols = list(lignes[0])
            con.executemany(f"INSERT INTO {table} ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
                            [tuple(l[c] for c in cols) for l in lignes])
    inserer("source", SOURCES)
    inserer("champ", CHAMPS)
    inserer("formation", nouvelles_formations)
    inserer("lieu", nouveaux_lieux)
    inserer("valeur", [v for v in ecoles.valeurs if v["champ"].startswith("ecole_")])
    inserer("noeud", ecoles.noeuds + ecoles.concours_noeuds)
    inserer("identifiant", ecoles.concours_ids)
    # Alias de recherche (B517) : lus par l'index du moteur à C3 ; écrits ici pour que la base de travail les porte.
    inserer("identifiant", [{"noeud_id": i, "systeme": sy, "valeur": v, "source_id": S_ONISEP}
                            for i, sy, v in ecoles.alias + ecoles.cles])
    con.commit()
