"""Lot prépas (ordre 2026-10-09-1335, décisions de Matteo 11993 et 11998) : données de la chaîne d'une prépa et
conditions d'accès des certificats de spécialisation (B36), extraites des sources brutes par script.

Règle du dépôt : une liste d'identifiants ou de noms s'extrait de sa source, jamais à la main. Chaque fait porte sa
source, son millésime et la phrase qui l'établit, recopiée de la source.

    python -m src.collect.prepas src/v2 [--base <base.sqlite>] [--pages-psup <dossier>]

`--base` : la base dont on lit les ids et UAI des fiches (par défaut `data/processed/base_etape_c.sqlite`) ; au lot A,
la base servie, pour que les fiches de la chaîne soient celles que la prod sert.

Entrées :
- `data/procedures/copies/legi-cpge-organisation-1995.txt` (arrêté du 10/02/1995 consolidé, copie du corpus) ;
- `data/procedures/copies/esr-cpge-46496.txt` (page CPGE du ministère, copie du corpus) ;
- `data/raw/prepas/mesr_cpge_effectifs_2025-26.csv` (MESR-SIES, Licence Ouverte Etalab 2.0) ;
- `data/raw/prepas/scei2026/{mp,mpi,psi,pc,pt,tsi,bcpst,tb,tpc}.html` (SCEI, statistiques 2026, relevées le 21/11/2026 ;
  lot A après prépa, arbitrage 1 de Jarvis du 21/11 : un seul millésime pour les 9 2e années ; décision de Matteo 11998 :
  utilisées en citant la source, isolées dans leur propre fichier, retirées d'un seul geste si SCEI refuse) ;
- `data/raw/pages_publiques/psup/<n>.html` (fiches publiques Parcoursup relevées le 25/09, bloc « Poursuite d'études »
  des CUPGE) ;
- `data/raw/prepas/*.pdf` (arrêtés de création des deux CS et décret de renommage, B36) ;
- la base C, lue seule (identifiants et UAI des fiches).

Sorties, posées À PLAT dans `src/v2` (décision D12 de Jarvis, 09/10) : `src_v2_sha` ne hache que les fichiers .py et
.json posés directement dans `src/v2` (`sha_src_v2`, `glob("*")`, lu le 09/10) ; un sous-dossier échapperait à
l'empreinte. `prepas_chaine.json` (tout sauf SCEI), `prepas_scei_2026.json` (SCEI seul : le retirer retire SCEI,
K-outil-4), `cs_acces.json` (B36).
"""
from __future__ import annotations

import csv
import hashlib
import html
import json
import re
import sqlite3
import subprocess
import sys
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
COPIES = RACINE / "data/procedures/copies"
BRUT = RACINE / "data/raw/prepas"
PAGES_PSUP = RACINE / "data/raw/pages_publiques/psup"
BASE = RACINE / "data/processed/base_etape_c.sqlite"

# Lot prépas (09/10) : MPSI, MP2I ; lot A après prépa (ordre 2026-11-21-1235, périmètre A de Matteo 15853) : les six
# autres voies scientifiques de 1re année. Leur liste et celle des 2e années sont recoupées à la construction contre la
# page du ministère (l. 50 et 51 : « 8 voies en première année », « 9 voies en seconde année »), voir `voies_arrete`.
VOIES_LOT = ("MPSI", "MP2I", "PCSI", "PTSI", "TSI", "TPC", "BCPST", "TB")
FILIERES_2E = ("MP", "MPI", "PSI", "PC", "PT", "TSI", "TPC", "BCPST", "TB")
# Lot A, morceau 2 : les voies de commerce dont la 2e année se lit au MESR (filière « économique »). La spécialité MESR
# de 2e année d'une voie se reconnaît par une règle sur son libellé (mesure du 21/11, mesr_cpge_effectifs_2025-26.csv :
# « CL. PREPAR. ECON.&COMMERC.GENER. », « CL. PREPAR. ECON.&COMMERC.TECHN. »).
VOIES_COMMERCE = {"ECG": "ECON.&COMMERC.GENER", "ECT": "ECON.&COMMERC.TECHN"}
MILLESIME_SCEI = "2026"

SOURCES = {
    "arrete_1995": {"id": "legi-cpge-organisation-1995", "organisme": "Légifrance",
                    "libelle": "Arrêté du 10 février 1995 fixant l'organisation générale des études et les horaires des "
                               "classes préparatoires scientifiques aux grandes écoles (version consolidée)",
                    "url": "https://www.legifrance.gouv.fr/loda/id/JORFTEXT000000734373", "releve": "2026-09-27",
                    "licence": "texte officiel"},
    "esr_cpge": {"id": "esr-cpge-46496", "organisme": "Ministère de l'Enseignement supérieur",
                 "libelle": "Classes préparatoires aux grandes écoles (CPGE)",
                 "url": "https://www.enseignementsup-recherche.gouv.fr/fr/classes-preparatoires-aux-grandes-ecoles-"
                        "cpge-46496", "releve": "2026-09-27", "licence": "Licence Ouverte Etalab 2.0"},
    "mesr_cpge": {"id": "mesr_effectifs_cpge_2025_26", "organisme": "MESR-SIES",
                  "libelle": "Effectifs d'étudiants inscrits en classes préparatoires aux grandes écoles, année "
                             "2025-2026",
                  "url": "https://data.enseignementsup-recherche.gouv.fr/explore/dataset/fr-esr-effectifs-d-etudiants-"
                         "inscrits-en-classes-preparatoires-aux-grandes-ecole/",
                  "releve": "2026-10-08", "licence": "Licence Ouverte Etalab 2.0"},
    "scei_2026": {"id": "scei_statistiques_2026", "organisme": "SCEI",
                  "libelle": "SCEI, statistiques 2026 (pages par 2e année, relevées le 21/11/2026 ; date de réalisation non lue)",
                  "millesime": "2026",
                  "url": "https://www.scei-concours.fr/statistiques.html", "releve": "2026-11-21",
                  "licence": "non établie ; utilisée en citant la source (décision de Matteo 11998), autorisation "
                             "obtenue selon Matteo (15772), écrit non lu (B550)"},
    "psup_fiche": {"id": "page_publique_parcoursup", "organisme": "Parcoursup",
                   "libelle": "Fiche publique Parcoursup, bloc « Poursuite d'études » rédigé par l'établissement",
                   "url": "https://dossierappel.parcoursup.fr/", "releve": "2026-09-25", "licence": "ouverte"},
}

SITES_CONCOURS = {   # liens officiels seulement (décision 11998 : on ne copie pas leur contenu)
    "Banque ECOLE POLYTECHNIQUE - interENS": "https://www.polytechnique.edu/",
    "Banque CENTRALE-SUPELEC": "https://www.concours-centrale-supelec.fr/",
    "Concours Commun MINES-PONTS": "https://concoursminesponts.fr/",
    "Concours Mines - Télécom": "https://www.concours-mines-telecom.fr/",
    "Concours Commun INP": "https://www.concours-commun-inp.fr/",
    "Banque épreuves CCINP": "https://www.concours-commun-inp.fr/",
}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _phrase(texte: str, debut: str, fin: str = ".") -> str:
    """La phrase de la source qui commence par `debut`, jusqu'à `fin` inclus, espaces normalisés. Une phrase absente
    arrête la construction : rien n'est servi qui ne soit dans la source."""
    i = texte.find(debut)
    if i < 0:
        raise ValueError(f"phrase absente de la source : {debut[:60]!r}")
    j = texte.find(fin, i + len(debut))
    return re.sub(r"\s+", " ", texte[i:j + len(fin)]).strip()


def _exacte(texte: str, morceau: str) -> str:
    """Un morceau cité tel quel : il doit figurer mot pour mot dans la source (espaces normalisés), sinon la construction
    s'arrête. Sert aux coupes marquées « […] » d'une citation."""
    if morceau not in re.sub(r"\s+", " ", texte):
        raise ValueError(f"morceau absent de la source : {morceau[:60]!r}")
    return morceau


# ── Arrêté de 1995 : voie -> 2e année ──────────────────────────────────────────────────────
def voies_arrete(copie: Path, esr: Path) -> dict:
    """Voie de 1re année -> 2e année, lue dans la copie de l'arrêté, jamais tapée (lot prépas, puis lot A) :
    - article 2 : chaque phrase « La classe de [...] (VOIE) conduit en seconde année [...] ; » donne ses 2e années,
      lues dans les sigles entre parenthèses (MPSI, MP2I, PCSI, PTSI) ;
    - TSI et TPC (art. 10 et 11) et BCPST (art. 12) : l'arrêté nomme les « classes de première et seconde années » de la
      voie, la 2e année porte son nom ;
    - TB : l'arrêté ne nomme pas sa seconde année (art. 15) ; la page du ministère la nomme (« 9 voies en seconde
      année », l. 51), citée avec sa source.
    Témoins : les 2e années lues pour chaque voie, puis les listes « 8 voies en première année » et « 9 voies en seconde
    année » de la page du ministère, qui doivent être exactement les voies et les 2e années construites ici. Options
    (art. 4, 4-1, 5) et classes étoilées (art. 9)."""
    t = copie.read_text(encoding="utf-8")
    m_esr = esr.read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r"La classe de [^;\n]*?\((MPSI|MP2I|PCSI|PTSI)\) conduit en seconde année([^;\n]*)[;.]", t):
        voie, reste = m.group(1), m.group(2)
        deuxiemes = list(dict.fromkeys(re.findall(r"\((MP|MPI|PSI|PC|PT)\)", reste)))
        conditions = re.findall(r"articles? ([\d\-et ]+?) ci-dessous", reste)
        out[voie] = {"deuxiemes_annees": deuxiemes, "phrase": re.sub(r"\s+", " ", m.group(0)).strip(),
                     "article": "2", "conditions_articles": [c.strip() for c in conditions]}
    # même nom en 2e année : la phrase qui nomme la voie, et celle qui nomme ses « première et seconde années »
    art10 = _phrase(t, "Les classes de technologie et sciences industrielles (TSI) et de technologie, physique et "
                       "chimie (TPC) sont destinées")
    art11 = _phrase(t, "Les horaires hebdomadaires des classes de première et seconde années mentionnées à l'article 10")
    art12 = _phrase(t, "L'horaire hebdomadaire des classes de première et seconde années de biologie, chimie, physique et "
                       "sciences de la terre (BCPST)")
    art15 = _phrase(t, "Les classes de technologie et biologie (TB) sont destinées")
    seconde = _phrase(m_esr, "9 voies en seconde année :", "\n").rstrip(",")   # la ligne entière, virgule finale ôtée
    # Constat R4 C4 du 21/11 : la phrase citée en tête doit PORTER la 2e année. TSI, TPC : l'article 11 (« classes de
    # première et seconde années mentionnées à l'article 10 »), l'article 10 en contexte (qui elles accueillent) ;
    # BCPST : l'article 12 ; TB : la page du ministère, l'article 15 en contexte (l'article 16 qui nommait ses deux
    # années est abrogé depuis le 02/09/2004, constat R1 m2).
    for voie, phrase, source, article, complement in (
            ("TSI", art11, "arrete_1995", "11", {"phrase": art10, "source": "arrete_1995", "article": "10"}),
            ("TPC", art11, "arrete_1995", "11", {"phrase": art10, "source": "arrete_1995", "article": "10"}),
            ("BCPST", art12, "arrete_1995", "12", None),
            ("TB", seconde, "esr_cpge", None, {"phrase": art15, "source": "arrete_1995", "article": "15"})):
        out[voie] = {"deuxiemes_annees": [voie], "phrase": phrase, "source": source, "article": article,
                     "conditions_articles": []}
        if complement:
            out[voie]["complement"] = complement
    attendu = {"MPSI": {"MP", "PSI", "MPI"}, "MP2I": {"MP", "MPI", "PSI"},   # témoin : relu dans la copie, l. 55 et 57
               "PCSI": {"PC", "PSI"}, "PTSI": {"PT", "PSI"},                 # l. 59 et 61 (relu le 21/11)
               "TSI": {"TSI"}, "TPC": {"TPC"}, "BCPST": {"BCPST"}, "TB": {"TB"}}
    if {v: set(x["deuxiemes_annees"]) for v, x in out.items()} != attendu:
        raise ValueError(f"2e années lues {out}, attendu {attendu}")
    premiere = _phrase(m_esr, "8 voies en première année :", "\n")
    sigles = lambda p: set(re.findall(r"\b[A-Z][A-Z0-9]{1,4}\b", p.split(":", 1)[1]))  # noqa: E731
    if sigles(premiere) != set(VOIES_LOT) or set(out) != set(VOIES_LOT):
        raise ValueError(f"voies lues {sorted(out)}, ministère {sorted(sigles(premiere))}, attendu {VOIES_LOT}")
    if sigles(seconde) != set(FILIERES_2E) or {d for x in out.values() for d in x["deuxiemes_annees"]} != set(FILIERES_2E):
        raise ValueError(f"2e années du ministère {sorted(sigles(seconde))}, attendu {FILIERES_2E}")
    # Constat R4 C4 : « Elle détermine » sans son sujet ; la phrase de l'affectation qui le porte est citée avant.
    out["MP2I"]["option"] = (_phrase(t, "L'affectation des étudiants, dont on a préalablement recueilli les vœux, soit en "
                                        "option sciences informatiques") + " "
                             + _phrase(t, "Elle détermine l'accès des étudiants en classe de seconde année"))
    out["MPSI"]["option"] = _phrase(t, "En deuxième période, les classes de première année de mathématique, physique "
                                       "et sciences de l'ingénieur (MPSI)")
    out["PTSI"]["option"] = out["MPSI"]["option"]   # article 4 : la même phrase nomme MPSI et PTSI
    out["PCSI"]["option"] = (_phrase(t, "L'affectation des élèves, dont on a préalablement recueilli les voeux, soit en "
                                        "option Physique et chimie") + " "
                             + _phrase(t, "Elle détermine l'accès des étudiants respectivement en classe de seconde année"))
    etoile = _phrase(t, "L'organisation des études et les horaires hebdomadaires fixés aux titres Ier et VII du présent "
                        "arrêté sont applicables aux classes mentionnées à l'article 7, affectées d'une étoile")
    # Lot A, retouche après le banc (Q07, B618) : quelles 2e années la phrase de l'article 2 soumet à des conditions
    # (celles nommées après « dans les conditions fixées aux articles ... ci-dessous »), et lesquelles la phrase d'option
    # citée couvre. MPSI : PSI et MPI conditionnées, l'article 4 ne nomme que la PSI (relu le 21/11).
    for x in out.values():
        if x["article"] == "2":
            apres = x["phrase"].split("ci-dessous", 1)[1] if "ci-dessous" in x["phrase"] else ""
            x["conditionnees"] = list(dict.fromkeys(re.findall(r"\((MP|MPI|PSI|PC|PT)\)", apres)))
            x["option_couvre"] = [d for d in x["deuxiemes_annees"] if f"({d})" in x.get("option", "")]
    admission = _phrase(t, "A l'issue de la première année d'études, les étudiants sont admis en seconde année")
    return {"voies": out, "etoile": {"phrase": etoile, "article": "9"}, "admission": {"phrase": admission, "article": "18"}}


# ── Page du ministère : 3e année, banques, poursuite à l'université ───────────────────────
def faits_ministere(copie: Path) -> dict:
    t = copie.read_text(encoding="utf-8")
    return {
        "troisieme_annee": _phrase(t, "Le cursus de deux ans, ou trois en cas de redoublement de la seconde année"),
        "banques_filiere": _phrase(t, "Les concours de la filière scientifique s’organisent en 8 grands concours "
                                      "communs ou banques d’épreuves"),
        "prepare_aux": _phrase(t, "La filière scientifique prépare aux concours"),
        # lot A, morceau 2 : le seul texte officiel lu qui relie les voies de commerce aux banques BCE et Ecricome (l. 19)
        # avec la phrase qui suit (constat R3 C4) : sans elle, une ECG lit que sa voie prépare aussi les concours D1, D2
        # retouche après le banc (Q05) : les deux morceaux de la l. 19 qui portent sur l'ECG et l'ECT, cités tels quels
        # avec une coupe marquée ; un morceau absent de la source arrête la construction
        "commerce_ecoles": _exacte(t, "La filière économique et commerciale prépare aux concours des écoles supérieures "
                                      "de commerce et de management (groupes BCE et Ecricome)"),
        "commerce_voies": _exacte(t, "une voie générale (ECG), qui offre quatre parcours possibles, et une voie "
                                     "technologique (ECT)"),
        "commerce_prepare_aux": (_phrase(t, "La filière économique et commerciale prépare aux concours des écoles "
                                            "supérieures de commerce et de management (groupes BCE et Ecricome)") + " "
                                 + _phrase(t, "Outre les voies D1 et D2 qui conduisent aux ENS")),
    }


# ── MESR : 2e années (étoilées ou non) dans le lycée de chaque fiche ──────────────────────
def voie_de_fiche(filiere: str | None) -> str | None:
    """La voie d'une fiche de CPGE de la chaîne, lue dans sa filière Parcoursup : une voie scientifique telle quelle,
    « ECG - ... » et « ECT - ... » ramenées à ECG et ECT (lot A, morceau 2)."""
    fil = filiere or ""
    if fil in VOIES_LOT:
        return fil
    return next((v for v in VOIES_COMMERCE if fil.startswith(f"{v} - ")), None)


def lycees_mesr(csv_path: Path, base: Path, voies: dict) -> dict:
    """La 2e année de la voie, étoilée ou non, dans le lycée de chaque fiche (MESR 2025-2026, jointure par UAI).
    `sur_place` ne garde que les 2e années de la voie de la fiche (une MPSI ne reçoit jamais la PC ou la BCPST de son
    lycée). Une fiche dont l'UAI n'est pas dans le fichier du MESR n'a pas d'entrée : rien n'est dit sur place ; un lycée
    du fichier sans 2e année de la voie a `sur_place` vide (« aucune de ces 2e années »)."""
    par_uai: dict[str, set] = defaultdict(set)
    annee, uai_mesr = set(), set()
    for x in csv.DictReader(open(csv_path, encoding="utf-8-sig"), delimiter=";"):
        annee.add(x["annee_scolaire"])
        uai_mesr.add(x["uai"])
        if x["degre_d_etudes"] != "2":
            continue
        if x["filiere"] == "scientifique":
            classe = x["specialite"].split(" (")[0].strip().replace(" *", "*")
            if classe.rstrip("*") in FILIERES_2E:
                par_uai[x["uai"]].add(classe)
        elif x["filiere"] == "économique":
            for voie, motif in VOIES_COMMERCE.items():
                if motif in x["specialite"]:
                    par_uai[x["uai"]].add(voie)
    if annee != {"2025-2026"}:
        raise ValueError(f"millésime MESR inattendu : {annee}")
    deux = {v: set(x["deuxiemes_annees"]) for v, x in voies.items()} | {v: {v} for v in VOIES_COMMERCE}
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    fiches = {}
    for fid, fil, uai, etab in con.execute(
            "SELECT id, filiere, uai, etablissement FROM formation WHERE type = 'cpge' ORDER BY id"):
        voie = voie_de_fiche(fil)
        if voie is None or uai not in uai_mesr:
            continue
        fiches[fid] = {"voie": voie, "uai": uai, "etablissement": etab,
                       "sur_place": sorted((c for c in par_uai.get(uai, set()) if c.rstrip("*") in deux[voie]),
                                           key=lambda c: (c.rstrip("*"), c))}
    return {"annee": "2025-2026", "fiches": fiches}


# ── SCEI : banques et lignes école des 9 2e années ────────────────────────────────────────
class _Table(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lignes, self.ligne, self.cellule, self.attrs, self.banque, self.h3 = [], None, None, {}, None, None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.ligne, self.attrs = [], {}
        elif tag in ("td", "th"):
            self.cellule = ""
            if tag == "td":
                self.attrs.update({k: v for k, v in attrs if k.startswith("data-")})
                if self.ligne is not None and not self.ligne:   # lot A : marqueurs de structure de la 1re cellule
                    self.attrs["_classe"] = dict(attrs).get("class") or ""
        elif tag == "strong" and self.ligne is not None and not self.ligne and self.cellule is not None:
            self.attrs["_gras"] = "1"
        elif tag == "h3":
            self.h3 = ""

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.ligne is not None and self.cellule is not None:
            self.ligne.append(re.sub(r"\s+", " ", self.cellule).strip())
            self.cellule = None
        elif tag == "tr" and self.ligne is not None:
            self.lignes.append((self.banque, self.ligne, dict(self.attrs)))
            self.ligne = None
        elif tag == "h3" and self.h3 is not None:
            self.banque, self.h3 = re.sub(r"\s+", " ", self.h3).strip(), None

    def handle_data(self, data):
        if self.cellule is not None:
            self.cellule += data
        if self.h3 is not None:
            self.h3 += data


def _entier(x: str) -> int | None:
    x = (x or "").replace("*", "").replace(" ", "").replace(" ", "").strip()
    return int(x) if x.isdigit() else None


# Lot A : structure de la page SCEI, relevée le 21/11 sur les 9 pages 2026 (constats R1 et R2 de la relecture) : la 1re
# cellule d'une ligne de total d'un concours porte la classe `tdAvecBarreNoireEnBas` (177 lignes, toutes en gras, aucune
# ligne d'école ne la porte) ; les lignes d'école de ce concours, au-dessus de lui, portent `tdAvecBarreNoireAGauche`
# (1 897 lignes, aucune sans son total, chaque total égal à la somme de ses lignes) ; une ligne d'école à concours propre
# n'a aucune classe (324 lignes).
TOTAL, FILLE = "tdAvecBarreNoireEnBas", "tdAvecBarreNoireAGauche"
_SIGLES_2E = re.compile(r"\b(?:MPI|MP|PSI|PCI|PC|PT|TSI|TPC|BCPST|TB)\b")


def filieres_du_libelle(libelle: str) -> list[str] | None:
    """Les 2e années qu'un libellé de SCEI énumère entre parenthèses (« ECOLE POLYTECHNIQUE (MP,MPI,PCI,PSI,PT,BCPST) »,
    « Concours UniLaSalle (interfilière MP,MPI,PC,PSI) »), ou None s'il n'en énumère pas au moins deux. « PCI » est lu
    comme PC (graphie de la page)."""
    for m in re.finditer(r"\(([^()]*)\)", libelle or ""):
        sig = _SIGLES_2E.findall(m.group(1))
        if len(sig) >= 2 and re.fullmatch(r"[^\d()]*", m.group(1)):   # des mots et des sigles, pas de nombre
            return ["PC" if x == "PCI" else x for x in sig]
    return None


def scei(dossier: Path) -> dict:
    """Une ligne « école - concours » de SCEI est gardée telle que SCEI la nomme. Une ligne de total d'un concours
    (inscrits du concours, places somme de ses écoles) est écartée sur le marqueur de structure de la page (`TOTAL`),
    jamais sur son libellé : la règle d'avant (« commence par Concours » et code partagé par 3 lignes) laissait passer
    les deux totaux de G2E écrits avec une minuscule (constat R1 B1 du 21/11). Levier `scei_agregats_par_libelle` : la
    règle d'avant. Chaque ligne d'école porte son `concours` : le libellé du total de son bloc, ou None pour une école à
    concours propre.

    Places (lot A) : la colonne « Places » d'une ligne d'école est propre à la 2e année de la page (mesure du 21/11 sur
    les pages 2026 : entre MP et PC, 157 lignes non étoilées ont des places différentes, 48 égales ; légende de la page :
    « les écoles pour lesquelles sont affichés les nombres de places et d'intégrés »). Une ligne marquée d'une étoile
    (« 76* ») est interfilière : ses places sont communes à plusieurs 2e années (« Nb intégrés interfilières »), elles
    vont dans `places_communes`, jamais dans `places`. Une ligne sans place (0 ou vide) n'a pas de `places`."""
    import os
    ancienne = os.environ.get("ORIENTIA_SABOTAGE_V2") == "scei_agregats_par_libelle"
    out = {}
    for fil in FILIERES_2E:
        p = _Table()
        p.feed((dossier / f"{fil.lower()}.html").read_text(encoding="utf-8", errors="replace"))
        brutes = [(b, r, a) for b, r, a in p.lignes if "data-eco_cod" in a and len(r) >= 17]
        n_con = Counter(a.get("data-con_cod") for _, _, a in brutes)
        banques: dict[str, list] = defaultdict(list)
        concours: dict[str, list] = defaultdict(list)
        agregats, en_attente = [], []
        for b, r, a in brutes:
            commune = "*" in r[16]
            n = _entier(r[16]) or None
            ligne = {"ecole": r[0], "integres": _entier(r[10]), "places": None if commune else n,
                     "places_communes": n if commune else None, "concours": None,
                     "gras": a.get("_gras") == "1", "hors_filiere_libelle": None}
            classes = a.get("_classe", "").split()
            total = (r[0].startswith("Concours") and n_con[a.get("data-con_cod")] >= 3) if ancienne else TOTAL in classes
            if total:
                agregats.append({"banque": b, **ligne})
                fils_c = filieres_du_libelle(r[0])
                for x in en_attente:
                    x["concours"] = r[0]
                    if fils_c and fil not in fils_c:       # le nom du concours énumère des 2e années sans la sienne
                        x["hors_filiere_libelle"] = fils_c
                concours[b].append({"nom": r[0], "places": None if commune else n, "places_communes": n if commune
                                    else None, "lignes": len(en_attente)})
                en_attente = []
                continue
            fils = filieres_du_libelle(r[0])
            if fils and fil not in fils:
                ligne["hors_filiere_libelle"] = fils
            banques[b].append(ligne)
            if FILLE in classes:
                en_attente.append(ligne)
        if en_attente and not ancienne:
            raise ValueError(f"{fil} : {len(en_attente)} lignes d'un concours sans ligne de total")
        lignes = [x for v in banques.values() for x in v]
        avec = sorted((x for x in lignes if x["integres"]), key=lambda x: (-x["integres"], x["ecole"]))
        total = sum(x["integres"] for x in avec)
        # Les plus fréquentes : les 5 premières lignes, et toutes celles à égalité avec la 5e, jusqu'à 10 (constat R4 C2)
        seuil = avec[4]["integres"] if len(avec) >= 5 else 0
        tete = [x for x in avec if x["integres"] >= seuil]
        out[fil] = {
            "banques": [{"banque": b, "site": SITES_CONCOURS.get(b), "ecoles": v,
                         "places_filiere": sum(x["places"] for x in v if x["places"]),
                         "lignes_places_communes": sum(1 for x in v if x["places_communes"]),
                         "concours": concours.get(b, []),
                         "ecoles_concours_propre": sum(1 for x in v if x["concours"] is None)}
                        for b, v in banques.items()],
            "agregats_ecartes": agregats,
            "lignes_ecole": len(lignes), "lignes_avec_integre": len(avec), "integres_lignes_ecole": total,
            "part_5_premieres": round(100 * sum(x["integres"] for x in avec[:5]) / total, 1) if total else None,
            "premieres": [{"ecole": x["ecole"], "integres": x["integres"],
                           "part": round(100 * x["integres"] / total, 1)} for x in tete[:10]],
            "ex_aequo_non_montres": max(0, len(tete) - 10),
        }
    return out


# ── CUPGE : bloc « Poursuite d'études » des fiches publiques ──────────────────────────────
def poursuites_cupge(base: Path, pages: Path) -> dict:
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    out = {}
    for fid, etab in con.execute("SELECT id, etablissement FROM formation WHERE intitule LIKE 'CUPGE - %' ORDER BY id"):
        page = pages / f"{fid.split(':', 1)[1]}.html"
        bloc = None
        if page.exists():
            t = page.read_text(encoding="utf-8", errors="replace")
            t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
            t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
            m = re.search(r"Poursuite d'études (.*?)(?: Débouchés professionnels| Visualiser les chiffres| Contacter et "
                          r"échanger|$)", t)
            bloc = m.group(1).strip()[:1200] if m else None
        out[fid] = {"etablissement": etab, "poursuite": bloc, "page_relevee": page.exists()}
    return out


# ── B36 : conditions d'accès des deux CS ──────────────────────────────────────────────────
CS_SOURCES = {
    "dn:cs:CYBERSECURITE": {
        "pdf": "joe_20230310_MC_cyber.pdf", "debut": "L’accès en formation à la spécialité « cybersécurité »",
        "texte": "Arrêté du 6 février 2023 portant création de la spécialité « cybersécurité » de mention "
                 "complémentaire (JO du 10 mars 2023, NOR MENE2303765A), article 4",
        "url": "https://sti.eduscol.education.fr/sites/eduscol.education.fr.sti/files/joe_20230310_0059_0011_MC_cyber.pdf"},
    "dn:cs:SERVICES NUMERIQUES AUX ORGANISATIONS": {
        "pdf": "bo6_menjs_sno.pdf", "debut": "L'accès en formation à la mention complémentaire services numériques",
        "texte": "Arrêté du 14 décembre 2020 portant création de la mention complémentaire services numériques aux "
                 "organisations (JO du 22 janvier 2021, NOR MENE2035350A ; Bulletin officiel n° 6 du 11 février "
                 "2021), article 2",
        "url": "https://www.education.gouv.fr/sites/default/files/imported_files/documents/BO_6_MENJS_V4_1381076.pdf"},
}
RENOMMAGE = {"pdf": "joe_20230827_decret_cs.pdf",
             "debut": "Notice : le décret modifie, à compter de la session d’examen 2025",
             "texte": "Décret n° 2023-824 du 25 août 2023 (JO du 27 août 2023, NOR MENE2320610D)",
             "url": "https://voie-professionnelle.ac-versailles.fr/IMG/pdf/joe_20230827_0198_0005.pdf"}   # copie du JO téléchargée le 09/10


def _pdf(p: Path) -> str:
    return subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True, check=True).stdout


def cs_acces(dossier: Path) -> dict:
    out = {}
    for noeud, s in CS_SOURCES.items():
        t = _pdf(dossier / s["pdf"])
        out[noeud] = {"acces": _phrase(t, s["debut"]), "source": s["texte"], "url": s["url"],
                      "sha256_pdf": sha(dossier / s["pdf"])}
    r = RENOMMAGE
    renommage = {"phrase": _phrase(_pdf(dossier / r["pdf"]), r["debut"]), "source": r["texte"], "url": r["url"],
                 "sha256_pdf": sha(dossier / r["pdf"])}
    return {"cs": out, "renommage": renommage}


def construire(sortie: Path, base: Path = BASE, pages_psup: Path = PAGES_PSUP, cupge_de: Path | None = None) -> dict:
    """`cupge_de` : un `prepas_chaine.json` dont on reprend le bloc `cupge` tel quel au lieu de le reconstruire. Lot A
    (21/11) : reconstruit sur la base servie, il passerait de 23 à 32 CUPGE, et les 11 nouvelles, dont aucune page n'a été
    relevée, recevraient « page vide au relevé du 25/09 », ce qui est faux ; hors lot, backlog B6xx."""
    sortie.mkdir(parents=True, exist_ok=True)
    arrete = COPIES / "legi-cpge-organisation-1995.txt"
    esr = COPIES / "esr-cpge-46496.txt"
    voies = voies_arrete(arrete, esr)
    mesr = BRUT / "mesr_cpge_effectifs_2025-26.csv"
    chaine = {
        "sources": {k: SOURCES[k] for k in ("arrete_1995", "esr_cpge", "mesr_cpge", "psup_fiche")},
        "empreintes": {"arrete_1995": sha(arrete), "esr_cpge": sha(esr), "mesr_cpge": sha(mesr)},
        "arrete": voies, "ministere": faits_ministere(esr),
        "lycees": lycees_mesr(mesr, base, voies["voies"]),
        "cupge": (json.loads(cupge_de.read_text(encoding="utf-8"))["cupge"] if cupge_de
                  else poursuites_cupge(base, pages_psup)),
    }
    dossier = BRUT / f"scei{MILLESIME_SCEI}"
    scei_d = {"source": SOURCES[f"scei_{MILLESIME_SCEI}"],
              "empreintes": {f: sha(dossier / f"{f.lower()}.html") for f in FILIERES_2E},
              "filieres": scei(dossier)}
    cs = cs_acces(BRUT)
    for nom, d in (("prepas_chaine.json", chaine), (f"prepas_scei_{MILLESIME_SCEI}.json", scei_d), ("cs_acces.json", cs)):
        (sortie / nom).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return {"chaine": chaine, "scei": scei_d, "cs": cs}


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("sortie")
    ap.add_argument("--base", type=Path, default=BASE)
    ap.add_argument("--pages-psup", type=Path, default=PAGES_PSUP)
    ap.add_argument("--cupge-de", type=Path, default=None)
    a = ap.parse_args()
    d = construire(Path(a.sortie), a.base, a.pages_psup, a.cupge_de)
    print({f: (x["lignes_ecole"], x["lignes_avec_integre"], x["integres_lignes_ecole"], x["part_5_premieres"])
           for f, x in d["scei"]["filieres"].items()}, file=sys.stderr)
