"""Ordre 2026-10-13-1117, étape 2 : compare à l'octet le rejeu de main et celui de la branche, et confronte les appels qui
changent aux classes « peut changer » de l'inventaire (écrites avant le rejeu). Un appel changé hors de ses classes est
un écart ; un appel de M4 dont une fiche porte un coût DOIT changer. usage :
python3 -I compare.py <inventaire.json> <rejeu_main.json> <rejeu_branche.json>"""
import json
import sys
from collections import Counter

inv = {json.dumps([a["nom"], a["arguments"]], sort_keys=True, ensure_ascii=False): a
       for a in json.load(open(sys.argv[1], encoding="utf-8"))}
avant, apres = (json.load(open(p, encoding="utf-8")) for p in sys.argv[2:4])
assert avant.keys() == apres.keys() == inv.keys(), "les rejeux ne portent pas sur les mêmes appels"
change = {k for k in avant if avant[k] != apres[k]}
hors = sorted(k for k in change if not inv[k]["peut_changer"])
print(f"appels : {len(avant)} ; identiques à l'octet : {len(avant) - len(change)} ; changés : {len(change)}")
print(f"changés HORS de toute classe attendue : {len(hors)}")
for k in hors:
    print("  ÉCART :", k[:160])
par = Counter()
for k in change:
    for c in inv[k]["peut_changer"]:
        par[c] += 1
print("changés par classe :", dict(par), "; classés « peut changer » :",
      dict(Counter(c for a in inv.values() for c in a["peut_changer"])))
print("\ndétail des changés :")
for k in sorted(change):
    a, b = json.loads(avant[k]), json.loads(apres[k])
    gagnes = [i for i in (b["ids"] or []) if i not in (a["ids"] or [])]
    perdus = [i for i in (a["ids"] or []) if i not in (b["ids"] or [])]
    print(f"  {inv[k]['peut_changer']} {k[:110]:110s} erreur {a['erreur']}->{b['erreur']} gagnées {len(gagnes)} perdues {perdus}")
sys.exit(1 if hors else 0)
