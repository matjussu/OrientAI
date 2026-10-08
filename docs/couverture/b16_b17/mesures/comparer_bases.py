"""B16 et B17 : non-régression de la base (critères 2 et 6 de CONCEPTION-b16-b17.md, section 4), lecture seule.

Compare la base de prod d'avant (0174aadc8313) et la base du lot :
- `rangement_lu` : identique ;
- liens `releve_de` : ceux qui apparaissent ou disparaissent, rangés par cas (certificat vers dn:cs, CIEL vers son SN,
  autre) ;
- `insertion_lue` et la valeur résumée `insertion` : fiches dont les lignes changent, rangées CIEL ou non ;
- fiches qui atteignent un métier (un pas `releve_de` puis `metier_lu`, comme l'outil `metiers`) : celles qui gagnent
  ou perdent, rangées certificat ou non.

    python3 docs/couverture/b16_b17/mesures/comparer_bases.py <base_avant> <base_apres> > <sortie.json>
"""
import json
import sqlite3
import sys

avant, apres = (sqlite3.connect(f"file:{p}?mode=ro", uri=True) for p in sys.argv[1:3])
CIEL = "Cybersécurité, Informatique et réseaux, ELectronique - Option%"
CS = "Certificat de Spécialisation%"


def ids(con, sql, *a):
    return {r[0] for r in con.execute(sql, a)}


ciel = ids(apres, "SELECT id FROM formation WHERE filiere LIKE ?", CIEL)
ciel_scol = ids(apres, "SELECT id FROM formation WHERE filiere LIKE ? AND apprentissage = 0", CIEL)
cs = ids(apres, "SELECT id FROM formation WHERE intitule LIKE ?", CS)
assert ids(avant, "SELECT id FROM formation") == ids(apres, "SELECT id FROM formation"), "fiches différentes"
out = {"fiches": len(ids(apres, "SELECT id FROM formation")), "ciel": len(ciel), "ciel_voie_scolaire": len(ciel_scol),
       "certificats": len(cs)}

q = "SELECT * FROM rangement_lu ORDER BY 1, 2, 3, 4"
out["rangement_lu_identique"] = avant.execute(q).fetchall() == apres.execute(q).fetchall()

q = "SELECT de, vers, regle_id, statut FROM lien WHERE nature = 'releve_de'"
la, lb = set(avant.execute(q).fetchall()), set(apres.execute(q).fetchall())
def cas(x):
    if x[0] in cs and x[1].startswith("dn:cs:"):
        return "certificat vers dn:cs"
    if x[0] in ciel_scol and x[2] == "uai_specialite_predecesseur":
        return "CIEL vers son SN (prédécesseur)"
    return "autre"
out["releve_de_nouveaux"] = {}
for x in sorted(lb - la):
    out["releve_de_nouveaux"][cas(x)] = out["releve_de_nouveaux"].get(cas(x), 0) + 1
out["releve_de_retires"] = len(la - lb)
out["releve_de_nouveaux_autres_exemples"] = [x for x in sorted(lb - la) if cas(x) == "autre"][:5]

q = "SELECT * FROM insertion_lue ORDER BY id, rang"
def par_id(con, sql):
    d = {}
    for r in con.execute(sql):
        d.setdefault(r[0], []).append(tuple(r))
    return d
ia, ib = par_id(avant, q), par_id(apres, q)
changees = {i for i in set(ia) | set(ib) if ia.get(i) != ib.get(i)}
q = "SELECT id, statut, valeur_num, valeur_texte, raison, rattachement FROM valeur WHERE champ = 'insertion'"
va, vb = par_id(avant, q), par_id(apres, q)
resumes = {i for i in set(va) | set(vb) if va.get(i) != vb.get(i)}
out["insertion_lue_fiches_changees"] = len(changees)
out["insertion_lue_changees_hors_ciel_scolaire"] = sorted(changees - ciel_scol)[:5]
out["insertion_resume_changes"] = len(resumes)
out["insertion_resume_changes_hors_ciel"] = sorted(resumes - ciel)[:5]
out["ciel_scolaire_avec_un_taux"] = {o: len(ids(apres, (
    "SELECT DISTINCT i.id FROM insertion_lue i JOIN formation f ON f.id = i.id WHERE f.filiere LIKE ? AND "
    "f.apprentissage = 0 AND coalesce(i.taux_emploi_6m, i.taux_emploi_12m, i.taux_poursuite_etudes) IS NOT NULL"),
    CIEL[:-1] + f" {o}%")) for o in "AB"}
out["ciel_apprentissage_avec_insertion"] = len(ids(apres, "SELECT DISTINCT i.id FROM insertion_lue i JOIN formation f "
                                                   "ON f.id = i.id WHERE f.filiere LIKE ? AND f.apprentissage = 1", CIEL))
out["raisons_ciel_sans_taux"] = dict(apres.execute(
    "SELECT raison, count(*) FROM valeur v JOIN formation f ON f.id = v.id WHERE v.champ = 'insertion' AND "
    "v.statut = 'non_disponible' AND f.filiere LIKE ? GROUP BY raison", (CIEL,)).fetchall())

q = ("SELECT DISTINCT l.de FROM lien_lu l JOIN metier_lu m ON m.de = l.vers WHERE l.nature = 'releve_de'")
ma, mb = ids(avant, q), ids(apres, q)
out["avec_metier"] = {"avant": len(ma), "apres": len(mb), "gagnent": len(mb - ma), "gagnent_hors_certificats":
                      sorted((mb - ma) - cs)[:5], "perdent": sorted(ma - mb)[:5],
                      "certificats_avec_metier": len(mb & cs)}
q = "SELECT de, metier FROM metier_lu"
out["metier_lu"] = {"nouveaux": sorted(set(apres.execute(q).fetchall()) - set(avant.execute(q).fetchall())),
                    "retires": sorted(set(avant.execute(q).fetchall()) - set(apres.execute(q).fetchall()))}
# Toutes les tables de données : lignes ajoutées ou retirées hors du périmètre du lot (fiches CIEL, noeuds dn:cs:, métier
# créé MET.298, lignes InserJeunes) ; la reconstruction de B-1 et B-2 rejoue le code du jour sur les entrées du 02/10.
out["tables"] = {}
for t in ("formation", "valeur", "lieu", "alternance_lien", "fait", "noeud", "identifiant"):
    ra, rb = set(avant.execute(f"SELECT * FROM {t}").fetchall()), set(apres.execute(f"SELECT * FROM {t}").fetchall())
    hors = [x for x in (ra - rb) | (rb - ra)
            if not (str(x[0]) in ciel or str(x[0]).startswith(("dn:cs:", "met:MET.298", "de:inserjeunes:")))]
    out["tables"][t] = {"retirees": len(ra - rb), "ajoutees": len(rb - ra), "hors_perimetre": len(hors),
                        "exemples_hors": [list(map(str, x))[:4] for x in hors[:3]]}
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
