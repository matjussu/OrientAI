"""Recopie de la relecture Q3 de Matteo (11821, « Ok recos ! » sur RECO-liens-lot4-jarvis.md) dans
`liens_metiers_decides.csv` : un lien option ou parcours vers métier par ligne, valide ou rejete. Les numéros L sont relus
dans RELECTURE-liens-lot4.md (générée), le noeud de chaque FOR dans correspondance_for_lot4.csv : rien de tapé hors des
listes de numéros recopiées du message de Jarvis (Telegram 11821, relayé le 08/10).

    PYTHONPATH=. python3 docs/couverture/lot4/recopie_11821.py
"""
import csv
import re
from pathlib import Path

from src.collect.graphe_metiers import fiches_brutes

R = Path(__file__).resolve().parents[3]
VALIDE = "L01 L02 L04 L07 L08 L09 L10 L11 L13 L14 L19 L20 L23 L25 L27 L30 L34 L37 L39 L40 L41 L43 L45 L46 L47 L49 L51 L52 L53 L55 L57 L60 L61 L63 L64 L65 L67 L68 L70 L73 L74 L76 L77 L78 L79 L80".split()
REJETE = {"sans rapport avec ce diplôme": "L03 L06 L12 L15 L16 L28 L35 L36 L62 L69 L71",
          "métier d'un autre parcours ou d'une autre option": "L05 L17 L18 L22 L24 L26 L31 L32 L33 L38 L44 L48 L56 L59 L66 L72 L75",
          "R1 : niveau d'accès Onisep bac ou équivalent, inférieur à bac+2, sur un BUT": "L21 L29 L42 L50 L54 L58"}
motif = {l: m for m, ls in REJETE.items() for l in ls.split()}
assert len(VALIDE) == 46 and len(motif) == 34 and not set(VALIDE) & set(motif)

liens, fo = {}, None
for ligne in (R / "docs/couverture/lot4/RELECTURE-liens-lot4.md").read_text(encoding="utf-8").splitlines():
    if m := re.match(r"## (FOR\.\d+) :", ligne):
        fo = m.group(1)
    elif m := re.match(r"- \*\*(L\d\d)\*\* (MET\.\d+) ", ligne):
        liens[m.group(1)] = (fo, m.group(2))
assert len(liens) == 80 and set(liens) == set(VALIDE) | set(motif)
with (R / "data/reference/metiers/correspondance_for_lot4.csv").open(encoding="utf-8", newline="") as fh:
    noeud = {x["FOR"]: x["noeud"] for x in csv.DictReader(fh, delimiter=";")}
p = R / "data/reference/metiers/liens_metiers_decides.csv"
with p.open(encoding="utf-8", newline="") as fh:
    r = csv.DictReader(fh, delimiter=";")
    champs, lignes = r.fieldnames, list(r)
deja = {(x["mention_noeud"], x["metier"]) for x in lignes}
f = fiches_brutes()
neuves = []
for l, (fo, met) in sorted(liens.items()):
    cle = (noeud[fo], f"met:{met}")
    assert cle not in deja, cle
    neuves.append({"mention_noeud": cle[0], "metier": cle[1], "libelle": f[met]["nom_metier"],
                   "statut": "valide" if l in VALIDE else "rejete", "relu_par": "Matteo", "relu_le": "2026-10-08",
                   "message": "11821",
                   "note": f"{l} ; recos Jarvis RECO-liens-lot4-jarvis.md" + (f" ; {motif[l]}" if l in motif else "")})
with p.open("a", encoding="utf-8", newline="") as fh:
    csv.DictWriter(fh, fieldnames=champs, delimiter=";", lineterminator="\n").writerows(neuves)
print(len(neuves), sum(x["statut"] == "valide" for x in neuves))
