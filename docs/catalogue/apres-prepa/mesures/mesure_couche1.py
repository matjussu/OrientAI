"""Ce que la couche 1 (V3b, Claudette 2) fournit au maillon « prépa ECG vers les écoles » (ordre 2026-11-18-2030).

Lecture seule de ses tables gelées, extraites par `git show` de la branche feat/v3b-couche1-c2 (tête 81a6a0d0) :
data/reference/v3b_places_2026.csv (places 2026 du document du ministère, une ligne par porte) et
data/reference/v3b_actions.json (actions Onisep retenues, avec leur porte d'entrée calculée).

    python3 -I mesure_couche1.py <dossier_des_deux_fichiers> <sortie.json>
"""
import csv, json, sys
from collections import Counter

d, sortie = sys.argv[1:3]
places = list(csv.DictReader(open(f"{d}/v3b_places_2026.csv", encoding="utf-8"), delimiter=";"))
actions = json.load(open(f"{d}/v3b_actions.json", encoding="utf-8"))["lignes"]
prepa = [x for x in places if x["porte_colonne"] == "prepa"]
rncp_prepa = {x["rncp"] for x in prepa}
l3 = [x for x in actions if x["porte"] == "L3"]
rncp_l3 = {x["rncp"] for x in l3}


def somme(xs):
    return sum(int(x["nombre"]) for x in xs if x["nombre"].isdigit())


bce = [x for x in prepa if x["porte_libelle"].upper().startswith("BCE")]
ecri = [x for x in prepa if x["porte_libelle"].upper() == "ECRICOME PREPA"]
litt = [x for x in prepa if "ittéraires" in x["porte_libelle"]]
out = {
    "lignes_places": len(places), "par_porte": Counter(x["porte_colonne"] for x in places).most_common(),
    "porte_prepa": {"lignes": len(prepa), "programmes_n": len({x["n"] for x in prepa}), "libelles": Counter(x["porte_libelle"] for x in prepa).most_common()},
    "bce": {"lignes": len(bce), "programmes": len({x["n"] for x in bce}), "places": somme(bce)},
    "ecricome_prepa": {"lignes": len(ecri), "programmes": len({x["n"] for x in ecri}), "places": somme(ecri)},
    "litteraires": {"lignes": len(litt), "programmes": len({x["n"] for x in litt}), "places": somme(litt)},
    "sans_nombre": [f"{x['n']} {x['ecole_programme']} : {x['porte_libelle']!r}" for x in prepa if not x["nombre"].isdigit()],
    "actions_porte_L3": len(l3), "rncp_porte_L3": len(rncp_l3),
    "rncp_places_prepa": len(rncp_prepa),
    "rncp_places_prepa_avec_action_L3": len(rncp_prepa & rncp_l3),
    "rncp_places_prepa_sans_action_L3": sorted(rncp_prepa - rncp_l3),
    "programmes_sans_action_L3": sorted({x["ecole_programme"] for x in prepa if x["rncp"] not in rncp_l3}),
    "rncp_L3_sans_places_prepa": sorted(rncp_l3 - rncp_prepa),
}
json.dump(out, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
