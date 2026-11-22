"""Les écoles d'ingénieurs « UAI absent de la base » sont-elles vraiment absentes, ou un autre UAI pour la même école ?

Échantillon de 12 actions (graine 20261118) parmi les diplômes d'ingénieur à sortie bac+5 dont l'UAI du lieu n'est
porté par aucune fiche de la base servie. Pour chacune : y a-t-il une fiche ecole_ingenieur de la base dans la même
commune dont l'établissement contient les deux premiers mots longs du lieu Onisep ? Un échantillon, pas une preuve.

    python3 -I echantillon_uai_absents.py <actions.csv> <base.sqlite>
"""
import csv, random, re, sqlite3, sys, unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "docs/couverture/carte_v0/mesures"))
from compare_onisep import famille_onisep  # noqa: E402

L = [r for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig"), delimiter=";") if famille_onisep(r) == "école d'ingénieurs"]
con = sqlite3.connect(f"file:{sys.argv[2]}?mode=ro", uri=True)
ua = {r[0] for r in con.execute("SELECT uai FROM formation WHERE uai IS NOT NULL")}


def n(t):
    t = unicodedata.normalize("NFKD", (t or "").lower())
    return re.sub(r"[^a-z0-9 ]", " ", "".join(c for c in t if not unicodedata.combining(c)))


etabs = [(n(e), c) for e, c in con.execute("SELECT f.etablissement, l.commune FROM formation f JOIN lieu l ON l.id = f.id "
                                           "AND l.rang = 1 WHERE f.type = 'ecole_ingenieur'")]
absents = [r for r in L if r["FOR niveau de sortie"].strip().endswith("5") and r["ENS code UAI"] not in ua
           and not r["FOR type"].strip().startswith("cycle")]
print(f"diplômes d'ingénieur bac+5 à UAI absent de la base : {len(absents)} actions")
random.seed(20261118)
for r in random.sample(absents, 12):
    mots = [m for m in n(r["Lieu d'enseignement (ENS) libellé"]).split() if len(m) > 3][:3]
    hit = [e for e, c in etabs if c == r["ENS commune"] and all(m in e for m in mots[:2])]
    print(f"{r['ENS code UAI']} | {r['Lieu d' + chr(39) + 'enseignement (ENS) libellé'][:60]} | {r['ENS commune']} | "
          f"fiche ingénieur de même nom dans la commune : {len(hit)}")
