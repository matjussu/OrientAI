"""Fil des maths, marche F1 : liens licence vers master et insertion des masters, dans le graphe, lus par rien.

Ordre 2026-10-04-1315 (Jarvis) ; plan `~/projets/_orientai-ref/fil-maths/PLAN-fil-des-maths.md`, décisions de Matteo
F0-1 à F0-5 (« ok recos », 11355). Contrat : `docs/debouches/CONTRAT-donnees-debouches.md` v1.5 (sections 2.2, 2.5,
6.2, 9.4, 10.4, 17).

Périmètre : les licences et les masters dont un rangement principal s'affiche « Maths » (la même règle que la vue
`rangement_lu`, recalculée ici sur le graphe en mémoire ; T-FIL-PERIMETRE vérifie l'égalité sur la base écrite).

Ce module ajoute :
- les noeuds `diplome_national` des mentions (`dn:licence:<mention normée>`, `dn:master:<mention normée>`) ;
- `compatible_reglementaire` : mention de licence vers mention de master, une ligne par paire écrite dans l'annexe de
  l'arrêté du 29/06/2026 (`data/reference/debouches/sources/compat_licence_master_2026.csv`, extrait par
  `docs/debouches/fil_maths/extraire_annexe_compat.py`) ; `exact_code` quand la graphie de l'annexe donne la mention,
  statut de la ligne d'alias (`alias_mention_master.csv`) sinon. Aucun rapprochement par ressemblance (F0-2) ;
- `releve_de` d'une fiche vers sa mention nationale (licence : filière Parcoursup ; master : mention MonMaster), et,
  pour une double licence, vers sa seconde mention (`doubles_licences.csv`) au statut de `regles_relues_fil.csv` ;
- l'insertion des masters (contrat 11.5) : noeud InserSup « Master LMD », ses faits, et un lien `releve_de` au statut
  de `regles_relues_fil.csv` (propose tant que Matteo n'a pas validé la règle) ;
- la vue `lien_lu` (P5 appliqué aux liens qui portent eux-mêmes l'information) : liens `exact_code` ou `valide`, d'une
  source ouverte.

Rien ne lit `lien_lu` ni les noeuds `diplome_national` avant F2 ; les liens d'insertion sont `propose`, donc invisibles
de `fait_expose`. Les sorties des outils restent identiques à l'octet (preuve : docs/debouches/fil_maths/).

Levier de falsification : les sabotages `fil_*` de `ORIENTIA_SABOTAGE_SOCLE` (src.collect.graphe_debouches).
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sqlite3
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from src.collect.inclusion import Inclusion
from src.collect.insertion import ORDRE_PROMOS, CalculInsertion, norme_libelle

RACINE = Path(__file__).resolve().parents[2]
REFERENCES = RACINE / "data/reference/debouches"
DOMAINES = RACINE / "data/reference/domaines"
SOURCE_ANNEXE = "annexe_compat_licence_master_2026"
SOURCE_SALAIRES_2022 = "insersup_salaires_2022"
PAIRES = REFERENCES / "sources/compat_licence_master_2026.csv"
PDF = REFERENCES / "sources/bo_esr_2026_29_annexe_compat_licence_master.pdf"
LIENS_DECIDES = REFERENCES / "liens_fil_decides.csv"
ALIAS_LICENCE = REFERENCES / "alias_mention_licence.csv"
URL_PDF = "https://www.enseignementsup-recherche.gouv.fr/sites/default/files/ensup441_annexe.ok_.pdf.pdf"
CLE_AFFICHAGE = "dom:aff:maths"
# Périmètre du fil licence-master : les clés d'affichage marquées `fil_licence_master = oui` dans la table d'inclusion
# (lot L0 de la couverture totale, ordre 2026-10-27-0900). Elle reprend les décisions d'avant : les maths (F2), puis
# l'informatique (couverture, lot 1, ordre 2026-10-07-1611, conception `docs/couverture/CONCEPTION-lots-1-2.md`) et
# l'économie-gestion (lot 1, ordre 2026-10-22-1450, contrat docs/domaines/eco_gestion/, sections 3 et 4), libellés relus
# par Matteo (11302). La santé n'y est pas : ses diplômes ont leur propre règle (graphe_metiers.Sante).
CLES_VUE_PERIMETRE = Inclusion.charger().cles_fil()
CLES_PERIMETRE = tuple(f"dom:aff:{c}" for c in CLES_VUE_PERIMETRE)
EXPOSES = ("exact_code", "valide")
# Raison posée à la construction sur l'insertion de tout master (base_etape_c), d'avant le graphe. Fausse depuis que
# l'insertion des masters passe par ce module (453 des 480 masters ont une ligne, mesure du 12/10 sur 68ab218c61f8).
# Lot insertion, défaut D-1 de l'éclaireur (go de Matteo 12124) : `resumes` la remplace par la cause MESURÉE du manque,
# et T-FIL-RAISON-MASTER refuse une base où elle reste. Causes mesurées le 12/10 sur les 27 masters qui la portaient
# (docs/couverture/insertion/mesures/masters_sans_ligne_68ab218c61f8.json) : 23 mention absente pour l'établissement,
# 4 établissement absent ; témoin, les 453 masters qui ont une ligne trouvent tous leur clé.
RAISON_MASTER_B1 = "insertion des masters non collectée (l'étape B-1 couvre le post-bac)"
RAISONS_MASTER = {
    "sans_paysage": "MonMaster ne donne pas l'identifiant Paysage de cet établissement : aucun rapprochement possible "
                    "avec InserSup",
    "etablissement_absent": "InserSup ne publie aucune ligne de master sous l'identifiant (Paysage) de cet établissement",
    "mention_absente": "InserSup ne publie pas cette mention de master pour cet établissement",
    "plusieurs_lignes": "plusieurs lignes InserSup possibles pour cette mention dans cet établissement : aucune n'est "
                        "choisie",
}
# Règles dont le statut vient d'une ligne de référence relue (validation par règle, contrat 16.5 et 17).
REGLES_RELUES = ("seconde_mention_double_licence", "paysage_mention_master")
REGLES_EXACTES = ("mention_licence_annexe_2026", "mention_master_annexe_2026", "compat_annexe_2026",
                  "mention_master_monmaster_2025")
NATURES_LUES = ("compatible_reglementaire", "mene_a_observe", "mene_a_reglementaire", "alimente")
POPULATION = "diplômés sortants, ensemble (genre, nationalité, régime d'inscription)"


def lire_csv(p: Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def id_mention(niveau: str, libelle: str) -> str:
    return f"dn:{niveau}:{norme_libelle(libelle)}"


def sans_tiret_final(texte: str) -> str:
    """« Physique - » (doubles_licences.csv, intitulé coupé) -> « Physique »."""
    return re.sub(r"\s*-\s*$", "", texte or "").strip()


@dataclass
class ReferencesFil:
    paires: list[dict] = field(default_factory=list)
    alias: dict[str, dict] = field(default_factory=dict)
    # Une ligne par règle et par périmètre relu (colonne `perimetre`), chacune avec son relecteur et son message.
    relues: dict[str, list[dict]] = field(default_factory=dict)
    doubles: dict[str, dict] = field(default_factory=dict)
    # Décisions de Matteo sur un lien nommé (de, vers, règle) : priment sur la ligne de sa règle (11360 : 6 liens de
    # seconde mention retirés).
    decides: dict[tuple, dict] = field(default_factory=dict)
    # Lot L4, relecture L3 (13655) : mention Parcoursup d'une licence vers sa graphie de l'annexe (LLCER, info-com, STAPS
    # par parcours). Une ligne à motif ne vaut que pour une fiche dont l'intitulé le porte.
    alias_licence: dict[str, list[dict]] = field(default_factory=dict)

    @classmethod
    def charger(cls) -> "ReferencesFil":
        releves = json.loads((REFERENCES / "sources/releves.json").read_text(encoding="utf-8"))
        for p in (PAIRES, PDF):
            attendu = releves[p.name]["sha256"]
            if hashlib.sha256(p.read_bytes()).hexdigest() != attendu:
                raise ValueError(f"{p.name} : sha différent de releves.json ({attendu[:12]})")
        r = cls()
        r.paires = lire_csv(PAIRES)
        r.alias = {}
        for a in lire_csv(REFERENCES / "alias_mention_master.csv"):
            if a["graphie_annexe"] in r.alias:
                raise ValueError(f"alias_mention_master.csv : graphie en double {a['graphie_annexe']!r}")
            r.alias[a["graphie_annexe"]] = a
        r.relues = defaultdict(list)
        for x in lire_csv(REFERENCES / "regles_relues_fil.csv"):
            cles = x["perimetre"].split(",")
            if not set(cles) <= set(CLES_VUE_PERIMETRE):
                raise ValueError(f"regles_relues_fil.csv : périmètre inconnu {x['perimetre']!r} ({x['regle_id']})")
            if any(set(cles) & set(y["perimetre"].split(",")) for y in r.relues[x["regle_id"]]):
                raise ValueError(f"regles_relues_fil.csv : deux lignes pour un même périmètre ({x['regle_id']})")
            r.relues[x["regle_id"]].append(x)
        r.relues = dict(r.relues)
        manquantes = set(REGLES_RELUES) - set(r.relues)
        if manquantes:
            raise ValueError(f"regles_relues_fil.csv : règles sans ligne {sorted(manquantes)}")
        r.doubles = {x["id"]: x for x in lire_csv(DOMAINES / "doubles_licences.csv")}
        graphies = {p["licence"] for p in r.paires}
        r.alias_licence = defaultdict(list)
        for a in lire_csv(ALIAS_LICENCE):
            if a["graphie_annexe"] not in graphies:
                raise ValueError(f"alias_mention_licence.csv : graphie absente de l'annexe {a['graphie_annexe']!r}")
            re.compile(a["motif"])
            r.alias_licence[a["mention"]].append(a)
        r.alias_licence = dict(r.alias_licence)
        for d in lire_csv(LIENS_DECIDES):
            if not d["relu_par"] or not d["relu_le"]:
                raise ValueError(f"liens_fil_decides.csv : décision sans relecteur {d['de']} -> {d['vers']}")
            r.decides[(d["de"], d["vers"], d["regle_id"])] = d
        return r

    @staticmethod
    def fichiers() -> list[Path]:
        return [PAIRES, PDF, REFERENCES / "alias_mention_master.csv", REFERENCES / "regles_relues_fil.csv",
                LIENS_DECIDES, ALIAS_LICENCE]

    def graphies_licence(self, mention: str, intitule: str) -> list[dict]:
        """Lignes d'alias d'une mention Parcoursup de licence qui valent pour cette fiche (motif vide, ou porté par
        l'intitulé)."""
        return [a for a in self.alias_licence.get(mention, []) if not a["motif"] or re.search(a["motif"], intitule or "")]

    def mention_master(self, graphie: str) -> tuple[str, dict | None]:
        """(mention de master, ligne d'alias ou None) d'une graphie de l'annexe."""
        a = self.alias.get(graphie)
        return (a["mention"], a) if a else (graphie, None)

    def paires_texte(self) -> set[tuple[str, str]]:
        """(noeud licence, noeud master) de toutes les paires du texte, alias appliqués quel que soit leur statut :
        la référence de T-FIL-TEXTE."""
        return {(id_mention("licence", p["licence"]), id_mention("master", self.mention_master(p["master"])[0]))
                for p in self.paires}


def source_annexe() -> dict:
    """Ligne de la table `source` de l'annexe (le statut de licence vient de sources_statut.csv)."""
    return {"source_id": SOURCE_ANNEXE,
            "libelle": "MESR, arrêté du 29/06/2026 (BO ESR n° 29 du 16/07/2026), annexe : compatibilités des mentions "
                       "de licence avec les mentions de master",
            "url": URL_PDF, "licence": "etalab-2.0 (mention du site)", "collecte": "2026-10-03",
            "sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(), "lignes": len(lire_csv(PAIRES))}


def source_salaires_2022(verrou: dict) -> dict:
    """Ligne de la table `source` des salaires de la promo 2022 (le statut de licence vient de sources_statut.csv)."""
    v = verrou[SOURCE_SALAIRES_2022]
    return {"source_id": SOURCE_SALAIRES_2022, "libelle": v["producteur"], "url": v["url"], "licence": v["licence"],
            "collecte": v["telecharge_le"], "sha256": v["sha256"], "lignes": v.get("lignes")}


def perimetre(g, cle_affichage: str = CLE_AFFICHAGE) -> set[str]:
    """Fiches dont un rangement principal s'affiche `cle_affichage`, avec la règle de la vue `rangement_lu`
    (src.collect.graphe_domaines.VUE_RANGEMENT) : rangement et rattachement d'affichage exact_code ou valide, libellé
    au statut « valide », libellé du plus proche poste qui en porte un."""
    if json.loads(g.noeud[cle_affichage]["attributs_json"] or "{}").get("statut") != "valide":
        return set()
    parent = {de: vers for (de, vers, nat) in g.lien if nat == "sous_domaine_de"}
    aff: dict[str, set] = defaultdict(set)
    for (de, vers, nat), li in g.lien.items():
        if nat == "affiche_comme" and li["statut"] in EXPOSES:
            aff[de].add(vers)

    def affiche(poste: str | None) -> set:
        for _ in range(7):
            if poste is None:
                return set()
            if poste in aff:
                return aff[poste]
            poste = parent.get(poste)
        return set()

    return {de for (de, vers, nat), li in g.lien.items()
            if nat == "rangee_dans" and li["role"] == "principal" and li["statut"] in EXPOSES
            and cle_affichage in affiche(vers)}


class FilMaths:
    """Ajoute au graphe (`graphe_debouches.Graphe`, partagé) les liens du fil des maths."""

    def __init__(self, constructeur, formations: list[dict], monmaster: list[dict], insersup: list[dict],
                 refs: ReferencesFil, insersup_2022: list[dict] | None = None) -> None:
        self.c = constructeur                     # graphe_debouches.ConstructeurGraphe (graphe, version, faits)
        self.g = constructeur.g
        self.formations = {f["id"]: f for f in formations}
        self.monmaster = {str(r["ifc"]): r for r in monmaster}
        self.refs = refs
        self.alarmes: list[str] = []
        self.comptes: dict[str, int] = defaultdict(int)
        self.perimetre: list[str] = []
        # Lot L2 : mention d'un master hors des cibles de l'annexe reliée par son libellé MonMaster exact, dès que la
        # table d'inclusion fait entrer tous les masters (ligne « sise »).
        self.mention_monmaster = Inclusion.charger().master_sise
        # Lot insertion (D-1) : cause du manque d'insertion de chaque master du périmètre sans ligne (clé de RAISONS_MASTER).
        self.cause_insertion: dict[str, str] = {}
        self.insersup: dict[tuple, list[dict]] = defaultdict(list)
        for r in insersup:
            if r["type_diplome_long"] == "Master LMD" and not r["libelle_diplome"].startswith("Tout") \
                    and r["promo"] in ORDRE_PROMOS:
                self.insersup[(r["id_paysage_actuel"], norme_libelle(r["libelle_diplome"]))].append(r)
        # Lot v2 : promo 2022, lue pour la médiane de salaire seule (SOURCE_SALAIRES_2022).
        self.insersup_2022: dict[tuple, list[dict]] = defaultdict(list)
        for r in insersup_2022 or []:
            if r["type_diplome_long"] == "Master LMD" and not r["libelle_diplome"].startswith("Tout") \
                    and r["promo"] == "2022":
                self.insersup_2022[(r["id_paysage_actuel"], norme_libelle(r["libelle_diplome"]))].append(r)

    def _lien(self, de: str, vers: str, nature: str, regle: str, *, statut: str = "exact_code", relu_par=None,
              relu_le=None, preuve=None, motif=None, source_id=None, ordre=None) -> None:
        self.g._une_fois(self.g.lien, (de, vers, nature), {
            "de": de, "vers": vers, "nature": nature, "statut": statut, "regle_id": regle,
            "regle_version": self.c.version(regle), "relu_par": relu_par or None, "relu_le": relu_le or None,
            "preuve": preuve, "motif": motif or None, "ordre": ordre, "raison_affichee": None, "role": None,
            "source_id": source_id}, "lien")

    def _relue(self, regle: str, fid: str) -> dict:
        st, rp, rl = statut_relu(self.refs.relues[regle], fid, self.par_cle)
        return {"statut": st, "relu_par": rp, "relu_le": rl}

    # ── Mentions de licence des fiches ─────────────────────────────────────────────────────
    def licences(self, fiches: list[str], licences_annexe: dict[str, str]) -> set[str]:
        atteintes = set()
        for fid in fiches:
            f = self.formations[fid]
            noeud = id_mention("licence", f["filiere"])
            if noeud in licences_annexe:
                self._lien(fid, noeud, "releve_de", "mention_licence_annexe_2026", source_id="parcoursup_2025",
                           preuve=f"filière Parcoursup « {f['filiere']} »")
                atteintes.add(noeud)
            else:
                alias = [a for a in self.refs.graphies_licence(f["filiere"], f.get("intitule"))
                         if id_mention("licence", a["graphie_annexe"]) in licences_annexe]
                if not alias:
                    self.alarmes.append(f"licence sans mention dans l'annexe 2026 : {fid} « {f['filiere']} »")
                    self.comptes["licences_sans_mention_annexe"] += 1
                    continue
                for a in alias:
                    vers = id_mention("licence", a["graphie_annexe"])
                    self._lien(fid, vers, "releve_de", "mention_licence_annexe_2026_alias", source_id="parcoursup_2025",
                               preuve=f"filière Parcoursup « {f['filiere']} » ; alias_mention_licence.csv:"
                                      f"{a['mention']}|{a['graphie_annexe']}",
                               statut=a["statut"], relu_par=a["relu_par"], relu_le=a["relu_le"], motif=a["note"])
                    if a["statut"] != "rejete":
                        atteintes.add(vers)
                self.comptes["licences_reliees_par_alias"] += 1
                noeud = id_mention("licence", alias[0]["graphie_annexe"])
            self.comptes["licences_reliees"] += 1
            d = self.refs.doubles.get(fid)
            if not d or d["classe"] != "double_licence":
                continue
            autres = {sans_tiret_final(m) for m in (d["mention_1"], d["mention_2"])} - {"", f["filiere"]}
            for m in sorted(autres):
                second = id_mention("licence", m)
                if second not in licences_annexe:
                    # Lot L4 (13655) : la seconde mention passe par la même table d'alias que la mention de la fiche.
                    alias = [id_mention("licence", a["graphie_annexe"])
                             for a in self.refs.graphies_licence(m, f.get("intitule"))]
                    second = next((x for x in alias if x in licences_annexe), second)
                if second == noeud:
                    continue
                if second not in licences_annexe:
                    self.alarmes.append(f"double licence : seconde mention hors de l'annexe 2026 : {fid} « {m} »")
                    continue
                d = self.refs.decides.get((fid, second, "seconde_mention_double_licence"))
                statut = ({"statut": d["statut"], "relu_par": d["relu_par"], "relu_le": d["relu_le"]} if d
                          else self._relue("seconde_mention_double_licence", fid))
                self._lien(fid, second, "releve_de", "seconde_mention_double_licence", source_id="parcoursup_2025",
                           preuve=f"doubles_licences.csv:{fid}",
                           motif=d["note"] if d else "seconde mention d'une double licence", **statut)
                if statut["statut"] == "rejete":
                    # Retiré par décision : la mention n'est pas atteinte par cette fiche (trace gardée, P5).
                    self.comptes["doubles_seconde_mention_rejetees"] += 1
                    continue
                atteintes.add(second)
                self.comptes["doubles_seconde_mention"] += 1
        return atteintes

    # ── Compatibilités de l'annexe ─────────────────────────────────────────────────────────
    def compatibilites(self, licences: set[str]) -> set[str]:
        """Liens de chaque mention de licence atteinte vers ses mentions de master ; rend les noeuds de master."""
        par_cle: dict[tuple, dict] = {}
        # Libellé d'un noeud de master : la graphie la plus fréquente de l'annexe pour cette mention normée, la première
        # rencontrée départageant. Avant le lot 1 éco-gestion, c'était la première graphie parmi les licences atteintes :
        # étendre le périmètre changeait donc un libellé déjà servi (« Comptabilité - contrôle - audit », 1 graphie sur
        # 5, devenu « Comptabilité-contrôle-audit » à la construction du 22/10). Mesure du 22/10 sur l'annexe : la règle
        # garde 300 des 301 libellés de la base 8b2cd7faadd4 ; seul celui-là change, vers la graphie majoritaire (4 sur 5).
        graphies: dict[str, Counter] = defaultdict(Counter)
        for p in self.refs.paires:
            mention, _ = self.refs.mention_master(p["master"])
            graphies[id_mention("master", mention)][mention] += 1
        libelle = {k: c.most_common(1)[0][0] for k, c in graphies.items()}   # à égalité, l'ordre d'insertion (Counter)
        for p in self.refs.paires:
            de = id_mention("licence", p["licence"])
            if de not in licences:
                continue
            mention, alias = self.refs.mention_master(p["master"])
            vers = id_mention("master", mention)
            if vers not in self.g.noeud:
                self.g.ajouter_noeud(vers, "diplome_national", libelle[vers], "compat_annexe_2026", type_formation="master",
                                     attributs={"niveau": "master", "source": SOURCE_ANNEXE})
                self.g.ajouter_identifiant(vers, "mention_officielle_norme", norme_libelle(mention), SOURCE_ANNEXE)
            e = par_cle.setdefault((de, vers), {"pages": set(), "directe": False, "alias": None})
            e["pages"].add(int(p["page"]))
            if alias is None:
                e["directe"] = True
            elif e["alias"] is None:
                e["alias"] = alias
        for (de, vers), e in sorted(par_cle.items()):
            pages = ", ".join(str(x) for x in sorted(e["pages"]))
            preuve = f"{SOURCE_ANNEXE} p. {pages}"
            if e["directe"]:
                # Une graphie de l'annexe donne déjà la mention : le texte suffit, l'alias n'ajoute rien.
                self._lien(de, vers, "compatible_reglementaire", "compat_annexe_2026", source_id=SOURCE_ANNEXE,
                           preuve=preuve)
            else:
                a = e["alias"]
                self._lien(de, vers, "compatible_reglementaire", "compat_annexe_2026_alias", source_id=SOURCE_ANNEXE,
                           preuve=f"{preuve} ; alias_mention_master.csv:{a['graphie_annexe']}", statut=a["statut"],
                           relu_par=a["relu_par"], relu_le=a["relu_le"], motif=a["note"])
            self.comptes["compatibilites"] += 1
        return {vers for (_, vers) in par_cle}

    # ── Mentions de master des fiches ──────────────────────────────────────────────────────
    def masters(self, fiches: list[str], masters_annexe: set[str]) -> None:
        for fid in fiches:
            f = self.formations[fid]
            noeud = id_mention("master", f["filiere"])
            if noeud not in masters_annexe:
                # Lot L2 (ordre 2026-10-27-1310) : une mention absente des cibles de l'annexe (MEEF : 1 121 parcours le
                # 27/10, génie civil, design...) prend son noeud du libellé MonMaster EXACT (MonMaster ne publie que des
                # masters nationaux, sous leur mention) ; aucun rapprochement par ressemblance. Avant le lot (fil restreint
                # aux maths, à l'info et à l'éco) : alarme et aucun lien.
                if not self.mention_monmaster:
                    self.alarmes.append(f"master hors des cibles de l'annexe 2026 : {fid} « {f['filiere']} »")
                    self.comptes["masters_sans_mention_annexe"] += 1
                    continue
                if noeud not in self.g.noeud:
                    self.g.ajouter_noeud(noeud, "diplome_national", f["filiere"], "mention_master_monmaster_2025",
                                         type_formation="master", attributs={"niveau": "master", "source": "monmaster_2025"})
                    self.g.ajouter_identifiant(noeud, "mention_officielle_norme", norme_libelle(f["filiere"]),
                                               "monmaster_2025")
                self._lien(fid, noeud, "releve_de", "mention_master_monmaster_2025", source_id="monmaster_2025",
                           preuve=f"mention MonMaster « {f['filiere']} » (absente des cibles de l'annexe 2026)")
                self.comptes["masters_relies_mention_monmaster"] += 1
                continue
            self._lien(fid, noeud, "releve_de", "mention_master_annexe_2026", source_id="monmaster_2025",
                       preuve=f"mention MonMaster « {f['filiere']} »")
            self.comptes["masters_relies"] += 1

    # ── Insertion des masters (contrat 11.5) ───────────────────────────────────────────────
    def insertion_masters(self, fiches: list[str]) -> None:
        for fid in fiches:
            relue = self._relue("paysage_mention_master", fid)
            m = self.monmaster.get(str(self.formations[fid]["identifiant_source"]))
            if not m or not m.get("id_paysage_actuel"):
                self.comptes["insertion_sans_paysage"] += 1
                self.cause_insertion[fid] = "sans_paysage"
                continue
            mention = norme_libelle(m.get("mention"))
            # Clés de T-COHERENCE (masters au grain de la mention, contrat 6.2 v1.5) : mention normée et Paysage actuel.
            self.g.ajouter_identifiant(fid, "cle_fine", mention)
            self.g.ajouter_identifiant(fid, "paysage", m["id_paysage_actuel"])
            lignes = self.insersup.get((m["id_paysage_actuel"], mention), [])
            if not lignes:
                self.comptes["insertion_aucune_ligne"] += 1
                connu = any(k[0] == m["id_paysage_actuel"] for k in self.insersup)
                self.cause_insertion[fid] = "mention_absente" if connu else "etablissement_absent"
                continue
            promo = next(p for p in ORDRE_PROMOS if any(r["promo"] == p for r in lignes))
            candidates = [r for r in lignes if r["promo"] == promo]
            if len(candidates) != 1:
                # Refuser plutôt que choisir (11.5, point 2) : aucun lien, la fiche est nommée.
                self.alarmes.append(f"master refusé, {len(candidates)} lignes InserSup promo {promo} : {fid} "
                                    f"({', '.join(r['id'] for r in candidates)})")
                self.comptes["insertion_refus_plusieurs_lignes"] += 1
                self.cause_insertion[fid] = "plusieurs_lignes"
                continue
            r = candidates[0]
            publiee = CalculInsertion.ligne_insersup(r)
            per = publiee["perimetre"]
            noeud = f"de:insersup:{r['id_paysage_actuel']}:{r['diplome']}"
            attributs = {"dispositif": "InserSup", "regime": "ensemble", "granularite": per["granularite"],
                         "etablissement": per["etablissement"], "diplome": per["diplome"],
                         "perimetre_json": json.dumps(per, ensure_ascii=False, sort_keys=True)}
            self.g.ajouter_noeud(noeud, "diplome_etablissement", f"{r['libelle_diplome']} ({r['uo_lib']})",
                                 "paysage_mention_master", type_formation=r["type_diplome"], attributs=attributs)
            for sys_, val in (("paysage", r["id_paysage"]), ("paysage", r["id_paysage_actuel"]),
                              ("uai", r["etablissement"]), ("sise_diplome", r["diplome"]),
                              ("libelle_officiel_norme", norme_libelle(r["libelle_diplome"]))):
                self.g.ajouter_identifiant(noeud, sys_, val, "insersup")
            ligne = {p["colonne"]: None for p in self.c.proj_insertion}
            ligne.update({"id": fid, **publiee["indicateurs"], "effectif_sortants": publiee["effectif_sortants"],
                          "effectif_poursuivants": publiee["effectif_poursuivants"],
                          "non_diffuse": json.dumps(publiee["non_diffuse"], ensure_ascii=False)})
            communs = {"millesime": r["promo"], "source_id": "insersup", "population": POPULATION,
                       "methode_code": "insersup_appariement", "origine": f"insersup:id={r['id']}",
                       "domaine_portee": f"insersup_sectdis:{r['sectdis_lib']}"}
            effectifs = {h: ("sortants", _nombre(r.get(f"nb_sortants_{h}"))) for h in (6, 12, 18)}
            self.c._faits_ligne(noeud, ligne, communs, effectifs)
            motif = "rattachement de master (11.5) à relire"
            if r["etablissement"] != m.get("eta_uai"):
                motif += f" ; UAI différent (MonMaster {m.get('eta_uai')}, InserSup {r['etablissement']}), même Paysage actuel"
                self.comptes["insertion_uai_different"] += 1
            self._lien(fid, noeud, "releve_de", "paysage_mention_master", ordre=1, preuve=communs["origine"],
                       motif=motif, **relue)
            self.comptes["insertion_rattaches"] += 1
            if publiee["indicateurs"].get("salaire_median_net_12m_eur") is None:
                self._salaire_2022(fid, m, mention, r, motif, relue)
            if any(v is not None for v in publiee["indicateurs"].values()):
                self.comptes["insertion_avec_taux"] += 1

    def _salaire_2022(self, fid: str, m: dict, mention: str, r_courant: dict, motif: str, relue: dict) -> None:
        """Lot v2 (« salaires là où ils existent », Matteo 12275 ; GO de Jarvis du 13/10) : la promo courante d'un master
        ne publie pas de salaire ; si la promo 2022 en publie un, pour la même mention au même établissement (une seule
        ligne, même code SISE), il est posé sur un noeud À PART, « promotion 2022 », avec ce seul fait. La vue
        `insertion_lue` en fait une ligne à elle, qui dit sa promotion : jamais un salaire 2022 sous une étiquette 2024.
        Mesure avant code (docs/v2/mesures/salaires_217.txt) : 75 des 217 faits gagnent une valeur, dont 71 masters."""
        lignes = [x for x in self.insersup_2022.get((m["id_paysage_actuel"], mention), [])
                  if x["diplome"] == r_courant["diplome"]]
        if len(lignes) != 1:
            self.comptes["salaire_2022_sans_ligne_unique"] += 1
            return
        r = lignes[0]
        publiee = CalculInsertion.ligne_insersup(r)
        salaire = publiee["indicateurs"].get("salaire_median_net_12m_eur")
        if salaire is None:
            self.comptes["salaire_2022_non_diffuse"] += 1
            return
        per = publiee["perimetre"]
        noeud = f"de:insersup:{r['id_paysage_actuel']}:{r['diplome']}:promo2022"
        attributs = {"dispositif": "InserSup", "regime": "ensemble", "granularite": per["granularite"],
                     "etablissement": per["etablissement"], "diplome": per["diplome"],
                     "perimetre_json": json.dumps(per, ensure_ascii=False, sort_keys=True)}
        self.g.ajouter_noeud(noeud, "diplome_etablissement", f"{r['libelle_diplome']} ({r['uo_lib']}), promotion 2022",
                             "paysage_mention_master", type_formation=r["type_diplome"], attributs=attributs)
        # Mêmes identifiants que le noeud de la promo courante : T-COHERENCE compare la fiche à ces clés.
        for sys_, val in (("paysage", r["id_paysage"]), ("paysage", r["id_paysage_actuel"]),
                          ("uai", r["etablissement"]), ("sise_diplome", r["diplome"]),
                          ("libelle_officiel_norme", norme_libelle(r["libelle_diplome"]))):
            self.g.ajouter_identifiant(noeud, sys_, val, "insersup")
        ligne = {p["colonne"]: None for p in self.c.proj_insertion}
        ligne.update({"id": fid, "salaire_median_net_12m_eur": salaire, "non_diffuse": "[]"})
        communs = {"millesime": "2022", "source_id": SOURCE_SALAIRES_2022, "population": POPULATION,
                   "methode_code": "insersup_appariement", "origine": f"insersup:id={r['id']}",
                   "domaine_portee": f"insersup_sectdis:{r['sectdis_lib']}"}
        self.c._faits_ligne(noeud, ligne, communs, {12: ("sortants", _nombre(r.get("nb_sortants_12")))})
        self._lien(fid, noeud, "releve_de", "paysage_mention_master", ordre=2, preuve=communs["origine"],
                   motif=motif + " ; salaire de la promotion 2022 (la promotion courante n'en publie pas)", **relue)
        self.comptes["salaire_2022_rattache"] += 1

    def construire(self) -> None:
        self.par_cle = {c: perimetre(self.g, aff) for c, aff in zip(CLES_VUE_PERIMETRE, CLES_PERIMETRE)}
        fiches = set().union(*self.par_cle.values())
        licences = sorted(f for f in fiches if self.formations.get(f, {}).get("type") == "licence")
        masters = sorted(f for f in fiches if self.formations.get(f, {}).get("type") == "master")
        self.perimetre = licences + masters
        self.comptes.update({"perimetre_licences": len(licences), "perimetre_masters": len(masters)})
        libelles: dict[str, str] = {}
        for p in self.refs.paires:
            libelles.setdefault(id_mention("licence", p["licence"]), p["licence"])
        atteintes = self.licences(licences, libelles)
        for noeud in sorted(atteintes):
            self.g.ajouter_noeud(noeud, "diplome_national", libelles[noeud], "compat_annexe_2026",
                                 type_formation="licence", attributs={"niveau": "licence", "source": SOURCE_ANNEXE})
            self.g.ajouter_identifiant(noeud, "mention_officielle_norme", noeud.split(":", 2)[2], SOURCE_ANNEXE)
        cibles = self.compatibilites(atteintes)
        self.masters(masters, cibles)
        # Insertion : tout master de la base, pas seulement ceux du périmètre (lot 1 éco-gestion). Les 90 MBFA ont un
        # principal exact (secteur 63) mais un affichage à relire (discipline 31, `propose`) : hors périmètre, ils
        # gardaient la raison d'avant le graphe et T-FIL-RAISON-MASTER refusait la base (construction du 22/10). Leur
        # lien reste `propose` (statut_relu borné au périmètre relu). Mesure du 22/10 sur 8f1827b322de : les 480 masters
        # de la prod sont tous dans le périmètre, ce changement ne touche donc aucun d'eux.
        tous = sorted(f for f, x in self.formations.items() if x.get("type") == "master")
        self.comptes["insertion_masters_hors_perimetre"] = len(set(tous) - set(masters))
        self.insertion_masters(tous)

    def meta(self) -> dict:
        return {"perimetre": self.perimetre, "comptes": dict(sorted(self.comptes.items()))}

    def resumes(self, valeurs: list[dict]) -> list[dict]:
        """Le champ `insertion` d'un master suit ses liens rendus (exact_code ou valide). Tant que la règle
        paysage_mention_master est `propose`, aucun n'est rendu et la valeur reste celle d'avant, à l'octet."""
        from src.collect.graphe_debouches import RAISON_A_RELIRE
        rendus: dict[str, list[dict]] = defaultdict(list)
        a_relire: set[str] = set()
        for (de, vers, nat), li in self.g.lien.items():
            if li["regle_id"] == "paysage_mention_master":
                (rendus[de].append(li) if li["statut"] in EXPOSES else a_relire.add(de))
        if not rendus:
            return valeurs
        promos = {}
        for fa in self.g.fait.values():
            promos[fa["portee"]] = fa["millesime"]
        out = []
        for v in valeurs:
            if v["champ"] == "insertion" and v["id"] in rendus:
                li = rendus[v["id"]]
                v = {**v, "statut": "disponible", "raison": None, "valeur_num": len(li), "unite": "lignes",
                     "valeur_texte": "InserSup", "source_id": "insersup",
                     "millesime": f"promotion {promos[li[0]['vers']]}", "rattachement": "paysage_mention_master"}
            elif v["champ"] == "insertion" and v.get("raison") == RAISON_MASTER_B1:
                # Lot insertion (D-1) : la cause mesurée ; une fiche sans cause garde l'ancienne, et T-FIL-RAISON-MASTER
                # refuse alors la base (jamais de raison générique posée au jugé).
                cause = RAISON_A_RELIRE if v["id"] in a_relire else RAISONS_MASTER.get(self.cause_insertion.get(v["id"]))
                if cause:
                    v = {**v, "raison": cause}
            out.append(v)
        return out


def _nombre(texte) -> int | None:
    try:
        return int(float(str(texte).replace(",", ".")))
    except (TypeError, ValueError):
        return None


# ── Vue de lecture des liens ───────────────────────────────────────────────────────────────
def vue_lien(*, filtre_statut: bool = True, filtre_licence: bool = True) -> str:
    from src.collect.graphe_debouches import LICENCES_EXPOSEES
    natures = ", ".join(f"'{n}'" for n in NATURES_LUES)
    statut = f"AND l.statut IN ({', '.join(repr(s) for s in EXPOSES)})" if filtre_statut else ""
    licence = f"AND s.licence_statut IN ({', '.join(repr(s) for s in LICENCES_EXPOSEES)})" if filtre_licence else ""
    return f"""
CREATE VIEW lien_lu AS
SELECT l.de AS de, l.vers AS vers, l.nature AS nature, l.regle_id AS regle_id, l.source_id AS source_id,
       l.preuve AS preuve, d.libelle AS libelle_de, v.libelle AS libelle_vers, v.type_noeud AS type_vers
FROM lien l JOIN noeud d ON d.noeud_id = l.de JOIN noeud v ON v.noeud_id = l.vers
JOIN source s ON s.source_id = l.source_id
WHERE (l.nature IN ({natures}) OR (l.nature = 'releve_de' AND v.type_noeud = 'diplome_national'))
  {statut} {licence};
"""


# ── Contrôles bloquants (contrat 17) ───────────────────────────────────────────────────────
def statut_relu(lignes: list[dict], fid: str, par_cle: dict[str, set]) -> tuple:
    """(statut, relu_par, relu_le) d'un lien d'une règle relue. Une validation porte sur le périmètre où la règle a été
    relue (colonne `perimetre`, clés de `rangement_lu`) : hors de lui, le lien reste propose. Mesuré le 07/10 (lot 1,
    base 8403a226d37b) : sans cette borne, la validation 11360, faite sur un échantillon des maths, passait valides 281
    insertions de masters info et 6 secondes mentions du motif que 11360 a retiré (doubles Paris-Saclay). Une ligne par
    périmètre relu : la validation de l'info (11784) n'attribue pas aux masters info la relecture des maths (11360)."""
    for r in lignes:
        if any(fid in par_cle.get(c, ()) for c in r["perimetre"].split(",")):
            return (r["statut"], r["relu_par"] or None, r["relu_le"] or None)
    return ("propose", None, None)


def regle_relue(refs: ReferencesFil, regle: str, preuve: str | None, de: str = "", vers: str = "",
                par_cle: dict[str, set] | None = None) -> tuple:
    """(statut, relu_par, relu_le) qu'impose la référence à un lien du fil : la décision sur ce lien s'il en a une,
    sinon la ligne de sa règle, bornée à son périmètre de relecture."""
    if (d := refs.decides.get((de, vers, regle))) is not None:
        return (d["statut"], d["relu_par"], d["relu_le"])
    if regle in REGLES_EXACTES:
        return ("exact_code", None, None)
    if regle in REGLES_RELUES:
        return statut_relu(refs.relues[regle], de, par_cle or {})
    if regle == "mention_licence_annexe_2026_alias":
        mention, graphie = (preuve or "").rsplit("alias_mention_licence.csv:", 1)[-1].split("|", 1)
        a = next((x for x in refs.alias_licence.get(mention, []) if x["graphie_annexe"] == graphie), None)
        return (a["statut"], a["relu_par"] or None, a["relu_le"] or None) if a else ("alias absent", None, None)
    if regle == "compat_annexe_2026_alias":
        graphie = (preuve or "").rsplit("alias_mention_master.csv:", 1)[-1]
        a = refs.alias.get(graphie)
        return (a["statut"], a["relu_par"] or None, a["relu_le"] or None) if a else ("alias absent", None, None)
    return ("?", None, None)


def controler(con: sqlite3.Connection, refs: ReferencesFil | None = None) -> dict[str, list]:
    from src.collect.graphe_debouches import LICENCES_EXPOSEES
    refs = refs or ReferencesFil.charger()
    q = lambda sql, *a: [tuple(r) for r in con.execute(sql, a).fetchall()]  # noqa: E731
    regles = REGLES_EXACTES + REGLES_RELUES + ("compat_annexe_2026_alias", "mention_licence_annexe_2026_alias")
    marques = ", ".join(f"'{r}'" for r in regles)
    texte = refs.paires_texte()
    par_cle: dict[str, set] = defaultdict(set)
    for i, c in con.execute("SELECT DISTINCT id, cle FROM rangement_lu WHERE role = 'principal'"):
        par_cle[c].add(i)
    fautes = {
        # Une paire absente du texte n'entre jamais, quel que soit son statut (F0-2 : aucun rapprochement).
        "T-FIL-TEXTE": [(de, vers) for de, vers in q(
            "SELECT de, vers FROM lien WHERE nature = 'compatible_reglementaire' ORDER BY de, vers")
            if (de, vers) not in texte][:5],
        "T-FIL-RELUE": [(de, vers, (st, rp, rl), att) for de, vers, regle, preuve, st, rp, rl in q(
            f"SELECT de, vers, regle_id, preuve, statut, relu_par, relu_le FROM lien WHERE regle_id IN ({marques}) "
            "ORDER BY de, vers") if (att := regle_relue(refs, regle, preuve, de, vers, par_cle)) != (st, rp, rl)][:5],
        "T-FIL-STATUT": q(f"""SELECT lu.de, lu.vers, l.statut FROM lien_lu lu JOIN lien l ON l.de = lu.de
            AND l.vers = lu.vers AND l.nature = lu.nature WHERE l.statut NOT IN ({', '.join(repr(s) for s in EXPOSES)})
            LIMIT 5"""),
        "T-FIL-LICENCE": q(f"""SELECT lu.de, lu.vers, s.licence_statut FROM lien_lu lu JOIN source s
            ON s.source_id = lu.source_id WHERE s.licence_statut NOT IN ({', '.join(repr(s) for s in LICENCES_EXPOSEES)})
            LIMIT 5"""),
        # Natures et niveaux : licence -> mention de licence, master -> mention de master, licence -> master.
        "T-FIL-NIVEAU": q("""SELECT l.de, l.vers, l.nature FROM lien l JOIN noeud a ON a.noeud_id = l.de
            JOIN noeud b ON b.noeud_id = l.vers WHERE b.type_noeud = 'diplome_national' AND NOT (
                (l.nature = 'releve_de' AND a.type_noeud = 'formation' AND a.type_formation = b.type_formation
                 AND b.type_formation IN ('licence', 'master'))
             OR (l.nature = 'compatible_reglementaire' AND a.type_noeud = 'diplome_national'
                 AND a.type_formation = 'licence' AND b.type_formation = 'master')
             -- Couverture, lot 2 : une fiche de santé vers le diplôme de sa ligne de correspondance (graphe_metiers).
             OR (l.nature = 'releve_de' AND l.regle_id = 'correspondance_for_sante_2026' AND a.type_noeud = 'formation'
                 AND a.type_formation IN ('ifsi', 'diplome_sante', 'bts')
                 AND b.type_formation IN ('diplome_etat', 'certificat_capacite', 'dts', 'bts'))
             -- Couverture, lot 4 : une fiche de BTS ou de BUT vers une option ou un parcours de son diplôme (deux BTS
             -- en apprentissage sont typés « autre », mesure du 08/10).
             OR (l.nature = 'releve_de' AND l.regle_id = 'correspondance_for_lot4_2026' AND a.type_noeud = 'formation'
                 AND b.type_formation IN ('bts', 'but')
                 AND (a.type_formation = b.type_formation OR a.type_formation = 'autre'))
             -- B16 : un certificat de spécialisation (typé « autre ») vers le noeud de son certificat.
             OR (l.nature = 'releve_de' AND l.regle_id = 'correspondance_for_lot4_2026' AND a.type_noeud = 'formation'
                 AND a.type_formation = 'autre' AND b.type_formation = 'cs')
             -- Lot 1 éco-gestion : un DCG (typé « autre ») vers le noeud du diplôme (correspondance_for_lot4.csv).
             OR (l.nature = 'releve_de' AND l.regle_id = 'correspondance_for_lot4_2026' AND a.type_noeud = 'formation'
                 AND a.type_formation = 'autre' AND b.type_formation = 'dcg')
             -- Train P2 (B225) : une formation spécifique du lot L4 vers le diplôme de son type (même type des deux côtés).
             OR (l.nature = 'releve_de' AND l.regle_id = 'correspondance_for_lot4_2026' AND a.type_noeud = 'formation'
                 AND a.type_formation = b.type_formation
                 AND b.type_formation IN ('efts', 'dn_made', 'dna', 'deust', 'dejeps', 'titre_pro', 'iep'))
             -- Vague 2 (poursuites Onisep) : une licence pro née de SISE (typée « autre ») vers le noeud de sa mention ;
             -- une poursuite d'études nationale de l'Onisep d'un diplôme national vers un autre, à tout niveau
             -- (contrôlée par T-ONISEP-POURSUITE, graphe_poursuites_onisep).
             OR (l.nature = 'releve_de' AND l.regle_id = 'sise_lp_mention' AND a.type_noeud = 'formation'
                 AND a.type_formation = 'autre' AND b.type_formation = 'licence_pro')
             OR (l.nature = 'poursuite_onisep' AND l.regle_id = 'onisep_poursuite'
                 AND a.type_noeud = 'diplome_national')) LIMIT 5""")
        + q("""SELECT l.de, l.vers, l.nature FROM lien l JOIN noeud a ON a.noeud_id = l.de
            JOIN noeud b ON b.noeud_id = l.vers WHERE l.nature = 'compatible_reglementaire'
            AND (a.type_noeud <> 'diplome_national' OR b.type_noeud <> 'diplome_national') LIMIT 5"""),
        # Une décision sur un lien nommé qui ne désigne aucun lien construit ne décide rien : refusée.
        "T-FIL-DECIDE": [k for k in sorted(refs.decides) if not q(
            "SELECT 1 FROM lien WHERE de = ? AND vers = ? AND regle_id = ?", *k)][:5],
        # Le périmètre recalculé en mémoire (écrit dans meta par la construction) doit être celui de la vue.
        "T-FIL-PERIMETRE": perimetre_ecarts(con),
        # Lot insertion (D-1) : plus aucune fiche ne porte la raison d'avant le graphe.
        "T-FIL-RAISON-MASTER": q("SELECT id, champ FROM valeur WHERE raison = ? LIMIT 5", RAISON_MASTER_B1),
    }
    return {k: v for k, v in fautes.items() if v}


def perimetre_ecarts(con: sqlite3.Connection) -> list:
    ecrit = con.execute("SELECT valeur FROM meta WHERE cle = 'fil_maths'").fetchone()
    if ecrit is None:
        return [("meta fil_maths absente : périmètre de la construction inconnu",)]
    memoire = set(json.loads(ecrit[0])["perimetre"])
    vue = {r[0] for r in con.execute("""SELECT DISTINCT r.id FROM rangement_lu r JOIN formation f ON f.id = r.id
        WHERE r.role = 'principal' AND r.cle IN ({}) AND f.type IN ('licence', 'master')""".format(
        ", ".join(repr(c) for c in CLES_VUE_PERIMETRE)))}
    # Les mentions de licence et de master seules : les diplômes de santé (lot 2, `graphe_metiers.Sante`) ont leur
    # propre règle et leur propre contrôle.
    relies = {r[0] for r in con.execute("""SELECT DISTINCT l.de FROM lien l JOIN noeud b ON b.noeud_id = l.vers
        WHERE b.type_noeud = 'diplome_national' AND l.nature = 'releve_de'
        AND (b.noeud_id LIKE 'dn:licence:%' OR b.noeud_id LIKE 'dn:master:%')""")}
    return ([(x, "dans la vue, pas dans la construction") for x in sorted(vue - memoire)]
            + [(x, "dans la construction, pas dans la vue") for x in sorted(memoire - vue)]
            + [(x, "relié au fil hors périmètre") for x in sorted(relies - memoire)])[:5]


def alarmes(con: sqlite3.Connection) -> list[str]:
    return [f"liens du fil des maths à relire (propose) : {n} par la règle {regle}" for regle, n in con.execute(
        "SELECT regle_id, count(*) FROM lien WHERE regle_id IN ('seconde_mention_double_licence', "
        "'paysage_mention_master', 'compat_annexe_2026_alias') AND statut = 'propose' GROUP BY 1 ORDER BY 1")]


# ── Sabotages (ORIENTIA_SABOTAGE_SOCLE=fil_*) ──────────────────────────────────────────────
def saboter(con: sqlite3.Connection, nom: str) -> None:
    if nom == "fil_statut":
        # S5 étendu aux liens : la vue rend aussi les liens propose (alias MIASHS, secondes mentions).
        con.executescript("DROP VIEW lien_lu;" + vue_lien(filtre_statut=False))
    elif nom == "fil_licence":
        # S15 étendu : la source de l'annexe passe « non établie » et la vue ne filtre plus la licence.
        con.execute("UPDATE source SET licence_statut = 'non_etablie', licence_etablie = 0 WHERE source_id = ?",
                    (SOURCE_ANNEXE,))
        con.executescript("DROP VIEW lien_lu;" + vue_lien(filtre_licence=False))
    elif nom == "fil_relecteur":
        # S6 étendu : un lien de compatibilité passé valide sans relecteur.
        con.execute("UPDATE lien SET statut = 'valide', relu_par = NULL, relu_le = NULL WHERE rowid = (SELECT "
                    "min(rowid) FROM lien WHERE regle_id = 'compat_annexe_2026_alias')")
    elif nom == "fil_hors_texte":
        # Un lien absent du texte : licence Mathématiques vers master Droit public, posé exact_code.
        vers = id_mention("master", "Droit public")
        con.execute("INSERT OR IGNORE INTO noeud (noeud_id, type_noeud, libelle, type_formation, cree_par_regle) "
                    "VALUES (?, 'diplome_national', 'Droit public', 'master', 'compat_annexe_2026')", (vers,))
        con.execute("INSERT INTO lien (de, vers, nature, statut, regle_id, regle_version, source_id) VALUES "
                    "(?, ?, 'compatible_reglementaire', 'exact_code', 'compat_annexe_2026', 'sabotage', ?)",
                    (id_mention("licence", "Mathématiques"), vers, SOURCE_ANNEXE))
    elif nom == "fil_relu_sans_regle":
        # Un rattachement d'insertion de master dont statut ou relecteur ne vient pas de la ligne de sa règle (depuis
        # 11360 la règle est valide : le sabotage remplace le relecteur ; avant, il passait un lien propose en valide).
        con.execute("UPDATE lien SET statut = 'valide', relu_par = 'sabotage', relu_le = '2026-10-04' WHERE rowid = "
                    "(SELECT min(rowid) FROM lien WHERE regle_id = 'paysage_mention_master')")
    elif nom == "fil_relu_hors_perimetre":
        # La relecture des maths (11360, leur échantillon) portée sur un master du seul périmètre info : hors du
        # périmètre de sa ligne. Avant la relecture de l'info (11784), le lien visé était propose ; depuis, il porte la
        # ligne de l'info, et le sabotage lui donne celle des maths.
        (r,) = [x for x in ReferencesFil.charger().relues["paysage_mention_master"] if x["perimetre"] == "maths"]
        con.execute("UPDATE lien SET statut = ?, relu_par = ?, relu_le = ? WHERE rowid = (SELECT min(rowid) FROM lien "
                    "WHERE regle_id = 'paysage_mention_master' AND de IN (SELECT id FROM rangement_lu WHERE role = "
                    "'principal' AND cle = 'info') AND de NOT IN (SELECT id FROM rangement_lu WHERE role = 'principal' "
                    "AND cle = 'maths'))", (r["statut"], r["relu_par"], r["relu_le"]))
    elif nom == "fil_raison_master_perimee":
        # Lot insertion (D-1) : la raison d'avant le graphe revient sur le premier master sans ligne.
        con.execute("UPDATE valeur SET raison = ? WHERE rowid = (SELECT min(v.rowid) FROM valeur v JOIN formation f "
                    "ON f.id = v.id WHERE f.type = 'master' AND v.champ = 'insertion' AND v.statut = 'non_disponible')",
                    (RAISON_MASTER_B1,))
    elif nom == "fil_niveau":
        # Un master relié à une mention de LICENCE.
        de = con.execute("SELECT de FROM lien WHERE regle_id = 'mention_master_annexe_2026' ORDER BY de").fetchone()[0]
        con.execute("UPDATE lien SET vers = ? WHERE de = ? AND regle_id = 'mention_master_annexe_2026'",
                    (id_mention("licence", "Mathématiques"), de))
    else:
        raise ValueError(f"sabotage {nom!r} inconnu")
