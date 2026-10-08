"""Lot 4 (ordre 2026-10-08-0820, partie B) : état de départ des BUT et BTS info, mesuré sur une base (lecture seule).
Comptes par type et filière (affichage info, rangement principal ; CIEL : où qu'il soit rangé), parcours ouverts par
BUT lus dans la cartographie Parcoursup 2025 (champ `fl`, source verrouillée `cartographie_parcoursup_2025`) et
rapprochés des libellés Onisep des FOR de parcours (jamais une liste tapée), métiers Onisep par FOR (formations
minimales requises des fiches métiers, brut du 15/09/2026) et présence de ces métiers dans la base.

    PYTHONPATH=. python3 docs/couverture/lot4/mesures/etat_lot4.py <base.sqlite> [<sortie.json>]
"""
import csv
import json
import re
import sqlite3
import sys
import unicodedata
from collections import Counter, defaultdict

from src.collect.graphe_metiers import Sources, fiches_brutes

def norme_libelle(t: str) -> str:
    """Majuscules sans accents, mots alphanumériques. Pas `insertion.norme_libelle` : elle coupe la fin d'un libellé de
    parcours (mesure du 08/10 : une seule clé, vide, par spécialité)."""
    s = "".join(c for c in unicodedata.normalize("NFKD", t or "") if not unicodedata.combining(c)).upper()
    return " ".join(re.findall(r"[A-Z0-9]+", s))

from src.collect.sources_officielles import SOURCES

base = sys.argv[1]
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
out: dict = {}

# 1. Fiches par type et filière.
rangement: dict[str, set] = defaultdict(set)          # une fiche peut avoir plusieurs rangements principaux (BUT SD)
for fid, cle in con.execute("SELECT id, cle FROM rangement_lu WHERE role = 'principal'"):
    rangement[fid].add(cle)
fiches = {}
for fid, typ, fil, app, ident, intitule in con.execute(
        "SELECT id, type, filiere, apprentissage, identifiant_source, intitule FROM formation"):
    lot4 = ("info" in rangement.get(fid, ()) and typ in ("bts", "but", "autre")) or (fil or "").startswith(
        "Cybersécurité, Informatique et réseaux")
    if lot4:
        fiches[fid] = {"type": typ, "filiere": fil, "apprentissage": app, "gta": ident, "intitule": intitule,
                       "affichage": "+".join(sorted(rangement.get(fid, ())))}
out["comptes"] = sorted(([*k, n] for k, n in Counter(
    (f["affichage"], f["type"], f["filiere"], f["apprentissage"]) for f in fiches.values()).items()),
    key=lambda r: (r[0] or "", r[1], -r[4]))

# 2. FOR Onisep de parcours et d'option, par libellé (src : Idéo-Actions et formations des fiches métiers).
s = Sources.charger()
prefixes = {"Informatique": "but informatique parcours ", "Science des données": "but science des donnees parcours ",
            "Réseaux et télécommunications": "but reseaux et telecommunications parcours "}
parcours: dict[str, dict[str, str]] = defaultdict(dict)       # spécialité -> parcours normé -> FOR
for fo, lib in s.for_libelle.items():
    n = norme_libelle(lib)
    for spe, pre in prefixes.items():
        if n.startswith(norme_libelle(pre)):
            parcours[spe][n[len(norme_libelle(pre)):].strip()] = fo
out["for_parcours"] = {k: dict(sorted(v.items())) for k, v in parcours.items()}

# 3. Parcours ouverts par BUT : éléments de `fl` (« BUT - <parcours> ») reconnus parmi les parcours Onisep.
carto_path = SOURCES["cartographie_parcoursup_2025"].chemin
csv.field_size_limit(10**9)
with open(carto_path, encoding="utf-8-sig", newline="") as fh:
    carto = {r["gta"]: r for r in csv.DictReader(fh, delimiter=";")}
etat_parcours = Counter()
detail = {}
for fid, f in fiches.items():
    if f["type"] != "but":
        continue
    r = carto.get(f["gta"])
    fl = norme_libelle((r or {}).get("fl") or "")
    connus = sorted(p for p in parcours.get(f["filiere"], {}) if f"BUT {p}" in fl)
    detail[fid] = connus
    etat_parcours[(f["filiere"], "sans ligne carto" if r is None else f"{len(connus)} parcours lus")] += 1
out["but_parcours"] = sorted([*k, n] for k, n in etat_parcours.items())
out["but_parcours_detail"] = detail

# 4. Métiers Onisep par FOR (formation minimale requise), présence du noeud métier dans la base.
par_for = defaultdict(list)
for met, x in fiches_brutes().items():
    for fo in x["formations_min_requise"]:
        par_for[fo["id"]].append(met)
en_base = {r[0].removeprefix("met:") for r in con.execute("SELECT noeud_id FROM noeud WHERE type_noeud = 'metier'")}
lus = {r[0].removeprefix("met:") for r in con.execute("SELECT DISTINCT metier FROM metier_lu")}
options = {fo: lib for fo, lib in s.for_libelle.items() if norme_libelle(lib).startswith(
    (norme_libelle("BTS services informatiques aux organisations option"),
     norme_libelle("BTS cybersécurité, informatique et réseaux, électronique option")))}
toutes = {**options, **{fo: s.for_libelle[fo] for v in parcours.values() for fo in v.values()}}
out["metiers_par_for"] = {fo: {"libelle": lib, "metiers": sorted(par_for.get(fo, []))} for fo, lib in sorted(toutes.items())}
union = sorted({m for fo in toutes for m in par_for.get(fo, [])})
out["metiers_union"] = {"total": len(union), "noeud_en_base": len([m for m in union if m in en_base]),
                        "lisibles_metier_lu": len([m for m in union if m in lus]),
                        "a_creer": [(m, fiches_brutes()[m]["nom_metier"]) for m in union if m not in en_base]}
txt = json.dumps(out, ensure_ascii=False, indent=1)
if len(sys.argv) > 2:
    open(sys.argv[2], "w", encoding="utf-8").write(txt + "\n")
print(json.dumps({k: v for k, v in out.items() if k not in ("but_parcours_detail", "metiers_par_for")},
                 ensure_ascii=False, indent=1))
