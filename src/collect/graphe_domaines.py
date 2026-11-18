"""Domaines du graphe : chaque formation rangée dans une nomenclature officielle (ordre 2026-10-03-1255, marche M1).

Contrat : `docs/debouches/CONTRAT-donnees-debouches.md` v1.3 (sections 2.3, 2.5 et 16). Plan validé par Matteo
(« ok recos », 11295) : `docs/domaines/PLAN-rangement-par-domaine.md`.

M1 est un AJOUT : noeuds `domaine` et trois natures de lien, que rien ne lit. Les vues de lecture ne prennent que les
liens `releve_de`, les outils ne lisent ni `noeud` ni `lien` : les sorties restent identiques à l'octet (preuve :
docs/domaines/m1/).

- Nomenclatures officielles, chargées en entier depuis leur source : SISE (domaine de licence, discipline, secteur) lue
  dans InserSup, la source de nos faits universitaires (MonMaster porte les mêmes codes, contrôlé ici) ; NSF (domaine,
  sous-domaine, groupe) extraite du document INSEE (`docs/domaines/extraire_nsf.py`). Lien `sous_domaine_de` vers le
  poste parent.
- Couche d'affichage (P12) : `dom:aff:<cle>`, libellés en langage d'élève, seule couche inventée par nous ; lien
  `affiche_comme` d'un poste officiel vers son libellé, hérité par les postes enfants.
- `rangee_dans` : formation vers un poste officiel, `role` principal ou secondaire. Principal = la mention, la
  spécialité ou le diplôme (deux pour une double licence, marquée `double_diplome` dans les attributs de la
  formation ; `ordre` 1 et 2 dans l'ordre de l'intitulé, Matteo 11313) ; secondaire = parcours, option,
  majeure. Exception tracée (lot 4 de la couverture, Matteo 11815 et 11817) : un second principal par filière exacte,
  lu dans `principal_supplementaire.csv` (BTS CIEL option A : ingénieur, puis Informatique), marqué
  `principal_supplementaire` dans les attributs ; jamais avec un double diplôme (T-PRINCIPAL). La raison d'inclusion reste `formation.domaine` et `domaine_regle`, sans changement.

Levier de falsification : les sabotages `rangement_*` de `ORIENTIA_SABOTAGE_SOCLE` (src.collect.graphe_debouches).
"""
from __future__ import annotations

import csv
import json
import re
import sqlite3
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from src.collect import domaines as table_a
from src.collect.insertion import norme_libelle
from src.collect.mentions_decidees import MentionsDecidees
from src.collect.specifiques import Specifiques, specialite as specialite_l4
from src.collect.nsf_bts import GroupesBTS, cle_specialite

RACINE = Path(__file__).resolve().parents[2]
REFERENCES = RACINE / "data/reference/domaines"

# Intitulé de double diplôme (licences) : mesuré le 03/10 sur la base c84404ba22aa, 58 fiches. Une virgule dans la
# mention n'en est pas un signe (« Physique, chimie » est une mention nationale unique).
EST_DOUBLE = re.compile(r"\bdouble[- ](licence|dipl[ôo]me)\b", re.I)
NIVEAUX = {"sise": ("dom", "disc", "sect"), "nsf": ("dom", "sous", "grp")}
NIVEAU_NSF = {"domaine": "dom", "sous_domaine": "sous", "groupe": "grp"}
STATUTS_PRINCIPAL = ("exact_code", "valide", "propose")
# Règles de la table A lues pour les secondaires : celles qui rangent par un mot de l'intitulé (parcours, option).
REGLES_SECONDAIRES = ("I08", "I09", "I10", "I11", "M03", "S05")


def id_poste(nomenclature: str, niveau: str, code: str) -> str:
    return f"dom:{nomenclature}:{niveau}:{code}"


def id_affichage(cle: str) -> str:
    return f"dom:aff:{cle}"


def lire_csv(p: Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def sans_prefixe(texte: str | None, *prefixes: str) -> str:
    t = (texte or "").strip()
    for p in prefixes:
        t = re.sub(rf"^{p}\s+", "", t, flags=re.I)
    return t


@dataclass
class ReferencesDomaines:
    dossier: Path = REFERENCES
    nsf: list[dict] = field(default_factory=list)
    affichage: list[dict] = field(default_factory=list)
    affiche_comme: list[dict] = field(default_factory=list)
    par_type: list[dict] = field(default_factory=list)
    alias_mention: dict[str, dict] = field(default_factory=dict)
    doubles: dict[str, dict] = field(default_factory=dict)
    secondaires: dict[str, dict] = field(default_factory=dict)
    bts_nsf: dict[str, dict] = field(default_factory=dict)
    principal_supplementaire: dict[str, dict] = field(default_factory=dict)
    mentions_decidees: MentionsDecidees = field(default_factory=MentionsDecidees)
    specifiques: Specifiques = field(default_factory=Specifiques)

    @classmethod
    def charger(cls, dossier: Path = REFERENCES) -> "ReferencesDomaines":
        r = cls(dossier=dossier)
        r.nsf = lire_csv(dossier / "nsf.csv")
        r.affichage = lire_csv(dossier / "affichage.csv")
        r.affiche_comme = lire_csv(dossier / "affiche_comme.csv")
        r.par_type = lire_csv(dossier / "regles_par_type.csv")
        ids = [x["id"] for x in r.par_type]
        if len(ids) != len(set(ids)) or "" in ids:
            raise ValueError("regles_par_type.csv : identifiant vide ou en double (clé de preuve des liens)")
        r.alias_mention = {x["mention"]: x for x in lire_csv(dossier / "alias_mention.csv")}
        r.doubles = {x["id"]: x for x in lire_csv(dossier / "doubles_licences.csv")}
        r.secondaires = {x["regle_table_a"]: x for x in lire_csv(dossier / "secondaires_table_a.csv")}
        # Lot L1 : clé normée de la spécialité (nsf_bts.cle_specialite), la table s'écrivant par règle (table_bts_nsf).
        r.bts_nsf = {cle_specialite(x["specialite"]): x for x in lire_csv(dossier / "bts_nsf.csv")}
        r.principal_supplementaire = {x["filiere"]: x for x in lire_csv(dossier / "principal_supplementaire.csv")}
        r.mentions_decidees = MentionsDecidees.charger(dossier / "mention_decidee.csv")
        r.specifiques = Specifiques.charger(dossier / "specifiques_nsf.csv")
        return r

    def fichiers(self) -> list[Path]:
        return sorted(self.dossier.glob("*.csv"))


class Rangement:
    """Ajoute au graphe (`graphe_debouches.Graphe`) les noeuds de domaine et les liens de rangement."""

    def __init__(self, g, formations: list[dict], insersup: list[dict], monmaster: list[dict],
                 inserjeunes: list[dict], refs: ReferencesDomaines, version,
                 details: dict[str, str] | None = None, inserjeunes_cfa: list[dict] | None = None) -> None:
        self.g = g
        self.formations = sorted(formations, key=lambda f: f["id"])
        self.refs = refs
        self.version = version
        self.alarmes: list[str] = []
        self.sans_secondaire: list[tuple[str, str]] = []
        self.insersup = [r for r in insersup if r["sectdis"] != "all"]
        self.monmaster = {str(r["ifc"]): r for r in monmaster}
        self.inserjeunes = inserjeunes
        self.inserjeunes_cfa = inserjeunes_cfa or []
        self.regles_a = {r.regle: r for r in table_a.charger_table()}
        # Intitulé officiel et détail Parcoursup (corpus), plus riches que `formation.intitule` : 30 bachelors
        # d'écoles d'ingénieurs n'y ont que « Formation Bac + 3 » (mesuré le 03/10). Lus par les règles par type.
        self.details = details or {}
        self.regle_type: dict[str, dict] = {}
        self.doubles_a_relire: list[str] = []   # lot L3 : doubles diplômes rangés en « propose » (B182)

    # ── Nomenclatures ──────────────────────────────────────────────────────────────────────
    def _noeud(self, noeud_id: str, libelle: str, regle: str, attributs: dict) -> None:
        self.g.ajouter_noeud(noeud_id, "domaine", libelle, regle, attributs=attributs)

    def _lien(self, de: str, vers: str, nature: str, regle: str, *, statut: str = "exact_code", role=None,
              ordre=None, relu_par=None, relu_le=None, preuve=None, motif=None) -> None:
        self.g._une_fois(self.g.lien, (de, vers, nature), {
            "de": de, "vers": vers, "nature": nature, "statut": statut, "regle_id": regle,
            "regle_version": self.version(regle), "relu_par": relu_par or None, "relu_le": relu_le or None,
            "preuve": preuve, "motif": motif, "ordre": ordre, "raison_affichee": None, "role": role,
            "source_id": None}, "lien")

    def nomenclature_sise(self) -> None:
        parents: dict[str, set] = defaultdict(set)
        for r in self.insersup:
            postes = (("dom", r["dom"], r["dom_lib"]), ("disc", r["discipli"], r["discipli_lib"]),
                      ("sect", r["sectdis"], r["sectdis_lib"]))
            for niveau, code, libelle in postes:
                self._noeud(id_poste("sise", niveau, code), libelle, "nomenclature_sise",
                            {"nomenclature": "sise", "niveau": niveau, "code": code, "source": "insersup"})
            parents[id_poste("sise", "disc", r["discipli"])].add(id_poste("sise", "dom", r["dom"]))
            parents[id_poste("sise", "sect", r["sectdis"])].add(id_poste("sise", "disc", r["discipli"]))
        for enfant, p in sorted(parents.items()):
            if len(p) != 1:
                raise ValueError(f"SISE : {enfant} a {len(p)} parents dans InserSup : {sorted(p)}")
            self._lien(enfant, p.pop(), "sous_domaine_de", "nomenclature_sise")
        for ifc, r in sorted(self.monmaster.items()):
            for niveau, code, libelle in (("disc", r["discipline"], r["disci_lib"]),
                                          ("sect", r["secteur_disci"], r["secteur_disci_lib"])):
                n = self.g.noeud.get(id_poste("sise", niveau, code))
                if n is None or norme_libelle(n["libelle"]) != norme_libelle(libelle):
                    raise ValueError(f"MonMaster ifc {ifc} : {niveau} {code} « {libelle} » absent d'InserSup ou "
                                     "de libellé différent")

    def nomenclature_mentions(self) -> None:
        """Relectures 13645 : un poste par ligne `secteur_mention` incluse de `inclusion.csv` (MEEF, AEI), sous le secteur
        SISE de la ligne (sous sa discipline : la hiérarchie compte deux niveaux au plus, T-HIERARCHIE). Le master de cette mention y est rangé (règle exacte : c'est sa mention MonMaster), et la ligne
        `sise;mention;<id>` de `affiche_comme.csv` porte l'affichage décidé par Matteo, qui passe avant celui du
        secteur (la ligne d'affichage la plus proche gagne)."""
        from src.collect.inclusion import Inclusion
        secteurs = {r["secteur_disci_lib"]: r["discipline"] for r in self.monmaster.values()}
        self.postes_mention: dict[tuple[str, str], str] = {}
        for l in Inclusion.charger().lignes:
            if l["critere"] != "secteur_mention" or l["effet"] != "inclure":
                continue
            secteur, mention = l["valeur"].split("|", 1)
            if secteur not in secteurs:
                raise ValueError(f"inclusion.csv {l['id']} : secteur {secteur!r} absent de MonMaster")
            poste = id_poste("sise", "mention", l["id"])
            self._noeud(poste, mention, "nomenclature_sise",
                        {"nomenclature": "sise", "niveau": "mention", "code": l["id"], "source": "inclusion.csv"})
            self._lien(poste, id_poste("sise", "disc", secteurs[secteur]), "sous_domaine_de", "nomenclature_sise")
            self.postes_mention[(secteur, mention)] = poste

    def nomenclature_nsf(self) -> None:
        for r in self.refs.nsf:
            niveau = NIVEAU_NSF[r["niveau"]]
            self._noeud(id_poste("nsf", niveau, r["code"]), r["libelle"], "nomenclature_nsf",
                        {"nomenclature": "nsf", "niveau": niveau, "code": r["code"], "source": "insee_nsf_fqp03"})
        for r in self.refs.nsf:
            if r["parent"]:
                niveau = NIVEAU_NSF[r["niveau"]]
                parent = NIVEAUX["nsf"][NIVEAUX["nsf"].index(niveau) - 1]
                self._lien(id_poste("nsf", niveau, r["code"]), id_poste("nsf", parent, r["parent"]),
                           "sous_domaine_de", "nomenclature_nsf")

    def affichage(self) -> None:
        for a in self.refs.affichage:
            self._noeud(id_affichage(a["cle"]), a["libelle"], "affichage_eleve",
                        {"ordre": int(a["ordre"]), "statut": a["statut"], "relu_par": a["relu_par"] or None,
                         "relu_le": a["relu_le"] or None})
        for m in self.refs.affiche_comme:
            poste = id_poste(m["nomenclature"], m["niveau"], m["code"])
            if poste not in self.g.noeud:
                raise ValueError(f"affiche_comme.csv : poste {poste} absent des nomenclatures")
            if id_affichage(m["affichage"]) not in self.g.noeud:
                raise ValueError(f"affiche_comme.csv : libellé {m['affichage']} absent d'affichage.csv")
            self._lien(poste, id_affichage(m["affichage"]), "affiche_comme", "affichage_eleve", statut=m["statut"],
                       relu_par=m["relu_par"], relu_le=m["relu_le"], preuve=f"affiche_comme.csv:{poste}",
                       motif=m["note"] or None)

    # ── Correspondances officielles ───────────────────────────────────────────────────────
    def _secteur_par_libelle(self, types: tuple[str, ...]) -> dict[str, set]:
        t: dict[str, set] = defaultdict(set)
        for r in self.insersup:
            if r["type_diplome_long"] in types:
                t[norme_libelle(r["libelle_diplome"])].add(r["sectdis"])
        return t

    def _mention(self, mention: str, decidee: bool = False) -> tuple[str, str, dict] | None:
        """(poste, règle, champs de statut) du secteur SISE d'une mention de licence, ou None.

        `decidee` : à défaut de secteur unique, la mention tranchée par Matteo (mention_decidee.csv, 13655). Lue pour le
        principal d'une licence et les mentions d'une double licence, jamais pour le secondaire d'une PASS ou d'une LAS
        (sa majeure n'a pas été relue à ce titre)."""
        sect = self.mentions.get(norme_libelle(mention))
        if sect and len(sect) == 1:
            return id_poste("sise", "sect", next(iter(sect))), "domaine_mention_insersup", {
                "preuve": f"insersup:Licence générale:{mention}"}
        alias = self.refs.alias_mention.get(mention)
        if alias:
            sect = self.mentions.get(norme_libelle(alias["libelle_insersup"]))
            if not sect or len(sect) != 1:
                raise ValueError(f"alias_mention.csv : {alias['libelle_insersup']!r} sans secteur unique dans InserSup")
            return id_poste("sise", "sect", next(iter(sect))), "domaine_mention_alias", {
                "statut": alias["statut"], "relu_par": alias["relu_par"], "relu_le": alias["relu_le"],
                "preuve": f"insersup:Licence générale:{alias['libelle_insersup']}", "motif": alias["note"] or None}
        d = self.refs.mentions_decidees.ligne("Licence", mention) if decidee else None
        if d:
            return self._decidee(d)
        return None

    @staticmethod
    def _decidee(d: dict) -> tuple[str, str, dict]:
        return id_poste(d["nomenclature"], d["niveau"], d["code"]), "domaine_mention_decidee", {
            "statut": d["statut"], "relu_par": d["relu_par"] or None, "relu_le": d["relu_le"] or None,
            "preuve": f"mention_decidee.csv:{d['fili']}:{d['mention']}", "motif": d["note"] or None}

    def _par_type(self, f: dict) -> dict | None:
        texte = " | ".join(x for x in (f.get("intitule"), f.get("filiere"), f.get("specialite"),
                                       self.details.get(f["id"])) if x)
        # Relecture L4, section 6 (Matteo 13712) : une fiche d'un autre lot retypée vers un type du lot L4 (hors entrée
        # SPEC:) garde la règle validée de son type d'avant, « autre » ; son rangement ne change pas. Import local :
        # base_etape_c importe ce module.
        from src.collect.base_etape_c import TYPES_L4
        types = (f["type"], "autre") if f["type"] in TYPES_L4 and not (f.get("domaine_regle") or "").startswith("SPEC:") \
            else (f["type"],)
        for r in self.refs.par_type:
            if r["type"] in types and r["domaine_regle"] in ("*", f.get("domaine_regle")) \
                    and re.search(r["motif"], texte, re.I):
                return r
        return None

    def principaux(self, f: dict) -> list[dict]:
        """Liens principaux d'une formation : [{poste, regle, statut, ...}]."""
        t, fid = f["type"], f["id"]
        if f.get("domaine_regle") == "V3B-AUCUN":
            # V3b : école neuve au domaine non calculé, jamais rangée (marque domaine_non_precise). Mesure du 18/11 sur la
            # base reconstruite : sans ce retour, les règles « * » A-DEFAUT et A-DATA-BUSINESS rangeaient 10 de ces
            # fiches (ESMOD, Institut Français de la Mode...) au groupe 326 ou 310, en « valide ».
            return []
        if (f.get("domaine_regle") or "").startswith("SPEC:"):
            # Lot L4 (ordre 2026-10-27-1555) : poste écrit par la construction (« SPEC:type:nomenclature:niveau:code »),
            # statut de la ligne de specifiques_nsf.csv (type d'un bloc, sinon spécialité), comme les BTS (bts_nsf.csv).
            _, type_l4, n, niv, code = f["domaine_regle"].split(":")
            spe = "*" if (type_l4, "*") in self.refs.specifiques.lignes else specialite_l4(f.get("filiere"))
            x = self.refs.specifiques.lignes.get((type_l4, spe))
            if x is None:
                raise ValueError(f"{fid} : entrée par specifiques_nsf.csv sans ligne ({type_l4}, {spe!r})")
            if n == "aucun":
                # Train P2 (B263, 13739) : domaine non précisé, aucun rangement ; la fiche est marquée (T-PRINCIPAL).
                if x["nomenclature"] != "aucun" or x["statut"] != "valide":
                    raise ValueError(f"{fid} : entrée sans domaine sans ligne « aucun » validée ({type_l4}, {spe!r})")
                return []
            return [{"poste": id_poste(n, niv, code), "regle": "domaine_specifique", "statut": x["statut"],
                     "relu_par": x["relu_par"] or None, "relu_le": x["relu_le"] or None,
                     "preuve": f"specifiques_nsf.csv:{type_l4}|{spe}", "motif": x["note"] or None}]
        if t == "licence":
            d = self.refs.doubles.get(fid)
            if d and d["classe"] == "double_licence":
                out = []
                for m in (d["mention_1"], d["mention_2"]):
                    p = self._mention(m, decidee=True)
                    if p is None:
                        raise ValueError(f"{fid} : mention {m!r} de double licence sans secteur SISE")
                    out.append({"poste": p[0], "regle": "domaine_double_licence", "statut": d["statut"],
                                "relu_par": d["relu_par"], "relu_le": d["relu_le"], "preuve": p[2].get("preuve"),
                                "motif": d["note"] or None})
                # Lot L3 : deux mentions d'un même secteur SISE (droit et droit des affaires...) donnent un seul
                # rangement : un double diplôme au sens des domaines est un diplôme de deux domaines.
                return out[:1] if out[0]["poste"] == out[1]["poste"] else out
            a_relire = False
            if EST_DOUBLE.search(f.get("intitule") or "") and (not d or d["classe"] != "licence_plus_autre"):
                # Lot L3 (ordre 2026-10-27-1345, B182) : un double diplôme absent de la table ou « a_relire » est rangé
                # par la mention de sa fiche (principal de « licence_plus_autre », décision Q6 de Matteo 11295), en
                # « propose » jusqu'à la relecture ; avant le lot, la construction s'arrêtait (258 fiches sur la première base
                # L3 du 27/10, règle domaine_double_a_relire).
                self.doubles_a_relire.append(fid)
                a_relire = True
            # Lot 1 éco-gestion : une licence du jeu apprentissage (typée par son intitulé, T14) n'a pas de spécialité, sa
            # mention est dans la filière (mesure du 22/10 : 0 licence sans spécialité dans la base de prod).
            p = self._mention(sans_prefixe(f.get("specialite") or f.get("filiere"), "mention"), decidee=True)
            if p:
                if a_relire:
                    return [{"poste": p[0], **p[2], "regle": "domaine_double_a_relire", "statut": "propose",
                             "relu_par": None, "relu_le": None,
                             "motif": "double diplôme à relire (doubles_licences.csv) : rangé par la mention de la fiche"}]
                return [{"poste": p[0], "regle": p[1], "statut": "exact_code", **p[2]}]
        elif t == "master":
            r = self.monmaster.get(str(f["identifiant_source"]))
            if r:
                poste = self.postes_mention.get((r["secteur_disci_lib"], r["mention"]))
                if poste:
                    return [{"poste": poste, "regle": "domaine_secteur_monmaster", "statut": "exact_code",
                             "preuve": f"monmaster:ifc={r['ifc']}"}]
                return [{"poste": id_poste("sise", "sect", r["secteur_disci"]), "regle": "domaine_secteur_monmaster",
                         "statut": "exact_code", "preuve": f"monmaster:ifc={r['ifc']}"}]
        elif t == "but":
            spe = re.sub(r"\s+parcours\s+.*$", "", sans_prefixe(f.get("specialite"), "spécialité"), flags=re.I)
            sect = self.buts.get(norme_libelle(spe))
            if sect and len(sect) == 1:
                return [{"poste": id_poste("sise", "sect", next(iter(sect))), "regle": "domaine_specialite_but",
                         "statut": "exact_code", "preuve": f"insersup:BUT:{spe}"}]
            d = self.refs.mentions_decidees.ligne("BUT", spe)
            if d:
                # Lot L4, relecture L3 (13655) : spécialité à plusieurs secteurs SISE, tranchée par Matteo.
                p = self._decidee(d)
                return [{"poste": p[0], "regle": p[1], **p[2]}]
        elif t == "bts":
            # B31 (lot PASS/LAS) : les 2 BTS en apprentissage retypés par leur intitulé n'ont pas de spécialité, elle est
            # dans la filière ; mesure du 10/10 : aucun autre BTS de la base n'a de spécialité vide.
            spe = re.sub(r"\s+-\s+option\s+.*$", "", sans_prefixe(f.get("specialite") or f.get("filiere"), "spécialité"),
                         flags=re.I)
            # Lot L1 (ordre 2026-10-27-1200) : InserJeunes lycée, puis CFA, puis la table relue (nsf_bts.GroupesBTS).
            # Positions du groupe NSF SUPPOSÉES (D5 du socle) : le classement d'une spécialité est relu dans
            # bts_nsf.csv ; sans ligne validée, le lien reste à relire, jamais exact_code.
            lu, source, ligne = self.groupes_bts.groupe(spe)
            # Un groupe de la table (RNCP ou relecture) ne passe pas avant une règle par type qui s'applique : mesuré le
            # 27/10, les BTS Biologie médicale et Diététique, rangés en Santé par une règle validée, en sortaient et
            # perdaient leurs métiers (152 liens).
            if lu and source == "table" and self._par_type(f):
                lu = None
            if lu:
                lycee = self.groupes_bts.lycee.get(cle_specialite(spe), set()) == {lu}
                regle, motif = (("domaine_nsf_mefstat11", "groupe NSF lu en positions 7 à 9 du MEFSTAT11 : position supposée (D5)")
                                if source == "inserjeunes" and lycee else
                                ("domaine_nsf_inserjeunes_cfa", "groupe NSF lu en positions 4 à 6 du code CFA : position supposée")
                                if source == "inserjeunes" else
                                ("domaine_nsf_table", f"groupe NSF de bts_nsf.csv (source : {ligne.get('source') or 'relecture'})"))
                return [{"poste": id_poste("nsf", "grp", lu), "regle": regle,
                         "statut": ligne["statut"] if ligne else "propose",
                         "relu_par": (ligne["relu_par"] or None) if ligne else None,
                         "relu_le": (ligne["relu_le"] or None) if ligne else None,
                         "preuve": f"bts_nsf.csv:{spe}", "motif": motif}]
        r = self._par_type(f)
        if r:
            self.regle_type[fid] = r
            postes = [id_poste(r["nomenclature"], r["niveau"], r["code"])]
            if r.get("code_2"):
                # Double diplôme d'école (deux principaux, comme une double licence).
                postes.append(id_poste(r["nomenclature_2"], r["niveau_2"], r["code_2"]))
            return [{"poste": p, "regle": r["regle"], "statut": r["statut"], "relu_par": r["relu_par"],
                     "relu_le": r["relu_le"], "preuve": f"regles_par_type.csv:{r['id']}", "motif": r["note"] or None}
                    for p in postes]
        return []

    def secondaires(self, f: dict, principaux: list[str]) -> list[dict]:
        out = []
        if f["type"] in ("las", "pass"):
            # Spécialité libre : « option Droit - Université de Bordeaux - Antenne d'Agen », « mineure X ». La
            # mention est avant le premier « - » (mesuré le 03/10 sur les 800 PASS et LAS).
            m = sans_prefixe(f.get("specialite"), "majeure", "option", "mineure")
            p = None
            for candidat in dict.fromkeys((m, m.split(" - ")[0].strip())):
                p = self._mention(candidat) if candidat else None
                if p:
                    break
            if p:
                out.append({"poste": p[0], "regle": "domaine_secondaire_mention",
                            "statut": p[2].get("statut", "exact_code"), "relu_par": p[2].get("relu_par"),
                            "relu_le": p[2].get("relu_le"), "preuve": p[2].get("preuve"), "motif": p[2].get("motif")})
            elif m:
                self.sans_secondaire.append((f["id"], m))
        r = self.regle_type.get(f["id"])
        if r and r.get("sec_code"):
            out.append({"poste": id_poste(r["sec_nomenclature"], r["sec_niveau"], r["sec_code"]),
                        "regle": "domaine_par_type", "statut": r["statut"], "relu_par": r["relu_par"],
                        "relu_le": r["relu_le"], "preuve": f"regles_par_type.csv:{r['id']}",
                        "motif": r["note"] or None})
        # La raison d'inclusion (règle de la table A qui a fait entrer la fiche, lue sur l'intitulé complet de la
        # cartographie et le détail Parcoursup, plus riches que `intitule`) : psup:35342, Économie et gestion parcours
        # Informatique, n'a « informatique » que là.
        regle_inclusion = f.get("domaine_regle")
        if regle_inclusion in self.refs.secondaires:
            s = self.refs.secondaires[regle_inclusion]
            out.append({"poste": id_poste(s["nomenclature"], s["niveau"], s["code"]),
                        "regle": "domaine_secondaire_inclusion", "statut": s["statut"], "relu_par": s["relu_par"],
                        "relu_le": s["relu_le"], "preuve": f"domaine_regle {regle_inclusion}",
                        "motif": "raison d'inclusion dans la base (table A)"})
        texte = " | ".join(x for x in (f.get("intitule"), f.get("specialite")) if x)
        for regle_id in REGLES_SECONDAIRES:
            r = self.regles_a[regle_id]
            if r.intitule and r.intitule.search(table_a._norm(texte)):
                s = self.refs.secondaires[regle_id]
                out.append({"poste": id_poste(s["nomenclature"], s["niveau"], s["code"]),
                            "regle": "domaine_secondaire_intitule", "statut": s["statut"], "relu_par": s["relu_par"],
                            "relu_le": s["relu_le"], "preuve": f"table A {regle_id}",
                            "motif": "secondaire tiré de l'intitulé"})
        vus, garde = set(principaux), []
        montres = set().union(*(self.affiche(p) for p in principaux))
        for s in out:
            # Un secondaire n'est gardé que s'il montre un libellé de plus que les principaux et les secondaires déjà
            # gardés (dans l'ordre des sources) ; un poste peut porter deux libellés (Matteo 11302 : secteur 42).
            if s["poste"] in vus or self.affiche(s["poste"]) <= montres:
                continue
            vus.add(s["poste"])
            montres |= self.affiche(s["poste"])
            garde.append(s)
        return garde

    def affiche(self, poste: str) -> frozenset[str]:
        """Libellés d'affichage d'un poste (un ou plusieurs) : les siens, sinon ceux du plus proche parent (héritage)."""
        while poste:
            if poste in self.aff:
                return self.aff[poste]
            poste = self.parent.get(poste)
        return frozenset()

    def construire(self) -> None:
        self.nomenclature_sise()
        self.nomenclature_mentions()
        self.nomenclature_nsf()
        self.affichage()
        self.mentions = self._secteur_par_libelle(("Licence générale",))
        self.buts = self._secteur_par_libelle(("Bachelor universitaire de technologie",))
        self.groupes_bts = GroupesBTS.charger(self.inserjeunes, self.inserjeunes_cfa, self.refs.dossier)
        self.parent = {de: vers for (de, vers, nat) in self.g.lien if nat == "sous_domaine_de"}
        aff: dict[str, set] = defaultdict(set)
        for (de, vers, nat) in self.g.lien:
            if nat == "affiche_comme":
                aff[de].add(vers)
        self.aff = {k: frozenset(v) for k, v in aff.items()}
        self.sans_supplementaire: list[str] = []
        self.ranger(self.formations)
        if self.sans_secondaire:
            self.alarmes.append(f"{len(self.sans_secondaire)} PASS ou LAS sans secondaire (option ou majeure hors "
                                f"mention de licence), ex. {self.sans_secondaire[:3]}")

    def ranger(self, formations: list[dict]) -> None:
        """Rangements principaux et secondaires de `formations`. Appelée par `construire` sur toutes les fiches, puis par
        la construction sur les fiches neuves posées après elle (V3b couche 1, refus du 18/11 par T-PRINCIPAL : les
        écoles neuves passent par le même mécanisme, `regles_par_type.csv`, pas par un chemin à part)."""
        for f in formations:
            ps = self.principaux(f)
            marque = "double_diplome" if len(ps) == 2 else None
            if not ps and (f.get("domaine_regle") or "").startswith("SPEC:") and ":aucun:" in f["domaine_regle"]:
                marque = "domaine_non_precise"         # B263 : exemptée de T-PRINCIPAL, elle seule
            if not ps and f.get("domaine_regle") == "V3B-AUCUN":
                marque = "domaine_non_precise"         # V3b : école neuve au domaine non calculé (arbitrage du 18/11)
            sup = self.refs.principal_supplementaire.get(f.get("filiere") or "")
            if sup and marque and (self.refs.doubles.get(f["id"]) or {}).get("statut") == "valide":
                # Relecture L4, section 6 bis (Matteo 13712) : une double relue garde ses deux principaux, sans le principal
                # supplémentaire de sa filière (licence Sciences et technologies : maths). Une double non relue arrête
                # toujours la construction (ci-dessous).
                self.sans_supplementaire.append(f["id"])
                sup = None
            if sup:
                # Lot 4 (Matteo 11815, 11817) : second principal par filière exacte, après le principal du diplôme.
                if marque:
                    raise ValueError(f"{f['id']} : principal supplémentaire sur un double diplôme")
                ps = [*ps, {"poste": id_poste(sup["nomenclature"], sup["niveau"], sup["code"]),
                            "regle": "domaine_principal_supplementaire", "statut": sup["statut"],
                            "relu_par": sup["relu_par"], "relu_le": sup["relu_le"],
                            "preuve": f"principal_supplementaire.csv:{f['filiere']}", "motif": sup["note"] or None}]
                marque = "principal_supplementaire"
            # Deux principaux d'un double diplôme : même niveau (rôle principal tous les deux, marque double_diplome) ;
            # `ordre` suit l'intitulé (« Mathématiques / Informatique » : Maths puis Informatique), Matteo 11313.
            for i, p in enumerate(ps, 1):
                self._lien(f["id"], p["poste"], "rangee_dans", p["regle"], statut=p["statut"], role="principal",
                           ordre=i, relu_par=p.get("relu_par"), relu_le=p.get("relu_le"), preuve=p.get("preuve"),
                           motif=p.get("motif"))
            if marque:
                n = self.g.noeud[f["id"]]
                attributs = json.loads(n["attributs_json"]) if n["attributs_json"] else {}
                n["attributs_json"] = json.dumps({**attributs, marque: True}, ensure_ascii=False, sort_keys=True)
            for i, s in enumerate(self.secondaires(f, [p["poste"] for p in ps]), 1):
                self._lien(f["id"], s["poste"], "rangee_dans", s["regle"], statut=s["statut"], role="secondaire",
                           ordre=i, relu_par=s.get("relu_par"), relu_le=s.get("relu_le"), preuve=s.get("preuve"),
                           motif=s.get("motif"))


# ── Contrôles bloquants (contrat 16.4) ─────────────────────────────────────────────────────
AFFICHE = """WITH RECURSIVE monte(depart, poste, n) AS (
    SELECT noeud_id, noeud_id, 0 FROM noeud WHERE type_noeud = 'domaine' AND noeud_id NOT LIKE 'dom:aff:%'
    UNION ALL SELECT m.depart, l.vers, m.n + 1 FROM monte m
    JOIN lien l ON l.de = m.poste AND l.nature = 'sous_domaine_de' WHERE m.n < 6),
porte(depart, n, aff) AS (
    SELECT m.depart, m.n, a.vers FROM monte m JOIN lien a ON a.de = m.poste AND a.nature = 'affiche_comme'),
affiche(poste, aff) AS (
    SELECT p.depart, p.aff FROM porte p WHERE p.n = (SELECT min(q.n) FROM porte q WHERE q.depart = p.depart))"""


# Vue de lecture des domaines (marche M2) : P5 appliqué aux rangements. Seuls les rangements exact_code ou valide,
# affichés par un rattachement exact_code ou valide vers un libellé relu (statut « valide » dans affichage.csv), sortent.
VUE_RANGEMENT = """
CREATE VIEW rangement_lu AS
WITH RECURSIVE monte(depart, poste, n) AS (
    SELECT noeud_id, noeud_id, 0 FROM noeud WHERE type_noeud = 'domaine' AND noeud_id NOT LIKE 'dom:aff:%'
    UNION ALL SELECT m.depart, l.vers, m.n + 1 FROM monte m
    JOIN lien l ON l.de = m.poste AND l.nature = 'sous_domaine_de' WHERE m.n < 6),
porte(depart, n, aff) AS (
    SELECT m.depart, m.n, a.vers FROM monte m JOIN lien a ON a.de = m.poste AND a.nature = 'affiche_comme'
    AND a.statut IN ('exact_code', 'valide')),
affiche(poste, aff) AS (
    SELECT p.depart, p.aff FROM porte p WHERE p.n = (SELECT min(q.n) FROM porte q WHERE q.depart = p.depart))
SELECT l.de AS id, l.role AS role, l.ordre AS ordre, l.vers AS poste, substr(af.aff, 9) AS cle, n.libelle AS libelle,
       CAST(json_extract(n.attributs_json, '$.ordre') AS INTEGER) AS rang
FROM lien l JOIN affiche af ON af.poste = l.vers JOIN noeud n ON n.noeud_id = af.aff
WHERE l.nature = 'rangee_dans' AND l.statut IN ('exact_code', 'valide')
  AND json_extract(n.attributs_json, '$.statut') = 'valide';
"""


# site_dauphine_2026 (lot Dauphine, accord de Jarvis du 30/10) : le rangement d'une fiche née d'un site vers la branche
# propre dom:site, exact par construction ; son affichage reste « propose » faute de ligne relue (F1, B330).
# sise_fiches_neuves (vague 2, ordre 2026-11-16-1340, conception V2 relue par Jarvis le 16/11, choix 2 = A) : même
# rangement que le lot Dauphine, vers la même branche dom:site, exact par construction.
EXACTS = ("domaine_mention_insersup", "domaine_secteur_monmaster", "domaine_specialite_but", "site_dauphine_2026",
          "sise_fiches_neuves")


def regle_relue(refs: ReferencesDomaines, de: str, vers: str, nature: str, regle: str, preuve: str | None) -> tuple:
    """(statut, relu_par, relu_le) que la ligne de référence d'un lien de domaine lui impose (validation par règle)."""
    def de_ligne(r: dict | None) -> tuple:
        return (r["statut"], r["relu_par"] or None, r["relu_le"] or None) if r else ("propose", None, None)
    preuve = preuve or ""
    if nature == "sous_domaine_de" or regle in EXACTS:
        return ("exact_code", None, None)
    if nature == "affiche_comme":
        return de_ligne(next((m for m in refs.affiche_comme if f"dom:{m['nomenclature']}:{m['niveau']}:{m['code']}"
                              == de and id_affichage(m["affichage"]) == vers), None))
    if preuve.startswith("regles_par_type.csv:"):
        return de_ligne(next((r for r in refs.par_type if r["id"] == preuve.split(":", 1)[1]), None))
    if preuve.startswith("bts_nsf.csv:"):
        return de_ligne(refs.bts_nsf.get(cle_specialite(preuve.split(":", 1)[1])))
    if preuve.startswith("specifiques_nsf.csv:"):
        return de_ligne(refs.specifiques.lignes.get(tuple(preuve.split(":", 1)[1].split("|", 1))))
    if preuve.startswith("principal_supplementaire.csv:"):
        return de_ligne(refs.principal_supplementaire.get(preuve.split(":", 1)[1]))
    if regle == "domaine_double_licence":
        return de_ligne(refs.doubles.get(de))
    if regle == "domaine_double_a_relire":
        return ("propose", None, None)                    # lot L3 (B182) : aucune ligne relue ne le porte encore
    if regle == "domaine_mention_decidee":
        # Lot L4 (13655) : après les règles des doubles, dont la preuve peut aussi nommer la mention tranchée.
        fili, mention = preuve.removeprefix("mention_decidee.csv:").split(":", 1)
        return de_ligne(refs.mentions_decidees.ligne(fili, mention))
    if regle in ("domaine_secondaire_inclusion", "domaine_secondaire_intitule"):
        return de_ligne(refs.secondaires.get((preuve.split() or [""])[-1]))
    if regle in ("domaine_mention_alias", "domaine_secondaire_mention"):
        alias = next((a for a in refs.alias_mention.values()
                      if preuve.endswith(":" + a["libelle_insersup"])), None)
        return de_ligne(alias) if alias or regle == "domaine_mention_alias" else ("exact_code", None, None)
    return ("?", None, None)


def controler(con: sqlite3.Connection, refs: ReferencesDomaines | None = None) -> dict[str, list]:
    refs = refs or ReferencesDomaines.charger()
    q = lambda sql: [tuple(r) for r in con.execute(sql).fetchall()]  # noqa: E731

    def principal(a: str) -> str:
        return f"{a}.nature = 'rangee_dans' AND {a}.role = 'principal' AND {a}.statut <> 'rejete'"

    fautes = {
        "T-PRINCIPAL": q(f"""SELECT f.id, count(l.vers), json_extract(n.attributs_json, '$.double_diplome')
            FROM formation f JOIN noeud n ON n.noeud_id = f.id LEFT JOIN lien l ON l.de = f.id AND {principal('l')}
            GROUP BY f.id HAVING (count(l.vers) = 0
                                  AND coalesce(json_extract(n.attributs_json, '$.domaine_non_precise'), 0) <> 1)
            OR (count(l.vers) > 0 AND coalesce(json_extract(n.attributs_json, '$.domaine_non_precise'), 0) = 1)
            OR count(l.vers) > 2
            OR (count(l.vers) = 2) <> ((coalesce(json_extract(n.attributs_json, '$.double_diplome'), 0) = 1)
                                       + (coalesce(json_extract(n.attributs_json, '$.principal_supplementaire'), 0) = 1)
                                       = 1)
            LIMIT 5"""),
        # Lot 4 : un second principal hors des filières de principal_supplementaire.csv (Matteo 11815, 11817).
        "T-PRINCIPAL-SUPPLEMENTAIRE": [r for r in q(
            "SELECT f.id, f.filiere, l.vers FROM formation f JOIN lien l ON l.de = f.id AND l.nature = 'rangee_dans' "
            "AND l.regle_id = 'domaine_principal_supplementaire'")
            if (x := refs.principal_supplementaire.get(r[1] or "")) is None
            or r[2] != id_poste(x["nomenclature"], x["niveau"], x["code"])][:5],
        "T-HIERARCHIE": q("""WITH RECURSIVE monte(depart, poste, n) AS (
                SELECT noeud_id, noeud_id, 0 FROM noeud WHERE type_noeud = 'domaine' AND noeud_id NOT LIKE 'dom:aff:%'
                UNION ALL SELECT m.depart, l.vers, m.n + 1 FROM monte m
                JOIN lien l ON l.de = m.poste AND l.nature = 'sous_domaine_de' WHERE m.n < 6)
            SELECT depart, max(n), 'pas de racine dom: ou cycle' FROM monte GROUP BY depart
            HAVING max(n) > 2 OR sum(poste LIKE 'dom:%:dom:%') <> 1 LIMIT 5""")
        + q("""SELECT de, count(*), 'plusieurs parents' FROM lien WHERE nature = 'sous_domaine_de' GROUP BY de
               HAVING count(*) > 1 LIMIT 5""")
        + q("""SELECT n.noeud_id, 0, 'poste sans parent' FROM noeud n WHERE n.type_noeud = 'domaine'
               AND n.noeud_id NOT LIKE 'dom:aff:%' AND n.noeud_id NOT LIKE 'dom:%:dom:%'
               AND NOT EXISTS (SELECT 1 FROM lien l WHERE l.de = n.noeud_id AND l.nature = 'sous_domaine_de')
               LIMIT 5"""),
        "T-AFFICHAGE": q(f"""{AFFICHE} SELECT l.de, l.vers FROM lien l LEFT JOIN affiche a ON a.poste = l.vers
            WHERE {principal('l')} AND a.aff IS NULL LIMIT 5"""),
        # Un secondaire doit montrer au moins un libellé que les principaux ne montrent pas (contrat 16.4).
        "T-SECONDAIRE": q(f"""{AFFICHE} SELECT s.de, s.vers FROM lien s
            WHERE s.nature = 'rangee_dans' AND s.role = 'secondaire' AND NOT EXISTS (
                SELECT 1 FROM affiche sa WHERE sa.poste = s.vers AND sa.aff NOT IN (
                    SELECT pa.aff FROM lien p JOIN affiche pa ON pa.poste = p.vers
                    WHERE p.de = s.de AND {principal('p')})) LIMIT 5"""),
        "T-NATURES": q("""SELECT l.de, l.vers, l.nature FROM lien l JOIN noeud a ON a.noeud_id = l.de
            JOIN noeud b ON b.noeud_id = l.vers WHERE
            (l.nature = 'rangee_dans' AND NOT (a.type_noeud = 'formation' AND b.type_noeud = 'domaine'
                                                AND b.noeud_id NOT LIKE 'dom:aff:%'))
            OR (l.nature = 'sous_domaine_de' AND NOT (a.type_noeud = 'domaine' AND b.type_noeud = 'domaine'
                AND substr(a.noeud_id, 1, 8) = substr(b.noeud_id, 1, 8) AND b.noeud_id NOT LIKE 'dom:aff:%'))
            OR (l.nature = 'affiche_comme' AND NOT (a.type_noeud = 'domaine' AND b.noeud_id LIKE 'dom:aff:%'))
            LIMIT 5"""),
    }
    # Validation par règle (plan M2, 1.1) : un lien ne change de statut que par sa ligne de référence.
    fautes["T-REGLE-RELUE"] = [
        (de, vers, nature, (statut, relu_par, relu_le), attendu)
        for de, vers, nature, regle, preuve, statut, relu_par, relu_le in con.execute(
            "SELECT de, vers, nature, regle_id, preuve, statut, relu_par, relu_le FROM lien "
            "WHERE nature IN ('rangee_dans', 'sous_domaine_de', 'affiche_comme') ORDER BY de, vers")
        if (attendu := regle_relue(refs, de, vers, nature, regle, preuve)) != (statut, relu_par, relu_le)][:5]
    return {k: v for k, v in fautes.items() if v}


def alarmes(con: sqlite3.Connection) -> list[str]:
    """Rangements à relire, comptés par règle et par rôle (la liste nommée est dans la base, nature rangee_dans)."""
    return [f"rangements à relire (propose) : {n} {role}(s) par la règle {regle}" for regle, role, n in con.execute(
        "SELECT regle_id, role, count(*) FROM lien WHERE nature = 'rangee_dans' AND statut = 'propose' "
        "GROUP BY regle_id, role ORDER BY regle_id, role")] + [
        f"libellés d'affichage à relire (P12) : {n}" for (n,) in con.execute(
            "SELECT count(*) FROM noeud WHERE noeud_id LIKE 'dom:aff:%' "
            "AND json_extract(attributs_json, '$.statut') <> 'valide'") if n]


def saboter(con: sqlite3.Connection, nom: str) -> None:
    un = lambda sql: con.execute(sql).fetchone()  # noqa: E731
    if nom == "rangement_supplementaire_hors_perimetre":
        # Lot 4 : une fiche hors CIEL A reçoit un second principal marqué (règle et attribut), comme un CIEL A.
        # Statut et preuve cohérents avec une ligne absente (propose) : seul le périmètre est faux.
        de, fil = un("SELECT f.id, f.filiere FROM formation f JOIN noeud n ON n.noeud_id = f.id WHERE f.type = 'bts' "
                     "AND f.filiere NOT LIKE 'Cybersécurité%' AND json_extract(n.attributs_json, '$.double_diplome') "
                     "IS NULL ORDER BY f.id")
        con.execute("INSERT INTO lien (de, vers, nature, statut, regle_id, regle_version, role, ordre, preuve) VALUES "
                    "(?, 'dom:sise:sect:14', 'rangee_dans', 'propose', 'domaine_principal_supplementaire', 'sabotage', "
                    "'principal', 2, ?)", (de, f"principal_supplementaire.csv:{fil}"))
        con.execute("UPDATE noeud SET attributs_json = json_set(coalesce(attributs_json, '{}'), "
                    "'$.principal_supplementaire', 1) WHERE noeud_id = ?", (de,))
    elif nom == "rangement_sans_principal":
        de = un("SELECT de FROM lien WHERE nature = 'rangee_dans' AND role = 'principal' AND de LIKE 'psup:%' "
                "ORDER BY de")[0]
        con.execute("DELETE FROM lien WHERE de = ? AND nature = 'rangee_dans' AND role = 'principal'", (de,))
    elif nom == "rangement_double_un_principal":
        de, vers = un("SELECT l.de, max(l.vers) FROM lien l JOIN noeud n ON n.noeud_id = l.de WHERE l.nature = "
                      "'rangee_dans' AND l.role = 'principal' AND json_extract(n.attributs_json, '$.double_diplome') = 1 "
                      "GROUP BY l.de ORDER BY l.de")
        con.execute("DELETE FROM lien WHERE de = ? AND vers = ? AND nature = 'rangee_dans'", (de, vers))
    elif nom == "rangement_cycle":
        con.execute("INSERT INTO lien (de, vers, nature, statut, regle_id, regle_version) VALUES "
                    "('dom:sise:dom:STS', 'dom:sise:sect:14', 'sous_domaine_de', 'exact_code', 'nomenclature_sise', "
                    "'sabotage')")
    elif nom == "rangement_orphelin":
        con.execute("DELETE FROM lien WHERE de = 'dom:nsf:grp:331' AND nature = 'sous_domaine_de'")
    elif nom == "rangement_sans_affichage":
        con.execute("DELETE FROM lien WHERE nature = 'affiche_comme' AND vers = 'dom:aff:sante'")
    elif nom == "rangement_secondaire_egal":
        # Un secondaire d'un autre poste mais du même libellé affiché que le principal (Informatique en NSF 326
        # sur une licence de secteur SISE Informatique).
        de = un("SELECT de FROM lien WHERE nature = 'rangee_dans' AND role = 'principal' "
                "AND vers = 'dom:sise:sect:14' AND de LIKE 'psup:%' ORDER BY de")[0]
        con.execute("DELETE FROM lien WHERE de = ? AND vers = 'dom:nsf:grp:326' AND nature = 'rangee_dans'", (de,))
        con.execute("INSERT INTO lien (de, vers, nature, statut, regle_id, regle_version, role, ordre) VALUES "
                    "(?, 'dom:nsf:grp:326', 'rangee_dans', 'propose', 'domaine_secondaire_intitule', 'sabotage', "
                    "'secondaire', 9)", (de,))
    elif nom == "rangement_relu_sans_regle":
        # Un rattachement d'affichage passé « valide » dans la base sans que sa ligne de référence le soit.
        con.execute("UPDATE lien SET statut = 'valide', relu_par = 'sabotage', relu_le = '2026-10-03' WHERE rowid = "
                    "(SELECT min(rowid) FROM lien WHERE nature = 'affiche_comme' AND statut = 'propose')")
    elif nom == "rangement_eco_sans_principal":
        # Lot 1 éco-gestion : T-PRINCIPAL sur une fiche du domaine (la première école de commerce, règle EG-ECOLE).
        de = un("SELECT f.id FROM formation f WHERE f.domaine_regle = 'E06' ORDER BY f.id")[0]
        con.execute("DELETE FROM lien WHERE de = ? AND nature = 'rangee_dans' AND role = 'principal'", (de,))
    elif nom == "rangement_eco_orphelin":
        # Lot 1 éco-gestion : T-HIERARCHIE, le groupe NSF 314 (rangement du DCG) détaché de son sous-domaine.
        con.execute("DELETE FROM lien WHERE de = 'dom:nsf:grp:314' AND nature = 'sous_domaine_de'")
    elif nom == "rangement_eco_sans_affichage":
        # Lot 1 éco-gestion : T-AFFICHAGE, plus aucun poste n'est affiché « Économie et gestion ».
        con.execute("DELETE FROM lien WHERE nature = 'affiche_comme' AND vers = 'dom:aff:eco_gestion'")
    elif nom == "rangement_nature":
        con.execute("UPDATE lien SET vers = 'dom:aff:info' WHERE rowid = (SELECT min(rowid) FROM lien "
                    "WHERE nature = 'rangee_dans' AND role = 'principal')")
    else:
        raise ValueError(f"sabotage {nom!r} inconnu")
