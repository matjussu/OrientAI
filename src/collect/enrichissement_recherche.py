"""B72 (ordre 2026-10-13-0836, go de Jarvis après la phase 1) : mots de discipline des diplômes de santé intitulés par
leur métier, pour la recherche par intitulé. L'élève dit « orthophonie », l'intitulé dit « Certificat de capacité
d'Orthophoniste » : la recherche ne les reliait pas (docs/couverture/b72/MESURE-B72.md).

Chaque mot s'extrait d'une source, jamais à la main ; seule la liste blanche des codes Formacode est choisie, parce que
les autres codes d'une même fiche RNCP font des faux voisins mesurés (« Psychologie cognitive » sur l'audioprothésiste,
« Prévention éducation santé », « Encadrement santé » ; docs/couverture/b72/PHASE1-enrichissement.md, sections 2 et 3).

- Formacode : fiche de la base -> diplôme national (lien `releve_de`) -> formation Idéo-Actions au même libellé ->
  « FOR URL référentiel » (numéro RNCP) -> export RNCP de France compétences, fichier Formacode.
- Soins infirmiers : les fiches de type `ifsi` (filière Parcoursup « IFSI ») ; l'expression est relevée dans les noms
  d'établissement de ces fiches (« Institut de formation en soins infirmiers »), et son nombre d'occurrences est écrit.

    python -m src.collect.enrichissement_recherche src/v2 [--base B] [--ideo CSV] [--rncp ZIP]

Sortie, à plat dans `src/v2` (une donnée hors de `src/v2` échapperait à `src_v2_sha`) : `enrichissement_recherche.json`.
La base n'est pas modifiée.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sqlite3
import unicodedata
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
NOM = "enrichissement_recherche.json"
# Liste blanche : codes Formacode de discipline (phase 1, section 5). Les libellés sont lus dans l'export RNCP.
FORMACODES = ("43405", "43470", "43480", "43491", "43493", "43495")
FICHIER_FORMACODE = "export_fiches_CSV_Formacode_2026_10_04.csv"
SOURCES = {
    "ideo_actions_es": {"libelle": "Onisep, Idéo-Actions de formation initiale, enseignement supérieur", "licence": "ODbL",
                        "champ": "FOR URL référentiel (numéro RNCP)"},
    "rncp_export": {"libelle": "France compétences, export des fiches RNCP en CSV du 04/10/2026, fichier Formacode",
                    "licence": "Licence Ouverte",
                    "decision": "Matteo 12227 (13/10/2026) : usage accepté des libellés Formacode (référentiel du "
                                "Centre Inffo) comme 6 mots de recherche internes, jamais affichés à l'élève, source "
                                "citée (code Formacode et numéro RNCP, export France compétences en Licence Ouverte)"},
    "parcoursup_filiere_ifsi": {"libelle": "Parcoursup, filière « IFSI » (type ifsi de la base) et noms d'établissement",
                                "licence": "Licence Ouverte"},
}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def norme(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def rncp_par_formation(ideo: Path) -> dict[str, set[str]]:
    with ideo.open(encoding="utf-8-sig", newline="") as f:
        r = csv.reader(f, delimiter=";")
        h = next(r)
        i_lib, i_ref = h.index("Formation (FOR) libellé"), h.index("FOR URL référentiel")
        out: dict[str, set[str]] = defaultdict(set)
        for x in r:
            m = re.search(r"rncp/(\d+)", x[i_ref] or "")
            if m:
                out[x[i_lib].strip().lower()].add("RNCP" + m.group(1))
    return out


def formacodes(zrncp: Path) -> dict[str, list[tuple[str, str]]]:
    with zipfile.ZipFile(zrncp) as z, z.open(FICHIER_FORMACODE) as f:
        r = csv.reader(io.TextIOWrapper(f, encoding="utf-8-sig"), delimiter=";")
        next(r)
        out: dict[str, list[tuple[str, str]]] = defaultdict(list)
        for num, code, lib in r:
            out[num].append((code, lib))
    return out


def construire(base: Path, ideo: Path, zrncp: Path) -> dict:
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    try:
        intitule = dict(con.execute("SELECT id, intitule FROM formation"))
        dn: dict[str, set[str]] = defaultdict(set)
        for fid, lib in con.execute(
                "SELECT n1.formation_id, n2.libelle FROM lien l JOIN noeud n1 ON n1.noeud_id = l.de "
                "JOIN noeud n2 ON n2.noeud_id = l.vers WHERE l.nature = 'releve_de' "
                "AND n2.type_noeud = 'diplome_national' AND n1.formation_id IS NOT NULL"):
            dn[fid].add(lib.strip().lower())
        ifsi = [(i, e) for i, e in con.execute("SELECT id, etablissement FROM formation WHERE type = 'ifsi' ORDER BY id")]
    finally:
        con.close()
    for_rncp, fc = rncp_par_formation(ideo), formacodes(zrncp)
    groupes: dict[tuple, dict] = {}
    for fid in sorted(dn):
        for d in sorted(dn[fid]):
            for num in sorted(for_rncp.get(d, ())):
                for code, lib in fc.get(num, []):
                    if code in FORMACODES:
                        g = groupes.setdefault(("formacode", code), {
                            "mots": lib, "source": {"type": "formacode", "formacode": code, "libelle": lib,
                                                    "rncp": set(), "diplome_national": set()},
                            "intitules": Counter()})
                        g["source"]["rncp"].add(num)
                        g["source"]["diplome_national"].add(d)
                        g["intitules"][intitule[fid]] += 1
    # Soins infirmiers : l'expression relevée dans les noms d'établissement des fiches ifsi.
    expr = Counter(m.group(0) for _, e in ifsi for m in [re.search(r"soins infirmiers", norme(e or ""))] if m)
    if ifsi and expr:
        groupes[("ifsi",)] = {"mots": "soins infirmiers",
                              "source": {"type": "filiere_parcoursup", "filiere": "IFSI",
                                         "etablissements_portant_l_expression": expr["soins infirmiers"],
                                         "fiches_ifsi": len(ifsi)},
                              "intitules": Counter(intitule[i] for i, _ in ifsi)}
    sortie = []
    for cle in sorted(groupes, key=str):
        g = groupes[cle]
        s = {k: (sorted(v) if isinstance(v, set) else v) for k, v in g["source"].items()}
        sortie.append({"mots": g["mots"], "intitules": dict(sorted(g["intitules"].items())), "source": s})
    return {"_regle": "Mots de discipline ajoutés à l'index des outils pour les fiches dont l'intitulé est listé ; "
                      "consultés par la recherche par intitulé (chercher_formations, trouver_formation). Une "
                      "correspondance littérale passe avant une correspondance par ces mots, à score égal.",
            "sources": SOURCES,
            "empreintes": {"ideo_actions_es": sha(ideo)[:12], "rncp_export": sha(zrncp)[:12], "base": sha(base)[:12]},
            "liste_blanche_formacode": list(FORMACODES),
            "groupes": sortie}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sortie", type=Path)
    ap.add_argument("--base", type=Path, default=RACINE / "data/processed/base_etape_c.sqlite")
    ap.add_argument("--ideo", type=Path, default=RACINE / "data/raw/onisep/ideo_actions_es.csv")
    ap.add_argument("--rncp", type=Path, default=RACINE / "data/raw/rncp/rncp_export_fiches_csv_2026-10-05.zip")
    a = ap.parse_args(argv)
    d = construire(a.base, a.ideo, a.rncp)
    (a.sortie / NOM).write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for g in d["groupes"]:
        print(g["mots"], sum(g["intitules"].values()), list(g["intitules"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
