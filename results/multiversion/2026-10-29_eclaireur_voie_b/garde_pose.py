"""Exigence d'artefact sur la 1re conversation du banc (règle de Matteo 13779), pour (b) : au moins un tour y a fait
l'appel qui pose les jetons avec l'effort « low » envoyé et son contrôle tracé. Appelé une fois par `jouer.sh`, après la
1re conversation de (b) (`V2RB.arret` vérifie le reste à chaque conversation). Rend 1 sinon.
Usage : python3 garde_pose.py <fichier jsonl de v2rb> <conversation>
"""
import json
import sys

fichier, conv = sys.argv[1], sys.argv[2]
poses = [(x.get("trace") or {}).get("pose_jetons") or {} for x in map(json.loads, open(fichier, encoding="utf-8"))
         if x["id"] == conv]
if not any(p.get("appel") and p.get("effort_envoye") == "low" and ("ok" in p or p.get("repli")) for p in poses):
    print(f"ARRÊT : aucun appel qui pose les jetons fait avec l'effort low envoyé dans {conv}, 1re conversation du banc")
    sys.exit(1)
