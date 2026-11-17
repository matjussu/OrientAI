"""Mesure et tirage relu des poursuites d'études Onisep (Idéo-Fiches formations, ODbL), vague 2, AVANT construction.

Départ : la formation Onisep (FOR) portée par un nœud de diplôme national de la base (identifiant `onisep_for`, déjà
posé par le lot métiers). Arrivée : un nœud de diplôme national de la base par son `onisep_for`, ou, pour une licence pro,
la mention normée d'une licence pro née de SISE (« licence pro mention X » -> X). Tirage : random.Random(20261118),
30 liens dont les deux bouts sont en base. Verdict à la main dans RELECTURE-poursuites-onisep.md.
Usage : poursuites_onisep.py <base.sqlite> <Ideo-Fiches formations.xml>
"""
import collections
import json
import random
import re
import sqlite3
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, ".")
from src.collect.insertion import norme_libelle  # noqa: E402


def main():
    con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
    fiches = {x.findtext("identifiant"): x for x in ET.parse(sys.argv[2]).getroot()}
    dn = collections.defaultdict(list)
    for n, v in con.execute("SELECT noeud_id, valeur FROM identifiant WHERE systeme = 'onisep_for'"):
        dn[v].append(n)
    lib = dict(con.execute("SELECT noeud_id, libelle FROM noeud WHERE noeud_id LIKE 'dn:%'"))
    lp = collections.defaultdict(list)
    for fid, f, e in con.execute("SELECT id, filiere, etablissement FROM formation WHERE id LIKE 'univ:s%' "
                                 "AND type_libelle = 'Licence professionnelle'"):
        lp[norme_libelle(f)].append((fid, e))
    liens = []
    for fid, x in sorted(fiches.items()):
        for p in x.iter("formation_poursuite_Etudes"):
            texte = (p.text or "").strip()
            m = re.match(r"licence pro(?:fessionnelle)? mention (.*)$", texte)
            if p.get("id") in dn:
                arrivee = [{"noeud": n, "libelle": lib.get(n)} for n in dn[p.get("id")]]
            elif m and norme_libelle(m.group(1)) in lp:
                k = norme_libelle(m.group(1))
                arrivee = [{"mention_lp": k, "fiches": len(lp[k]), "exemple": lp[k][0]}]
            else:
                continue
            if fid not in dn:
                continue
            liens.append({"depart_for": fid, "depart_onisep": x.findtext("libelle_complet"),
                          "depart_base": [{"noeud": n, "libelle": lib.get(n)} for n in dn[fid]],
                          "arrivee_for": p.get("id"), "arrivee_onisep": texte, "arrivee_base": arrivee})
    tirage = random.Random(20261118).sample(liens, 30)
    json.dump({"liens_deux_bouts": len(liens), "tirage": tirage}, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
