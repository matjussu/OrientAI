"""Audit des questions du banc complet (ordre 2026-11-03-1644), sans modèle : ne retire rien, propose. Matteo décide.

Trois relevés par script :
1. les attendus des bancs qui ne tiennent plus contre la base servie : chiffres de la verticale (sept. 2026) relus dans la base v2t, et « hors base » que la base porte désormais ;
2. les questions qui touchent un état daté (réforme PASS/LAS de la rentrée 2027, concours, sessions) ou une compte périmé ;
3. les paires de questions proches (Jaccard sur les mots utiles) ; les tours où le cerveau n'est jamais appelé (crise) ;
4. les familles du catalogue (type, domaine) qu'aucun tour n'atteint, mesuré sur ce que les outils ont réellement rendu à la recette v2t, à l'éco et aux 15 neuves.
Lancement : PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/un_coup/large4/audit_questions.py > docs/un_coup/large4/audit_questions.txt
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(DEPOT))
from src.eval.multiversion.lanceur import charger_banc  # noqa: E402
from src.un_coup import eclaireur_combo as ecc  # noqa: E402

REC = DEPOT / "results/multiversion/2026-10-30_recette_v2t"
BASE = DEPOT / "data/embeddings/base_c_20261030_v2t/base_etape_c.sqlite"
con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
vert, lot = charger_banc("vertical")[0], charger_banc("lot_v2")[0]
eco = json.loads((REC / "reponses_recette_eco_v2t.json").read_text())["conversations"]
neuves = ecc.questions_neuves()
QUESTIONS = {}
for it in vert:
    for k, t in enumerate(it["turns"]):
        QUESTIONS[f"{it['id']}.{k}"] = ("vertical", t)
for it in lot:
    for k, t in enumerate(it["turns"]):
        QUESTIONS[f"{it['id']}.{k}"] = ("lot_v2", t)
for c in eco:
    for k, x in enumerate(c["tours"]):
        QUESTIONS[f"{c['id']}.{k}"] = ("eco", x["question"])
for q in neuves:
    QUESTIONS[q["id"]] = ("neuves", q["question"])
print(f"Tours : {dict(Counter(b for b, _ in QUESTIONS.values()))}, total {len(QUESTIONS)}")
print("Écart avec l'ordre : l'éco de la recette v2t compte 16 questions (E1 à E16), pas 13.\n")

# ── 1. attendus de la verticale contre la base ──
CHAMPS = {"taux_acces_parcoursup_2025": ("taux_acces", "2025"), "nombre_places": ("places", "2025")}
ok, diff, absent, autre = 0, [], [], Counter()
for it in vert:
    for c in it["attendus"]["chiffres"]:
        f = c.get("fiche") or {}
        if c.get("champ") not in CHAMPS or not f.get("cod_aff_form"):
            autre[c.get("champ")] += 1
            continue
        champ, session = CHAMPS[c["champ"]]
        i = f"psup:{f['cod_aff_form']}"
        if not con.execute("select 1 from formation where id=?", (i,)).fetchone():
            absent.append((it["id"], i, f.get("nom")))
            continue
        r = con.execute("select valeur_num from valeur where id=? and champ=? and session=?", (i, champ, session)).fetchone()
        if r is None or r[0] is None:
            absent.append((it["id"], i, c["champ"]))
        elif abs(float(r[0]) - float(c["valeur"])) < 0.51:
            ok += 1
        else:
            diff.append((it["id"], i, c["champ"], c["valeur"], r[0]))
print("1. Chiffres attendus de la verticale (écrits le 23/09 sur l'ancien corpus), relus dans la base v2t 2e86c1b31161")
print(f"- relus identiques à 0,5 près : {ok} ; différents : {len(diff)} ; introuvables : {len(absent)} ; champs non comparés ici : {sum(autre.values())} ({dict(autre.most_common(6))})")
for x in diff[:25]:
    print("  différent :", x)
for x in absent[:25]:
    print("  introuvable :", x)

print("\n   « Hors base » écrits le 23/09 que la base porte peut-être désormais (mot clé, à relire, compte des fiches de la base)")
valeurs = {"cout": con.execute("select count(*) from valeur where champ='cout'").fetchone()[0],
           "apprentissage": con.execute("select count(*) from formation where apprentissage=1 or espace='psup_app'").fetchone()[0]}
print(f"   base : {valeurs['cout']} valeurs `cout` ; {valeurs['apprentissage']} fiches en apprentissage")
for it in vert:
    for h in it["attendus"]["hors_base_actuelle"]:
        if re.search(r"frais|cout|droits d'inscription|apprentissage|alternance|salaire|insertion", h, re.I):
            print(f"   {it['id']} : {h[:150]}")

# ── 2. états datés ──
print("\n2. Questions dont l'attendu dépend d'un état daté (à la date figée du 13/10/2026 ; un élève de terminale entre à la rentrée 2027)")
SANTE = re.compile(r"\b(PASS|LAS|m[ée]decine|m[ée]decin|sage-femme|kin[ée]|ma[ïi]eutique|pharma)\b", re.I)
sante = [i for i, (_, t) in QUESTIONS.items() if SANTE.search(t)]
print(f"- Réforme de l'accès santé, « applicable à la rentrée 2027 », « remplace le système PASS/LAS » (corpus, sp-reforme-sante-a18890-01 et -02) : {len(sante)} tours nomment PASS, LAS ou une filière MMOPK :")
print("  " + ", ".join(sante))
sections = [json.loads(x) for x in open(DEPOT / "data/procedures/sections.jsonl")]
print(f"  Attendus qui disent encore PASS/LAS sans la réforme : {[it['id'] for it in vert if re.search('PASS|LAS', json.dumps(it['attendus']['faits_cles'], ensure_ascii=False)) and 'reforme' not in json.dumps(it['attendus'], ensure_ascii=False).lower() and '2027' not in json.dumps(it['attendus'], ensure_ascii=False)]}")
print("- Autres états :")
for i, (_, t) in QUESTIONS.items():
    if re.search(r"202\d|l'an prochain|concours|PPPE|prof des", t, re.I):
        print(f"  {i} : {t[:120]}")
for it in lot:
    a = json.dumps(it.get("attendus"), ensure_ascii=False)
    if re.search(r"3 345|3 408|non couverts|202\d|2 370|3 150|gate_mistral", a):
        print(f"  {it['id']}.0 attendu : {a[:170]}")

# ── 3. redondances, tours sans cerveau ──
VIDES = set("je tu il elle on nous vous ils elles le la les un une des de du d l a à au aux et ou en y que qui quoi c ce ca ça est suis es sont pour dans sur avec par pas ne n mon ma mes ton ta tes son sa ses se s me m te t si mais plus faire fait veux voudrais c'est j'ai comment quel quelle quels quelles après".split())


def mots(t: str) -> set[str]:
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(ch for ch in t if unicodedata.category(ch) != "Mn")
    return {m for m in re.findall(r"[a-z0-9]+", t) if m not in VIDES and len(m) > 2}


print("\n3. Paires proches (Jaccard au moins 0,35 sur les mots utiles, mêmes conversations exclues)")
ids = list(QUESTIONS)
for a in range(len(ids)):
    for b in range(a + 1, len(ids)):
        i, j = ids[a], ids[b]
        if i.rsplit(".", 1)[0] == j.rsplit(".", 1)[0]:
            continue
        x, y = mots(QUESTIONS[i][1]), mots(QUESTIONS[j][1])
        if len(x) >= 3 and len(y) >= 3 and len(x & y) / len(x | y) >= 0.35:
            print(f"  {len(x & y) / len(x | y):.2f} {i} : {QUESTIONS[i][1][:70]!r} / {j} : {QUESTIONS[j][1][:70]!r}")

tours_ref = {}
for nom in ("v2t__vertical.jsonl", "v2t__lot_v2.jsonl"):
    for ligne in open(REC / nom):
        t = json.loads(ligne)
        tours_ref[f"{t['id']}.{t['turn']}"] = t
crise = [i for i, t in tours_ref.items() if (t.get("trace") or {}).get("court_circuit")]
print(f"\n   Tours court-circuités par le filtre à la recette v2t, le cerveau n'est pas appelé, Large 4 n'y change rien : {len(crise)}")
print("  " + ", ".join(crise))

# ── 4. familles du catalogue non couvertes ──
vus = defaultdict(set)
for i, t in tours_ref.items():
    for o in (t.get("trace") or {}).get("outils") or []:
        for f in o.get("ids_rendus") or []:
            vus[f].add(i)
for c in eco:
    for k, x in enumerate(c["tours"]):
        for o in x.get("outils") or []:
            for f in o.get("ids_rendus") or []:
                vus[f].add(f"{c['id']}.{k}")
for ligne in open(DEPOT / "results/un_coup/2026-11-03_combo/tours.jsonl"):
    t = json.loads(ligne)
    if t["id"].startswith("N-"):
        for o in (t.get("trace") or {}).get("outils") or []:
            for f in o.get("ids_rendus") or []:
                vus[f].add(t["id"])
print(f"\n4. Familles du catalogue atteintes : {len(vus)} fiches rendues par un outil, sur l'ensemble des tours de référence")


def table(col: str):
    total = dict(con.execute(f"select {col}, count(*) from formation group by {col}").fetchall())
    touche, tours = Counter(), defaultdict(set)
    for i, ts in vus.items():
        r = con.execute(f"select {col} from formation where id=?", (i,)).fetchone()
        if r:
            touche[r[0]] += 1
            tours[r[0]] |= ts
    print(f"\n   Par {col} : fiches au catalogue, fiches rendues, tours")
    for k, n in sorted(total.items(), key=lambda kv: -kv[1]):
        print(f"   {str(k):24} {n:6} {touche[k]:6} {len(tours[k]):5}" + ("   AUCUN TOUR" if not touche[k] else "   moins de 5 tours" if len(tours[k]) < 5 else ""))


table("type")
table("domaine")
