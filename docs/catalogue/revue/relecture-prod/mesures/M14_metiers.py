"""M14 : (a) liens master -> métier (formation minimale Onisep, vue metier_lu) dont le métier a un niveau d'accès
Onisep inférieur au master ; (b) métiers dont le compte « cite N formations minimales, dont K dans ma base » ne se
recoupe pas avec les listes rendues (liens rejetés ni comptés ni listés) ; (c) métiers sous deux identifiants."""
import sqlite3, collections, json, re
from pathlib import Path
B = Path.home() / "projets/.orientia-bases-ref/train1_0cf2d76283bc.sqlite"
con = sqlite3.connect(f"file:{B}?mode=ro", uri=True)
niv = dict(con.execute("SELECT portee, valeur_texte FROM fait_metier_lu WHERE indicateur='niveau_acces_metier'"))
print("niveaux d'accès :", collections.Counter(niv.values()).most_common())
ml = con.execute("SELECT de, niveau, metier FROM metier_lu WHERE regle_id='onisep_formation_min_requise'").fetchall()
print("liens formation minimale (vue lue) par niveau du diplôme :", collections.Counter(n for _, n, _ in ml).most_common())
master = [(d, m) for d, n, m in ml if n == "master"]
bas = collections.Counter(niv.get(m) for d, m in master)
print("liens master -> métier :", len(master), "; par niveau d'accès du métier :", bas.most_common())
sous = [(d, m) for d, m in master if niv.get(m) and re.search(r"bac \+ ?[1-4]\b|CAP|bac\b(?! \+)", niv[m])]
print("dont métier d'accès sous bac + 5 :", len(sous), "liens ;", len({m for _, m in sous}), "métiers ;", len({d for d, _ in sous}), "masters (noeuds)")
# (b) liens rejetés
rej = con.execute("SELECT l.vers, d.type_formation FROM lien l JOIN noeud d ON d.noeud_id=l.de JOIN noeud m ON m.noeud_id=l.vers "
                  "WHERE l.nature='accessible_avec' AND m.type_noeud='metier' AND l.statut='rejete' AND l.regle_id='onisep_formation_min_requise'").fetchall()
print("liens formation minimale rejetés :", len(rej), "; métiers touchés :", len({v for v, _ in rej}), "; par niveau du diplôme :", collections.Counter(t for _, t in rej).most_common(6))
# (c) même libellé de métier, plusieurs noeuds
lib = collections.defaultdict(set)
for nid, l in con.execute("SELECT noeud_id, libelle FROM noeud WHERE type_noeud='metier'"):
    lib[l].add(nid)
d = {l: s for l, s in lib.items() if len(s) > 1}
print("libellés de métier portés par plusieurs noeuds :", len(d), "; noeuds :", sum(len(s) for s in d.values()), "; ex.", list(d.items())[:2])
