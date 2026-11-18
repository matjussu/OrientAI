"""M19 : textes internes recopiables, dans les définitions de champ (table champ) et les raisons (table valeur).
Lecture seule. Compte les fiches servies dont une ligne porte le texte."""
import sqlite3, sys
con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
q = lambda s, *a: con.execute(s, a).fetchall()
tables = {r[0] for r in q("SELECT name FROM sqlite_master")}
print("table insertion_ligne dans la base :", "insertion_ligne" in tables)
for motif in ("insertion_ligne", "mesure du 17/11", "Paris, Créteil et Versailles", "Le niveau réel en maths", "Pas la chance"):
    for champ, col in q("SELECT champ, CASE WHEN definition LIKE ? THEN 'definition' ELSE 'ne_dit_pas' END FROM champ "
                        "WHERE definition LIKE ? OR ne_dit_pas LIKE ?", f"%{motif}%", f"%{motif}%", f"%{motif}%"):
        n = q("SELECT count(DISTINCT id) FROM valeur WHERE champ = ? AND statut='disponible'", champ)[0][0]
        print(f"« {motif} » dans {col} de {champ} : {n} fiches avec une valeur disponible de ce champ")
for motif in ("page publique non relevée", "jeu Parcoursup", "jeu apprentissage", "étape B-1", "cartographie Parcoursup",
              "lieu d'enseignement dans le jeu Onisep", "en cours de relecture", "UAI"):
    print(f"raison contenant « {motif} » :", q("SELECT count(*), count(DISTINCT id) FROM valeur WHERE raison LIKE ?", f"%{motif}%")[0])
print("fiches servies :", q("SELECT count(*) FROM formation")[0][0])
# Compte « N autres chiffres » : la notion « cout » est retirée du compte (src/v2/outils.py:2127) ; une fiche dont le
# coût n'a que sa ligne de notion (non disponible) a une ligne de détail non comptée.
print("fiches dont le champ cout est non disponible :", q("SELECT count(DISTINCT id) FROM valeur WHERE champ='cout' AND statut='non_disponible'")[0][0],
      "; disponible :", q("SELECT count(DISTINCT id) FROM valeur WHERE champ='cout' AND statut='disponible'")[0][0])
