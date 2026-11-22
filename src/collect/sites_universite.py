"""Sites d'université dans la base C : lot Dauphine (ordre 2026-10-30-0840).

Contrat : `docs/universites/dauphine/lot/CONTRAT-lot-dauphine.md` (v0.2). Décisions : U2 = C lu en (a), U3 = A, U5 = C,
U8 = A (Matteo 13835, Jarvis 30/10).

Entrées : fichiers VERSIONNÉS de `docs/universites/dauphine/` seulement, jamais le cache du collecteur (hors git) :
- `inventaire_dauphine.json` (champs lus sur le site, avec l'URL et la date de chaque valeur) ;
- `lot/fiches_neuves.json` (130 fiches qui naissent, extraites par script) ;
- `lot/sources_pages.json` (une ligne par page citée : URL, sha256, date) ;
- `lot/metiers_relus.csv` (fiches métier du site, relues ; leurs noms Onisep).

L'étape est posée APRÈS toutes les autres étapes du graphe : aucune étape existante ne voit une fiche `univ:`, et la
base ne perd rien de ce qu'elle portait (le diff de base ne doit montrer que des ajouts).
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
DOSSIER = RACINE / "docs/universites/dauphine"
# Statut de licence des pages, déclaré UNE fois dans data/reference/debouches/sources_statut.csv (U8 = A) et recopié
# sur chaque ligne de page.
FAMILLE = "site_dauphine"
ETABLISSEMENT = "Université Paris Dauphine - PSL"
# Nom d'usage, pour le bouton « Voir sur le site de Dauphine » (Matteo 13863 : tiré de la donnée, pas écrit dans le
# front). Le site se nomme lui-même « Dauphine-PSL » (fiches lues le 22/10, ex. « la Licence Mathématiques-Informatique
# de Dauphine-PSL ») ; « Dauphine » est le libellé choisi par Matteo.
NOM_USAGE = "Dauphine"
UAI = "0750736T"
SELON = f"selon l'{ETABLISSEMENT.split(' - ')[0]}"
REGLE, VERSION = "site_dauphine_2026", "D 2026-10-30"
# Règle À PART pour l'affichage de la branche dom:site : REGLE est dans graphe_domaines.EXACTS (rangement exact par
# construction), et regle_relue impose exact_code à toute règle de EXACTS ; l'affichage, lui, doit rester « propose »
# faute de ligne relue (test_branche_dom_site..., 30/10).
REGLE_AFFICHAGE = "site_dauphine_affichage_2026"
# Domaine propre des fiches nées du site : hors de tout périmètre national (conception B, Jarvis 30/10).
DOMAINE = "site_universite"
# Rangement propre (accord de Jarvis du 30/10, après T-PRINCIPAL) : branche dom:site, affichage « propose » et libellé
# « a_relire ». rangement_lu ne garde que les affichages exact_code ou valide vers un libellé valide : les fiches du site
# n'y entrent pas (ni recherche par domaine, ni fil, ni compte), et Perimetre ne lit que les libellés valides.
RACINE_SITE, POSTE_SITE, AFF_SITE = "dom:site:dom:universite", "dom:site:universite", "dom:aff:site_universite"
# Clés nationales portées en IDENTIFIANTS de la fiche (accord de Jarvis du 30/10, après T-COHERENCE : le type
# diplome_etablissement est celui du rattachement InserSup, réservé au national).
CLES = ("cle_insersup_site", "cle_mention_site")
ORDRE_ANNEE = {"L1": 1, "L2": 2, "L3": 3, "M1": 4, "M2": 5}
# Une valeur `site_*` SANS source est impossible par construction (CHECK du schéma : statut disponible => source_id ;
# test_valeur_sans_source_refusee_par_le_schema). Le défaut qui reste possible : l'attribuer à une source nationale.
SABOTAGES = ("source_nationale", "ecrase_national", "fiche_sans_cle", "univ_dans_etapes", "unite_absente")
# Unité de chaque champ site_, lue dans la table des champs (colonne `unite`), jamais retapée. Recette v2t, R1 du 30/10
# (D-R1-1) : écrites sans unité, les capacités du site n'étaient jamais données au vérificateur (src/v2/outils.py,
# _valeurs_structurees ne garde que les unités connues) et chaque phrase qui les citait était retirée (Q5, Q10 :
# 6 phrases chacune, results/multiversion/2026-10-30_recette_v2t/RAPPORT_R1.md).
TABLE_CHAMPS = RACINE / "data/reference/champs_etape_c.csv"
# Champ de la base -> (champ de l'inventaire, lecture). Préfixe site_ : une valeur du site ne remplace jamais une
# valeur nationale du même sens (contrat 3.3 ; MIAGE M1 : 72 places MonMaster et 80 sur le site, U7).
CHAMPS_SITE = ("site_programme_ue", "site_prerequis", "site_capacite", "site_ects", "site_langue", "site_regime",
               "site_stage", "site_alternance", "site_candidature", "site_metiers", "site_metiers_onisep")


ENTREES = ("inventaire_dauphine.json", "lot/fiches_neuves.json", "lot/sources_pages.json", "lot/metiers_relus.csv",
           "lot/alias_recherche_relus.csv")


def entrees(dossier: Path = DOSSIER) -> list[Path]:
    """Fichiers lus par la construction, dont le manifeste garde le sha256."""
    return [dossier / n for n in ENTREES]


def sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_DAUPHINE") or None
    if s and s not in SABOTAGES:
        raise ValueError(f"ORIENTIA_SABOTAGE_DAUPHINE={s!r} inconnu ; connus : {', '.join(SABOTAGES)}")
    return s


def unites(p: Path = TABLE_CHAMPS) -> dict[str, str]:
    """{champ site_: unité} de la table des champs, pour les champs qui en déclarent une."""
    with p.open(encoding="utf-8", newline="") as f:
        return {r["champ"]: r["unite"] for r in csv.DictReader(f, delimiter=";")
                if r["champ"].startswith("site_") and r["unite"]}


def norm_url(url: str) -> str:
    return url.rstrip("/")


def _h(url: str) -> str:
    return hashlib.sha256(norm_url(url).encode("utf-8")).hexdigest()[:10]


def id_fiche(url: str) -> str:
    """Identifiant d'une fiche née du site : forme courte, compatible avec FORMAT_ID (alphanumérique, 24 au plus)."""
    return f"univ:d{_h(url)}"


def id_source(url: str) -> str:
    return f"site:dauphine:{_h(url)}"


def _texte(v) -> str | None:
    if v is None:
        return None
    if isinstance(v, list):
        return " ; ".join(str(x) for x in v if str(x).strip()) or None
    return str(v).strip() or None


def lire_champs(champs: dict) -> dict[str, tuple[float | None, str | None, str]]:
    """Champs de l'inventaire d'une fiche -> {champ site_: (nombre, texte, url de la page)}. Un champ absent du site
    n'est pas écrit : l'absence d'une valeur d'université n'est pas une valeur."""
    out: dict[str, tuple] = {}

    def poser(nom, num, texte, c):
        if (num is not None or texte) and c.get("url"):
            out[nom] = (num, texte, c["url"])

    if (c := champs.get("programme_ue")) and isinstance(c.get("valeur"), dict):
        ues = c["valeur"].get("intitules") or []
        poser("site_programme_ue", c["valeur"].get("nombre"), " ; ".join(ues) or None, c)
    if c := champs.get("admission_prerequis"):
        poser("site_prerequis", None, _texte(c.get("valeur")), c)
    if (c := champs.get("capacite")) and isinstance(c.get("valeur"), dict):
        poser("site_capacite", c["valeur"].get("nombre"), _texte(c["valeur"].get("texte")), c)
    if c := champs.get("ects"):
        t = _texte(c.get("valeur"))
        m = re.search(r"\d+", t or "")
        poser("site_ects", int(m.group()) if m else None, t, c)
    for nom, cle in (("site_langue", "langue"), ("site_regime", "regime"), ("site_stage", "stage")):
        if c := champs.get(cle):
            poser(nom, None, _texte(c.get("valeur")), c)
    if (c := champs.get("alternance")) and isinstance(c.get("valeur"), dict):
        poser("site_alternance", None, _texte(c["valeur"].get("regimes")), c)
    if c := champs.get("plateforme_candidature"):
        dates = (champs.get("calendrier_dates") or {}).get("valeur")
        t = _texte(c.get("valeur"))
        if t and dates:
            t += " ; dates citées : " + _texte(dates)
        poser("site_candidature", None, t, c)
    return out


class SiteUniversite:
    """Ajoute à la construction les fiches, valeurs, poursuites et métiers du site (contrat, section 3)."""

    def __init__(self, g, formations: list[dict], lieux: list[dict], valeurs: list[dict], centres: dict[str, dict],
                 insersup: list[dict], affichage_sise: dict, inclusion, dossier: Path = DOSSIER) -> None:
        """`centres` : communes de geo.api.gouv.fr par code INSEE (Constructeur.centres), comme pour les masters."""
        self.g, self.formations, self.lieux, self.valeurs = g, formations, lieux, valeurs
        self.par_id = {f["id"]: f for f in formations}
        self.unites = unites()
        self.centres = centres
        self.affichage_sise, self.inclusion = affichage_sise, inclusion
        self.insersup = defaultdict(list)
        for r in insersup:
            if r.get("etablissement") == UAI:
                self.insersup[r["libelle_diplome"]].append(r)
        self.dossier = dossier
        self.sabotage = sabotage()
        self.pages: dict[str, dict] = {}
        self.sources_citees: set[str] = set()
        self.comptes: Counter = Counter()
        self.refusees: list[dict] = []
        self.alarmes: list[str] = []

    def _json(self, nom: str):
        return json.loads((self.dossier / nom).read_text(encoding="utf-8"))

    def _source(self, url: str) -> str:
        u = norm_url(url)
        if u not in self.pages:
            raise ValueError(f"page citée absente de lot/sources_pages.json : {u}")
        self.sources_citees.add(u)
        return id_source(u)

    # ── domaine d'une fiche neuve : celui de sa clé (contrat 3.2)
    def _domaine(self, neuve: dict, m1_ids: list[str]) -> tuple[str | None, str | None, str | None]:
        """(domaine de la clé, poste national de la clé, règle), écrits dans domaine_regle seulement (conception B) ;
        (None, None, None) si le domaine de la clé ne se calcule pas, ce qui est compté, jamais deviné."""
        if neuve["voie"] == "m1_de_la_mention":
            for mid in m1_ids:
                f = self.par_id.get(mid)
                poste = next((l["vers"] for l in self.g.lien.values() if l["de"] == mid
                              and l["nature"] == "rangee_dans" and l["role"] == "principal"), None)
                if f and poste:
                    return f["domaine"], poste, f"domaine du M1 de la mention ({mid})"
            return None, None, None
        lib = neuve["cles"][0].split(":", 2)[2]
        lignes = self.insersup.get(lib) or []
        secteurs = {(r.get("sectdis"), r.get("sectdis_lib"), r.get("discipli")) for r in lignes}
        if len(secteurs) != 1:
            return None, None, None
        code, sect_lib, disc = secteurs.pop()
        dom = self.inclusion.domaine_master(sect_lib)
        if dom == "sise":
            dom = self.affichage_sise.get(("sect", code)) or self.affichage_sise.get(("disc", disc))
        if not dom:
            return None, None, None
        poste = f"dom:sise:sect:{code}"
        if poste not in self.g.noeud:
            return None, None, None
        return dom, poste, f"secteur InserSup {code} ({sect_lib})"

    def _lieu(self, id_: str, neuve: dict) -> None:
        if "tunis" in (neuve["intitule"] + " " + neuve["url"]).lower():
            self.lieux.append({"id": id_, "rang": 1, "libelle": f"{ETABLISSEMENT} - Tunis", "commune": "Tunis",
                               "code_insee": None, "arrondissement": None, "code_departement": "99",
                               "departement": "Etranger", "region": None, "academie": "Etranger", "lat": None,
                               "lon": None, "precision_geo": "non_disponible", "source_id": self._source(neuve["url"])})
            return
        lon, lat = self.centres["75056"]["centre"]["coordinates"]
        self.lieux.append({"id": id_, "rang": 1, "libelle": ETABLISSEMENT, "commune": "Paris", "code_insee": "75056",
                           "arrondissement": None, "code_departement": "75", "departement": None,
                           "region": "Île-de-France", "academie": "Paris", "lat": lat, "lon": lon,
                           "precision_geo": "commune", "source_id": "geo_api_communes"})

    def construire(self) -> None:
        inv = {norm_url(f["url"]): f for f in self._json("inventaire_dauphine.json")["formations"]}
        self.pages = {norm_url(u): p for u, p in self._json("lot/sources_pages.json")["pages"].items()}
        fiches_neuves = self._json("lot/fiches_neuves.json")
        # url -> ids de la base (présentes) ou id univ (neuves)
        ids: dict[str, list[str]] = {}
        for u, f in inv.items():
            if f["statut_base"] == "presente":
                ids[u] = [i for i in f["identifiants"]["base"] if i in self.par_id]
                if len(ids[u]) != len(f["identifiants"]["base"]):
                    raise ValueError(f"fiche présente au rattachement, absente de la construction : {u}")
        for n in fiches_neuves["neuves"]:
            u = norm_url(n["url"])
            id_ = id_fiche(u)
            # Conception B (Jarvis, 30/10) : une fiche du site n'entre dans AUCUN périmètre national (fil des maths, lots
            # de domaine : T-FIL-PERIMETRE et T-ECO-PERIMETRE, construction refusée du 30/10). Domaine propre, aucun
            # rangee_dans ; le domaine de sa clé reste écrit dans domaine_regle, pour la recherche par domaine (F1).
            dom_cle, _, regle_dom = self._domaine(n, n["cles"] if n["voie"] == "m1_de_la_mention" else [])
            regle_dom = f"{dom_cle} par {regle_dom}" if dom_cle else "domaine de la clé non calculé"
            self.comptes["domaine_de_la_cle:" + (dom_cle or "non_calcule")] += 1
            f = inv[u]
            # Type : précédent de la base, pas l'année. La L1 de Dauphine « valant grade de licence » est de type
            # `autre` (psup:25821, v2s) ; seul un diplôme national de master est `master` (mesure du 30/10 sur les 130 :
            # 30 « Diplôme national de Master », 1 « Diplôme national », le reste « grand établissement »).
            td = _texte(f["champs"].get("type_diplome", {}).get("valeur")) or ""
            type_ = "master" if td.startswith("Diplôme national") else "autre"
            self.formations.append({
                "id": id_, "espace": "univ", "identifiant_source": u.split("://", 1)[1].split("/", 1)[1],
                "intitule": f["intitule"], "etablissement": ETABLISSEMENT, "uai": UAI, "statut": "Public",
                "statut_detaille": None, "type": type_,
                "type_libelle": td or None,
                "filiere": None, "specialite": None,
                "apprentissage": 1 if (f["champs"].get("alternance") or {}).get("valeur") else 0,
                "selectivite": None, "domaine": DOMAINE, "domaine_regle": f"SITE:{regle_dom}",
                "region_academique": None, "lien_officiel": u, "derniere_session": "-"})
            self.par_id[id_] = self.formations[-1]
            self._lieu(id_, n)
            sid = self._source(u)
            self.g.ajouter_noeud(id_, "formation", f["intitule"], REGLE, type_formation=type_, formation_id=id_,
                                 attributs={"selon": ETABLISSEMENT, "url": u, "annee": n["annee"], "site_nom": NOM_USAGE})
            self.g.ajouter_identifiant(id_, "url_site", u, sid)
            if dom_cle:
                # F1 (CONCEPTION-F1.md, recherche B329) : le domaine de la clé, lu par la recherche des outils pour mettre
                # la fiche dans la même liste que les autres, sans rangement national (conception B tenue).
                self.g.ajouter_identifiant(id_, "domaine_cle_site", dom_cle, sid)
            self.g.ajouter_identifiant(id_, "uai", UAI)
            if self.sabotage != "fiche_sans_cle":
                if n["voie"] == "insersup":
                    # La ligne InserSup de la mention, appariée sur le nom de mention lu sur la page de la fiche.
                    self.g.ajouter_identifiant(id_, "cle_insersup_site", n["cles"][0], sid)
                else:
                    # Le M1 présent de la mention, que la page de mention du site regroupe avec ce M2.
                    for mid in n["cles"]:
                        self.g.ajouter_identifiant(id_, "cle_mention_site", mid, self._source(f["parent"]))
            self._ranger(id_)
            ids[u] = [id_]
            self.comptes[f"fiches_neuves:{n['voie']}"] += 1
        # Une fiche de la base alimentée par plusieurs pages du site (M1 Mathématiques appliquées : 3 majeures, une
        # seule ligne MonMaster) n'a pas UNE valeur du site : on n'en écrit aucune plutôt que d'en choisir une (B328).
        pages_par_id = Counter(i for cibles in ids.values() for i in cibles)
        self._valeurs(inv, ids, pages_par_id)
        self._poursuites(inv, ids, fiches_neuves["sans_cle"])
        self._metiers(inv, ids, pages_par_id)
        self._alias()

    def _alias(self) -> None:
        """B332 (a), Jarvis 30/10 : alias de recherche relus (« MIDO »), JUGEMENTS consignés avec leur page de preuve.
        Lus par l'index des outils seulement (`Outils._indexer`), jamais affichés."""
        with (self.dossier / "lot/alias_recherche_relus.csv").open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh, delimiter=";"):
                if r["id"] not in self.par_id:
                    raise ValueError(f"alias relu pour une fiche absente de la construction : {r['id']}")
                self.g.ajouter_identifiant(r["id"], "alias_recherche_site", r["alias"], self._source(r["preuve"]))
                self.comptes["alias_recherche"] += 1

    def _ranger(self, id_: str) -> None:
        if POSTE_SITE not in self.g.noeud:
            self.g.ajouter_noeud(RACINE_SITE, "domaine", "Sites d'université", REGLE,
                                 attributs={"nomenclature": "site", "niveau": "dom", "code": "universite"})
            self.g.ajouter_noeud(POSTE_SITE, "domaine", "Formations lues sur un site d'université", REGLE,
                                 attributs={"nomenclature": "site", "niveau": "poste", "code": "universite"})
            self.g.ajouter_noeud(AFF_SITE, "domaine", "Formations des sites d'université", REGLE,
                                 attributs={"statut": "a_relire", "ordre": 99})
            self.g.ajouter_lien(POSTE_SITE, RACINE_SITE, REGLE, VERSION, nature="sous_domaine_de", statut="exact_code")
            self.g.ajouter_lien(POSTE_SITE, AFF_SITE, REGLE_AFFICHAGE, VERSION, nature="affiche_comme",
                                statut="propose")
            self.g.lien[(POSTE_SITE, AFF_SITE, "affiche_comme")]["motif"] = \
                "affichage des fiches d'université à décider au lot F1 (B330)"
        self.g.ajouter_lien(id_, POSTE_SITE, REGLE, VERSION, nature="rangee_dans", statut="exact_code", ordre=1,
                            preuve="fiche née du site (U2 = C)")
        self.g.lien[(id_, POSTE_SITE, "rangee_dans")]["role"] = "principal"

    def _lien(self, de: str, vers: str, nature: str, sid: str | None, **kw) -> None:
        """Un lien déjà posé par une autre page (deux majeures d'un même M1, deux fiches métier relues vers le même
        métier) n'est pas reposé : le premier garde sa preuve, le doublon est compté."""
        if (de, vers, nature) in self.g.lien:
            self.comptes[f"liens_doublons:{nature}"] += 1
            return
        self.g.ajouter_lien(de, vers, REGLE, VERSION, nature=nature, **kw)
        self.g.lien[(de, vers, nature)]["source_id"] = sid

    def _unite(self, champ: str) -> str | None:
        return None if self.sabotage == "unite_absente" else self.unites.get(champ)

    def _valeurs(self, inv: dict, ids: dict, pages_par_id: Counter) -> None:
        for u, cibles in ids.items():
            for nom, (num, texte, url) in lire_champs(inv[u]["champs"]).items():
                sid = "parcoursup_2025" if self.sabotage == "source_nationale" else self._source(url)
                for id_ in cibles:
                    if pages_par_id[id_] > 1:
                        self.comptes[f"valeurs_ambigues:{nom}"] += 1
                        continue
                    champ = nom
                    if self.sabotage == "ecrase_national" and nom == "site_capacite" and id_.startswith("mm:"):
                        champ = "capacite_accueil"
                        self.valeurs[:] = [v for v in self.valeurs if not (v["id"] == id_ and v["champ"] == champ)]
                    self.valeurs.append({"id": id_, "champ": champ, "session": "-", "valeur_num": num,
                                         "valeur_texte": texte, "unite": self._unite(nom), "statut": "disponible", "raison": None,
                                         "source_id": sid, "millesime": "2026/2027", "identifiant_source": None,
                                         "rattachement": SELON, "portee": "universite"})
                    self.comptes[f"valeurs:{nom}"] += 1

    def _poursuites(self, inv: dict, ids: dict, sans_cle: list[dict]) -> None:
        dehors = {norm_url(x["url"]): x for x in sans_cle}
        nature = "poursuite_possible" if self.sabotage == "univ_dans_etapes" else "poursuite_site"
        for u, sources in ids.items():
            c = inv[u]["champs"].get("poursuite_liens_internes")
            if not c:
                continue
            sid = self._source(c["url"])
            for lien in c.get("valeur") or []:
                v = norm_url(lien["vers"])
                cible = inv.get(v)
                if v in ids:
                    vers_ids = ids[v]
                elif v in dehors:
                    # U2 lu en (a) (Jarvis, 30/10) : les 12 formations sans clé restent DEHORS, sans nœud ni lien.
                    self.comptes["poursuites_vers_formation_dehors"] += 1
                    continue
                else:
                    self.comptes["poursuites_vers_page_hors_fiche"] += 1
                    continue
                ordre = ORDRE_ANNEE.get((cible or {}).get("annee"))
                for de in sources:
                    for vers in vers_ids:
                        if de == vers:
                            continue
                        self._lien(de, vers, nature, sid, statut="exact_code", ordre=ordre, preuve=c["url"])
                        self.comptes["poursuites"] += 1

    def _metiers(self, inv: dict, ids: dict, pages_par_id: Counter) -> None:
        """U5 = C sous la conception A (Jarvis, 30/10) : AUCUN nœud ni lien métier. Le contrat Métiers v0.4 réserve le
        nœud `metier` aux fiches Onisep et `accessible_avec` au chemin diplôme national vers métier (T-METIER-NATURE,
        T-METIER-NOMS, T-METIER-RELU, construction refusée du 30/10). Les métiers du site sont des VALEURS de la fiche,
        posées seulement là où la page de la formation elle-même les cite (`liens_fiches_metier`, onglet carrières) :
        - site_metiers : les métiers tels que la page les nomme ;
        - site_metiers_onisep : pour ceux que la relecture relie, le libellé Onisep exact de la base."""
        relus = defaultdict(list)
        with (self.dossier / "lot/metiers_relus.csv").open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                relus[norm_url(r["url"])].append(r)
        for u, cibles in ids.items():
            c = inv[u]["champs"].get("liens_fiches_metier")
            if not c or not c.get("valeur"):
                continue
            noms, onisep = [], []
            for l in c["valeur"]:
                # La page cite parfois la fiche métier avec une requête (« ?no_cache=1 », juriste-en-assurance, mesuré
                # le 30/10) : même page, la requête est retirée pour retrouver sa relecture.
                v = norm_url(l["vers"].split("?", 1)[0])
                if v not in relus:
                    raise ValueError(f"fiche métier citée sans relecture dans lot/metiers_relus.csv : {v}")
                noms.append(l["texte"].strip())
                onisep += [r["libelle_base"] for r in relus[v] if r["verdict"] == "relie"]
            sid = self._source(c["url"])
            for nom, texte, n in (("site_metiers", " ; ".join(dict.fromkeys(noms)), len(dict.fromkeys(noms))),
                                  ("site_metiers_onisep", " ; ".join(dict.fromkeys(onisep)), len(dict.fromkeys(onisep)))):
                if not texte:
                    continue
                for id_ in cibles:
                    if pages_par_id[id_] > 1:
                        self.comptes[f"valeurs_ambigues:{nom}"] += 1
                        continue
                    self.valeurs.append({"id": id_, "champ": nom, "session": "-", "valeur_num": n,
                                         "valeur_texte": texte, "unite": self._unite(nom), "statut": "disponible", "raison": None,
                                         "source_id": sid, "millesime": "2026/2027", "identifiant_source": None,
                                         "rattachement": SELON, "portee": "universite"})
                    self.comptes[f"valeurs:{nom}"] += 1

    def sources(self, statut_famille: dict) -> list[dict]:
        """Une ligne `source` par page citée (U3 = A), statut de licence de la famille `site_dauphine` de
        sources_statut.csv (U8 = A) : {niveau, licence_statut, licence_etablie, motif}."""
        out = []
        for u in sorted(self.sources_citees):
            p = self.pages[u]
            out.append({"source_id": id_source(u), "libelle": f"{ETABLISSEMENT}, page {u.split('dauphine.psl.eu', 1)[1]}",
                        "url": u, "licence": "information publique d'une administration (supposé)",
                        "collecte": p["consulte_le"][:10],
                        "sha256": p["sha256"], "lignes": None, "niveau": statut_famille["niveau"],
                        "licence_statut": statut_famille["licence_statut"],
                        "licence_etablie": int(statut_famille["licence_etablie"]),
                        "licence_motif": statut_famille["motif"]})
        return out

    def meta(self) -> dict:
        return {"comptes": dict(sorted(self.comptes.items())), "refusees": self.refusees,
                "pages_sources": len(self.sources_citees), "sabotage": self.sabotage}


def controler(con) -> dict[str, list]:
    """Contrôles bloquants du lot, sur la base construite (contrat, section 6). Chacun a son levier de sabotage."""
    fautes: dict[str, list] = {}
    q = lambda sql: con.execute(sql).fetchall()  # noqa: E731
    fautes["T-UNIV-URL"] = q("SELECT v.id, v.champ FROM valeur v LEFT JOIN source s ON s.source_id = v.source_id "
                             "WHERE v.champ LIKE 'site\\_%' ESCAPE '\\' AND (s.url IS NULL OR s.source_id NOT LIKE 'site:%')")
    fautes["T-UNIV-NATIONAL"] = q("SELECT id, champ FROM valeur WHERE source_id LIKE 'site:%' "
                                  "AND champ NOT LIKE 'site\\_%' ESCAPE '\\'")
    # Vague 2 : une fiche `univ` de nature sise porte sa clé SISE (contrôlée par T-SISE-FICHE, graphe_fiches_sise).
    # V3b couche 1 (refus du 18/11, arbitrage de Jarvis) : une fiche neuve d'école (`univ:e…`) porte sa clé
    # `cle_ecole_v3b` (source Onisep), une et une seule. Toute fiche `univ` porte exactement UN type de clé : mesure du
    # 18/11 sur la base refusée, 1 395 fiches à une ligne de clé et 4 à deux lignes du même type (cle_mention_site,
    # univ:d7a9f56733e et 3 autres) ; on compte donc les types, pas les lignes, sauf pour l'école (une ligne).
    fautes["T-UNIV-CLE"] = q(
        "SELECT f.id FROM formation f WHERE f.espace = 'univ' AND ((SELECT count(DISTINCT i.systeme) FROM identifiant i "
        "WHERE i.noeud_id = f.id AND ((i.systeme IN ('cle_insersup_site', 'cle_mention_site') AND i.source_id LIKE "
        "'site:%') OR (i.systeme = 'cle_sise' AND i.source_id = 'sise_diplomes_2024_25') OR (i.systeme = "
        "'cle_ecole_v3b' AND i.source_id = 'onisep_ideo_actions_es_20261020' AND f.id LIKE 'univ:e%'))) <> 1 "
        "OR (f.id LIKE 'univ:e%' AND (SELECT count(*) FROM identifiant i WHERE i.noeud_id = f.id "
        "AND i.systeme = 'cle_ecole_v3b') <> 1))")
    vues = {r[0] for r in q("SELECT name FROM sqlite_master WHERE type = 'view'")}
    fautes["T-UNIV-ETAPES"] = q("SELECT de, vers FROM etape_lue WHERE de LIKE 'univ:%' OR vers LIKE 'univ:%' "
                                "OR regle_id LIKE 'site\\_%' ESCAPE '\\'") if "etape_lue" in vues else \
        [("vue etape_lue absente : contrôle aveugle",)]
    # D-R1-1 : une valeur du site porte l'unité que la table des champs déclare (sinon le vérificateur ne la voit pas).
    fautes["T-UNIV-UNITE"] = q("SELECT v.id, v.champ FROM valeur v JOIN champ c ON c.champ = v.champ "
                               "WHERE v.champ LIKE 'site\\_%' ESCAPE '\\' AND COALESCE(c.unite, '') <> '' "
                               "AND COALESCE(v.unite, '') <> c.unite") \
        if q("SELECT 1 FROM champ WHERE champ = 'site_capacite' AND unite = 'places'") else \
        [("table champ sans l'unité de site_capacite : contrôle aveugle",)]
    return {k: v for k, v in fautes.items() if v}
