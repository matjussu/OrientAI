"""Garde après chaque conversation (demande de Jarvis du 29/10, refus 402 de Mistral) : le filtre et l'embedding sont
chez Mistral ; un 402 sur le filtre lève une erreur de tour, un 402 sur l'embedding devient une erreur d'OUTIL, que le
modèle lit sans que le tour échoue. Rend 1 si un tour de la conversation porte un refus de paiement, dans son erreur
ou dans celle d'un outil.
Usage : python3 garde_402.py <fichier jsonl> <conversation>
"""
import json
import re
import sys

REFUS = re.compile(r"\b402\b.{0,80}(payment|paiement|limit|capped|quota)|(payment required|usage limit|capped)",
                   re.IGNORECASE)
fichier, conv = sys.argv[1], sys.argv[2]
trouves = []
for x in map(json.loads, open(fichier, encoding="utf-8")):
    if x["id"] != conv:
        continue
    morceaux = [x.get("error") or ""] + [str(o.get("erreur") or "") for o in (x.get("trace") or {}).get("outils") or []]
    if any(REFUS.search(m) for m in morceaux):
        trouves.append(f"{x['id']}.{x['turn']}")
if trouves:
    print(f"ARRÊT : refus de paiement (402) dans {', '.join(trouves)}")
    sys.exit(1)
