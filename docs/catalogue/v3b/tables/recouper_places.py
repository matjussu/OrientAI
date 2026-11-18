"""V3b couche 1, B528 : recoupement de la table des places par une méthode qui ne passe PAS par l'extracteur (exigence de
Jarvis du 18/11, après le défaut des ordinaux lus comme nombres).

Méthode : le texte brut du PDF en mise en page (`pdftotext -layout`, pas les boîtes ni les filets de
`extraire_places.py`), pages mises bout à bout. Chaque rangée du document est repérée par le début de son nom d'école
dans la première colonne, dans l'ordre de la table ; son bloc va jusqu'au début de la rangée suivante. Tous les nombres
du bloc sont comparés, en multiensemble, à tous les nombres de la table pour cette rangée (toutes portes, tous statuts) :
un nombre du document absent de la table, ou l'inverse, signale la rangée.

Règles d'exclusion, écrites AVANT le premier passage (ce ne sont pas des nombres de places) :
- un ordinal : « 1ère », « 2ème », « 1er » ; une année « 25/26 » ;
- « Bac+3 », « bac +5 », « AST 2 », « AST2 », « D1 », « D2 » (lettre et chiffre collés) ;
- « Annexe 3 », et un chiffre collé à des lettres (« 3iS ») ;
- « NC » n'a pas de nombre.
Les rangées signalées sont relues une à une contre l'image de la page (`pdftoppm`), décision écrite dans
`relire_places.py`. Lecture seule. Sortie : `recoupement_places.json`.
"""
from __future__ import annotations

import csv
import json
import re
import subprocess
import unicodedata
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
PDF = Path.home() / "projets/_orientai-ref/v3b-mesures-2026-11-17/textes/annexes/places_concours_2026.pdf"

EXCLUS = re.compile(r"\d+\s?(?:ème|ère|er)\b|\d{2}/\d{2}|[Bb]ac\s?\+\s?\d|AST\s?\d|\b[A-Z]\d\b|Annexe \d|\d+[A-Za-z]")
NOMBRE = re.compile(r"(?<![\w/+])\d{1,3}(?: \d{3})+(?![\w/])|(?<![\w/+])\d+(?![\w/])")


def plat(s: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()).strip()


def nombres(texte: str) -> Counter:
    return Counter(int(m.group(0).replace(" ", "")) for m in NOMBRE.finditer(EXCLUS.sub(" ", texte)))


def main() -> None:
    pages = subprocess.run(["pdftotext", "-layout", str(PDF), "-"], capture_output=True, text=True,
                           check=True).stdout.split("\f")
    lignes = [l for p in pages for l in p.split("\n")]
    with open(DEPOT / "data/reference/v3b_places_2026.csv", encoding="utf-8") as fh:
        table = list(csv.DictReader(fh, delimiter=";"))
    par_n: dict[int, dict] = {}
    for r in table:
        x = par_n.setdefault(int(r["n"]), {"ecole": r["ecole_programme"], "nombres": Counter(), "statut": r["statut"]})
        if r["nombre"]:
            x["nombres"][int(r["nombre"])] += 1
    # Repère de chaque rangée : la première ligne, à partir du repère précédent, dont la première colonne commence par
    # le premier mot du nom d'école (premier passage du 18/11 avec deux mots : 48 rangées sur 252 non repérées, le nom
    # étant coupé sur deux lignes dans la colonne).
    pos, reperes = 0, {}
    for n in sorted(par_n):
        cle = re.sub(r"[^a-z0-9]", "", plat(par_n[n]["ecole"]).split()[0])
        for i in range(pos, len(lignes)):
            tete = plat(lignes[i]).split()
            # Première colonne seulement : le mot commence dans les trois premiers caractères (« EGC » de la colonne des
            # banques, ligne de continuation, est indenté ; « Rennes School » commence au 2e caractère, page 6).
            if tete and lignes[i][:3].strip() and re.sub(r"[^a-z0-9]", "", tete[0]) == cle:
                reperes[n] = i
                pos = i + 1
                break
    ordre = sorted(reperes.items(), key=lambda x: x[1])
    sortie, ecarts = [], []
    for k, (n, debut) in enumerate(ordre):
        fin = ordre[k + 1][1] if k + 1 < len(ordre) else len(lignes)
        bloc = "\n".join(lignes[debut:fin])
        doc, tab = nombres(bloc), par_n[n]["nombres"]
        e = {"n": n, "ecole": par_n[n]["ecole"][:80], "statut": par_n[n]["statut"],
             "absents_de_la_table": sorted((doc - tab).elements()), "absents_du_document": sorted((tab - doc).elements())}
        sortie.append(e)
        if e["absents_de_la_table"] or e["absents_du_document"]:
            ecarts.append(e)
    non_reperees = sorted(set(par_n) - set(reperes))
    (ICI / "recoupement_places.json").write_text(json.dumps(
        {"rangees": len(par_n), "reperees": len(reperes), "non_reperees": non_reperees, "ecarts": ecarts},
        ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"rangees": len(par_n), "reperees": len(reperes), "non_reperees": non_reperees,
                      "rangees_en_ecart": len(ecarts)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
