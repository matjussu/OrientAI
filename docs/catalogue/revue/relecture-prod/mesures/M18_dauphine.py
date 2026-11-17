"""M18 : fiches du site de Dauphine (règle site_dauphine_2026) touchées par chaque constat."""
import sqlite3, sys
con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
D = "f.id IN (SELECT noeud_id FROM noeud WHERE cree_par_regle = 'site_dauphine_2026')"
q = lambda sql: con.execute(sql).fetchall()  # noqa: E731
print("fiches Dauphine :", q(f"SELECT count(*) FROM formation f WHERE {D}"))
reg = dict(q(f"SELECT f.id, v.valeur_texte FROM formation f JOIN valeur v ON v.id = f.id AND v.champ = 'site_regime' WHERE {D}"))
app = dict(q(f"SELECT f.id, f.apprentissage FROM formation f WHERE {D}"))
alt = dict(q(f"SELECT f.id, v.valeur_texte FROM formation f JOIN valeur v ON v.id = f.id AND v.champ = 'site_alternance' WHERE {D}"))
a1 = [i for i, a in app.items() if a == 1]
print("apprentissage=1 (en-tête « en apprentissage ») :", len(a1))
print("  dont régime qui contient « initiale » :", sum("initiale" in (reg.get(i) or "").lower() for i in a1))
print("  dont régime absent :", sum(i not in reg for i in a1))
print("  régimes distincts :", sorted({reg.get(i) for i in a1}, key=str))
a0 = [i for i, a in app.items() if a == 0]
print("apprentissage=0 avec régime qui cite alternance/apprentissage/work-based :",
      [(i, reg[i]) for i in a0 if i in reg and any(k in reg[i].lower() for k in ("altern", "apprenti", "work-based"))])
print("site_alternance posée :", len(alt), "; = apprentissage=1 :", set(alt) == set(a1))
cand = q(f"SELECT count(*), sum(v.valeur_texte LIKE '%dates citées%') FROM formation f JOIN valeur v ON v.id = f.id "
         f"AND v.champ = 'site_candidature' WHERE {D}")
print("site_candidature (fiches, dont avec dates) :", cand)
import re
sans_annee = 0
for (t,) in q(f"SELECT v.valeur_texte FROM formation f JOIN valeur v ON v.id = f.id AND v.champ = 'site_candidature' WHERE {D} AND v.valeur_texte LIKE '%dates citées%'"):
    if not re.search(r"20\d\d", t.split("dates citées", 1)[1]):
        sans_annee += 1
print("  dont dates sans aucune année :", sans_annee)
# champs rendus par leur nombre seul alors que le texte porte les intitulés (format_d._valeur_lisible)
for ch in ("site_programme_ue", "site_metiers", "site_metiers_onisep", "site_capacite", "site_ects"):
    print(ch, q(f"SELECT count(*), sum(v.valeur_num IS NOT NULL AND v.valeur_texte IS NOT NULL) FROM formation f JOIN valeur v "
                f"ON v.id = f.id AND v.champ = '{ch}' WHERE {D} AND v.statut = 'disponible'"))
print("toutes fiches de la base : valeurs à nombre ET texte, par champ :",
      q("SELECT champ, count(*) FROM valeur WHERE statut = 'disponible' AND valeur_num IS NOT NULL AND valeur_texte IS NOT NULL GROUP BY 1 ORDER BY 2 DESC LIMIT 15"))
print("lieu Dauphine sans département :", q(f"SELECT count(DISTINCT f.id) FROM formation f JOIN lieu l ON l.id = f.id AND l.rang = 1 WHERE {D} AND l.code_departement IS NULL"))
print("en-tête « Commune (None) » (lieu.departement vide, commune posée), par espace :",
      q("SELECT f.espace, count(DISTINCT f.id) FROM formation f JOIN lieu l ON l.id = f.id AND l.rang = 1 "
        "WHERE l.departement IS NULL AND l.commune IS NOT NULL GROUP BY 1"))
