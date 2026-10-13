"""B72, phase 2 : compare à l'octet deux rejeux (rejeu_b72.py) et confronte les appels qui changent aux 28 attendus par
la simulation de la phase 1 (variante B, out/enrichi_bilan.json).
usage : python3 -I compare_rejeu_b72.py <rejeu_main.json> <rejeu_branche.json> <enrichi_bilan.json>"""
import json
import sys

avant, apres = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:3])
attendus = {json.dumps(c["appel"], sort_keys=True, ensure_ascii=False)
            for c in json.load(open(sys.argv[3], encoding="utf-8"))["B"]}
assert avant.keys() == apres.keys(), "les deux rejeux ne portent pas sur les mêmes appels"
change = {k for k in avant if avant[k] != apres[k]}
print(f"appels : {len(avant)} ; identiques à l'octet : {len(avant) - len(change)} ; changés : {len(change)} ; "
      f"attendus : {len(attendus)}")
print(f"changés et attendus : {len(change & attendus)} ; changés NON attendus : {len(change - attendus)} ; "
      f"attendus NON changés : {len(attendus - change)}")
for k in sorted(change - attendus) + sorted(attendus - change):
    print("  écart :", k[:140])
for k in sorted(change):
    a, b = json.loads(avant[k]), json.loads(apres[k])
    perdus, gagnes = [i for i in a["ids"] if i not in b["ids"]], [i for i in b["ids"] if i not in a["ids"]]
    print(f"  {k[:100]:100s} gagnées {len(gagnes):2d} perdues {len(perdus)} {perdus}")
