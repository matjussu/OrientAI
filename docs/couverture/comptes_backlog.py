"""Comptes du backlog (`docs/couverture/BACKLOG.md`) par famille et statut, lus dans les étiquettes des cellules de
numéro (« | B123 · F2 · ouvert | »). Ce sont eux qui remplissent la table « Comptes » de l'en-tête.

    python3 docs/couverture/comptes_backlog.py docs/couverture/BACKLOG.md             # imprime la table
    python3 docs/couverture/comptes_backlog.py docs/couverture/BACKLOG.md --verifier  # sort en 1 si la table publiée diffère

Sort en erreur sur un numéro en double, un statut inconnu ou un fichier sans étiquette (une preuve sur zéro item ne
passe pas). Écrit par Claudette 2 le 30/11 (ordre 2026-11-30-1301, tri par famille), mis au dépôt le 01/12 (ordre
2026-12-01-1205) ; il a produit chaque table publiée depuis #366. Témoins du 01/12 : il redonne à l'identique la table
de `main` 01dddf34 ; `--verifier` rougit sur une étiquette changée dans une copie (commit qui l'introduit).
"""
import re
import sys
from collections import Counter

FAMS, STATS = ["F1", "F2", "F3", "F4", "—"], ["ouvert", "à confirmer", "non revérifié", "fermé"]
RX = re.compile(r"^\| ([A-Z]\d+) · (?:(F[1-4]) · )?([^|]+?) \|", re.M)
RX_TABLE = re.compile(r"^\| Famille \| ouvert .*?\n\| \*\*Total\*\* [^\n]*", re.M | re.S)


def lire(texte):
    items = {}
    for num, fam, stat in RX.findall(texte):
        if num in items:
            raise SystemExit(f"numéro en double : {num}")
        if stat not in STATS:
            raise SystemExit(f"statut inconnu : {num} {stat!r}")
        items[num] = (fam or "—", stat)
    if not items:
        raise SystemExit("aucune étiquette lue")
    return items


def table(items):
    c = Counter(items.values())
    t = ["| Famille | " + " | ".join(STATS) + " | Total |", "|---|" + "---|" * (len(STATS) + 1)]
    for f in FAMS:
        n = [c.get((f, s), 0) for s in STATS]
        t.append(f"| {f if f != '—' else 'sans famille'} | " + " | ".join(map(str, n)) + f" | {sum(n)} |")
    tot = [sum(c.get((f, s), 0) for f in FAMS) for s in STATS]
    t.append("| **Total** | " + " | ".join(map(str, tot)) + f" | {sum(tot)} |")
    return "\n".join(t)


if __name__ == "__main__":
    texte = open(sys.argv[1], encoding="utf-8").read()
    calculee = table(lire(texte))
    if "--verifier" in sys.argv[2:]:
        publiees = RX_TABLE.findall(texte)
        if len(publiees) != 1:
            raise SystemExit(f"table « Comptes » trouvée {len(publiees)} fois, attendu 1")
        if publiees[0] != calculee:
            print("table publiée différente des étiquettes :\n" + calculee)
            raise SystemExit(1)
        print("table publiée conforme aux étiquettes")
    else:
        print(calculee)
