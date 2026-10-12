"""B31, liste des changements de type ATTENDUS, mesurée avant le code (critère K-outil-6).

Règle proposée : une fiche que la table des types range en « autre » (T99) devient `cupge` si son intitulé commence par
« CUPGE - », `bts` s'il commence par « BTS - ». Les règles sur l'intitulé ne s'appliquent qu'après toutes les autres :
sans cette condition, le préfixe « Licence - » retyperait les 798 PASS et LAS en `licence` (mesuré ici, ligne
`sans_condition`). Lecture seule de la base passée en argument.

    python3 -I b31_changements_attendus.py <base.sqlite> > b31_changements_attendus.json
"""
import collections, json, sqlite3, sys

con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
REGLE = {"CUPGE - ": "cupge", "BTS - ": "bts"}
attendus, sans_condition = [], collections.Counter()
for fid, typ, intitule in con.execute("SELECT id, type, intitule FROM formation ORDER BY id"):
    for prefixe, nouveau in REGLE.items():
        if (intitule or "").startswith(prefixe) and typ == "autre":
            attendus.append({"id": fid, "avant": typ, "apres": nouveau, "intitule": intitule})
    for prefixe, nouveau in {**REGLE, "Licence - ": "licence", "BUT - ": "but", "CPGE - ": "cpge"}.items():
        if (intitule or "").startswith(prefixe) and typ != nouveau:
            sans_condition[f"{prefixe.strip(' -')}: {typ} -> {nouveau}"] += 1
json.dump({"attendus": attendus, "nb": len(attendus),
           "par_changement": collections.Counter(f"{a['avant']} -> {a['apres']}" for a in attendus),
           "sans_condition": sans_condition}, sys.stdout, ensure_ascii=False, indent=1)
