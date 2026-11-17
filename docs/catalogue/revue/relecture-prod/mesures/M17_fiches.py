"""M17 : fiches servies touchées par chaque sous-défaut santé (base servie, lecture seule)."""
import re, sqlite3, sys
B = sys.argv[1]
con = sqlite3.connect(f"file:{B}?mode=ro", uri=True)
q = lambda s, *a: con.execute(s, a).fetchall()
print("PASS, LAS servies :", q("SELECT type, count(*) FROM formation WHERE type IN ('pass','las') GROUP BY 1"))
# fiches avec places, par université (portée du fait) et type
rows = q("SELECT DISTINCT e.id, f.type, x.portee, x.millesime FROM fait_expose e JOIN formation f ON f.id = e.id "
         "JOIN fait x ON x.fait_id = e.fait_id WHERE e.indicateur LIKE 'capacites_mmopk_%'")
par_u = {}
for fid, t, portee, mill in rows:
    par_u.setdefault(portee, {}).setdefault(t, set()).add(fid)
for u, d in sorted(par_u.items()):
    print(f"  {u}: " + ", ".join(f"{t} {len(s)}" for t, s in d.items()))
ecart = ("Université de Bordeaux", "Nantes Université", "Université de Lille", "Université Sorbonne Paris Nord", "Université de Montpellier")
print("G3-13, fiches des 5 universités à total non additif :",
      len({fid for u, d in par_u.items() if any(u.endswith(e) for e in ecart) for s in d.values() for fid in s}))
# G3-06 : année dans le lien de la fiche contre rentrée des places en base
lien = dict(q("SELECT id, valeur_texte FROM valeur WHERE champ = 'sante.lien_places_mmopk' AND statut = 'disponible'"))
mill = {}
for fid, t, portee, m in rows:
    mill[fid] = m
dec = []
for fid, m in mill.items():
    l = lien.get(fid) or ""
    ans_l = set(re.findall(r"20(2[4-9])", l))
    ans_m = set(re.findall(r"20(2[4-9])", m or ""))
    if ans_l and ans_m and not ans_l & ans_m:
        dec.append((fid, sorted(ans_l), sorted(ans_m)))
print(f"G3-06, fiches avec places dont le lien porte une autre année que les places : {len(dec)} ; ex. {dec[:4]}")
print("   fiches avec places et un lien :", sum(1 for f in mill if f in lien))
# G3-08 : filières candidatables non relevées
r = q("SELECT f.type, v.raison, count(*) FROM valeur v JOIN formation f ON f.id = v.id WHERE v.champ = "
      "'sante.filieres_candidatables' AND v.statut = 'non_disponible' GROUP BY 1,2")
print("G3-08, filières candidatables non disponibles :", r)
# G3-10 : définition du champ
for c in ("passage_mmopk_1_ou_2_ans_national", "passage_mmopk_pass_las_ensemble_national"):
    print("G3-10 champ", c, q("SELECT champ, libelle, definition FROM champ WHERE champ LIKE ?", c[:20] + "%")[:4])
print("\nG3-06 détail :")
for fid, al, am in dec:
    u = next(p for f, t, p, m in rows if f == fid)
    print(f"  {fid} {u[10:]} lien={lien[fid][-70:]} places={mill[fid][:40]}")
