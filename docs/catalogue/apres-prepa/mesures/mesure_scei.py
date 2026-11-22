"""SCEI 2025, les neuf pages de 2e année : le format est-il celui de MP, MPI, PSI ? (ordre 2026-11-18-2030)

Lecture seule des pages téléchargées le 08/10 (sources du lot 7, hors dépôt), avec le parseur de src/collect/prepas.py
(_Table) tel qu'il est sur main. Pour chaque page : sha256, colonnes des lignes école, en-têtes des colonnes 0, 10, 16
(celles que l'extracteur lit : école, intégrés, places), banques (h3), lignes école, agrégats écartés par la règle du
lot (« Concours » + code partagé par 3 lignes ou plus), intégrés et places sommés, lignes sans places.

    python3 -I mesure_scei.py <racine_code> <dossier_scei2025> <sortie.json>
"""
import hashlib, json, sys
from collections import Counter, defaultdict
from pathlib import Path

racine, dossier, sortie = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
sys.path.insert(0, racine)
from src.collect import prepas as cp  # noqa: E402

assert cp.__file__.startswith(racine), cp.__file__
out = {}
for fil in ("mp", "mpi", "psi", "pc", "pt", "tsi", "bcpst", "tb", "tpc"):
    f = dossier / f"{fil}.html"
    p = cp._Table()
    p.feed(f.read_text(encoding="utf-8", errors="replace"))
    ecole = [(b, r, a) for b, r, a in p.lignes if "data-eco_cod" in a]
    largeurs = Counter(len(r) for _, r, _ in ecole)
    # En-tête sur deux rangées (mesure du 18/11) : « Ecole - Concours, Inscrits, Admissibles, Classés, Intégrés, Nb intégrés
    # interfilières, Places » puis « Nb, Filles, 5/2 » x4, « Rg médian, Rg moyen ». D'où école = 0, intégrés (Nb) = 10,
    # places = 16. On garde les deux rangées telles quelles, une fois par tableau (banque).
    entete = [list(t) for t, _ in Counter(tuple(r) for _, r, a in p.lignes if "data-eco_cod" not in a and r).most_common(2)]
    n_tableaux = Counter(tuple(r) for _, r, a in p.lignes if "data-eco_cod" not in a and r).most_common(1)[0][1]
    brutes = [(b, r, a) for b, r, a in ecole if len(r) >= 17]
    n_con = Counter(a.get("data-con_cod") for _, _, a in brutes)
    banques, agregats = defaultdict(list), []
    for b, r, a in brutes:
        ligne = {"ecole": r[0], "integres": cp._entier(r[10]), "places": cp._entier(r[16])}
        (agregats if r[0].startswith("Concours") and n_con[a.get("data-con_cod")] >= 3 else banques[b]).append(ligne)
    lignes = [x for v in banques.values() for x in v]
    out[fil.upper()] = {
        "sha256_12": hashlib.sha256(f.read_bytes()).hexdigest()[:12],
        "largeurs_lignes_ecole": dict(largeurs), "entete_deux_rangees": entete, "tableaux": n_tableaux,
        "banques": len(banques), "noms_banques": list(banques), "lignes_ecole": len(lignes),
        "libelles_distincts": len({x["ecole"] for x in lignes}), "agregats_ecartes": len(agregats),
        "integres": sum(x["integres"] or 0 for x in lignes), "places": sum(x["places"] or 0 for x in lignes),
        "lignes_sans_places": sum(1 for x in lignes if x["places"] is None),
        "lignes_sans_integres": sum(1 for x in lignes if x["integres"] is None),
    }
json.dump(out, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in out.items():
    print(f"{k:6} sha={v['sha256_12']} larg={v['largeurs_lignes_ecole']} banques={v['banques']:2} lignes={v['lignes_ecole']:3} "
          f"distinctes={v['libelles_distincts']:3} agreg={v['agregats_ecartes']:2} integres={v['integres']:5} places={v['places']:5} "
          f"sans_places={v['lignes_sans_places']:3} tableaux={v['tableaux']}")
mp = out["MP"]["entete_deux_rangees"]
print("en-tête identique à MP sur les 9 pages :", all(v["entete_deux_rangees"] == mp for v in out.values()), mp)
