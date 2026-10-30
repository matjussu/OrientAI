"""Sites d'université dans la base C : lot Dauphine (ordre 2026-10-30-0840).

Contrat : `docs/universites/dauphine/lot/CONTRAT-lot-dauphine.md` (v0.2). Décisions : U2 = C lu en (a), U3 = A, U5 = C,
U8 = A (Matteo 13835, Jarvis 30/10).

Entrées : fichiers VERSIONNÉS de `docs/universites/dauphine/` seulement, jamais le cache du collecteur (hors git) :
- `inventaire_dauphine.json` (champs lus sur le site, avec l'URL et la date de chaque valeur) ;
- `lot/fiches_neuves.json` (130 fiches qui naissent, extraites par script) ;
- `lot/sources_pages.json` (une ligne par page citée : URL, sha256, date) ;
- `graphe_metiers.json` et `lot/metiers_relus.csv` (fiches métier du site, relues).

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
UAI = "0750736T"
SELON = f"selon l'{ETABLISSEMENT.split(' - ')[0]}"
REGLE, VERSION = "site_dauphine_2026", "D 2026-10-30"
RELU_PAR = "Claudette 1 (relecture des 63 fiches du 30/10, U5 = C, Matteo 13835)"
ORDRE_ANNEE = {"L1": 1, "L2": 2, "L3": 3, "M1": 4, "M2": 5}
# Une valeur `site_*` SANS source est impossible par construction (CHECK du schéma : statut disponible => source_id ;
# test_valeur_sans_source_refusee_par_le_schema). Le défaut qui reste possible : l'attribuer à une source nationale.
SABOTAGES = ("source_nationale", "ecrase_national", "fiche_sans_cle", "univ_dans_etapes")
# Champ de la base -> (champ de l'inventaire, lecture). Préfixe site_ : une valeur du site ne remplace jamais une
# valeur nationale du même sens (contrat 3.3 ; MIAGE M1 : 72 places MonMaster et 80 sur le site, U7).
CHAMPS_SITE = ("site_programme_ue", "site_prerequis", "site_capacite", "site_ects", "site_langue", "site_regime",
               "site_stage", "site_alternance", "site_candidature")


ENTREES = ("inventaire_dauphine.json", "lot/fiches_neuves.json", "lot/sources_pages.json", "graphe_metiers.json",
           "lot/metiers_relus.csv")


def entrees(dossier: Path = DOSSIER) -> list[Path]:
    """Fichiers lus par la construction, dont le manifeste garde le sha256."""
    return [dossier / n for n in ENTREES]


def sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_DAUPHINE") or None
    if s and s not in SABOTAGES:
        raise ValueError(f"ORIENTIA_SABOTAGE_DAUPHINE={s!r} inconnu ; connus : {', '.join(SABOTAGES)}")
    return s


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
        """(domaine, poste de rangement, règle) ; None si le domaine ne se calcule pas (fiche refusée, pas devinée)."""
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
            dom, poste, regle_dom = self._domaine(n, n["cles"] if n["voie"] == "m1_de_la_mention" else [])
            if dom is None:
                self.refusees.append({"url": u, "raison": "domaine non calculable depuis la clé"})
                continue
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
                "selectivite": None, "domaine": dom, "domaine_regle": f"SITE:{regle_dom}",
                "region_academique": None, "lien_officiel": u, "derniere_session": "-"})
            self.par_id[id_] = self.formations[-1]
            self._lieu(id_, n)
            sid = self._source(u)
            self.g.ajouter_noeud(id_, "formation", f["intitule"], REGLE, type_formation=type_, formation_id=id_,
                                 attributs={"selon": ETABLISSEMENT, "url": u, "annee": n["annee"]})
            self.g.ajouter_identifiant(id_, "url_site", u, sid)
            self.g.ajouter_identifiant(id_, "uai", UAI)
            if self.sabotage != "fiche_sans_cle":
                cle = n["cles"][0]
                vers = f"nat:site:{cle}" if n["voie"] == "insersup" else cle
                if n["voie"] == "insersup":
                    self.g.ajouter_noeud(vers, "diplome_etablissement", cle.split(":", 2)[2], REGLE,
                                         attributs={"source": "insersup", "uai": UAI})
                self.g.ajouter_lien(id_, vers, REGLE, VERSION, nature="releve_de", statut="exact_code",
                                    preuve=f"voie {n['voie']} (lot/fiches_neuves.json)")
            self.g.ajouter_lien(id_, poste, REGLE, VERSION, nature="rangee_dans", statut="exact_code", ordre=1,
                                preuve=regle_dom)
            self.g.lien[(id_, poste, "rangee_dans")]["role"] = "principal"
            ids[u] = [id_]
            self.comptes[f"fiches_neuves:{n['voie']}"] += 1
        self._valeurs(inv, ids)
        self._poursuites(inv, ids, fiches_neuves["sans_cle"])
        self._metiers(ids)

    def _lien(self, de: str, vers: str, nature: str, sid: str | None, **kw) -> None:
        """Un lien déjà posé par une autre page (deux majeures d'un même M1, deux fiches métier relues vers le même
        métier) n'est pas reposé : le premier garde sa preuve, le doublon est compté."""
        if (de, vers, nature) in self.g.lien:
            self.comptes[f"liens_doublons:{nature}"] += 1
            return
        self.g.ajouter_lien(de, vers, REGLE, VERSION, nature=nature, **kw)
        self.g.lien[(de, vers, nature)]["source_id"] = sid

    def _valeurs(self, inv: dict, ids: dict) -> None:
        # Une fiche de la base alimentée par plusieurs pages du site (M1 Mathématiques appliquées : 3 majeures, une
        # seule ligne MonMaster) n'a pas UNE valeur du site : on n'en écrit aucune plutôt que d'en choisir une.
        pages_par_id = Counter(i for cibles in ids.values() for i in cibles)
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
                                         "valeur_texte": texte, "unite": None, "statut": "disponible", "raison": None,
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
                    nid = f"etab:site:{id_fiche(v)[5:]}"
                    self.g.ajouter_noeud(nid, "diplome_etablissement", dehors[v]["intitule"], REGLE,
                                         attributs={"selon": ETABLISSEMENT, "url": v, "annee": dehors[v]["annee"]})
                    vers_ids = [nid]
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

    def _metiers(self, ids: dict) -> None:
        relus = defaultdict(list)
        with (self.dossier / "lot/metiers_relus.csv").open(encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                relus[norm_url(r["url"])].append(r)
        for m in self._json("graphe_metiers.json")["graphe"]:
            u = norm_url(m["url"])
            if u not in relus:
                raise ValueError(f"fiche métier sans relecture dans lot/metiers_relus.csv : {u}")
            sid = self._source(u)
            cibles = []
            for r in relus[u]:
                if r["verdict"] == "relie":
                    if r["metier_base"] not in self.g.noeud:
                        raise ValueError(f"métier relu absent du graphe : {r['metier_base']}")
                    cibles.append((r["metier_base"], "valide", RELU_PAR))
                else:
                    nid = f"met:site:dauphine:{_h(u)}"
                    nom = re.sub(r"^Comment devenir\s+|\s*\?\s*$", "", m["metier_site"]).strip()
                    self.g.ajouter_noeud(nid, "metier", nom, REGLE,
                                         attributs={"selon": ETABLISSEMENT, "url": u, "libelle_site": m["metier_site"]})
                    cibles.append((nid, "exact_code", None))
                    self.comptes["metiers_selon_universite"] += 1
            for f in m["formations_site"]:
                for de in ids.get(norm_url(f["vers"]), []):
                    for vers, statut, relu in cibles:
                        self._lien(de, vers, "accessible_avec", sid, statut=statut, preuve=u, relu_par=relu,
                                   relu_le="2026-10-30" if relu else None)
                        self.comptes["liens_metier"] += 1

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
    fautes["T-UNIV-CLE"] = q("SELECT f.id FROM formation f WHERE f.espace = 'univ' AND NOT EXISTS (SELECT 1 FROM lien l "
                             "WHERE l.de = f.id AND l.nature = 'releve_de')")
    vues = {r[0] for r in q("SELECT name FROM sqlite_master WHERE type = 'view'")}
    fautes["T-UNIV-ETAPES"] = q("SELECT de, vers FROM etape_lue WHERE de LIKE 'univ:%' OR vers LIKE 'univ:%' "
                                "OR regle_id LIKE 'site\\_%' ESCAPE '\\'") if "etape_lue" in vues else \
        [("vue etape_lue absente : contrôle aveugle",)]
    return {k: v for k, v in fautes.items() if v}
