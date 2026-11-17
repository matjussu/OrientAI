"""Test d'accès par le diplôme (relecture du 17/11, B451) : pour CHAQUE type de diplôme relié à des métiers, une fiche
qui en relève (`metiers(id=...)`) et le diplôme par son libellé (`metiers(mention=...)`) doivent rendre ses métiers.
Lecture seule, 0 appel payant. Usage : python docs/metiers/vm/mesures/test_acces_diplomes.py <base>"""
import sys, sqlite3
sys.path.insert(0, ".")
from src.v2.outils import Outils

base = sys.argv[1]
o = Outils(base, conversation=True, fil=True, l4=True); o.activer_metiers(v06=True)
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
types = con.execute("""SELECT n.type_formation, min(lu.de) FROM metier_lu lu JOIN noeud n ON n.noeud_id = lu.de
                       WHERE n.type_noeud = 'diplome_national' GROUP BY 1 ORDER BY 1""").fetchall()
rouges = 0
for typ, dn in types:
    lib = con.execute("SELECT libelle FROM noeud WHERE noeud_id = ?", (dn,)).fetchone()[0]
    fiche = con.execute("SELECT de FROM lien_lu WHERE vers = ? AND nature = 'releve_de' ORDER BY de LIMIT 1", (dn,)).fetchone()
    cases = {}
    for entree, kw in (("id", {"id": fiche[0]} if fiche else None),
                       ("mention", {"mention": lib if typ in ("licence_pro", "bts", "but", "cs", "dcg", "diplome_etat",
                                                              "certificat_capacite", "dts", "efts", "dn_made", "dna",
                                                              "deust", "dejeps", "titre_pro", "iep")
                                    else f"{typ} {lib}"})):
        if kw is None:
            cases[entree] = "ROUGE (aucune fiche de ce diplôme dans lien_lu)"
            rouges += 1
            continue
        r = o.executer("metiers", kw)
        ok = not r.erreur and (r.meta or {}).get("nb", 0) > 0 and "Pas de métiers" not in (r.texte or "")
        cases[entree] = "vert" if ok else f"ROUGE ({(r.texte or '')[:90]!r})"
        rouges += not ok
    print(f"{typ:20s} {dn[:60]:60s} {cases}")
print("rouges :", rouges)
