"""Chiffre national InserSup d'une mention (lot insertion, ordre 2026-10-12-1120, go de Matteo 12106).

Conception : docs/couverture/insertion/CONCEPTION-lot-insertion.md, sections 5.C et 9 (D4, D5, D7, D8). Une fiche de
licence, de BUT ou de master reçoit la ligne « National » d'InserSup de SA mention, présentée comme nationale (portée
nationale dans `valeur_lue`), jamais comme le taux de la formation : la fiche garde sa ligne d'insertion propre (ou son
absence) et son résumé d'insertion, que ce module ne touche pas.

Règle, mesurée le 12/10 sur la base 3b0cd297de49 (mesures/nationaux.json, composition_nationale.json) :
- clé EXACTE : BUT, la spécialité de la fiche sans parcours (`norme_libelle`) ; licence et master, le nom de son unique
  nœud de mention (`dn:licence:X`, `dn:master:X`, lien releve_de). Témoin : sur les fiches qui ont une ligne
  d'établissement, cette clé égale le libellé de la ligne dans 463 cas sur 463 ;
- une double licence n'en reçoit jamais (une seule mention ne la décrit pas ; décision de Matteo 11277 du 03/10) ;
- ligne de la promotion 2024, taux d'emploi salarié en France à 12 mois diffusé (D5) ;
- ligne réunissant au moins 5 établissements de la même mention (D8) : un « national » de 3 universités qui ne sont pas
  celle de l'élève induit en erreur (master science des données : Centrale Lille, Lille, Bretagne Sud, 23 sortants).

Leviers de falsification (jamais en usage normal) : ORIENTIA_SABOTAGE_NATIONAL = national_double (doubles licences
admises), national_cle_prefixe (clé approchée par préfixe), national_sans_seuil (seuil D8 levé), national_portee_etablissement
(nœud posé comme un établissement). Chacun doit faire refuser la construction (T-NATIONAL ou T-PORTEE).
"""
from __future__ import annotations

import os
import re
import sqlite3
from collections import Counter, defaultdict

from src.collect.insertion import norme_libelle

REGLE = "insersup_national_mention"
SOURCE = "insersup"
PROMO = "2024"
SEUIL_ETABLISSEMENTS = 5
TYPES = {"licence": "Licence générale", "master": "Master LMD", "but": "but"}
# (indicateur, colonne InserSup, unité, statistique, famille)
INDICATEURS = (
    ("insertion_nationale_emploi_salarie_fr", "tx_sortants_en_emploi_sal_fr_12", "%", "taux", "insertion"),
    ("insertion_nationale_sortants", "nb_sortants_12", "diplômés", "effectif", "insertion"),
    ("insertion_nationale_poursuivants", "nb_poursuivants_12", "diplômés", "effectif", "poursuite"),
)
SABOTAGES = ("national_double", "national_cle_prefixe", "national_sans_seuil", "national_portee_etablissement")


def sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_NATIONAL") or None
    if s is not None and s not in SABOTAGES:
        raise ValueError(f"ORIENTIA_SABOTAGE_NATIONAL={s!r} inconnu ; connus : {', '.join(SABOTAGES)}")
    return s


def _nombre(v) -> float | None:
    s = str(v or "").strip().replace(",", ".")
    if not s or s.lower() == "nd":
        return None
    return float(s)


def cle_but(specialite: str | None) -> str:
    return norme_libelle(re.sub(r"^spécialité\s+", "", specialite or "", flags=re.I))


def est_double(intitule: str | None) -> bool:
    return "DOUBLE" in (intitule or "").upper()


class InsertionNationale:
    def __init__(self, constructeur, formations: list[dict], insersup: list[dict]) -> None:
        self.c = constructeur
        self.g = constructeur.g
        self.formations = formations
        self.sabotage = sabotage()
        self.nat: dict[tuple[str, str], dict] = {}
        etabs: dict[tuple[str, str], set] = defaultdict(set)
        for r in insersup:
            t = r.get("type_diplome")
            if t not in TYPES.values():
                continue
            k = (t, norme_libelle(r.get("libelle_diplome")))
            if r.get("uo_lib") == "National":
                if r.get("promo") == PROMO:
                    self.nat[k] = r
            elif PROMO in (r.get("promo") or "").split(","):
                etabs[k].add(r.get("uo_lib"))
        self.etablissements = {k: len(v) for k, v in etabs.items()}
        self.comptes: Counter = Counter()

    def _mentions(self) -> dict[str, list[str]]:
        par_fiche: dict[str, list[str]] = defaultdict(list)
        for (de, vers, nature) in self.g.lien:
            if nature == "releve_de" and vers.startswith(("dn:licence:", "dn:master:")):
                par_fiche[de].append(vers)
        return par_fiche

    def cle(self, f: dict, mentions: dict[str, list[str]]) -> str | None:
        if f["type"] == "but":
            return cle_but(f.get("specialite"))
        if f["type"] == "licence" and est_double(f.get("intitule")) and self.sabotage != "national_double":
            return None
        m = [x for x in mentions.get(f["id"], []) if x.startswith(f"dn:{f['type']}:")]
        if len(m) != 1 and not (self.sabotage == "national_double" and m):
            return None
        return norme_libelle(m[0].split(":", 2)[2])

    def ligne(self, t: str, k: str) -> dict | None:
        if self.sabotage == "national_cle_prefixe":
            proches = sorted((kk for (tt, kk) in self.nat if tt == t and kk.startswith(k)), key=len)
            k = proches[-1] if proches else k
        r = self.nat.get((t, k))
        if r is None or _nombre(r.get("tx_sortants_en_emploi_sal_fr_12")) is None:
            return None
        if self.sabotage != "national_sans_seuil" and self.etablissements.get((t, k), 0) < SEUIL_ETABLISSEMENTS:
            return None
        return r

    def construire(self) -> None:
        from src.collect.graphe_debouches import fin_observation
        mentions = self._mentions()
        version = self.c.version(REGLE)
        type_noeud = "etablissement" if self.sabotage == "national_portee_etablissement" else "national"
        for f in sorted(self.formations, key=lambda x: x["id"]):
            if f["type"] not in TYPES:
                continue
            k = self.cle(f, mentions)
            if k is None:
                self.comptes[f"{f['type']}:sans clé"] += 1
                continue
            t = TYPES[f["type"]]
            r = self.ligne(t, k)
            if r is None:
                self.comptes[f"{f['type']}:pas de ligne nationale servie"] += 1
                continue
            kr = norme_libelle(r["libelle_diplome"])
            noeud = f"nat:insersup:{t}:{kr}"
            self.g.ajouter_noeud(noeud, type_noeud, f"{r['libelle_diplome']} ({r.get('type_diplome_long') or t}), France",
                                 REGLE, type_formation=t,
                                 attributs={"promotion": PROMO, "etablissements": self.etablissements.get((t, kr), 0)})
            for sys_, val in (("libelle_officiel_norme", kr), ("sise_diplome", r.get("diplome")),
                              ("nb_etablissements", self.etablissements.get((t, kr), 0))):
                self.g.ajouter_identifiant(noeud, sys_, val, SOURCE)
            origine = f"insersup:id={r['id']}"
            sortants = _nombre(r.get("nb_sortants_12"))
            for ind, col, unite, stat, famille in INDICATEURS:
                v = _nombre(r.get(col))
                if v is None:
                    continue
                taux = unite == "%"
                self.g.ajouter_fait({
                    "portee": noeud, "indicateur": ind, "famille": famille, "valeur_num": v if taux else int(v),
                    "unite": unite, "horizon_mois": 12, "millesime": PROMO, "source_id": SOURCE, "origine": origine,
                    "population": "diplômés de toutes les formations de cette mention en France (ensemble)",
                    "denominateur_type": "sortants" if taux else None, "effectif": int(sortants) if taux and sortants is not None else None,
                    "methode_code": "insersup_ligne_nationale", "statistique": stat,
                    # Secteur publié sur la ligne nationale : « Tous secteurs disciplinaires » (relevé le 12/10) ; T-DOMAINE
                    # exempte les nœuds nationaux, atteints par la clé exacte de la mention (T-NATIONAL).
                    "domaine_portee": f"insersup_national:{r.get('sectdis_lib')}",
                    "fin_observation": fin_observation(PROMO, 12)})
            self.g.ajouter_lien(f["id"], noeud, REGLE, version, preuve=origine)
            self.comptes[f"{f['type']}:national servi"] += 1

    def meta(self) -> dict:
        return {"regle": REGLE, "promotion": PROMO, "seuil_etablissements": SEUIL_ETABLISSEMENTS,
                "sabotage": self.sabotage, "comptes": dict(sorted(self.comptes.items()))}


def controler(con: sqlite3.Connection) -> dict[str, list]:
    """T-NATIONAL, lu sur la base construite : chaque lien de la règle part d'une fiche de licence, BUT ou master qui n'est
    pas une double licence, vers UN nœud national dont le libellé normé égale la clé de la fiche, réunissant au moins
    SEUIL_ETABLISSEMENTS établissements ; une fiche n'a qu'un tel lien."""
    fautes = []
    mentions: dict[str, list[str]] = defaultdict(list)
    for de, vers in con.execute("SELECT de, vers FROM lien WHERE nature = 'releve_de' AND (vers LIKE 'dn:licence:%' "
                                "OR vers LIKE 'dn:master:%')"):
        mentions[de].append(vers)
    vus = Counter()
    for de, vers, ftype, intit, spec, ntype, lib, nb in con.execute(
            "SELECT l.de, l.vers, f.type, f.intitule, f.specialite, n.type_noeud, "
            "(SELECT valeur FROM identifiant WHERE noeud_id = l.vers AND systeme = 'libelle_officiel_norme'), "
            "(SELECT valeur FROM identifiant WHERE noeud_id = l.vers AND systeme = 'nb_etablissements') "
            "FROM lien l JOIN formation f ON f.id = l.de JOIN noeud n ON n.noeud_id = l.vers "
            "WHERE l.nature = 'releve_de' AND l.regle_id = ?", (REGLE,)):
        vus[de] += 1
        if ftype == "but":
            cle = cle_but(spec)
        else:
            m = [x for x in mentions.get(de, []) if x.startswith(f"dn:{ftype}:")]
            cle = norme_libelle(m[0].split(":", 2)[2]) if len(m) == 1 else None
        if (ftype not in TYPES or (ftype == "licence" and est_double(intit)) or cle is None or ntype != "national"
                or lib != cle or int(nb or 0) < SEUIL_ETABLISSEMENTS):
            fautes.append((de, vers, cle, lib, nb))
    fautes += [(de, "plusieurs nationaux", n, None, None) for de, n in vus.items() if n > 1]
    return {"T-NATIONAL": fautes[:5]}
