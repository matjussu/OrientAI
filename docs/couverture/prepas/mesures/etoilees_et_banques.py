"""Avenant 11993 (chaîne jusqu'aux écoles) : comptes rejouables, lecture seule, aucun modèle.

1. Classes étoilées : pour les lycées des fiches MPSI et MP2I de la base (jointure UAI), quelles 2e années, étoilées
   ou non, existent en 2025-2026 d'après MESR-SIES (effectifs CPGE, Licence Ouverte Etalab 2.0).
2. Écoles par banque : lignes « école » de SCEI 2025 pour MP, MPI, PSI (CSV produit par les scripts des sources du
   lot 7 ; licence SCEI non établie : compte de couverture seulement, rien n'est chargé).

    python3 -I etoilees_et_banques.py <base.sqlite> <mesr_cpge_effectifs_2025-26.csv> <scei2025_integres_par_ecole.csv>
"""
import collections, csv, json, sqlite3, sys

base, mesr, scei = sys.argv[1:4]
par_uai = collections.defaultdict(set)
for x in csv.DictReader(open(mesr, encoding="utf-8-sig"), delimiter=";"):
    if x["degre_d_etudes"] == "2":
        par_uai[x["uai"]].add(x["specialite"].split(" (")[0].strip())
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
etoilees = {}
for voie in ("MPSI", "MP2I"):
    uais = [u for (u,) in con.execute("SELECT uai FROM formation WHERE type='cpge' AND filiere=?", (voie,))]
    c = collections.Counter(s for u in uais for s in par_uai.get(u, ()))
    etoilees[voie] = {"fiches": len(uais), "uai_absents_mesr": sum(u not in par_uai for u in uais),
                      **{k: c[k] for k in ("MP", "MP *", "MPI", "MPI *", "PSI", "PSI *")}}
banques = collections.defaultdict(lambda: collections.defaultdict(set))
for x in csv.DictReader(open(scei, encoding="utf-8")):
    if x["filiere"] in ("MP", "MPI", "PSI") and x["type_ligne"] == "ecole":
        banques[x["banque"]][x["filiere"]].add(x["ecole_concours"])
toutes = {f: set() for f in ("MP", "MPI", "PSI")}
for b in banques.values():
    for f, v in b.items():
        toutes[f] |= v
json.dump({"etoilees_par_voie": etoilees,
           "scei_lignes_ecole_par_banque": {b: {f: len(v) for f, v in sorted(d.items())} for b, d in sorted(banques.items())},
           "scei_lignes_ecole_distinctes": {f: len(v) for f, v in toutes.items()},
           "scei_banques": len(banques)}, sys.stdout, ensure_ascii=False, indent=1)
