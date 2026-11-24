"""Écrit RENDUS.md depuis rendus_avant.json et rendus_apres.json. Usage : python ecrire_rendus.py <dossier du lot>."""
import json, sys
from pathlib import Path
d = Path(sys.argv[1])
a = json.load(open(d / "sondes/rendus_avant.json"))["rendus"]
b = json.load(open(d / "sondes/rendus_apres.json"))["rendus"]
out = ["# Rendus avant et après (B589), pour la relecture indépendante", "",
       "Produits le 24/11 par `sondes/rendus.py` : appels réels du banc du 24/11 (arguments recopiés des traces de",
       "`results/multiversion/2026-11-24_fiches_justes*`) et appels témoins hors sujet, joués hors ligne sur la base servie",
       "6c6761484548. « Avant » : `git archive` de main 0e86132e dans le scratchpad ; « après » : copie de `src/` de la",
       "branche. Hors de l'arbre de travail, aucun serveur. `chercher_connaissance` est joué sans client d'embedding : le",
       "corpus passe en repli lexical, le bloc B589 n'en dépend pas. Contrôle du script : pour chaque appel, le texte",
       "d'après COMMENCE par le texte d'avant à l'octet (rien n'est changé, seulement ajouté) ; ci-dessous, l'ajout seul.", ""]
for x, y in zip(a, b):
    assert y["texte"].startswith(x["texte"]), x["qid"]
    aj = y["texte"][len(x["texte"]):].strip()
    out += [f"## {x['qid']} : {x['outil']}", "", "Arguments : `" + json.dumps(x["arguments"], ensure_ascii=False) + "`", "",
            f"Avant : {len(x['texte'])} caractères. Ajout : {len(y['texte']) - len(x['texte'])} caractères.", ""]
    out += (["```", aj, "```"] if aj else ["(aucun ajout)"]) + [""]
(d / "RENDUS.md").write_text("\n".join(out), encoding="utf-8")
print(len(a), "appels")
