"""Retire les rejets R1 des BUT (decision de Matteo, terminal de Claudette 2, 22/10 ; Jarvis 13404)."""
import sys
chemin = sys.argv[1]
NOTE = "appliquée aux BUT et au DCG, 13393"
with open(chemin, encoding="utf-8", newline="") as f:
    lignes = f.readlines()
garde, retire = [], []
for l in lignes:
    (retire if l.startswith("dn:but:") and NOTE in l and ";rejete;" in l else garde).append(l)
assert len(retire) == 37, len(retire)
assert all(l.split(";")[0].split(" PARCOURS")[0] in (
    "dn:but:TECHNIQUES DE COMMERCIALISATION",
    "dn:but:GESTION ADMINISTRATIVE ET COMMERCIALE DES ORGANISATIONS") for l in retire)
with open(chemin, "w", encoding="utf-8", newline="") as f:
    f.writelines(garde)
print(f"retirees {len(retire)}, gardees {len(garde)}")
