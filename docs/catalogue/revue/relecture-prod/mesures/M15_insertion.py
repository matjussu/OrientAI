"""M15 : insertion. Lecture seule."""
import json, re, sqlite3, sys
from collections import Counter, defaultdict
con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
typ = dict(con.execute("SELECT id, type FROM formation")); intit = dict(con.execute("SELECT id, intitule FROM formation"))
rows = defaultdict(list)
for r in con.execute("SELECT id, dispositif, promotion, regime, etablissement, diplome, taux_emploi_6m, taux_emploi_12m, "
                     "taux_poursuite_etudes, taux_emploi_salarie_fr_12m, perimetre_json FROM insertion_lue"):
    rows[r[0]].append(r)
dup = {}
for i, rs in rows.items():
    g = defaultdict(list)
    for r in rs: g[(r[1], r[2], r[3], r[4], r[5])].append(r)
    d = [k for k, v in g.items() if len(v) > 1 and len({x[6:10] for x in v}) > 1]
    if d: dup[i] = (d, g)
print("fiches avec au moins deux lignes d'insertion au même libellé (dispositif, promotion, régime, établissement, diplôme) et des chiffres différents :",
      len(dup), Counter(typ[i] for i in dup).most_common(), Counter(i.split(':')[0] for i in dup).most_common())
ex = next(iter(dup)); k = dup[ex][0][0]
print("   ex.", ex, [json.loads(x[10] or '{}').get('code_formation_apprentissage') or json.loads(x[10] or '{}').get('code_formation_diplome') or x[10][:80] for x in dup[ex][1][k]])
cles = Counter()
for i, (d, g) in dup.items():
    for kk in d:
        for x in g[kk]:
            cles.update([tuple(sorted(json.loads(x[10] or '{}').keys()))])
print("   clés du périmètre des lignes doublées :", cles.most_common(3))
# BUT : motif InserSup ne publie pas, alors qu'une ligne InserSup de la même mention existe en base sur une autre fiche
mot = "InserSup ne publie pas ce diplôme pour cet établissement"
but = [i for i, in con.execute("SELECT id FROM valeur WHERE champ='insertion' AND statut='non_disponible' AND raison LIKE ?", (mot + "%",))]
print("fiches au motif « InserSup ne publie pas ce diplôme pour cet établissement » :", len(but), Counter(typ[i] for i in but).most_common())
ins = [r for rs in rows.values() for r in rs if r[1] == "InserSup"]
par_dipl = defaultdict(set)
for r in ins: par_dipl[(r[5] or "").upper()].add((r[4], r[0]))
com = dict(con.execute("SELECT id, commune FROM lieu WHERE rang=1"))
fil = dict(con.execute("SELECT id, filiere FROM formation"))
sus = []
for i in [x for x in but if typ[x] == "but"]:
    f = (fil[i] or "").upper()
    for dip, s in par_dipl.items():
        if f and f[:25] in dip:
            for etab, autre in s:
                c = (com.get(i) or "").split()[0] if com.get(i) else ""
                if c and c.lower() in (etab or "").lower() and autre != i:
                    sus.append((i, com.get(i), etab, autre))
print("BUT au motif dont une ligne InserSup de la même mention, d'une université nommée par la commune de la fiche, est rattachée à une autre fiche :",
      len({x[0] for x in sus}))
for x in sorted(set(sus))[:8]: print("   ", x)
vet = [i for i in typ if intit[i].startswith("Formation Bac+6")]
print("fiches « Formation Bac+6 » :", len(vet), [(i, r) for i in vet for r, in con.execute("SELECT raison FROM valeur WHERE id=? AND champ='insertion'", (i,))][:3])
