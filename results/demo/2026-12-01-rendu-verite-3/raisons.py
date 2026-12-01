"""B795 : valeurs non disponibles de la base du train (06178b961537), par champ et par raison, rangées selon ce que le
rendu de lire_fiche en fait après le lot rendu vérité 3. Usage : raisons.py BASE (lancé depuis la racine du dépôt)."""
import hashlib, re, sqlite3, sys
from pathlib import Path
sys.path.insert(0, ".")
from src.v2 import outils as o
base = sys.argv[1]
assert hashlib.sha256(Path(base).read_bytes()).hexdigest()[:12] == "06178b961537"
c = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
EDITEUR = re.compile(r"^(InserJeunes|InserSup|l'Onisep|Prix : non publié par l'Onisep|la source ne publie|la page publique "
                     r"n'affiche|la fiche publique n'affiche|formation absente des données Parcoursup 2025 : chiffres "
                     r"non publiés par Parcoursup|aucune source nationale|aucune statistique)")

NOTRE_COTE = re.compile(r"^aucune ligne (InserJeunes|InserSup) trouvée|non identifié|en cours de relecture|impossible de dire "
                        r"lequel|^aucun diplôme d'ingénieur de cette école")


def classe(champ, r):
    if r in o.PAGE_NON_REPRISE:
        return "4-exclue (page, mesure)" if champ in o.PAGE_NON_REPRISE_EXCLUS else "1-B795 traitée"
    if champ in o.RESERVE_ABSENCE:
        return "3-écartée (pages consultées)" if "pages consultées" in r else "2-B772 réserve"
    if EDITEUR.match(r):
        return "5-écartée (l'éditeur nommé ne publie pas)"
    if NOTRE_COTE.search(r):
        return "6-écartée (rattachement de notre côté : le chiffre existe peut-être à la source)"
    return "7-hors sujet (aucun chiffre à la source pour cette formation ou cette session)"


lignes = [(classe(ch, r), n, ch, r) for n, ch, r in
          c.execute("SELECT count(*), champ, raison FROM valeur WHERE statut = 'non_disponible' GROUP BY champ, raison")]
tot = {}
for k, n, *_ in lignes:
    tot[k] = tot.get(k, [0, 0]); tot[k][0] += n; tot[k][1] += 1
for k in sorted(tot):
    print(f"{k} : {tot[k][0]} valeurs, {tot[k][1]} couples champ-raison")
print()
for k, n, ch, r in sorted(lignes, key=lambda x: (x[0], x[2], -x[1])):
    print(f"{k} | {n:7} | {ch} | {r}")
