"""M12 : ligne « Diplôme » de lire_fiche (outils.py _nature_diplome -> metiers._ce_qu_est). Lecture seule."""
import json, sqlite3, sys
from collections import Counter, defaultdict
con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
attr = {}
for n, a in con.execute("SELECT noeud_id, attributs_json FROM noeud WHERE type_noeud='diplome_national'"):
    d = json.loads(a or "{}").get("diplome")
    if d: attr[n] = d
lien = defaultdict(list)
for de, vers in con.execute("SELECT de, vers FROM lien_lu WHERE nature='releve_de' AND type_vers='diplome_national'"):
    if vers in attr: lien[de].append(vers)
typ = dict(con.execute("SELECT id, type FROM formation")); intit = dict(con.execute("SELECT id, intitule FROM formation"))
avec = {i for i in typ if lien.get(i)}
print("fiches servies avec une ligne Diplôme :", len(avec), "sur", len(typ))
sans = Counter(typ[i] for i in typ if i not in avec); tot = Counter(typ.values())
print("types sans aucune ligne Diplôme (fiches sans / total) :", [(t, sans[t], tot[t]) for t in sorted(tot) if sans[t] == tot[t]])
print("types partiellement couverts :", [(t, sans[t], tot[t]) for t in sorted(tot) if 0 < sans[t] < tot[t]])
multi = [i for i in avec if any(isinstance(attr[n]["duree"], list) and len(attr[n]["duree"]) > 1 for n in lien[i])]
print("fiches dont la durée affichée est une répartition nationale (plusieurs durées) :", len(multi), Counter(typ[i] for i in multi).most_common(10))
multi_niv = [i for i in avec if any(isinstance(attr[n]["niveau_sortie"], list) and len(attr[n]["niveau_sortie"]) > 1 for n in lien[i])]
print("fiches dont le niveau affiché est une répartition :", len(multi_niv))
cs = [i for i in avec if any(n.startswith("dn:cs:") for n in lien[i])]
cs_b1 = [i for i in cs if any("bac + 1" in json.dumps(attr[n]["niveau_sortie"], ensure_ascii=False) for n in lien[i] if n.startswith("dn:cs:"))]
print("fiches CS reliées à un dn:cs: :", len(cs), "; avec « niveau de sortie : bac + 1 » :", len(cs_b1),
      "; noeuds dn:cs: :", len([n for n in attr if n.startswith('dn:cs:')]))
iep = [i for i in avec if "dn:iep:BACHELOR DE SCIENCES PO" in lien[i]]
iep_d = [i for i in iep if "double" in intit[i].lower()]
print("fiches reliées au bachelor de Sciences Po :", len(iep), "; dont intitulé « double » :", len(iep_d),
      "; durée du noeud :", attr.get("dn:iep:BACHELOR DE SCIENCES PO", {}).get("duree"))
print("   ", [(i, intit[i][:60]) for i in iep_d[:15]])
