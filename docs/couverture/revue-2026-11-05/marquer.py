"""Marque chaque ligne de tableau d'un backlog avec son statut revérifié (inventaire.json), sans rien réécrire d'autre.

Le marqueur est posé en tête de la 2e cellule (moteur : « Sujet ») ou de la 1re (site : « Item »). La ligne visée est
retrouvée par son numéro dans le fichier de origin/main ET contrôlée par son contenu (identifiant ou début d'item) :
un décalage fait échouer le script au lieu de marquer la mauvaise ligne.
Usage : python marquer.py <inventaire.json> <moteur|site> <BACKLOG.md à modifier en place>
"""
import json
import unicodedata
import re
import sys

LIB = {"ouverte": "ouverte", "faite": "faite", "perimee": "périmée", "doublon": "doublon", "decision": "décision attendue",
       "non_reverifiee": "non revérifiée"}
inv, quel, chemin = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
lignes = open(chemin).read().split("\n")
rows = inv["moteur"] if quel == "moteur" else inv["site"]
ORIG = {r["line"]: r["cells"][0] for r in json.load(open(sys.argv[4]))} if len(sys.argv) > 4 else {}
n = 0
for r in rows:
    i = r["ligne"] - 1
    l = lignes[i]
    assert l.startswith("|"), (r["ligne"], l[:80])
    cel = re.split(r"(?<!\\)\|", l)
    # cel[0] = "" avant la 1re barre ; cible : cellule 2 (moteur) ou 1 (site)
    k = 2 if quel == "moteur" else 1
    if quel == "moteur":
        norm = lambda x: re.sub(r"\W+", "", unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode()).lower()  # noqa: E731
        a, b = norm(cel[1]), norm(r["id"])
        assert a and (a == b or a in b or b in a), (r["ligne"], cel[1], r["id"])
    else:
        # Les vérificateurs ont paraphrasé les items du site : le contrôle compare au texte d'origine extrait de
        # origin/main (s_rows.json, même fichier, même numéro de ligne), pas à leur paraphrase.
        orig = ORIG[r["ligne"]]
        assert cel[1].strip() == orig.strip(), (r["ligne"], cel[1][:60], orig[:60])
    marque = f"**[{LIB[r['statut']]}, 05/11]** "
    assert "05/11]**" not in cel[k], ("déjà marquée", r["ligne"])
    cel[k] = " " + marque + cel[k].lstrip()
    lignes[i] = "|".join(cel)
    n += 1
open(chemin, "w").write("\n".join(lignes))
print(f"{quel} : {n} lignes marquées")
