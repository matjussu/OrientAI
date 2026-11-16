"""Années ouvertes d'une licence ou d'un master déjà en base : inscrits en L2, L3 ou M2 (vague 2, ordre 2026-11-16-1340).

Conception : docs/catalogue/CONCEPTION-V2-milieu-des-etudes.md (choix 1 = A : l'année s'ajoute à la fiche existante,
décision de Jarvis du 16/11 par délégation). Une fiche de licence (Parcoursup) ou de master (MonMaster) reçoit un lien
vers le nœud « diplôme de son établissement » qui porte les inscrits de 2024-25 en 2e et 3e année (licence) ou en 2e
année (master), lus dans SISE (`sise_diplomes_2024_25`, Licence Ouverte 2.0). Ce nœud dit que l'année existe et combien
d'étudiants y sont ; jamais une capacité, jamais une condition d'entrée.

Clé de raccord, exacte : identifiant Paysage de l'établissement de la fiche (identifiant `paysage` de son nœud) ET
mention normée de son nœud de mention (`dn:licence:X`, `dn:master:X`, lien releve_de), égaux à l'identifiant Paysage
de l'établissement SISE et au libellé normé de la ligne SISE (`libelle_intitule_1`). Mesure du 16/11 sur la base servie
2e86c1b31161 : 1 330 des 2 059 lignes L2 et 1 232 des 1 909 lignes L3 de SISE ont une licence en base à cette clé.
Plusieurs codes de diplôme SISE à la même clé sont additionnés, et le fait le dit (`denombre_par_nous`).

Leviers de falsification (jamais en usage normal) : ORIENTIA_SABOTAGE_ANNEES = annees_capacite (le nœud reçoit aussi
une capacité), annees_cle_prefixe (raccord par préfixe de mention), annees_sans_sise (un nœud sans ligne SISE). Chacun
doit faire refuser la construction (T-ANNEES).
"""
from __future__ import annotations

import os
import sqlite3
from collections import Counter, defaultdict

from src.collect.insertion import norme_libelle

REGLE = "sise_annees_ouvertes"
SOURCE = "sise_diplomes_2024_25"
MILLESIME = "2024-25"
# (type de fiche, type de diplôme SISE, niveau SISE) -> indicateur
ANNEES = {
    ("licence", "Licence LMD", "2ème année"): "inscrits_l2",
    ("licence", "Licence LMD", "3ème année"): "inscrits_l3",
    ("master", "Master LMD", "2ème année"): "inscrits_m2",
    ("master", "Master enseignement", "2ème année"): "inscrits_m2",
}
LIBELLE_ANNEE = {"inscrits_l2": "2e année de licence (L2)", "inscrits_l3": "3e année de licence (L3)",
                 "inscrits_m2": "2e année de master (M2)"}
INDICATEURS = tuple(sorted(set(ANNEES.values())))
SABOTAGES = ("annees_capacite", "annees_cle_prefixe", "annees_sans_sise")


def sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_ANNEES") or None
    if s is not None and s not in SABOTAGES:
        raise ValueError(f"ORIENTIA_SABOTAGE_ANNEES={s!r} inconnu ; connus : {', '.join(SABOTAGES)}")
    return s


def source_ligne(verrou: dict) -> dict:
    """Ligne de la table `source` (statut de licence : data/reference/debouches/sources_statut.csv)."""
    v = verrou[SOURCE]
    return {"source_id": SOURCE, "libelle": v["producteur"], "url": v["url"], "licence": v["licence"],
            "collecte": v["telecharge_le"], "sha256": v["sha256"], "lignes": v.get("lignes")}


def noeud_id(paysage: str, type_: str, mention: str) -> str:
    return f"an:sise:{paysage}:{type_}:{mention}"


class AnneesOuvertes:
    def __init__(self, constructeur, formations: list[dict], sise: list[dict], poser: bool = False) -> None:
        """`poser` : faux depuis la décision de Matteo du 16/11 (15573, relayée par Jarvis) : des inscrits en L2 ou L3 sur
        une fiche de licence n'apprennent rien à un lycéen (on candidate à une licence, pas à une L1) et peuvent laisser
        croire à une entrée possible. Le module ne calcule plus que les clés ancrées (`servies`), dont les fiches neuves
        ont besoin pour ne pas doubler une formation déjà en base ; rien n'est posé dans la base."""
        self.c = constructeur
        self.g = constructeur.g
        self.poser = poser
        self.formations = formations
        self.sabotage = sabotage()
        self.comptes: Counter = Counter()
        # Clés SISE servies à une fiche de la base : les autres L3 et M2 deviennent des fiches neuves (graphe_fiches_sise).
        self.servies: set[tuple] = set()
        # (paysage, type de fiche, mention normée) -> {indicateur: [effectif, codes SISE, libellé, établissement]}
        self.sise: dict[tuple, dict[str, list]] = defaultdict(dict)
        for r in sise:
            ind = ANNEES.get((("licence" if r["typ_diplome_lib"].startswith("Licence") else "master"),
                              r["typ_diplome_lib"], r["niveau_lib"]))
            if ind is None or not r.get("etablissement_id_paysage"):
                continue
            type_ = "licence" if ind in ("inscrits_l2", "inscrits_l3") else "master"
            k = (r["etablissement_id_paysage"], type_, norme_libelle(r["libelle_intitule_1"]))
            e = self.sise[k].setdefault(ind, [0, set(), r["libelle_intitule_1"], r["etablissement_lib"]])
            e[0] += int(r.get("effectif") or 0)
            e[1].add(r["diplom"])

    def _cle_sise(self, paysage: str, type_: str, mention: str) -> tuple | None:
        k = (paysage, type_, mention)
        if k in self.sise:
            return k
        if self.sabotage == "annees_cle_prefixe":
            proches = sorted(kk for kk in self.sise if kk[:2] == k[:2] and kk[2].startswith(mention[:6]))
            return proches[0] if proches else None
        return None

    def construire(self) -> None:
        version = self.c.version(REGLE) if self.poser else None
        paysages: dict[str, set] = defaultdict(set)
        for (noeud, systeme, valeur) in self.g.identifiant:
            if systeme == "paysage":
                paysages[noeud].add(valeur)
        mentions: dict[str, list[str]] = defaultdict(list)
        for (de, vers, nature) in self.g.lien:
            if nature == "releve_de" and vers.startswith(("dn:licence:", "dn:master:")):
                mentions[de].append(vers)
        for f in sorted(self.formations, key=lambda x: x["id"]):
            if f["type"] not in ("licence", "master") or f["espace"] not in ("psup", "mm"):
                continue
            m = [x for x in mentions.get(f["id"], []) if x.startswith(f"dn:{f['type']}:")]
            if len(m) != 1:
                self.comptes[f"{f['type']}:pas une mention unique"] += 1
                continue
            mention = norme_libelle(m[0].split(":", 2)[2])
            servi = False
            for p in sorted(paysages.get(f["id"], ())):
                k = self._cle_sise(p, f["type"], mention)
                if k is None:
                    continue
                self.servies.add(k)
                servi = True
                if not self.poser:
                    continue
                noeud = noeud_id(*k)
                annees = self.sise[k]
                libelle, etab = next(iter(annees.values()))[2:4]
                # type_formation = type de source lu par la vue des faits (`fait_lu`, table `compatibilite`).
                self.g.ajouter_noeud(noeud, "diplome_etablissement",
                                     f"{'Licence' if k[1] == 'licence' else 'Master'} {libelle} ({etab})", REGLE,
                                     type_formation="sise", attributs={"annee_universitaire": MILLESIME,
                                                                       "type_diplome": k[1]})
                self.g.ajouter_identifiant(noeud, "paysage", k[0], SOURCE)
                for ind, (effectif, codes, _, _) in sorted(annees.items()):
                    for code in sorted(codes):
                        self.g.ajouter_identifiant(noeud, "sise_diplome", code, SOURCE)
                    self.g.ajouter_fait({
                        "portee": noeud, "indicateur": ind, "famille": "contexte", "valeur_num": effectif,
                        "unite": "inscrits", "millesime": MILLESIME, "source_id": SOURCE, "statistique": "effectif",
                        "population": f"inscrits en {LIBELLE_ANNEE[ind]} en {MILLESIME}, tous publics",
                        "methode_code": "sise_effectif_annee", "denombre_par_nous": int(len(codes) > 1),
                        "origine": f"sise:{k[0]}:{','.join(sorted(codes))}"})
                if self.sabotage == "annees_capacite":
                    self.g.ajouter_fait({"portee": noeud, "indicateur": "capacite_accueil_l2", "famille": "capacite",
                                         "valeur_num": 1, "unite": "places", "millesime": MILLESIME,
                                         "source_id": SOURCE, "statistique": "nombre"})
                self.g.ajouter_lien(f["id"], noeud, REGLE, version, preuve=f"paysage={k[0]} ; mention={mention}")
            self.comptes[f"{f['type']}:{'années servies' if servi else 'pas de ligne SISE'}"] += 1
        if self.sabotage == "annees_sans_sise":
            self.g.ajouter_noeud("an:sise:FAUX:licence:FAUX", "diplome_etablissement", "faux", REGLE,
                                 type_formation="sise", attributs={"annee_universitaire": MILLESIME})

    def meta(self) -> dict:
        return {"regle": REGLE, "millesime": MILLESIME, "sabotage": self.sabotage, "poser": self.poser,
                "cles_ancrees": len(self.servies),
                "comptes": dict(sorted(self.comptes.items()))}


def controler(con: sqlite3.Connection) -> dict[str, list]:
    """T-ANNEES, lu sur la base construite :
    - un nœud de la règle ne porte que des faits d'inscrits (jamais une capacité, jamais une condition) ;
    - un nœud de la règle porte au moins un fait d'inscrits ;
    - un lien de la règle part d'une fiche de licence ou de master dont la mention normée égale celle du nœud et dont
      un identifiant Paysage égale celui du nœud."""
    fautes = []
    for noeud, ind in con.execute("SELECT f.portee, f.indicateur FROM fait f JOIN noeud n ON n.noeud_id = f.portee "
                                  "WHERE n.cree_par_regle = ?", (REGLE,)):
        if ind not in INDICATEURS:
            fautes.append((noeud, f"indicateur {ind} sur un nœud d'années ouvertes"))
    for (noeud,) in con.execute("SELECT n.noeud_id FROM noeud n WHERE n.cree_par_regle = ? AND NOT EXISTS (SELECT 1 FROM "
                                "fait f WHERE f.portee = n.noeud_id)", (REGLE,)):
        fautes.append((noeud, "nœud d'années ouvertes sans aucun inscrit"))
    for de, vers in con.execute("SELECT de, vers FROM lien WHERE regle_id = ?", (REGLE,)):
        _, _, paysage, type_, mention = vers.split(":", 4)
        m = [r[0] for r in con.execute("SELECT vers FROM lien WHERE de = ? AND nature = 'releve_de' AND vers LIKE ?",
                                       (de, f"dn:{type_}:%"))]
        p = {r[0] for r in con.execute("SELECT valeur FROM identifiant WHERE noeud_id = ? AND systeme = 'paysage'", (de,))}
        if len(m) != 1 or norme_libelle(m[0].split(":", 2)[2]) != mention or paysage not in p:
            fautes.append((de, vers, "clé de raccord différente de la fiche"))
    return {"T-ANNEES": fautes[:5]} if fautes else {}
