"""Relecture simulée des lignes L6 à L8 (B15) sur une COPIE de la base : jamais une décision."""
import shutil, sqlite3, sys
base, copie = sys.argv[1], sys.argv[2]
shutil.copyfile(base, copie)
con = sqlite3.connect(copie)
n = con.execute("UPDATE lien SET statut = 'valide', relu_par = 'simulation', relu_le = '2026-10-08' WHERE statut = "
                "'propose' AND motif IN ('etapes_relevees.csv:L6', 'etapes_relevees.csv:L7', 'etapes_relevees.csv:L8')").rowcount
con.commit()
print(f"{n} liens propose -> valide")
if n != 8:
    sys.exit("attendu 8 (6 licences + M2E + métier)")
