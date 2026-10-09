"""Lot prépas (ordre 2026-10-09-1335, décisions de Matteo 11993 et 11998) : données de la chaîne d'une prépa et
conditions d'accès des certificats de spécialisation (B36), extraites des sources brutes par script.

Règle du dépôt : une liste d'identifiants ou de noms s'extrait de sa source, jamais à la main. Chaque fait porte sa
source, son millésime et la phrase qui l'établit, recopiée de la source.

    python -m src.collect.prepas src/v2

Entrées :
- `data/procedures/copies/legi-cpge-organisation-1995.txt` (arrêté du 10/02/1995 consolidé, copie du corpus) ;
- `data/procedures/copies/esr-cpge-46496.txt` (page CPGE du ministère, copie du corpus) ;
- `data/raw/prepas/mesr_cpge_effectifs_2025-26.csv` (MESR-SIES, Licence Ouverte Etalab 2.0) ;
- `data/raw/prepas/scei2025/{mp,mpi,psi}.html` (SCEI, statistiques 2025 ; décision de Matteo 11998 : utilisées en citant
  la source, isolées dans leur propre fichier, retirées d'un seul geste si SCEI refuse) ;
- `data/raw/pages_publiques/psup/<n>.html` (fiches publiques Parcoursup relevées le 25/09, bloc « Poursuite d'études »
  des CUPGE) ;
- `data/raw/prepas/*.pdf` (arrêtés de création des deux CS et décret de renommage, B36) ;
- la base C, lue seule (identifiants et UAI des fiches).

Sorties, posées À PLAT dans `src/v2` (décision D12 de Jarvis, 09/10) : `src_v2_sha` ne hache que les fichiers .py et
.json posés directement dans `src/v2` (`sha_src_v2`, `glob("*")`, lu le 09/10) ; un sous-dossier échapperait à
l'empreinte. `prepas_chaine.json` (tout sauf SCEI), `prepas_scei_2025.json` (SCEI seul : le retirer retire SCEI,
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

VOIES_LOT = ("MPSI", "MP2I")
FILIERES_2E = ("MP", "MPI", "PSI")      # les 2e années que l'arrêté ouvre aux deux voies du lot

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
    "scei_2025": {"id": "scei_statistiques_2025", "organisme": "SCEI",
                  "libelle": "SCEI, statistiques 2025 (réalisées le 01/10/2025, population globale des concours)",
                  "url": "https://www.scei-concours.fr/statistiques.html", "releve": "2026-10-08",
                  "licence": "non établie ; utilisée en citant la source (décision de Matteo 11998), autorisation "
                             "écrite demandée"},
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


# ── Arrêté de 1995 : voie -> 2e année ──────────────────────────────────────────────────────
def voies_arrete(copie: Path) -> dict:
    """Article 2 : chaque phrase « La classe de [...] (VOIE) conduit en seconde année [...] ; » donne ses 2e années,
    lues dans les sigles entre parenthèses de la phrase. Article 4-1 : la règle d'option de la MP2I. Article 9 : les
    classes étoilées."""
    t = copie.read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r"La classe de [^;\n]*?\((MPSI|MP2I)\) conduit en seconde année([^;\n]*)[;.]", t):
        voie, reste = m.group(1), m.group(2)
        deuxiemes = list(dict.fromkeys(re.findall(r"\((MP|MPI|PSI|PC|PT)\)", reste)))
        conditions = re.findall(r"articles? ([\d\-et ]+?) ci-dessous", reste)
        out[voie] = {"deuxiemes_annees": deuxiemes, "phrase": re.sub(r"\s+", " ", m.group(0)).strip(),
                     "article": "2", "conditions_articles": [c.strip() for c in conditions]}
    attendu = {"MPSI": {"MP", "PSI", "MPI"}, "MP2I": {"MP", "MPI", "PSI"}}   # témoin : relu dans la copie, l. 55 et 57
    if {v: set(x["deuxiemes_annees"]) for v, x in out.items()} != attendu:
        raise ValueError(f"article 2 : 2e années lues {out}, attendu {attendu}")
    if set(out) != set(VOIES_LOT):
        raise ValueError(f"article 2 : voies lues {sorted(out)}, attendu {VOIES_LOT}")
    out["MP2I"]["option"] = _phrase(t, "Elle détermine l'accès des étudiants en classe de seconde année")
    out["MPSI"]["option"] = _phrase(t, "En deuxième période, les classes de première année de mathématique, physique "
                                       "et sciences de l'ingénieur (MPSI)")
    etoile = _phrase(t, "L'organisation des études et les horaires hebdomadaires fixés aux titres Ier et VII du présent "
                        "arrêté sont applicables aux classes mentionnées à l'article 7, affectées d'une étoile")
    return {"voies": out, "etoile": {"phrase": etoile, "article": "9"}}


# ── Page du ministère : 3e année, banques, poursuite à l'université ───────────────────────
def faits_ministere(copie: Path) -> dict:
    t = copie.read_text(encoding="utf-8")
    return {
        "troisieme_annee": _phrase(t, "Le cursus de deux ans, ou trois en cas de redoublement de la seconde année"),
        "banques_filiere": _phrase(t, "Les concours de la filière scientifique s’organisent en 8 grands concours "
                                      "communs ou banques d’épreuves"),
        "prepare_aux": _phrase(t, "La filière scientifique prépare aux concours"),
    }


# ── MESR : 2e années (étoilées ou non) dans le lycée de chaque fiche ──────────────────────
def lycees_mesr(csv_path: Path, base: Path) -> dict:
    par_uai: dict[str, set] = defaultdict(set)
    annee = set()
    for x in csv.DictReader(open(csv_path, encoding="utf-8-sig"), delimiter=";"):
        annee.add(x["annee_scolaire"])
        if x["degre_d_etudes"] == "2" and x["filiere"] == "scientifique":
            classe = x["specialite"].split(" (")[0].strip().replace(" *", "*")
            if classe.rstrip("*") in FILIERES_2E:
                par_uai[x["uai"]].add(classe)
    if annee != {"2025-2026"}:
        raise ValueError(f"millésime MESR inattendu : {annee}")
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    fiches = {}
    for fid, voie, uai, etab in con.execute(
            "SELECT id, filiere, uai, etablissement FROM formation WHERE type = 'cpge' AND filiere IN (?, ?) "
            "ORDER BY id", VOIES_LOT):
        if uai not in par_uai and not any(u == uai for u in par_uai):
            fiches[fid] = {"voie": voie, "uai": uai, "etablissement": etab, "sur_place": None}
            continue
        fiches[fid] = {"voie": voie, "uai": uai, "etablissement": etab,
                       "sur_place": sorted(par_uai.get(uai, set()), key=lambda c: (c.rstrip("*"), c))}
    return {"annee": "2025-2026", "fiches": fiches}


# ── SCEI : banques et lignes école des 2e années MP, MPI, PSI ─────────────────────────────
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


def scei(dossier: Path) -> dict:
    """Une ligne « école - concours » de SCEI est gardée telle que SCEI la nomme. Une ligne est un agrégat de concours
    (inscrits du concours, écoles comptées ailleurs) si son libellé commence par « Concours » et que 2 autres lignes au
    moins de la page partagent son code de concours : règle des sources du lot 7, relue ligne à ligne par
    `relecture_scei` (sortie à part)."""
    out = {}
    for fil in FILIERES_2E:
        p = _Table()
        p.feed((dossier / f"{fil.lower()}.html").read_text(encoding="utf-8", errors="replace"))
        brutes = [(b, r, a) for b, r, a in p.lignes if "data-eco_cod" in a and len(r) >= 17]
        n_con = Counter(a.get("data-con_cod") for _, _, a in brutes)
        banques: dict[str, list] = defaultdict(list)
        agregats = []
        for b, r, a in brutes:
            ligne = {"ecole": r[0], "integres": _entier(r[10]), "places": _entier(r[16])}
            if r[0].startswith("Concours") and n_con[a.get("data-con_cod")] >= 3:
                agregats.append({"banque": b, **ligne})
            else:
                banques[b].append(ligne)
        lignes = [x for v in banques.values() for x in v]
        avec = sorted((x for x in lignes if x["integres"]), key=lambda x: (-x["integres"], x["ecole"]))
        total = sum(x["integres"] for x in avec)
        out[fil] = {
            "banques": [{"banque": b, "site": SITES_CONCOURS.get(b), "ecoles": v} for b, v in banques.items()],
            "agregats_ecartes": agregats,
            "lignes_ecole": len(lignes), "lignes_avec_integre": len(avec), "integres_lignes_ecole": total,
            "part_5_premieres": round(100 * sum(x["integres"] for x in avec[:5]) / total, 1) if total else None,
            "premieres": [{"ecole": x["ecole"], "integres": x["integres"],
                           "part": round(100 * x["integres"] / total, 1)} for x in avec[:5]],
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


def construire(sortie: Path) -> dict:
    sortie.mkdir(parents=True, exist_ok=True)
    arrete = COPIES / "legi-cpge-organisation-1995.txt"
    esr = COPIES / "esr-cpge-46496.txt"
    mesr = BRUT / "mesr_cpge_effectifs_2025-26.csv"
    chaine = {
        "sources": {k: SOURCES[k] for k in ("arrete_1995", "esr_cpge", "mesr_cpge", "psup_fiche")},
        "empreintes": {"arrete_1995": sha(arrete), "esr_cpge": sha(esr), "mesr_cpge": sha(mesr)},
        "arrete": voies_arrete(arrete), "ministere": faits_ministere(esr),
        "lycees": lycees_mesr(mesr, BASE), "cupge": poursuites_cupge(BASE, PAGES_PSUP),
    }
    scei_d = {"source": SOURCES["scei_2025"],
              "empreintes": {f: sha(BRUT / "scei2025" / f"{f.lower()}.html") for f in FILIERES_2E},
              "filieres": scei(BRUT / "scei2025")}
    cs = cs_acces(BRUT)
    for nom, d in (("prepas_chaine.json", chaine), ("prepas_scei_2025.json", scei_d), ("cs_acces.json", cs)):
        (sortie / nom).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return {"chaine": chaine, "scei": scei_d, "cs": cs}


if __name__ == "__main__":
    d = construire(Path(sys.argv[1]))
    print({f: (x["lignes_ecole"], x["lignes_avec_integre"], x["integres_lignes_ecole"], x["part_5_premieres"])
           for f, x in d["scei"]["filieres"].items()}, file=sys.stderr)
