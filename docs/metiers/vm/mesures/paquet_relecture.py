"""Paquet de relecture de la vague métiers pour Matteo (iPhone : un bloc par lien, aucun tableau large).

Lecture seule. Usage : python docs/metiers/vm/mesures/paquet_relecture.py <base VM> <sortie.md>
Contenu, demandé par Jarvis le 17/11 (ordre 2026-11-16-2350) :
1. la règle proposée « licence pro vers métier de niveau d'accès inférieur à bac+2 : rejeté », et sa mesure sur les
   décisions passées de Matteo (liens accessible_avec depuis un diplôme, statut valide ou rejete) ;
2. un tirage de 20 liens L3 (licence pro de la vague 2 vers métier), graine 20261117, 15 au-dessus du seuil et 5 en
   dessous, chacun avec ce que la règle en ferait ;
3. les liens encore `propose` hors L3 (L4), par diplôme.
"""
from __future__ import annotations

import json
import random
import sqlite3
import sys
from collections import Counter, defaultdict

GRAINE = 20261117
SOUS_BAC2 = {"bac ou équivalent", "CAP ou équivalent", "CAP ou équivalent + 1 an", "3E", "bac + 1"}
URL = "https://www.onisep.fr/http/redirection/metier/slug/{}"


def main(base: str, sortie: str) -> None:
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    attr = {n: json.loads(a or "{}") for n, a in con.execute(
        "SELECT noeud_id, attributs_json FROM noeud WHERE type_noeud = 'metier'")}
    lib = dict(con.execute("SELECT noeud_id, libelle FROM noeud"))
    niveau_dn = dict(con.execute("SELECT noeud_id, type_formation FROM noeud WHERE type_noeud = 'diplome_national'"))
    niv = lambda m: (attr[m].get("niveau_acces") or {}).get("libelle") or "non dit"  # noqa: E731

    # 1. Mesure de la règle sur les décisions passées.
    decisions = Counter()
    for de, vers, st in con.execute("SELECT de, vers, statut FROM lien WHERE nature = 'accessible_avec' AND de LIKE "
                                    "'dn:%' AND de NOT LIKE 'dn:lp:%' AND statut IN ('valide', 'rejete')"):
        decisions[(st, niv(vers) in SOUS_BAC2)] += 1
    l3 = [(de, vers, preuve) for de, vers, preuve in con.execute(
        "SELECT de, vers, preuve FROM lien WHERE nature = 'accessible_avec' AND de LIKE 'dn:lp:%' ORDER BY de, vers")]
    l3_sous = [x for x in l3 if niv(x[1]) in SOUS_BAC2]
    l4 = [(de, vers) for de, vers in con.execute(
        "SELECT de, vers FROM lien WHERE nature = 'accessible_avec' AND statut = 'propose' AND de NOT LIKE 'dn:lp:%' "
        "ORDER BY de, vers")]

    rng = random.Random(GRAINE)
    dessus = [x for x in l3 if niv(x[1]) not in SOUS_BAC2]
    tirage = rng.sample(dessus, min(15, len(dessus))) + rng.sample(l3_sous, min(5, len(l3_sous)))

    o = ["# Relecture vague métiers : 3 décisions", "",
         "Pour Matteo, à lire sur iPhone. Coche oui ou non sous chaque bloc. Rien de tout cela n'est visible des élèves "
         "tant que tu n'as pas décidé : ces liens sont « proposés ».", "",
         f"Base lue : `{base.rsplit('/', 2)[-2]}`. Graine du tirage : {GRAINE}. Rejouer : "
         "`python docs/metiers/vm/mesures/paquet_relecture.py <base> <sortie>`.", "",
         "## 1. Une règle pour les licences pro", "",
         f"La vague 2 a ajouté des licences pro. L'Onisep les cite comme formation minimale de certains métiers : cela "
         f"fait {len(l3)} liens licence pro vers métier, aujourd'hui invisibles.", "",
         "Règle proposée : **un lien licence pro vers un métier de niveau d'accès inférieur à bac+2 est rejeté ; les "
         "autres sont validés**, si le tirage de la partie 2 te convient.", "",
         "Pourquoi : c'est ce que tu as décidé jusqu'ici, lien par lien.", "",
         f"- Liens que tu as rejetés : {decisions[('rejete', True)] + decisions[('rejete', False)]}, dont "
         f"{decisions[('rejete', True)]} vers un métier de niveau inférieur à bac+2.",
         f"- Liens que tu as validés : {decisions[('valide', True)] + decisions[('valide', False)]}, dont "
         f"{decisions[('valide', True)]} seulement vers un métier de niveau inférieur à bac+2.", "",
         f"Effet sur les licences pro : {len(l3) - len(l3_sous)} liens validés, {len(l3_sous)} rejetés.", "",
         "- [ ] oui, j'adopte la règle", "- [ ] non, je veux relire les liens un par un", "",
         "## 2. Vingt liens tirés au hasard", "",
         "Chaque bloc : la licence pro, le métier, son niveau d'accès selon l'Onisep, ce que la règle en ferait.", ""]
    for k, (de, vers, preuve) in enumerate(tirage, 1):
        met = vers.split(":", 1)[1]
        regle = "rejeté (niveau inférieur à bac+2)" if niv(vers) in SOUS_BAC2 else "validé"
        titre = preuve.split(" « ", 1)[1].split(" » ", 1)[0] if " « " in preuve else lib[de]
        o += [f"### {k}. {titre}", f"Métier : {lib[vers]} ([fiche Onisep]({URL.format(met)}))",
              f"Niveau d'accès : {niv(vers)}", f"La règle : {regle}", f"Source : {preuve.split(' ; ')[0]}", "",
              "- [ ] d'accord avec la règle", "- [ ] pas d'accord", ""]
    par_dn = defaultdict(list)
    for de, vers in l4:
        par_dn[de].append(vers)
    o += ["## 3. Liens déjà construits, jamais relus", "",
          f"{len(l4)} liens sur {len(par_dn)} diplômes, en attente depuis les lots d'octobre.", ""]
    for de, metiers in sorted(par_dn.items()):
        o += [f"### {niveau_dn.get(de) or ''} « {lib[de]} »".replace("### ", "### ", 1).replace("###  ", "### ")]
        for vers in metiers:
            met = vers.split(":", 1)[1]
            o += [f"- {lib[vers]}, niveau {niv(vers)} ([fiche]({URL.format(met)})) : [ ] oui [ ] non"]
        o += [""]
    open(sortie, "w", encoding="utf-8").write("\n".join(o))
    print({"l3": len(l3), "l3_sous_bac2": len(l3_sous), "l4": len(l4), "l4_diplomes": len(par_dn),
           "decisions": {f"{s}_{'sous' if b else 'dessus'}": n for (s, b), n in decisions.items()}})


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
