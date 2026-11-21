"""Tableau du test d'accès depuis sa sortie JSON (ordre 2026-11-18-2030). Verdict par règle sur le texte rendu :
- ERREUR : la sortie commence par « erreur » (l'outil refuse la formulation) ;
- SUITE NON RELUE : la prépa est reconnue mais l'outil dit « pas encore le détail / pas encore relue » ;
- CHAÎNE : l'outil rend des banques de concours (« Banques de concours ouvertes à ») ;
- FICHES : l'outil rend des fiches (compte de fiches CPGE et école d'ingénieurs) ;
- AUTRE : le reste (sections du corpus, suites de licence...), à lire dans la colonne « début ».

    python3 -I tableau_acces.py <acces.json> <sortie.md>
"""
import json, sys
from collections import Counter

cas = json.load(open(sys.argv[1], encoding="utf-8"))["cas"]


def verdict(x):
    t = x["texte"].lstrip()
    if x["erreur"] or t.lower().startswith("erreur"):
        return "ERREUR"
    if x["hors_lot"]:
        return "SUITE NON RELUE"
    if "Banques de concours ouvertes à" in t or "Écoles qui recrutent" in t or "recrutent pour" in t[:4000] and "SCEI" in t:
        return "CHAÎNE"
    if x["fiches_rendues"]:
        return "FICHES"
    return "AUTRE"


lignes = ["| Voie | Outil | Formulation | Verdict | CPGE | Ingé | Fiches | Début de la sortie |", "|---|---|---|---|---|---|---|---|"]
for x in cas:
    x["verdict"] = verdict(x)
    debut = " ".join(x["texte"].split())[:140].replace("|", "/")
    lignes.append(f"| {x['voie']} | {x['outil']} | {x['formulation']} | {x['verdict']} | {x['fiches_cpge']} | "
                  f"{x['fiches_ingenieur']} | {x['fiches_rendues']} | {debut} |")
c = Counter(x["verdict"] for x in cas)
lignes += ["", f"Total : {len(cas)} cas ; " + " ; ".join(f"{k} {v}" for k, v in sorted(c.items()))]
open(sys.argv[2], "w", encoding="utf-8").write("\n".join(lignes) + "\n")
print(lignes[-1])
for v in ("ERREUR", "SUITE NON RELUE", "CHAÎNE"):
    print(v, [f"{x['voie']}/{x['outil']}/{x['formulation'][:30]}" for x in cas if x["verdict"] == v])
