"""Contrôle de la page de rendu : chaque chiffre et chaque lien affichés viennent de la base C (rien d'inventé).

    python docs/forme/mesures/controle_page.py [chemin.html]     # exit 1 au premier écart

Falsification (règle 9) : `FORME_SABOTAGE=chiffre_invente FORME_SORTIE=/tmp/x.html python page_rendu.py` ajoute 1 à
chaque chiffre ; ce contrôle doit alors rougir. Une page sans aucun chiffre contrôlé rougit aussi (preuve sur zéro
élément).
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import regle_forme as rf  # noqa: E402
from page_rendu import SORTIE, URL_MM  # noqa: E402


def main() -> int:
    chemin = Path(sys.argv[1]) if len(sys.argv) > 1 else SORTIE
    brut = re.search(r"const DONNEES = (\{.*?\});\n", chemin.read_text(encoding="utf-8"), re.S).group(1)
    donnees = json.loads(brut.replace("<\\/", "</"))
    c = sqlite3.connect(rf.BASE)
    chiffres = liens = 0
    ecarts = []
    for e in donnees["exemples"]:
        for g in (e.get("bloc") or {}).get("groupes", []):
            for l in g["lignes"]:
                f = c.execute("select espace, identifiant_source, uai, lien_officiel, intitule from formation where id = ?",
                              (l["id"],)).fetchone()
                if not f:
                    ecarts.append(f"{l['id']} absent de la base")
                    continue
                attendu = URL_MM.format(uai=f[2], ifc=f[1]) if f[0] == "mm" else f[3]
                liens += 1
                if l["lien"] != attendu:
                    ecarts.append(f"{l['id']} lien {l['lien']} au lieu de {attendu}")
                for v in l["valeurs"]:
                    if not v:
                        continue
                    r = c.execute("select valeur_num, valeur_texte from valeur where id = ? and champ = ? and session = ?",
                                  (l["id"], v["champ"], v["session"])).fetchone()
                    chiffres += 1
                    if not r or (r[0] if r[0] is not None else r[1]) != v["brut"]:
                        ecarts.append(f"{e['id']} {l['id']} {v['champ']}@{v['session']} : page {v['brut']}, base {r}")
    print(f"{chiffres} chiffres et {liens} liens contrôlés contre la base, {len(ecarts)} écart(s)")
    for x in ecarts[:10]:
        print("  ", x)
    if chiffres == 0 or liens == 0:
        print("aucun chiffre ou aucun lien contrôlé : la preuve porte sur zéro élément")
        return 1
    return 1 if ecarts else 0


if __name__ == "__main__":
    sys.exit(main())
