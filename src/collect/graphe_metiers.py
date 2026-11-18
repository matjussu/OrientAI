"""Métiers du fil des maths, phase B : noeuds `metier`, liens `accessible_avec`, étapes génériques, lus par rien.

Ordre 2026-10-05-1505 (Jarvis), go de Matteo 11541. Contrat : `docs/metiers/CONTRAT-metiers.md` v0.2.

Ce module ajoute au graphe, après le fil des maths (`graphe_fil_maths`) dont il lit les mentions :
- sur chaque mention nationale atteinte par le fil : la formation Idéo (`onisep_for`) jointe par libellé exact normé
  (« licence mention x », « master mention x ») ou par une ligne de `alias_mention_metier.csv`, et son numéro RNCP
  (colonne `FOR URL référentiel` d'Idéo-Actions) ;
- les noeuds `metier` (fiche Onisep MET.n, brut Idéo-Fiches métiers du 15/09/2026) dont les formations minimales
  requises citent cette FOR, leurs identifiants (`onisep_met`, `rome_v3`, `rome_4` quand le code est dans le ROME 4.0),
  leurs faits (niveau d'accès, voie d'accès, compétences « Principale » du ROME 4.0) ; jamais de salaire (R3) ;
- `accessible_avec` mention vers métier, au statut de la ligne de la mention dans `relecture_mentions.csv` (et de la
  ligne d'alias s'il y en a une) : `propose` tant que Matteo n'a pas relu (R4) ;
- `rncp_vise` mention vers métier quand un code ROME de la fiche RNCP de la mention est un code du métier : `propose`,
  lu par la page de revue seulement ;
- les étapes génériques de `etapes_relevees.csv` (concours CAPES externe de mathématiques, master M2E, doctorat) : noeuds,
  liens `poursuite_possible` et `accessible_avec` au statut de leur ligne, extrait verbatim dans la preuve ; faits
  d'étape écrits pour les lignes `valide` seulement (un relevé n'est pas une validation, P6) ;
- les vues `metier_lu`, `etape_lue` et `fait_metier_lu` (statut exposé, source ouverte, période en cours) ;
- v0.4 (ordre 2026-10-05-1805) : la table des noms de chaque métier dans ses attributs (`noms`, `noms_propres`,
  `homonymes`), dérivée du brut par `src.v2.metiers.noms_fiche` et recalculée par le contrôle T-METIER-NOMS.

Aucun outil de la v2g ne lit ces noeuds ni ces vues (`lien_lu` garde sa liste fermée de natures).

Levier de falsification : les sabotages `metier_*` et `etape_*` de `ORIENTIA_SABOTAGE_SOCLE`.
"""
from __future__ import annotations

import csv
import hashlib
import html
import io
import json
import os
import re
import sqlite3
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from src.collect.graphe_fil_maths import EXPOSES, id_mention
from src.collect.insertion import norme_libelle
from src.collect.metiers_vm import INDICATEURS_VM

RACINE = Path(__file__).resolve().parents[2]
REFERENCES = RACINE / "data/reference/metiers"
PAGES = REFERENCES / "sources"
SOURCE_FICHES = "onisep_ideo_fiches_metiers"
SOURCE_ACTIONS = "onisep_ideo_actions_es"
SOURCE_ROME = "rome_4_0_v61"
SOURCE_RNCP = "rncp_export_2026_10"
# Couverture, lot 2 (ordre 2026-10-07-1611) : diplômes de santé vers leur formation Onisep (correspondance_sante.py).
CLE_SANTE = "dom:aff:sante"
TYPES_SANTE = ("ifsi", "diplome_sante", "bts")
REGLE_SANTE = "correspondance_for_sante_2026"
# Couverture, lot 4 (ordre 2026-10-08-0820) : BTS et BUT d'informatique vers leurs options et parcours
# (correspondance_lot4.py). Raisons écrites dans la preuve du lien, lues par l'outil `metiers`.
REGLE_LOT4 = "correspondance_for_lot4_2026"
REGLE_AJOUT = "programme_national_metier"
# M6c (relecture de la prod, Matteo 15720) : 3 fiches « Certificat de Spécialisation Agricole - Technicien spécialisé en
# transformation laitière » sont typées « titre_pro » (base 0cf2d76283bc, mesure du 18/11 ; B541) ; l'intitulé CS reste
# exigé (INTITULE_CS), donc aucun titre professionnel n'entre par là.
TYPES_LOT4 = {"bts": ("bts", "autre"), "but": ("but",), "cs": ("autre", "titre_pro"), "dcg": ("autre",),
              # B225 (train P2) : formations spécifiques du lot L4, par leur type stocké (correspondance proposée le 28/10).
              "efts": ("efts",), "dn_made": ("dn_made",), "dna": ("dna",), "deust": ("deust",), "dejeps": ("dejeps",),
              "titre_pro": ("titre_pro",), "iep": ("iep",)}
# B16 (ordre 2026-10-08-1350) : un certificat de spécialisation se reconnaît aussi à son intitulé Parcoursup (la filière
# « Cybersécurité » seule ne suffit pas à le dire, d'autres types la portent).
INTITULE_CS = "Certificat de Spécialisation"
ACTIONS_ATTRIBUTS = {"type": "FOR type", "nature": "FOR nature du certificat", "niveau_sortie": "FOR niveau de sortie",
                     "duree": "AF durée cycle standard"}
OPTION_NON_DITE = "la fiche Parcoursup ne précise pas l'option"
PARCOURS_NON_PUBLIES = "parcours ouverts non publiés par la cartographie Parcoursup 2025"
PARCOURS_LU = "parcours lu dans la cartographie Parcoursup 2025"
# v0.3 : les trois étapes génériques ont un type de noeud à elles, `etape` (un fait n'a qu'un type de portée, T-PORTEE ;
# et une étape générique n'est pas une mention qui porte des fiches). `nature` dit ce qu'est l'étape.
ETAPES = {"concours": "etape:capes_externe:mathematiques",
          "m2e": "etape:m2e:professeur_second_degre",
          "doctorat": "etape:doctorat:mathematiques",
          "concours_nsi": "etape:capes_externe:numerique_sciences_informatiques",
          "m2e_nsi": "etape:m2e:professeur_second_degre:numerique_sciences_informatiques",
          "crpe": "etape:crpe_externe"}
NOEUDS_ETAPES = {
    ETAPES["concours"]: ("concours", "Concours externe du CAPES, section mathématiques", None),
    ETAPES["m2e"]: ("master", "Master M2E, mention Professeur du second degré", "master"),
    ETAPES["doctorat"]: ("doctorat", "Doctorat en mathématiques", "doctorat"),
    # B15 (ordre 2026-10-08-0820) : la voie NSI a son propre noeud M2E, de même libellé. Un noeud M2E partagé ferait
    # mener le CAPES NSI à « professeur/e de maths ou de physique-chimie » (lien L3), et la lecture à rebours de
    # `_bloc_etapes` ne suit que le premier prédécesseur d'une étape (src/v2/metiers.py, `cur[0]`).
    ETAPES["concours_nsi"]: ("concours", "Concours externe du CAPES, section numérique et sciences informatiques", None),
    ETAPES["m2e_nsi"]: ("master", "Master M2E, mention Professeur du second degré", "master"),
    # B201 (train P2, ordre 2026-10-28-0840) : la voie du professorat des écoles (devenirenseignant.gouv.fr, relevé du
    # 28/10), proposée à la relecture de Matteo.
    ETAPES["crpe"]: ("concours", "Concours externe de recrutement de professeurs des écoles (CRPE)", None),
}
# B201 : masters reliés au CRPE (« *masters_meef_1er_degre ») : les mentions MEEF 1er degré de l'affichage Enseignement
# et éducation. Mesure du 28/10 sur la base L4 : une mention, 169 masters.
MENTION_MEEF_1 = "MEEF 1ER DEGRE"
# B15 : licences reliées au CAPES NSI (« *licences_informatique ») : celles des affichages maths et info dont la mention
# porte un mot qui commence par INFORMATI. Mesure du 08/10 sur la base de prod fd46fb1a0ff4 : 6 mentions (Informatique,
# Informatique Mathématiques, Informatique Sciences de la vie, Droit Informatique, MIASHS, Mathématiques Physique
# Chimie Informatique), les mêmes que celles de tout le graphe dont le libellé porte INFORMATI.
MOT_INFORMATIQUE = "INFORMATI"
CLE_INFO = "dom:aff:info"
# Liste fermée des indicateurs d'un noeud métier (T-METIER-INDICATEURS). R3 (« aucun salaire ») est levée par l'ordre
# 2026-11-16-2350 pour le SEUL texte cité de l'Onisep, attribué et sans chiffre calculé (choix C1 tranché par Jarvis le
# 16/11) : aucun salaire chiffré d'une autre source (InserSup, par exemple) n'entre jamais sur un métier.
INDICATEURS_METIER = ("niveau_acces_metier", "voie_acces_metier", "competences_metier", *INDICATEURS_VM)
INDICATEURS_ETAPE = ("etape_condition_acces", "etape_modalite", "etape_duree", "etape_remuneration", "etape_transition")
# R2 (Matteo 11546) : les compétences ROME restent en base mais ne sont pas montrées (codes v3 parents trop larges) ;
# la vue fait_metier_lu ne les rend pas.
INDICATEURS_NON_MONTRES = ("competences_metier",)
REGLES_ETAPES = ("capes_externe_bac3_2026", "m2e_laureats_2026", "doctorat_apres_master", "regle_relue_metier",
                 "capes_externe_nsi_bac3_2026", "programme_national_metier")
URL_FICHE = "https://www.onisep.fr/http/redirection/metier/slug/{}"
MILLESIME_FICHES = "Idéo-Fiches métiers du 15/09/2026"
MILLESIME_ROME = "ROME 4.0 v61 (15/06/2026)"
# Vague métiers, L3 : jointure d'une licence pro de la vague 2 (noeud dn:lp, FOR posée par la construction de la vague 2)
# vers les métiers dont l'Onisep cite cette FOR comme formation minimale. Liens nés `propose` (R4) : Matteo décide.
JOINTURE_LP = "FOR du noeud dn:lp de la vague 2 : "
STATUTS_RELIES = ("valide", "rejete")


def lire_csv(p: Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_SOCLE") or ""
    return s if s.startswith(("metier_", "etape_")) else None


# M12a de la relecture de la prod (17/11) : la correspondance du lot 4 relie par la FILIÈRE Parcoursup, et la filière
# d'un double diplôme est celle du diplôme simple : 15 doubles diplômes de Sciences Po reliés au bachelor de 3 ans
# (durée, métiers), 2 doubles EFTS et 2 doubles BUT (mesure du 18/11 sur la base 0cf2d76283bc, 19 liens sur 18 079).
# Un double diplôme n'est pas le diplôme simple : il n'est pas relié par sa filière. Même motif que
# couts.EST_DOUBLE. Levier ORIENTIA_SABOTAGE_SOCLE=metier_double_relie_au_simple.
EST_DOUBLE = re.compile(r"\bdouble[- ](licence|dipl[ôo]me)\b", re.I)


def double_hors_correspondance(intitule: str | None) -> bool:
    return bool(EST_DOUBLE.search(intitule or "")) and sabotage() != "metier_double_relie_au_simple"


def texte_page(p: Path) -> str:
    """Texte d'une page archivée : HTML sans scripts ni balises, entités décodées, espaces réduits ; un .txt (texte
    copié du DOM) aux espaces réduits. Les extraits se relisent dans ce texte-là (T-ETAPE-EXTRAIT)."""
    s = p.read_text(encoding="utf-8")
    if p.suffix == ".html":
        s = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", s, flags=re.S)
        s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return re.sub(r"\s+", " ", s).strip()


_FICHES: dict[str, dict] | None = None


def fiches_brutes() -> dict[str, dict]:
    """Fiches métiers du brut Onisep (sha contrôlé par le verrou), par identifiant MET.n ; lues une fois."""
    global _FICHES
    if _FICHES is None:
        from src.collect.ideo_fiches import normalize_all_metiers
        from src.collect.sources_officielles import chemin_verifie
        with zipfile.ZipFile(chemin_verifie(SOURCE_FICHES)) as z:
            (nom,) = [n for n in z.namelist() if n.endswith(".xml")]
            with z.open(nom) as fh:
                _FICHES = {x["identifiant"]: x for x in normalize_all_metiers(ET.parse(fh).getroot().findall("metier"))}
    return _FICHES


def texte_source(nom: str, pages: dict[str, Path]) -> str:
    """Texte où un extrait se relit : une page archivée, ou un champ d'une fiche du brut Onisep, désigné
    `onisep_ideo_fiches_metiers:MET.n:champ` (R3, 11546 : l'extrait de MET.880 vient du brut, pas d'une page)."""
    if nom in pages:
        return texte_page(pages[nom])
    m = re.fullmatch(rf"{SOURCE_FICHES}:(MET\.\d+):(\w+)", nom)
    if m and m.group(1) in fiches_brutes():
        return sans_html(fiches_brutes()[m.group(1)].get(m.group(2)))
    raise KeyError(f"texte source inconnu : {nom}")


def sans_html(s: str | None) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


# ── Bruts ──────────────────────────────────────────────────────────────────────────────────
@dataclass
class Sources:
    fiches: list[dict] = field(default_factory=list)          # fiches métiers normalisées (src.collect.ideo_fiches)
    for_libelle: dict[str, str] = field(default_factory=dict)  # FOR.n -> libellé Onisep
    for_ref: dict[str, set] = field(default_factory=lambda: defaultdict(set))  # FOR.n -> URL de référentiel
    rome_codes: set = field(default_factory=set)
    rome_competences: dict[str, list[str]] = field(default_factory=dict)
    rncp_rome: dict[str, set] = field(default_factory=lambda: defaultdict(set))
    pages: dict[str, Path] = field(default_factory=dict)
    # Lot 4 : champ `fl` de la cartographie Parcoursup 2025, par code de formation (gta).
    fl: dict[str, str] = field(default_factory=dict)
    # B16 : ce qu'Idéo-Actions dit d'une FOR (type, nature, niveau de sortie, durée), compté sur ses actions de formation.
    for_actions: dict[str, dict[str, Counter]] = field(default_factory=dict)
    # Vague métiers : textes cités de chaque fiche (salaire du débutant, marché du travail), MET.n -> indicateur -> texte.
    sections: dict[str, dict[str, str]] = field(default_factory=dict)

    @staticmethod
    def charger_pages() -> dict[str, Path]:
        """Pages archivées, sha contrôlé contre `releves.json` (R6)."""
        releves = json.loads((PAGES / "releves.json").read_text(encoding="utf-8"))
        out = {}
        for nom, r in sorted(releves.items()):
            if nom == "note":
                continue
            octets = (PAGES / nom).read_bytes()
            if sabotage() == "metier_brut_altere" and nom.endswith("1394.html"):
                octets += b" "
            if hashlib.sha256(octets).hexdigest() != r["sha256"]:
                raise ValueError(f"T-SOURCE : page archivée {nom} : sha différent de releves.json ({r['sha256'][:12]})")
            out[nom] = PAGES / nom
        return out

    @classmethod
    def charger(cls) -> "Sources":
        from src.collect.ideo_fiches import normalize_all_metiers
        from src.collect.sources_officielles import chemin_verifie
        s = cls()
        with zipfile.ZipFile(chemin_verifie(SOURCE_FICHES)) as z:
            (nom,) = [n for n in z.namelist() if n.endswith(".xml")]
            with z.open(nom) as fh:
                s.fiches = normalize_all_metiers(ET.parse(fh).getroot().findall("metier"))
        with chemin_verifie(SOURCE_ACTIONS).open(encoding="utf-8-sig", newline="") as fh:
            for r in csv.DictReader(fh, delimiter=";"):
                fo = re.search(r"FOR\.\d+", r["FOR URL et ID Onisep"]).group(0)
                s.for_libelle.setdefault(fo, r["Formation (FOR) libellé"].strip())
                if r["FOR URL référentiel"]:
                    s.for_ref[fo].add(r["FOR URL référentiel"])
                a = s.for_actions.setdefault(fo, {k: Counter() for k in ACTIONS_ATTRIBUTS})
                for k, col in ACTIONS_ATTRIBUTS.items():
                    if (r.get(col) or "").strip():
                        a[k][r[col].strip()] += 1
        for x in s.fiches:
            for fo in x["formations_min_requise"]:
                s.for_libelle.setdefault(fo["id"], fo["libelle"].strip())
        with zipfile.ZipFile(chemin_verifie(SOURCE_ROME)) as z:
            def table(suffixe: str) -> list[dict]:
                (n,) = [n for n in z.namelist() if n.startswith(f"unix_{suffixe}_v") and n.endswith(".csv")]
                return list(csv.DictReader(io.TextIOWrapper(z.open(n), encoding="utf-8")))
            s.rome_codes = {r["code_rome"] for r in table("referentiel_code_rome")}
            comp = {r["code_ogr"]: r["libelle_competence"] for r in table("referentiel_competence")}
            par_code: dict[str, list[str]] = defaultdict(list)
            for r in table("coherence_item"):
                if r["coeur_metier"] == "Principale" and r["code_ogr"] in comp:
                    par_code[r["code_rome"]].append(comp[r["code_ogr"]])
            s.rome_competences = dict(par_code)
        with zipfile.ZipFile(chemin_verifie(SOURCE_RNCP)) as z:
            (n,) = [n for n in z.namelist() if "_Rome_" in n]
            for r in csv.DictReader(io.TextIOWrapper(z.open(n), encoding="utf-8-sig"), delimiter=";"):
                s.rncp_rome[r["Numero_Fiche"]].add(r["Codes_Rome_Code"])
        s.pages = cls.charger_pages()
        s.fl = parcours_ouverts()
        from src.collect import metiers_vm
        s.sections = metiers_vm.lire_sections(chemin_verifie(SOURCE_FICHES))
        return s

    def rncp(self, fo: str) -> list[str]:
        return sorted({n for u in self.for_ref.get(fo, ()) for n in re.findall(r"rncp/(\d+)", u.lower())})


@dataclass
class ReferencesMetiers:
    relecture: dict[str, dict] = field(default_factory=dict)   # noeud de mention -> ligne relue
    # Décision de Matteo sur un lien nommé (mention, métier) : prime sur la ligne de la mention (11546 : 4 retraits).
    decides: dict[tuple, dict] = field(default_factory=dict)
    alias: dict[str, dict] = field(default_factory=dict)       # noeud de mention -> ligne d'alias
    etapes: list[dict] = field(default_factory=list)
    noms: list[dict] = field(default_factory=list)             # v0.4 bis : noms de métier relus (absents de la source)
    # Couverture, lot 2 : noeud de diplôme de santé -> ligne de `correspondance_for_sante.csv` (une FOR par ligne).
    sante: dict[str, dict] = field(default_factory=dict)
    # Couverture, lot 4 : noeud d'option ou de parcours -> ligne de `correspondance_for_lot4.csv`.
    lot4: dict[str, dict] = field(default_factory=dict)
    lot4_lignes: list[dict] = field(default_factory=list)
    # Lot 4 : liens vers un métier ajoutés par nous sur un texte officiel (`liens_metiers_ajoutes.csv`).
    ajouts: list[dict] = field(default_factory=list)
    # Vague métiers : textes de salaire relus après le détecteur (`salaires_relus.csv`, verdict garde ou exclu).
    salaires_relus: dict[str, dict] = field(default_factory=dict)
    # Vague métiers, L3 : règle de statut des liens licence pro vers métier (`regle_licences_pro.csv`, Matteo 15603).
    regle_lp: dict | None = None

    @classmethod
    def charger(cls) -> "ReferencesMetiers":
        r = cls()
        for x in lire_csv(REFERENCES / "relecture_mentions.csv"):
            if x["mention_noeud"] in r.relecture:
                raise ValueError(f"relecture_mentions.csv : mention en double {x['mention_noeud']}")
            r.relecture[x["mention_noeud"]] = x
        for x in lire_csv(REFERENCES / "alias_mention_metier.csv"):
            if x["mention_noeud"] in r.alias:
                raise ValueError(f"alias_mention_metier.csv : mention en double {x['mention_noeud']}")
            r.alias[x["mention_noeud"]] = x
        r.etapes = lire_csv(REFERENCES / "etapes_relevees.csv")
        r.noms = lire_csv(REFERENCES / "noms_metiers_relus.csv")
        for x in lire_csv(REFERENCES / "liens_metiers_decides.csv"):
            if (x["mention_noeud"], x["metier"]) in r.decides:
                raise ValueError(f"liens_metiers_decides.csv : décision en double {x['mention_noeud']} -> {x['metier']}")
            r.decides[(x["mention_noeud"], x["metier"])] = x
        for x in lire_csv(REFERENCES / "correspondance_for_sante.csv"):
            if not x["noeud"]:
                continue                                  # ligne sans correspondance : aucun noeud, aucun lien
            if x["noeud"] in r.sante:
                raise ValueError(f"correspondance_for_sante.csv : noeud en double {x['noeud']}")
            r.sante[x["noeud"]] = x
        for x in lire_csv(REFERENCES / "correspondance_for_lot4.csv"):
            if x["noeud"] in r.lot4 and r.lot4[x["noeud"]]["FOR"] != x["FOR"]:
                raise ValueError(f"correspondance_for_lot4.csv : noeud {x['noeud']} porté par deux FOR")
            r.lot4.setdefault(x["noeud"], x)
            r.lot4_lignes.append(x)
        r.ajouts = lire_csv(REFERENCES / "liens_metiers_ajoutes.csv")
        from src.collect import metiers_vm
        r.salaires_relus = metiers_vm.lire_relus(REFERENCES / "salaires_relus.csv")
        (r.regle_lp,) = lire_csv(REFERENCES / "regle_licences_pro.csv")          # une seule règle, sinon refus
        if None in r.regle_lp or None in r.regle_lp.values():                    # « ; » dans un champ : colonnes décalées
            raise ValueError("regle_licences_pro.csv : ligne de largeur différente de l'en-tête")
        for k in ("niveaux_rejetes", "niveaux_valides"):
            r.regle_lp[k] = set(r.regle_lp[k].split("|"))
        if r.regle_lp["niveaux_rejetes"] & r.regle_lp["niveaux_valides"]:
            raise ValueError("regle_licences_pro.csv : un niveau dans les deux listes")
        for x in [*r.relecture.values(), *r.alias.values(), *r.etapes, *r.decides.values(), *r.noms,
                  *r.sante.values(), *r.lot4_lignes, *r.ajouts, r.regle_lp]:
            if x["statut"] == "valide" and (not x["relu_par"] or not x["relu_le"]):
                raise ValueError(f"ligne valide sans relecteur ni date : {x}")
        return r

    @staticmethod
    def fichiers() -> list[Path]:
        return [REFERENCES / n for n in ("relecture_mentions.csv", "alias_mention_metier.csv", "etapes_relevees.csv",
                                         "liens_metiers_decides.csv", "noms_metiers_relus.csv",
                                         "correspondance_for_sante.csv", "correspondance_for_lot4.csv",
                                         "liens_metiers_ajoutes.csv", "salaires_relus.csv", "regle_licences_pro.csv")] \
            + sorted(PAGES.glob("*"))


def statut_lien_mention(refs: ReferencesMetiers, mention: str, alias: bool, metier: str | None = None) -> dict:
    """Statut d'un lien mention vers métier : la décision sur ce lien s'il y en a une (elle prime), sinon celui de la ligne
    de la mention, rabattu à `propose` si la jointure passe par un alias qui n'est pas `valide` (R4 : les deux
    relectures sont nécessaires)."""
    d = refs.decides.get((mention, metier))
    # Lot 4 : un lien validé ne se lit que si la ligne de son option ou de son parcours est relue aussi (comme R4 pour un
    # alias) ; un rejet prime toujours. Mesure du 08/10 : sans ça, le sens métier montrait des options qu'aucune fiche
    # n'atteint encore (0 formation).
    if mention in refs.lot4 and refs.lot4[mention]["statut"] != "valide" and (d is None or d["statut"] != "rejete"):
        return {"statut": "propose", "relu_par": None, "relu_le": None}
    if d is not None:
        return {"statut": d["statut"], "relu_par": d["relu_par"] or None, "relu_le": d["relu_le"] or None}
    if mention.startswith("dn:lp:") and metier and refs.regle_lp and refs.regle_lp["statut"] == "valide":
        # Vague métiers, L3 (Matteo 15603) : statut par le niveau d'accès de la fiche ; hors des deux listes, propose.
        g = refs.regle_lp
        niveau = ((fiches_brutes().get(metier.removeprefix("met:")) or {}).get("niveau_acces_min") or {}).get("libelle")
        st = "rejete" if niveau in g["niveaux_rejetes"] else "valide" if niveau in g["niveaux_valides"] else None
        if st:
            return {"statut": st, "relu_par": g["relu_par"], "relu_le": g["relu_le"]}
    r = refs.relecture.get(mention)
    if r is None:
        return {"statut": "propose", "relu_par": None, "relu_le": None}
    if alias and refs.alias[mention]["statut"] != "valide":
        return {"statut": "propose", "relu_par": None, "relu_le": None}
    if mention in refs.sante and refs.sante[mention]["statut"] != "valide":
        return {"statut": "propose", "relu_par": None, "relu_le": None}
    return {"statut": r["statut"], "relu_par": r["relu_par"] or None, "relu_le": r["relu_le"] or None}


def noms_metiers(fiches: dict[str, dict], relus: list[dict] | None = None) -> dict[str, dict]:
    """Table des noms de chaque fiche (contrat Métiers v0.4, 6.2), dérivée du brut : `noms` (tous), `noms_propres`
    (nom et libellés), `homonymes` (forme -> autres fiches qui la portent, avec leur nom et si c'est un de leurs noms
    propres). v0.4 bis (Matteo 11562) : s'y ajoutent les noms des lignes `valide` de `noms_metiers_relus.csv`
    (`noms_relus`), et eux seulement ; aucun autre nom n'est ajouté à la main."""
    from src.v2.metiers import formes_nom, noms_fiche
    noms = {met: noms_fiche(x) for met, x in fiches.items()}
    ajoutes: dict[str, set] = defaultdict(set)
    for x in relus or []:
        met = x["metier"].removeprefix("met:")
        if met not in noms:
            raise ValueError(f"noms_metiers_relus.csv : {x['metier']} n'est pas une fiche du brut")
        if x["statut"] == "valide":
            ajoutes[met] |= formes_nom(x["nom"])
    noms = {met: (propres, tous | ajoutes[met]) for met, (propres, tous) in noms.items()}
    index: dict[str, set] = defaultdict(set)
    for met, (_, tous) in noms.items():
        for f in tous:
            index[f].add(met)
    return {met: {"noms": sorted(tous), "noms_propres": sorted(propres),
                  **({"noms_relus": sorted(ajoutes[met])} if ajoutes[met] else {}),
                  "homonymes": {f: [[o, fiches[o]["nom_metier"], f in noms[o][0]] for o in sorted(index[f] - {met})]
                                for f in sorted(tous) if len(index[f]) > 1}}
            for met, (propres, tous) in noms.items()}


def libelle_for_attendu(niveau: str, mention_norme: str) -> str:
    return norme_libelle(f"{niveau} mention {mention_norme}")


class Metiers:
    """Ajoute au graphe (partagé) la couche métiers du fil des maths."""

    def __init__(self, constructeur, fil, sources: Sources, refs: ReferencesMetiers) -> None:
        self.c, self.g, self.fil, self.s, self.refs = constructeur, constructeur.g, fil, sources, refs
        self.alarmes: list[str] = []
        self.comptes: dict[str, int] = defaultdict(int)
        self.par_for: dict[str, list[dict]] = defaultdict(list)
        for x in sources.fiches:
            for fo in x["formations_min_requise"]:
                self.par_for[fo["id"]].append(x)
        self.par_met = {x["identifiant"]: x for x in sources.fiches}
        self.noms = noms_metiers(self.par_met, refs.noms)
        self.index: dict[str, set] = defaultdict(set)    # libellé « niveau mention x » normé -> FOR
        for fo, lib in sources.for_libelle.items():
            m = re.fullmatch(r"(licence|master) mention (.+)", lib)
            if m:
                self.index[norme_libelle(lib)].add(fo)

    def _lien(self, de, vers, nature, regle, *, statut="propose", relu_par=None, relu_le=None, preuve=None, motif=None,
              source_id=None) -> None:
        self.g._une_fois(self.g.lien, (de, vers, nature), {
            "de": de, "vers": vers, "nature": nature, "statut": statut, "regle_id": regle,
            "regle_version": self.c.version(regle), "relu_par": relu_par, "relu_le": relu_le, "preuve": preuve,
            "motif": motif, "ordre": None, "raison_affichee": None, "role": None, "source_id": source_id}, "lien")

    def mentions(self, cles: tuple[str, ...] | None = None) -> dict[str, tuple[str, str]]:
        """Mentions nationales atteintes par le fil (liens `releve_de` des fiches du périmètre) : noeud -> (niveau,
        mention normée), lues sur le graphe en mémoire. `cles` restreint aux fiches de ces affichages."""
        perimetre = set(self.fil.perimetre)
        if cles is not None:
            from src.collect.graphe_fil_maths import perimetre as perimetre_affichage
            perimetre &= set().union(*(perimetre_affichage(self.g, c) for c in cles))
        out = {}
        for (de, vers, nat), li in self.g.lien.items():
            if nat == "releve_de" and de in perimetre and vers.startswith("dn:") and li["statut"] in EXPOSES:
                _, niveau, men = vers.split(":", 2)
                out[vers] = (niveau, men)
        return out

    def noeud_metier(self, met: str) -> str:
        x = self.par_met[met]
        noeud = f"met:{met}"
        if noeud in self.g.noeud:
            return noeud
        niveau = x.get("niveau_acces_min") or {}
        self.g.ajouter_noeud(noeud, "metier", x["nom_metier"], "onisep_fiche_metier",
                             attributs={"url_onisep": URL_FICHE.format(met), "niveau_acces": niveau,
                                        "libelle_masculin": x.get("libelle_masculin"),
                                        "libelle_feminin": x.get("libelle_feminin"), "source_id": SOURCE_FICHES,
                                        **self.noms[met]})
        self.g.ajouter_identifiant(noeud, "onisep_met", met, SOURCE_FICHES)
        communs = {"portee": noeud, "famille": "contexte", "unite": "texte", "statistique": "texte",
                   "population": "sans objet (fiche métier)", "denominateur_type": "inconnu"}
        if niveau.get("libelle"):
            self.g.ajouter_fait({**communs, "indicateur": "niveau_acces_metier", "valeur_texte": niveau["libelle"],
                                 "source_id": SOURCE_FICHES, "millesime": MILLESIME_FICHES,
                                 "origine": f"{SOURCE_FICHES}:{met}:niveau_acces_min"})
        voie = sans_html(x.get("acces_metier_description"))
        if voie:
            self.g.ajouter_fait({**communs, "indicateur": "voie_acces_metier", "valeur_texte": voie,
                                 "source_id": SOURCE_FICHES, "millesime": MILLESIME_FICHES,
                                 "origine": f"{SOURCE_FICHES}:{met}:acces_metier_description"})
        competences = []
        for code in x.get("codes_rome_v3") or []:
            self.g.ajouter_identifiant(noeud, "rome_v3", code, SOURCE_FICHES)
            if code in self.s.rome_codes:
                self.g.ajouter_identifiant(noeud, "rome_4", code, SOURCE_ROME)
                competences += [c for c in self.s.rome_competences.get(code, []) if c not in competences]
                self.comptes["codes_rome_presents_rome4"] += 1
            else:
                self.comptes["codes_rome_absents_rome4"] += 1
        if competences:
            self.g.ajouter_fait({**communs, "indicateur": "competences_metier", "valeur_texte": " ; ".join(competences),
                                 "source_id": SOURCE_ROME, "millesime": MILLESIME_ROME,
                                 "origine": f"{SOURCE_ROME}:{','.join(x.get('codes_rome_v3') or [])}:Principale"})
        self.comptes["metiers"] += 1
        return noeud

    def mention_vers_metiers(self, mentions: dict[str, tuple[str, str]]) -> None:
        for noeud, (niveau, men) in sorted(mentions.items()):
            alias = self.refs.alias.get(noeud)
            if noeud in self.refs.sante:
                fos, preuve_jointure = {self.refs.sante[noeud]["FOR"]}, f"correspondance_for_sante.csv:{noeud}"
            elif noeud in self.refs.lot4:
                fos, preuve_jointure = {self.refs.lot4[noeud]["FOR"]}, f"correspondance_for_lot4.csv:{noeud}"
            elif alias:
                fos, preuve_jointure = {alias["FOR"]}, f"alias_mention_metier.csv:{noeud}"
            else:
                fos, preuve_jointure = self.index.get(libelle_for_attendu(niveau, men), set()), "jointure exacte"
            if len(fos) != 1:
                self.comptes["mentions_sans_FOR" if not fos else "mentions_plusieurs_FOR"] += 1
                self.alarmes.append(f"métiers : mention sans formation Idéo unique : {noeud} ({sorted(fos)})")
                continue
            (fo,) = fos
            self.g.ajouter_identifiant(noeud, "onisep_for", fo, SOURCE_ACTIONS if fo in self.s.for_ref else SOURCE_FICHES)
            for n in self.s.rncp(fo):
                self.g.ajouter_identifiant(noeud, "rncp", n, SOURCE_ACTIONS)
            self.comptes["mentions_avec_FOR"] += 1
            fiches = self.par_for.get(fo, [])
            if not fiches:
                self.comptes["mentions_FOR_sans_metier"] += 1
                continue
            self.comptes["mentions_avec_metiers"] += 1
            romes_rncp = set().union(*(self.s.rncp_rome.get(f"RNCP{n}", set()) for n in self.s.rncp(fo)))
            for x in sorted(fiches, key=lambda y: y["identifiant"]):
                met = self.noeud_metier(x["identifiant"])
                st = statut_lien_mention(self.refs, noeud, bool(alias), met)
                self._lien(noeud, met, "accessible_avec", "onisep_formation_min_requise", source_id=SOURCE_FICHES,
                           preuve=f"{fo} « {self.s.for_libelle[fo]} » dans les formations minimales requises de "
                                  f"{x['identifiant']} ; {preuve_jointure}", **st)
                self.comptes["liens_accessible_avec"] += 1
                if romes_rncp & set(x.get("codes_rome_v3") or []):
                    self._lien(noeud, met, "rncp_vise", "rncp_code_rome", source_id=SOURCE_RNCP,
                               preuve=f"RNCP{','.join(self.s.rncp(fo))} : {sorted(romes_rncp & set(x['codes_rome_v3']))}")
                    self.comptes["liens_rncp_vise"] += 1

    def etapes(self, mentions: dict[str, tuple[str, str]],
               informatique: dict[str, tuple[str, str]] | None = None,
               enseignement: dict[str, tuple[str, str]] | None = None) -> None:
        for noeud, (nature, libelle, type_formation) in NOEUDS_ETAPES.items():
            if noeud not in self.g.noeud:
                self.g.ajouter_noeud(noeud, "etape", libelle, "etape_generique", type_formation=type_formation,
                                     attributs={"nature": nature})
        licences = sorted(k for k, (niv, _) in mentions.items() if niv == "licence")
        masters = sorted(k for k, (niv, _) in mentions.items() if niv == "master")
        licences_info = licences_informatique(informatique or {})
        meef_1 = sorted(k for k, (niv, men) in (enseignement or {}).items() if niv == "master" and MENTION_MEEF_1 in men)
        ensembles = {"*licences_fil": licences, "*masters_fil": masters, "*licences_informatique": licences_info,
                     "*masters_meef_1er_degre": meef_1}
        for e in self.refs.etapes:
            st = {"statut": e["statut"], "relu_par": e["relu_par"] or None, "relu_le": e["relu_le"] or None}
            preuve = f"{e['page']} : « {e['extrait']} »"
            if e["objet"] == "lien":
                des = ensembles.get(e["de"], [e["de"]])
                if not des:
                    # B201 : un ensemble vide ferait passer la ligne sans aucun lien (preuve sur zéro).
                    raise ValueError(f"etapes_relevees.csv {e['ligne_id']} : ensemble {e['de']!r} vide")
                vers = e["vers"]
                nature = "accessible_avec" if vers.startswith("met:") else "poursuite_possible"
                if nature == "accessible_avec":
                    vers = self.noeud_metier(vers.split(":", 1)[1])
                for de in des:
                    self._lien(de, vers, nature, e["regle_id"], source_id=e["source_id"], preuve=preuve,
                               motif=f"etapes_relevees.csv:{e['ligne_id']}", **st)
                    self.comptes[f"etape_liens_{e['statut']}"] += 1
            elif e["statut"] == "valide":
                # Un relevé n'est pas une validation (P6) : seul un fait relu entre dans la base.
                self.g.ajouter_fait(fait_etape(e))
                self.comptes["etape_faits"] += 1
            else:
                self.comptes["etape_faits_a_relire"] += 1

    def sante(self) -> dict[str, tuple[str, str]]:
        """Couverture, lot 2 : chaque fiche de santé (rangement principal Santé, type de la table) vers le noeud de son
        diplôme, par la filière exacte d'une ligne de `correspondance_for_sante.csv` ; noeud -> (niveau, spécialité)."""
        from src.collect.graphe_fil_maths import perimetre
        par_filiere = {(x["type"], x["filiere"]): x for x in self.refs.sante.values()}
        out: dict[str, tuple[str, str]] = {}
        for fid in sorted(perimetre(self.g, CLE_SANTE)):
            f = self.fil.formations.get(fid) or {}
            x = par_filiere.get((f.get("type"), f.get("filiere")))
            if x is None:
                if f.get("type") in TYPES_SANTE:
                    self.comptes["sante_fiches_sans_ligne"] += 1
                    self.alarmes.append(f"santé : fiche sans ligne de correspondance : {fid} « {f.get('filiere')} »")
                continue
            noeud = x["noeud"]
            if noeud not in self.g.noeud:
                self.g.ajouter_noeud(noeud, "diplome_national", x["libelle_for"], REGLE_SANTE,
                                     type_formation=x["niveau"],
                                     attributs={"niveau": x["niveau"], "source": SOURCE_FICHES, "FOR": x["FOR"]})
                # L'identifiant `onisep_for` est posé par `mention_vers_metiers`, avec sa source (Idéo-Actions ou fiches).
            self._lien(fid, noeud, "releve_de", REGLE_SANTE, source_id="parcoursup_2025",
                       preuve=f"filière Parcoursup « {f['filiere']} » ; correspondance_for_sante.csv:{noeud}",
                       statut=x["statut"], relu_par=x["relu_par"] or None, relu_le=x["relu_le"] or None)
            self.comptes["sante_fiches_reliees"] += 1
            out[noeud] = (x["niveau"], noeud.split(":", 2)[2])
        return out

    def lot4(self) -> dict[str, tuple[str, str]]:
        """Couverture, lot 4 : chaque fiche de BTS ou de BUT du périmètre vers les options ou les parcours qu'elle ouvre,
        par sa filière exacte (`correspondance_for_lot4.csv`) ; BUT : les parcours lus dans `fl`, sinon tous ceux du
        diplôme ; noeud -> (niveau, libellé normé)."""
        par_filiere: dict[str, list[dict]] = defaultdict(list)
        for x in self.refs.lot4_lignes:
            par_filiere[x["filiere"]].append(x)
        out: dict[str, tuple[str, str]] = {}
        for fid, f in sorted(self.fil.formations.items()):
            lignes = par_filiere.get(f.get("filiere") or "")
            if not lignes or f.get("type") not in TYPES_LOT4[lignes[0]["niveau"]]:
                continue
            if lignes[0]["niveau"] == "cs" and not (f.get("intitule") or "").startswith(INTITULE_CS):
                continue
            if double_hors_correspondance(f.get("intitule")):
                self.comptes["lot4_doubles_non_relies_au_simple"] += 1
                continue
            mode = lignes[0]["mode"]
            if mode == "parcours_fl":
                elements = elements_fl(self.s.fl.get(str(f.get("identifiant_source")), ""))
                lus = [(x, elements[mots_parcours(x["parcours"])]) for x in lignes
                       if mots_parcours(x["parcours"]) in elements]
                choisis = [(x, f"{PARCOURS_LU} : « {e} »") for x, e in lus] or [(x, PARCOURS_NON_PUBLIES) for x in lignes]
            elif mode == "options_toutes":
                choisis = [(x, OPTION_NON_DITE) for x in lignes]
            elif mode == "diplome":
                choisis = [(x, f"intitulé « {INTITULE_CS} »" if x["niveau"] == "cs" else "filière du diplôme")
                           for x in lignes]
            else:
                choisis = [(x, "option de la filière") for x in lignes]
            for x, raison in choisis:
                noeud = x["noeud"]
                if noeud not in self.g.noeud:
                    attributs = {"niveau": x["niveau"], "source": SOURCE_FICHES, "FOR": x["FOR"], "parcours": x["parcours"]}
                    if mode == "diplome":
                        # B16 : ce qu'est le diplôme, lu dans Idéo-Actions (« ce n'est pas un BTS » par la donnée).
                        attributs = {"niveau": x["niveau"], "source": SOURCE_FICHES, "FOR": x["FOR"],
                                     "diplome": attributs_actions(self.s.for_actions.get(x["FOR"]))}
                    self.g.ajouter_noeud(noeud, "diplome_national", x["libelle_for"], REGLE_LOT4,
                                         type_formation=x["niveau"], attributs=attributs)
                self._lien(fid, noeud, "releve_de", REGLE_LOT4, source_id="parcoursup_2025",
                           preuve=f"filière Parcoursup « {f['filiere']} » ; correspondance_for_lot4.csv:{noeud} ; {raison}",
                           statut=x["statut"], relu_par=x["relu_par"] or None, relu_le=x["relu_le"] or None)
                self.comptes[f"lot4_liens_{x['mode']}"] += 1
                out[noeud] = (x["niveau"], noeud.split(":", 2)[2])
            self.comptes["lot4_fiches"] += 1
            if choisis and choisis[0][1] == PARCOURS_NON_PUBLIES:
                self.comptes["lot4_fiches_parcours_non_publies"] += 1
        return out

    def ajouts(self) -> None:
        """Lot 4 : liens vers un métier relus et ajoutés par nous, appuyés sur un texte officiel archivé (pas une formation
        minimale Onisep) : `liens_metiers_ajoutes.csv`, règle `programme_national_metier`."""
        for x in self.refs.ajouts:
            met = self.noeud_metier(x["vers"].split(":", 1)[1])
            st = statut_ajout(self.refs, x)
            self._lien(x["de"], met, "accessible_avec", REGLE_AJOUT, source_id=x["source_id"],
                       preuve=f"{x['page']} : « {x['extrait']} »", motif=f"liens_metiers_ajoutes.csv:{x['ligne_id']}", **st)
            self.comptes[f"ajouts_{st['statut']}"] += 1

    def construire(self) -> None:
        mentions = self.mentions()
        self.comptes["mentions"] = len(mentions)
        self.mention_vers_metiers(mentions)
        # Les étapes génériques relues (CAPES de mathématiques, M2E, doctorat en mathématiques ; etapes_relevees.csv,
        # « *licences_fil », « *masters_fil ») restent celles du fil des MATHS : la couverture info (lot 1) ne les étend
        # pas. Mesure du 07/10 : sans cette restriction, les 300 masters info atteignaient enseignant-chercheur par le
        # doctorat en mathématiques, et les licences Droit ou Lettres le CAPES de mathématiques.
        # B15 : le CAPES NSI part des licences des affichages maths et info dont la mention porte « informatique ».
        from src.collect.graphe_fil_maths import CLE_AFFICHAGE
        self.etapes(self.mentions((CLE_AFFICHAGE,)), self.mentions((CLE_AFFICHAGE, CLE_INFO)),
                    self.mentions(("dom:aff:enseignement",)))
        sante = self.sante()
        self.comptes["sante_diplomes"] = len(sante)
        self.mention_vers_metiers(sante)
        lot4 = self.lot4()
        self.comptes["lot4_options_parcours"] = len(lot4)
        self.mention_vers_metiers(lot4)
        self.ajouts()
        # La vague métiers (licences_pro, vague_metiers) se pose plus tard, après les noeuds dn:lp de la vague 2
        # (base_etape_c) : sa règle « reliée » se lit sur tous les liens construits.

    def licences_pro(self) -> None:
        """L3 de la vague métiers : liens licence pro (dn:lp) vers métier, par la FOR que porte le noeud et les
        formations minimales des fiches Onisep. Statut par `statut_lien_mention` : `propose` tant qu'aucune décision."""
        for i in sorted(self.g.identifiant.values(), key=lambda x: (x["noeud_id"], x["valeur"])):
            if i["systeme"] != "onisep_for" or not i["noeud_id"].startswith("dn:lp:"):
                continue
            noeud, fo = i["noeud_id"], i["valeur"]
            for x in sorted(self.par_for.get(fo, []), key=lambda y: y["identifiant"]):
                met = self.noeud_metier(x["identifiant"])
                st = statut_lien_mention(self.refs, noeud, False, met)
                regle = self.refs.regle_lp
                motif = (f"regle_licences_pro.csv:{regle['regle_id']} ({regle['note'].split(' ; ')[0]})"
                         if st["statut"] != "propose" and (noeud, met) not in self.refs.decides else None)
                self._lien(noeud, met, "accessible_avec", "onisep_formation_min_requise", source_id=SOURCE_FICHES,
                           preuve=f"{fo} « {self.s.for_libelle[fo]} » dans les formations minimales requises de "
                                  f"{x['identifiant']} ; {JOINTURE_LP}{noeud}", motif=motif, **st)
                self.comptes[f"vm_liens_lp_{st['statut']}"] += 1

    def vague_metiers(self) -> None:
        """Vague métiers (ordre 2026-11-16-2350), en dernier : tous les liens sont posés. L2 : un noeud par fiche de
        l'Onisep, relié ou non (aucun lien créé ici). L1 et C3 : textes cités exactement. C2 : formations minimales
        qu'aucun diplôme de la base ne porte (une formation portée par un diplôme n'y entre jamais, que son lien soit
        validé, proposé ou rejeté)."""
        from src.collect import metiers_vm as vm
        for met in sorted(self.par_met):
            self.noeud_metier(met)
        # Une FOR est reliée à un métier si un diplôme qui la porte a un lien accessible_avec vers lui, validé ou rejeté
        # (un lien proposé n'a été ni lu ni refusé : sa formation reste citée comme non reliée).
        for_de: dict[str, set[str]] = defaultdict(set)
        for i in self.g.identifiant.values():
            if i["systeme"] == "onisep_for":
                for_de[i["noeud_id"]].add(i["valeur"])
        reliees: dict[str, set[str]] = defaultdict(set)
        for (de, vers, nature), li in self.g.lien.items():
            if nature == "accessible_avec" and li["statut"] in STATUTS_RELIES:
                reliees[vers] |= for_de.get(de, set())
        communs = {"famille": "contexte", "unite": "texte", "statistique": "texte", "source_id": SOURCE_FICHES,
                   "millesime": MILLESIME_FICHES, "population": "sans objet (fiche métier)",
                   "denominateur_type": "inconnu"}
        for noeud in sorted(n for n, x in self.g.noeud.items() if x["type_noeud"] == "metier"):
            met = noeud[4:]
            textes = self.s.sections.get(met, {})
            valeurs = {vm.IND_SALAIRE: vm.salaire_retenu(met, textes.get(vm.IND_SALAIRE), self.refs.salaires_relus),
                       vm.IND_MARCHE: textes.get(vm.IND_MARCHE),
                       vm.IND_NON_RELIEES: vm.fait_non_reliees(self.par_met[met], reliees[noeud])}
            origines = {vm.IND_SALAIRE: "vie_professionnelle:Salaire du débutant",
                        vm.IND_MARCHE: "vie_professionnelle:Intégrer le marché du travail",
                        vm.IND_NON_RELIEES: "formations_min_requise"}
            for ind, valeur in valeurs.items():
                if valeur:
                    self.g.ajouter_fait({**communs, "portee": noeud, "indicateur": ind, "valeur_texte": valeur,
                                         "origine": f"{SOURCE_FICHES}:{met}:{origines[ind]}"})
                    self.comptes[f"vm_{ind}"] += 1

    def meta(self) -> dict:
        return {"comptes": dict(sorted(self.comptes.items()))}


def attributs_actions(compte: dict[str, Counter] | None) -> dict:
    """B16 : attributs d'une FOR lus dans ses actions Idéo-Actions, avec la source. Une valeur unique est dite seule ; des
    valeurs différentes sont toutes dites, la plus fréquente d'abord, avec leur nombre d'actions (« 1 an » 32, « 2 ans »
    1)."""
    if not compte or not any(compte.values()):
        raise ValueError("B16 : FOR sans action Idéo-Actions, rien à dire du diplôme")
    out = {"source_id": SOURCE_ACTIONS, "actions": max(sum(c.values()) for c in compte.values())}
    for k, c in compte.items():
        vals = c.most_common()
        out[k] = vals[0][0] if len(vals) == 1 else [{"valeur": v, "actions": n} for v, n in vals]
    return out


def licences_informatique(mentions: dict[str, tuple[str, str]]) -> list[str]:
    """Licences dont la mention porte un mot qui commence par INFORMATI (B15)."""
    return sorted(k for k, (niv, men) in mentions.items()
                  if niv == "licence" and any(m.startswith(MOT_INFORMATIQUE) for m in men.split()))


def statut_ajout(refs: ReferencesMetiers, x: dict) -> dict:
    """Statut d'un lien ajouté (liens_metiers_ajoutes.csv) : celui de sa ligne, rabattu à `propose` tant que l'option ou
    le parcours de départ n'est pas relu (même règle que `statut_lien_mention` pour le lot 4)."""
    if x["de"] in refs.lot4 and refs.lot4[x["de"]]["statut"] != "valide" and x["statut"] != "rejete":
        return {"statut": "propose", "relu_par": None, "relu_le": None}
    return {"statut": x["statut"], "relu_par": x["relu_par"] or None, "relu_le": x["relu_le"] or None}


def parcours_ouverts() -> dict[str, str]:
    """Lot 4 : champ `fl` (« Mentions/Spécialités ») de la cartographie Parcoursup 2025, par gta (source verrouillée)."""
    from src.collect.sources_officielles import chemin_verifie
    csv.field_size_limit(10**9)
    with chemin_verifie("cartographie_parcoursup_2025").open(encoding="utf-8-sig", newline="") as fh:
        return {r["gta"]: r.get("fl") or "" for r in csv.DictReader(fh, delimiter=";")}


def mots_parcours(texte: str) -> tuple[str, ...]:
    from src.collect.correspondance_lot4 import mots
    return mots(texte)


def elements_fl(fl: str) -> dict[tuple[str, ...], str]:
    """Éléments « BUT - <x> » du champ `fl`, par leurs mots (mots vides retirés), écrits tels quels. Un nom de parcours
    peut porter des virgules (« conception, développement, validation ») : on coupe devant « BUT - », jamais ailleurs."""
    out = {}
    for e in re.split(r",(?=BUT - )", fl or ""):
        e = e.strip()
        if e.startswith("BUT - "):
            out[mots_parcours(e.removeprefix("BUT - "))] = e
    return out


def fait_etape(e: dict) -> dict:
    """Fait d'une ligne relevée de `etapes_relevees.csv` (valeur = extrait verbatim, origine = page et ligne)."""
    # Plusieurs faits d'une étape partagent indicateur et page : le numéro de ligne entre dans le millésime (et donc
    # dans fait_id), sinon le second écraserait le premier.
    return {"portee": e["de"], "indicateur": e["vers"], "famille": "contexte", "unite": "texte", "statistique": "texte",
            "valeur_texte": e["extrait"], "source_id": e["source_id"], "millesime": f"2026, {e['ligne_id']}",
            "population": "sans objet (étape)", "denominateur_type": "inconnu", "date_releve": "2026-10-05",
            "origine": f"{e['page']} ; etapes_relevees.csv:{e['ligne_id']}",
            "periode_debut": e["periode_debut"] or None, "periode_fin": e["periode_fin"] or None}


def sources_table() -> list[dict]:
    """Lignes de la table `source` des bruts métiers (statut de licence : sources_statut.csv)."""
    from src.collect.sources_officielles import SOURCES, charger_verrou
    verrou = charger_verrou()
    out = []
    for nom in (SOURCE_FICHES, SOURCE_ROME, SOURCE_RNCP):
        src, v = SOURCES[nom], verrou[nom]
        out.append({"source_id": nom, "libelle": src.producteur, "url": src.url, "licence": src.licence,
                    "collecte": v["telecharge_le"], "sha256": v["sha256"], "lignes": v.get("lignes")})
    releves = json.loads((PAGES / "releves.json").read_text(encoding="utf-8"))
    for sid, libelle, url, licence in (
            # B276 (29/10) : nombre de pages et dates tirés des relevés (le libellé écrit en dur disait « 3 pages, relevé du
            # 05/10/2026 » après l'ajout des 2 pages du CRPE de B201, relevées le 28/10).
            ("devenirenseignant_2026", "Ministère de l'Éducation nationale, devenirenseignant.gouv.fr : CAPES, master M2E "
             "et CRPE ({n} pages, {releves})", "https://www.devenirenseignant.gouv.fr", "etalab-2.0 (pied de page)"),
            ("arrete_doctorat_2016", "Arrêté du 25 mai 2016 fixant le cadre national de la formation doctorale, article "
             "11 (Légifrance, version en vigueur depuis le 01/09/2022)",
             "https://www.legifrance.gouv.fr/loda/id/JORFTEXT000032587086", "texte officiel"),
            # Lot 4 (08/10) : programmes nationaux du BUT (annexes de l'arrêté du 15/04/2022 modifié), PDF du ministère.
            ("mesr_pn_but_2022", "MESR, programmes nationaux du BUT (arrêté du 15/04/2022 modifié) : Science des "
             "données, « Programme national 2022 - Mis à jour en 2023 » (relevé du 08/10/2026)",
             "https://www.enseignementsup-recherche.gouv.fr/fr/lp-86602", "texte officiel")):
        pages = sorted((n, r) for n, r in releves.items() if n != "note" and r["source_id"] == sid)
        empreinte = hashlib.sha256("".join(r["sha256"] for _, r in pages).encode()).hexdigest()
        collecte = max(r["date_releve"] for _, r in pages)
        if "{n}" in libelle:
            dates = sorted({r["date_releve"] for _, r in pages})
            fr = ["/".join(reversed(d.split("-"))) for d in dates]
            libelle = libelle.format(n=len(pages), releves=f"relevé du {fr[0]}" if len(fr) == 1
                                     else f"relevés du {fr[0]} au {fr[-1]}")
        out.append({"source_id": sid, "libelle": libelle, "url": url, "licence": licence, "collecte": collecte,
                    "sha256": empreinte, "lignes": len(pages)})
    return out


# ── Vues de lecture ────────────────────────────────────────────────────────────────────────
def vues(*, filtre_statut: bool = True, filtre_licence: bool = True, filtre_periode: bool = True) -> str:
    from src.collect.graphe_debouches import LICENCES_EXPOSEES
    statut = f"AND l.statut IN ({', '.join(repr(s) for s in EXPOSES)})" if filtre_statut else ""
    licence = f"AND s.licence_statut IN ({', '.join(repr(s) for s in LICENCES_EXPOSEES)})" if filtre_licence else ""
    periode = ("AND (f.periode_fin IS NULL OR CAST(f.periode_fin AS INTEGER) >= CAST(strftime('%Y', 'now') AS INTEGER))"
               if filtre_periode else "")
    indicateurs = ", ".join(repr(i) for i in INDICATEURS_METIER + INDICATEURS_ETAPE if i not in INDICATEURS_NON_MONTRES)
    return f"""
CREATE VIEW metier_lu AS
SELECT l.de AS de, d.libelle AS libelle_de, d.type_noeud AS type_de, d.type_formation AS niveau, l.vers AS metier,
       m.libelle AS libelle_metier, json_extract(m.attributs_json, '$.url_onisep') AS url_onisep,
       l.regle_id AS regle_id, l.source_id AS source_id, l.preuve AS preuve
FROM lien l JOIN noeud d ON d.noeud_id = l.de JOIN noeud m ON m.noeud_id = l.vers
JOIN source s ON s.source_id = l.source_id
WHERE l.nature = 'accessible_avec' AND m.type_noeud = 'metier' {statut} {licence};

CREATE VIEW etape_lue AS
SELECT l.de AS de, d.libelle AS libelle_de, d.type_noeud AS type_de, l.vers AS vers, v.libelle AS libelle_vers,
       v.type_noeud AS type_vers, l.regle_id AS regle_id, l.source_id AS source_id, l.preuve AS preuve
FROM lien l JOIN noeud d ON d.noeud_id = l.de JOIN noeud v ON v.noeud_id = l.vers
JOIN source s ON s.source_id = l.source_id
WHERE l.nature = 'poursuite_possible' {statut} {licence};

CREATE VIEW fait_metier_lu AS
SELECT f.portee AS portee, n.type_noeud AS type_noeud, f.indicateur AS indicateur, f.valeur_texte AS valeur_texte,
       f.source_id AS source_id, s.libelle AS source_libelle, s.licence AS licence, f.millesime AS millesime,
       f.periode_debut AS periode_debut, f.periode_fin AS periode_fin, f.origine AS origine
FROM fait f JOIN noeud n ON n.noeud_id = f.portee JOIN source s ON s.source_id = f.source_id
WHERE f.indicateur IN ({indicateurs}) {licence.replace('l.', 'f.')} {periode};
"""


# ── Contrôles bloquants (contrat Métiers, 7.3) ─────────────────────────────────────────────
def controler(con: sqlite3.Connection, refs: ReferencesMetiers | None = None) -> dict[str, list]:
    from src.collect.graphe_debouches import LICENCES_EXPOSEES
    refs = refs or ReferencesMetiers.charger()
    q = lambda sql, *a: [tuple(r) for r in con.execute(sql, a).fetchall()]  # noqa: E731
    archives = Sources.charger_pages()
    textes: dict[str, str | None] = {}

    def texte(nom: str) -> str | None:
        if nom not in textes:
            try:
                textes[nom] = texte_source(nom, archives)
            except KeyError:
                textes[nom] = None
        return textes[nom]
    mention = dict(q("SELECT noeud_id, valeur FROM identifiant WHERE systeme = 'mention_officielle_norme'"))
    exact = []
    for de, vers, preuve in q("SELECT de, vers, preuve FROM lien WHERE regle_id = 'onisep_formation_min_requise'"):
        m = re.match(r"(FOR\.\d+) « (.*?) » dans .* ; (.*)$", preuve or "")
        if not m:
            exact.append((de, vers, "preuve illisible"))
            continue
        fo, lib, jointure = m.groups()
        if jointure.startswith("alias_mention_metier.csv:"):
            a = refs.alias.get(de)
            if a is None or a["FOR"] != fo:
                exact.append((de, vers, f"alias absent ou autre FOR ({fo})"))
        elif jointure.startswith("correspondance_for_sante.csv:"):
            x = refs.sante.get(de)
            if x is None or x["FOR"] != fo or x["libelle_for"] != lib:
                exact.append((de, vers, f"ligne de santé absente ou autre FOR ({fo})"))
        elif jointure.startswith("correspondance_for_lot4.csv:"):
            x = refs.lot4.get(de)
            if x is None or x["FOR"] != fo or x["libelle_for"] != lib:
                exact.append((de, vers, f"ligne du lot 4 absente ou autre FOR ({fo})"))
        elif jointure.startswith(JOINTURE_LP):
            cite = {f["id"] for f in fiches_brutes().get(vers[4:], {}).get("formations_min_requise") or []}
            if jointure != f"{JOINTURE_LP}{de}" or not q("SELECT 1 FROM identifiant WHERE noeud_id = ? AND systeme = "
                                                         "'onisep_for' AND valeur = ?", de, fo) or fo not in cite:
                exact.append((de, vers, f"licence pro : FOR {fo} absente du noeud ou de la fiche"))
        elif de not in mention or norme_libelle(lib) != libelle_for_attendu(de.split(":")[1], mention[de]):
            exact.append((de, vers, f"« {lib} » n'est pas la mention de {de}"))
    relu = []
    for de, vers, regle, st, rp, rl, preuve, motif in q(
            "SELECT de, vers, regle_id, statut, relu_par, relu_le, preuve, motif FROM lien WHERE nature IN "
            "('accessible_avec', 'poursuite_possible')"):
        if regle == "onisep_formation_min_requise":
            att = statut_lien_mention(refs, de, "alias_mention_metier.csv:" in (preuve or ""), vers)
        else:
            ligne = next((e for e in refs.etapes if f"etapes_relevees.csv:{e['ligne_id']}" == motif), None)
            ajout = next((a for a in refs.ajouts if f"liens_metiers_ajoutes.csv:{a['ligne_id']}" == motif), None)
            att = (statut_ajout(refs, ajout) if ajout else
                   {"statut": ligne["statut"], "relu_par": ligne["relu_par"] or None, "relu_le": ligne["relu_le"] or None}
                   if ligne else {"statut": "ligne absente", "relu_par": None, "relu_le": None})
        if (st, rp, rl) != (att["statut"], att["relu_par"], att["relu_le"]):
            relu.append((de, vers, (st, rp, rl), tuple(att.values())))
    extraits = []
    for de, vers, preuve in q("SELECT de, vers, preuve FROM lien WHERE regle_id IN "
                              f"({', '.join(repr(r) for r in REGLES_ETAPES)})"):
        m = re.match(r"(\S+) : « (.*) »$", preuve or "", re.S)
        if not m or texte(m.group(1)) is None or m.group(2) not in texte(m.group(1)):
            extraits.append((de, vers, (preuve or "")[:80]))
    for fid, origine, val in q("SELECT fait_id, origine, valeur_texte FROM fait WHERE indicateur IN "
                               f"({', '.join(repr(i) for i in INDICATEURS_ETAPE)})"):
        page = (origine or "").split(" ; ")[0]
        if texte(page) is None or (val or "") not in texte(page):
            extraits.append((fid, page, (val or "")[:80]))
    # v0.4 : la table des noms de chaque métier est celle que le brut donne, ni plus ni moins (aucun synonyme à la main).
    attendus = noms_metiers(fiches_brutes(), refs.noms)
    noms = []
    for noeud, attributs in q("SELECT noeud_id, attributs_json FROM noeud WHERE type_noeud = 'metier'"):
        a, att = json.loads(attributs or "{}"), attendus.get(noeud.removeprefix("met:"))
        if att is None or any(a.get(k) != v for k, v in att.items()):
            noms.append((noeud, sorted(set(a.get("noms") or []) ^ set((att or {}).get("noms") or []))[:3]))
    # Couverture, lot 2 : chaque lien d'une fiche de santé vers son diplôme a sa source et sa preuve, et la filière de la
    # fiche est celle de la ligne de correspondance que nomme la preuve.
    sante = []
    for de, vers, src, preuve, filiere in q(
            "SELECT l.de, l.vers, l.source_id, l.preuve, f.filiere FROM lien l LEFT JOIN formation f ON f.id = l.de "
            "WHERE l.regle_id = ?", REGLE_SANTE):
        x = refs.sante.get(vers)
        if not src or not preuve or x is None or x["filiere"] != filiere or f"correspondance_for_sante.csv:{vers}" not in preuve:
            sante.append((de, vers, filiere))
    # Couverture, lot 4 : une fiche vers une option ou un parcours de SA ligne (filière exacte) ; un parcours dit « lu » est
    # un élément du champ `fl` de SA formation (cartographie Parcoursup 2025), et ses mots sont ceux du parcours.
    lot4, fl = [], None
    # Lot L3 : deux graphies Parcoursup d'une même spécialité (« Végétal : » avec et sans espace insécable) sont deux
    # lignes de la table vers un même noeud ; la filière de la fiche doit être celle de l'UNE de ses lignes.
    filieres_noeud: dict[str, set] = defaultdict(set)
    for x in refs.lot4_lignes:
        filieres_noeud[x["noeud"]].add(x["filiere"])
    for de, vers, preuve, filiere, gta in q(
            "SELECT l.de, l.vers, l.preuve, f.filiere, f.identifiant_source FROM lien l LEFT JOIN formation f ON f.id = l.de "
            "WHERE l.regle_id = ?", REGLE_LOT4):
        x = refs.lot4.get(vers)
        lu = re.search(rf"{PARCOURS_LU} : « (.*) »$", preuve or "")
        if lu and fl is None:
            fl = parcours_ouverts()
        if x is None or filiere not in filieres_noeud[vers] or f"correspondance_for_lot4.csv:{vers}" not in (preuve or "") or (
                lu and (lu.group(1) not in elements_fl(fl.get(str(gta), "")).values()
                        or mots_parcours(lu.group(1).removeprefix("BUT - ")) != mots_parcours(x["parcours"]))):
            lot4.append((de, vers, filiere))
    fautes = {
        "T-LOT4-RELEVE": lot4[:5],
        "T-SANTE-RELEVE": sante[:5],
        "T-METIER-NOMS": noms[:5],
        "T-METIER-EXACT": exact[:5],
        "T-METIER-RELU": relu[:5],
        "T-METIER-NATURE": q("""SELECT l.de, l.vers, l.nature FROM lien l JOIN noeud a ON a.noeud_id = l.de
            JOIN noeud b ON b.noeud_id = l.vers WHERE
              (l.nature = 'accessible_avec' AND (a.type_noeud NOT IN ('diplome_national', 'etape') OR b.type_noeud <> 'metier'))
           OR (l.nature = 'rncp_vise' AND (a.type_noeud <> 'diplome_national' OR b.type_noeud <> 'metier'))
           OR (b.type_noeud = 'metier' AND l.nature NOT IN ('accessible_avec', 'rncp_vise'))
           OR (l.nature = 'poursuite_possible' AND (a.type_noeud NOT IN ('diplome_national', 'etape')
                                                    OR b.type_noeud <> 'etape'))
            LIMIT 5"""),
        "T-METIER-INDICATEURS": q(f"""SELECT f.fait_id FROM fait f JOIN noeud n ON n.noeud_id = f.portee
            WHERE n.type_noeud = 'metier' AND f.indicateur NOT IN ({', '.join(repr(i) for i in INDICATEURS_METIER)})
            LIMIT 5"""),
        "T-METIER-STATUT": q(f"""SELECT lu.de, lu.metier, l.statut FROM metier_lu lu JOIN lien l ON l.de = lu.de
            AND l.vers = lu.metier AND l.nature = 'accessible_avec'
            WHERE l.statut NOT IN ({', '.join(repr(s) for s in EXPOSES)}) LIMIT 5""")
        + q(f"""SELECT lu.de, lu.vers, l.statut FROM etape_lue lu JOIN lien l ON l.de = lu.de AND l.vers = lu.vers
            AND l.nature = 'poursuite_possible' WHERE l.statut NOT IN ({', '.join(repr(s) for s in EXPOSES)}) LIMIT 5"""),
        "T-METIER-LICENCE": q(f"""SELECT lu.de, lu.metier, s.licence_statut FROM metier_lu lu JOIN source s
            ON s.source_id = lu.source_id WHERE s.licence_statut NOT IN ({', '.join(repr(s) for s in LICENCES_EXPOSEES)})
            LIMIT 5""")
        + q(f"""SELECT fl.portee, fl.indicateur, s.licence_statut FROM fait_metier_lu fl JOIN source s
            ON s.source_id = fl.source_id WHERE s.licence_statut NOT IN ({', '.join(repr(s) for s in LICENCES_EXPOSEES)})
            LIMIT 5"""),
        "T-ETAPE-EXTRAIT": extraits[:5],
        # Une décision sur un lien nommé qui ne désigne aucun lien construit ne décide rien : refusée.
        # Vague 1 (catalogue neuf) : une décision dont le diplôme n'a plus aucun nœud dans la base, parce que toutes
        # ses formations sont sorties du catalogue demandé, est sans objet, pas fausse ; elle n'est pas comptée.
        # Sans catalogue demandé, rien ne change (la condition sur `sans_objet` est vide).
        "T-METIER-DECIDE": [k for k in sorted(refs.decides) if not q(
            "SELECT 1 FROM lien WHERE de = ? AND vers = ? AND nature = 'accessible_avec'", *k)
            and k not in decisions_sans_objet(con, refs)][:5],
        "T-ETAPE-PERIODE": q("""SELECT portee, indicateur, periode_fin FROM fait_metier_lu WHERE periode_fin IS NOT NULL
            AND CAST(periode_fin AS INTEGER) < CAST(strftime('%Y', 'now') AS INTEGER) LIMIT 5"""),
        # B15 : le CAPES NSI ne part que d'une licence dont la mention porte « informatique », quel que soit son statut.
        "T-ETAPE-NSI": [(de, vers) for de, vers in q(
            "SELECT de, vers FROM lien WHERE vers = ? AND nature = 'poursuite_possible'", ETAPES["concours_nsi"])
            if not (de.startswith("dn:licence:") and licences_informatique({de: ("licence", de.split(":", 2)[2])}))][:5],
    }
    from src.collect import metiers_vm
    from src.collect.sources_officielles import chemin_verifie
    fautes.update(metiers_vm.controler(con, chemin_verifie(SOURCE_FICHES), refs.salaires_relus))
    # L3 (Matteo 15603) : chaque lien licence pro vers métier porte le statut que la règle donne au niveau d'accès de la
    # fiche, relu ici sur la table et le brut, sans passer par statut_lien_mention ; aucun ne reste propose.
    l3 = []
    g = refs.regle_lp
    for de, vers, st, motif in q("SELECT de, vers, statut, motif FROM lien WHERE nature = 'accessible_avec' AND de "
                                 "LIKE 'dn:lp:%'"):
        if g is None or g["statut"] != "valide" or (de, vers) in refs.decides:
            continue
        niveau = ((fiches_brutes().get(vers.removeprefix("met:")) or {}).get("niveau_acces_min") or {}).get("libelle")
        veut = ("rejete" if niveau in g["niveaux_rejetes"] else "valide" if niveau in g["niveaux_valides"]
                else "niveau hors des listes de la règle")
        if st != veut or not (motif or "").startswith(f"regle_licences_pro.csv:{g['regle_id']}"):
            l3.append((de, vers, st, veut, niveau))
    fautes["T-METIER-L3"] = l3[:5]
    fautes["T-VUE-PROJECTION"] = projection_des_vues(con)[:5]
    return {k: v for k, v in fautes.items() if v}


# Natures que `lien_lu` projette (graphe_fil_maths.vue_lien) et statuts exposés : recopiés ici pour que le contrôle ne
# lise pas la définition de la vue qu'il contrôle.
NATURES_LIEN_LU = ("compatible_reglementaire", "mene_a_observe", "mene_a_reglementaire", "alimente")


def projection_des_vues(con: sqlite3.Connection) -> list[tuple]:
    """T-VUE-PROJECTION (B451, 17/11) : tout lien exposé de la table `lien` d'une nature que lit le moteur est projeté par
    sa vue (`lien_lu`, `metier_lu`), sauf si sa source existe et que sa licence n'est pas exposée (exclusion voulue). Un
    lien sans source, ou dont la source manque à la table `source`, est une absence muette : faute."""
    from src.collect.graphe_debouches import LICENCES_EXPOSEES
    q = lambda sql, *a: {tuple(r) for r in con.execute(sql, a).fetchall()}  # noqa: E731
    licences = dict(con.execute("SELECT source_id, licence_statut FROM source").fetchall())
    expose = ", ".join(repr(s) for s in EXPOSES)
    attendus = q(f"""SELECT l.de, l.vers, l.nature, l.source_id FROM lien l JOIN noeud v ON v.noeud_id = l.vers
        WHERE l.statut IN ({expose}) AND (l.nature IN ({', '.join(repr(n) for n in NATURES_LIEN_LU)})
              OR (l.nature = 'releve_de' AND v.type_noeud = 'diplome_national'))""")
    lus = q("SELECT de, vers, nature FROM lien_lu")
    metier_att = q(f"""SELECT l.de, l.vers, 'accessible_avec', l.source_id FROM lien l JOIN noeud v ON v.noeud_id = l.vers
        WHERE l.nature = 'accessible_avec' AND v.type_noeud = 'metier' AND l.statut IN ({expose})""")
    lus |= q("SELECT de, metier, 'accessible_avec' FROM metier_lu")
    fautes = []
    for de, vers, nature, sid in sorted(attendus | metier_att):
        if (de, vers, nature) in lus:
            continue
        if sid in licences and licences[sid] not in LICENCES_EXPOSEES:
            continue                                   # source fermée : exclusion voulue (P8)
        fautes.append((de, vers, nature, sid or "sans source"))
    return fautes


def catalogue_de_la_base(con: sqlite3.Connection) -> dict | None:
    """Catalogue demandé à la construction de cette base (`{"annee", "manifeste_sha256"}`), None sans catalogue."""
    ligne = con.execute("SELECT valeur FROM meta WHERE cle = 'entrees'").fetchone()
    return (json.loads(ligne[0]) if ligne else {}).get("catalogue")


def decisions_sans_objet(con: sqlite3.Connection, refs) -> set:
    """Décisions de métier dont le diplôme n'a plus de nœud dans la base construite sur un catalogue demandé. Ce que
    la fonction vérifie : l'absence du nœud, et rien d'autre. Que cette absence vienne de la sortie de toutes ses
    formations est SUPPOSÉ ; vérifié à la main pour le seul cas du catalogue 2026 (DEJEPS tennis, seule formation
    psup_app:38851, sortie du catalogue, docs/catalogue/RAPPORT-repetition-2026.md). Chaque décision écartée est
    écrite en alarme. Vide sans catalogue.

    Le catalogue se lit dans la base contrôlée (`meta.entrees.catalogue`, écrit par la construction avant ses
    contrôles), pas dans l'environnement de celui qui la relit : le 17/11, la base du train 1 (989775fc3c26, construite
    avec ORIENTIA_CATALOGUE=2026) était refusée par tests/test_metiers.py, lancé sans la variable, et acceptée par sa
    propre passe de contrôle. Même base, même code, deux verdicts."""
    if not catalogue_de_la_base(con):
        return set()
    presents = {r[0] for r in con.execute("SELECT noeud_id FROM noeud WHERE type_noeud = 'diplome_national'")}
    return {k for k in refs.decides if k[0] not in presents}


def alarmes(con: sqlite3.Connection) -> list[str]:
    sans_objet = [f"décision de métier sans objet au catalogue demandé (diplôme absent de la base) : {k[0]} -> {k[1]}"
                  for k in sorted(decisions_sans_objet(con, ReferencesMetiers.charger()))]
    return sans_objet + [f"liens métiers à relire (propose) : {n} par la règle {regle}" for regle, n in con.execute(
        "SELECT regle_id, count(*) FROM lien WHERE nature IN ('accessible_avec', 'poursuite_possible') "
        "AND statut = 'propose' GROUP BY 1 ORDER BY 1")]


# ── Sabotages (ORIENTIA_SABOTAGE_SOCLE=metier_*, etape_*) ──────────────────────────────────
def _saboter_vm(con: sqlite3.Connection, nom: str) -> None:
    """Leviers de la vague métiers : chacun casse une garantie de `metiers_vm.controler` dans la base construite."""
    from src.collect import metiers_vm as vm
    un = lambda sql, *a: con.execute(sql, a).fetchone()  # noqa: E731
    sal = vm.IND_SALAIRE
    if nom == "metier_salaire_chiffre_altere":
        fid, txt = un("SELECT fait_id, valeur_texte FROM fait WHERE indicateur = ? AND valeur_texte GLOB '*[0-9]*' "
                      "ORDER BY fait_id", sal)
        i = re.search(r"\d", txt).start()
        con.execute("UPDATE fait SET valeur_texte = ? WHERE fait_id = ?",
                    (txt[:i] + str((int(txt[i]) + 1) % 10) + txt[i + 1:], fid))
    elif nom == "metier_salaire_autre_fiche":
        (a, ta), (b, tb) = con.execute("SELECT fait_id, valeur_texte FROM fait WHERE indicateur = ? ORDER BY fait_id "
                                       "LIMIT 2", (sal,)).fetchall()
        con.execute("UPDATE fait SET valeur_texte = ? WHERE fait_id = ?", (tb, a))
    elif nom == "metier_salaire_coupe":
        fid, txt = un("SELECT fait_id, valeur_texte FROM fait WHERE indicateur = ? AND valeur_texte LIKE '%, %' "
                      "ORDER BY fait_id", sal)
        con.execute("UPDATE fait SET valeur_texte = ? WHERE fait_id = ?", (txt.split(", ")[0], fid))
    elif nom == "metier_salaire_perdu":
        con.execute("DELETE FROM fait WHERE fait_id = (SELECT min(fait_id) FROM fait WHERE indicateur = ?)", (sal,))
    elif nom == "metier_salaire_numerique":
        con.execute("UPDATE fait SET valeur_num = 1890 WHERE fait_id = (SELECT min(fait_id) FROM fait "
                    "WHERE indicateur = ?)", (sal,))
    elif nom == "metier_salaire_exclu":
        relus = ReferencesMetiers.charger().salaires_relus
        met = sorted(m for m, x in relus.items() if x["verdict"] == "exclu")[0]
        modele = un("SELECT * FROM fait WHERE indicateur = ? ORDER BY fait_id", sal)
        cols = [d[0] for d in con.execute("SELECT * FROM fait LIMIT 0").description]
        ligne = dict(zip(cols, modele), portee=f"met:{met}", fait_id=f"met:{met}|{sal}|sabotage")
        con.execute(f"INSERT INTO fait ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
                    [ligne[c] for c in cols])
    elif nom == "metier_salaire_suspect_non_relu":
        # Un second montant pour le même statut, ajouté à un texte que personne n'a relu.
        relus = ReferencesMetiers.charger().salaires_relus
        fid, txt = next((f, t) for f, p, t in con.execute(
            "SELECT fait_id, portee, valeur_texte FROM fait WHERE indicateur = ? AND valeur_texte GLOB '*[0-9]*' "
            "ORDER BY fait_id", (sal,)) if p[4:] not in relus and "\n" not in t)
        con.execute("UPDATE fait SET valeur_texte = ? WHERE fait_id = ?",
                    (txt + "\n" + re.sub(r"\d", "7", txt, count=1), fid))
    elif nom == "metier_marche_altere":
        fid, txt = un("SELECT fait_id, valeur_texte FROM fait WHERE indicateur = ? AND valeur_texte LIKE '%' || "
                      "char(10) || '%' ORDER BY fait_id", vm.IND_MARCHE)
        con.execute("UPDATE fait SET valeur_texte = ? WHERE fait_id = ?", (txt.rsplit("\n", 1)[0], fid))
    elif nom == "metier_citee_inventee":
        fid, txt = un("SELECT fait_id, valeur_texte FROM fait WHERE indicateur = ? ORDER BY fait_id", vm.IND_NON_RELIEES)
        con.execute("UPDATE fait SET valeur_texte = ? WHERE fait_id = ?",
                    (json.dumps([*json.loads(txt), {"for": "FOR.0", "libelle": "formation inventée"}],
                                ensure_ascii=False), fid))
    elif nom == "metier_citee_rejetee":
        # La FOR d'un lien que Matteo a rejeté, réexposée dans la liste des formations non reliées du métier.
        de, met, fo = un("SELECT l.de, l.vers, i.valeur FROM lien l JOIN identifiant i ON i.noeud_id = l.de "
                         "AND i.systeme = 'onisep_for' WHERE l.nature = 'accessible_avec' AND l.statut = 'rejete' "
                         "ORDER BY l.de, l.vers")
        lib = un("SELECT libelle FROM noeud WHERE noeud_id = ?", de)[0]
        ancien = un("SELECT fait_id, valeur_texte FROM fait WHERE portee = ? AND indicateur = ?", met, vm.IND_NON_RELIEES)
        nouveau = json.dumps([*(json.loads(ancien[1]) if ancien else []), {"for": fo, "libelle": lib}],
                             ensure_ascii=False)
        if ancien:
            con.execute("UPDATE fait SET valeur_texte = ? WHERE fait_id = ?", (nouveau, ancien[0]))
        else:
            modele = un("SELECT * FROM fait WHERE indicateur = ? ORDER BY fait_id", vm.IND_NON_RELIEES)
            cols = [d[0] for d in con.execute("SELECT * FROM fait LIMIT 0").description]
            ligne = dict(zip(cols, modele), portee=met, valeur_texte=nouveau,
                         fait_id=f"{met}|{vm.IND_NON_RELIEES}|sabotage")
            con.execute(f"INSERT INTO fait ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
                        [ligne[c] for c in cols])
    elif nom == "metier_vue_source_nulle":
        # Le défaut du 17/11 (B451) : des liens releve_de vers un diplôme sans source ; lien_lu les écarte sans erreur.
        con.execute("UPDATE lien SET source_id = NULL WHERE rowid IN (SELECT l.rowid FROM lien l JOIN noeud v ON "
                    "v.noeud_id = l.vers WHERE l.nature = 'releve_de' AND v.type_noeud = 'diplome_national' "
                    "ORDER BY l.de, l.vers LIMIT 3)")
    elif nom == "metier_lp_regle_inversee":
        # Un lien que la règle rejette (métier sous bac+2) passé valide, relecteur et motif gardés.
        con.execute("UPDATE lien SET statut = 'valide' WHERE rowid = (SELECT min(rowid) FROM lien WHERE de LIKE "
                    "'dn:lp:%' AND nature = 'accessible_avec' AND statut = 'rejete')")
    elif nom == "metier_lp_propose_reste":
        con.execute("UPDATE lien SET statut = 'propose', relu_par = NULL, relu_le = NULL, motif = NULL WHERE rowid = "
                    "(SELECT min(rowid) FROM lien WHERE de LIKE 'dn:lp:%' AND nature = 'accessible_avec')")
    elif nom == "metier_lp_autre_for":
        # L3 : un lien licence pro vers métier dont la preuve cite la FOR d'une autre licence pro (jointure fausse).
        de, vers, preuve = un("SELECT de, vers, preuve FROM lien WHERE preuve LIKE ? ORDER BY de, vers",
                              f"%{JOINTURE_LP}%")
        autre = un("SELECT valeur FROM identifiant WHERE systeme = 'onisep_for' AND noeud_id LIKE 'dn:lp:%' AND "
                   "noeud_id <> ? ORDER BY noeud_id", de)[0]
        con.execute("UPDATE lien SET preuve = ? WHERE de = ? AND vers = ? AND nature = 'accessible_avec'",
                    (re.sub(r"^FOR\.\d+", autre, preuve), de, vers))
    else:
        raise ValueError(f"sabotage vague métiers inconnu : {nom}")


def saboter(con: sqlite3.Connection, nom: str) -> None:
    un = lambda sql, *a: con.execute(sql, a).fetchone()  # noqa: E731
    if nom == "metier_brut_altere":
        return   # agit au chargement des pages (Sources.charger_pages) : la construction s'arrête avant d'arriver ici
    if nom == "metier_par_ressemblance":
        # Une mention reliée à un métier par une FOR dont le libellé n'est pas le sien, preuve « jointure exacte ».
        de = id_mention("licence", "Gestion")
        met = un("SELECT noeud_id FROM noeud WHERE type_noeud = 'metier' ORDER BY noeud_id")[0]
        con.execute("INSERT INTO lien (de, vers, nature, statut, regle_id, regle_version, source_id, preuve) VALUES "
                    "(?, ?, 'accessible_avec', 'propose', 'onisep_formation_min_requise', 'sabotage', ?, ?)",
                    (de, met, SOURCE_FICHES, "FOR.11137 « licence mention mathématiques » dans les formations minimales "
                     "requises de X ; jointure exacte"))
    elif nom == "metier_sans_relecture":
        # Depuis 11546 les mentions sont relues : le sabotage rend lisible un lien que Matteo a retiré, ou, à défaut, un
        # lien encore à relire.
        con.execute("UPDATE lien SET statut = 'valide', relu_par = 'Matteo', relu_le = '2026-10-05' WHERE rowid = "
                    "(SELECT min(rowid) FROM lien WHERE regle_id = 'onisep_formation_min_requise' AND statut <> 'valide')")
    elif nom == "metier_sens_observe":
        met = un("SELECT noeud_id FROM noeud WHERE type_noeud = 'metier' ORDER BY noeud_id")[0]
        de = un("SELECT id FROM formation WHERE type = 'master' ORDER BY id")[0]
        con.execute("INSERT INTO lien (de, vers, nature, statut, regle_id, regle_version) VALUES "
                    "(?, ?, 'mene_a_observe', 'exact_code', 'onisep_formation_min_requise', 'sabotage')", (de, met))
    elif nom == "metier_salaire":
        met = un("SELECT noeud_id FROM noeud WHERE type_noeud = 'metier' ORDER BY noeud_id")[0]
        con.execute("INSERT INTO fait (fait_id, portee, indicateur, famille, valeur_num, unite, millesime, source_id, "
                    "origine, statistique, courant) VALUES (?, ?, 'salaire_median_net', 'insertion', 2100, "
                    "'eur_net_mensuel', '2024', 'insersup', 'sabotage', 'mediane', 1)", (f"{met}|salaire|sabotage", met))
    elif nom.startswith(("metier_salaire_", "metier_marche_", "metier_citee_", "metier_lp_", "metier_vue_")):
        _saboter_vm(con, nom)
    elif nom == "metier_source_fermee":
        # La source des fiches passe « non établie », un lien relu reste lisible, et la vue ne filtre plus la licence.
        con.execute("UPDATE source SET licence_statut = 'non_etablie', licence_etablie = 0 WHERE source_id = ?",
                    (SOURCE_FICHES,))
        con.executescript("DROP VIEW metier_lu; DROP VIEW etape_lue; DROP VIEW fait_metier_lu;"
                          + vues(filtre_licence=False))
        _un_lien_lisible(con)
    elif nom == "metier_statut_expose":
        con.executescript("DROP VIEW metier_lu; DROP VIEW etape_lue; DROP VIEW fait_metier_lu;"
                          + vues(filtre_statut=False))
    elif nom == "metier_decision_orpheline":
        # Le lien qu'une décision de Matteo désigne disparaît : la décision ne décide plus rien.
        de, vers = sorted(ReferencesMetiers.charger().decides)[0]
        con.execute("DELETE FROM lien WHERE de = ? AND vers = ? AND nature IN ('accessible_avec', 'rncp_vise')", (de, vers))
    elif nom == "metier_sante_autre_diplome":
        # Couverture, lot 2 : une fiche de santé pointe le diplôme d'une autre filière (la preuve, elle, ne change pas).
        de, vers = un("SELECT de, vers FROM lien WHERE regle_id = ? ORDER BY de", REGLE_SANTE)
        autre = un("SELECT DISTINCT vers FROM lien WHERE regle_id = ? AND vers <> ? ORDER BY vers", REGLE_SANTE, vers)[0]
        con.execute("UPDATE lien SET vers = ? WHERE de = ? AND vers = ? AND regle_id = ?", (autre, de, vers, REGLE_SANTE))
    elif nom == "metier_lot4_autre_option":
        # Lot 4 : une fiche CIEL option A reliée au noeud de l'option B (la preuve, elle, ne change pas).
        de, vers = un("SELECT de, vers FROM lien WHERE regle_id = ? AND vers LIKE '%OPTION A INFORMATIQUE%' ORDER BY de",
                      REGLE_LOT4)
        con.execute("UPDATE lien SET vers = replace(vers, 'OPTION A INFORMATIQUE', 'OPTION B ELECTRONIQUE') WHERE de = ? "
                    "AND vers = ? AND regle_id = ?", (de, vers, REGLE_LOT4))
    elif nom == "metier_lot4_parcours_non_ouvert":
        # Lot 4 : psup:3053 (IUT de La Rochelle, parcours A et C lus) relié au parcours B, preuve « lu » inventée, lien
        # relu (lisible par l'outil ; le contrôle ne lit pas le statut).
        b = "dn:but:INFORMATIQUE PARCOURS DEPLOIEMENT D APPLICATIONS COMMUNICANTES ET SECURISEES"
        con.execute("INSERT INTO lien (de, vers, nature, statut, regle_id, regle_version, relu_par, relu_le, source_id, "
                    "preuve) VALUES ('psup:3053', ?, 'releve_de', 'valide', ?, 'sabotage', 'Matteo', '2026-10-08', "
                    "'parcoursup_2025', ?)",
                    (b, REGLE_LOT4, f"filière Parcoursup « Informatique » ; correspondance_for_lot4.csv:{b} ; {PARCOURS_LU} : "
                     "« BUT - Déploiement d'applications communicantes et sécurisées »"))
    elif nom == "metier_cs_relie_au_bts":
        # B16 : une fiche CS services numériques aux organisations reliée au noeud du BTS SIO option B (la preuve, elle,
        # ne change pas) : le CS n'est pas un BTS.
        de, vers = un("SELECT de, vers FROM lien WHERE regle_id = ? AND vers = ? ORDER BY de", REGLE_LOT4,
                      "dn:cs:SERVICES NUMERIQUES AUX ORGANISATIONS")
        sio = un("SELECT noeud_id FROM noeud WHERE noeud_id LIKE 'dn:bts:SERVICES INFORMATIQUES%OPTION B%'")[0]
        con.execute("UPDATE lien SET vers = ? WHERE de = ? AND vers = ? AND regle_id = ?", (sio, de, vers, REGLE_LOT4))
    elif nom == "metier_nom_invente":
        # Un nom écrit à la main, sans la source ni une ligne de noms_metiers_relus.csv (depuis 11562, « professeur de
        # mathématiques » est relu : le sabotage prend un nom que personne n'a relu).
        noeud = "met:MET.85"
        a = json.loads(un("SELECT attributs_json FROM noeud WHERE noeud_id = ?", noeud)[0])
        a["noms"] = sorted({*a["noms"], "PROFESSEUR DE PHYSIQUE CHIMIE"})
        con.execute("UPDATE noeud SET attributs_json = ? WHERE noeud_id = ?", (json.dumps(a, ensure_ascii=False), noeud))
    elif nom == "etape_extrait_paraphrase":
        con.execute("UPDATE lien SET preuve = replace(preuve, 'accessible à bac+3', 'accessible dès le bac') "
                    "WHERE regle_id = 'capes_externe_bac3_2026'")
    elif nom == "etape_nsi_hors_informatique":
        # B15 : la licence Mathématiques reliée au CAPES NSI par une copie relue du lien de la licence Informatique (même
        # source et même preuve, pour que la vue etape_lue la rende ; le contrôle, lui, ne lit pas le statut).
        con.execute("INSERT INTO lien (de, vers, nature, statut, regle_id, regle_version, relu_par, relu_le, preuve, "
                    "motif, source_id) SELECT ?, vers, nature, 'valide', regle_id, 'sabotage', 'Matteo', '2026-10-08', "
                    "preuve, motif, source_id FROM lien WHERE de = ? AND vers = ? AND nature = 'poursuite_possible'",
                    (id_mention("licence", "Mathématiques"), id_mention("licence", "Informatique"), ETAPES["concours_nsi"]))
    elif nom == "etape_transition_echue":
        con.execute("INSERT INTO fait (fait_id, portee, indicateur, famille, valeur_texte, unite, millesime, source_id, "
                    "origine, statistique, periode_debut, periode_fin, courant) VALUES (?, ?, 'etape_transition', "
                    "'contexte', 'transition échue', 'texte', '2020', 'devenirenseignant_2026', 'sabotage', 'texte', "
                    "'2019', '2020', 1)", (f"{ETAPES['concours']}|etape_transition|sabotage", ETAPES["concours"]))
        con.executescript("DROP VIEW metier_lu; DROP VIEW etape_lue; DROP VIEW fait_metier_lu;"
                          + vues(filtre_periode=False))
    else:
        raise ValueError(f"sabotage {nom!r} inconnu")


def _un_lien_lisible(con: sqlite3.Connection) -> None:
    """Pour un sabotage de licence : si aucun lien n'est lisible, en rendre un lisible (dans la base seulement), sinon la
    vue est vide et le contrôle ne peut rien voir (il passerait vert sans rien prouver)."""
    if con.execute("SELECT 1 FROM metier_lu LIMIT 1").fetchone():
        return
    con.execute("UPDATE lien SET statut = 'exact_code' WHERE rowid = (SELECT min(rowid) FROM lien "
                "WHERE regle_id = 'onisep_formation_min_requise')")
