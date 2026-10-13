"""Ordre 2026-10-13-1117, étape 2 : inventaire des appels d'outils archivés (results/**/*.jsonl, exécutés), rejouables
hors ligne (tous les outils sauf chercher_connaissance, qui demande des vecteurs, et mettre_a_jour_profil, qui écrit un
état), et classement AVANT le rejeu des appels que les correctifs peuvent changer :
- M2 : un mot normalisé d'un argument texte est une clé de src/v2/sigles_base.json ;
- M3 : `trouver_commune`, ou une commune nommée (commune, communes, pres_de) sans correspondance exacte unique ;
- M4 : `comparer` sans `champs`.
Tout autre appel doit sortir identique à l'octet. usage : python -I inventaire.py <racine_branche> <base> <sortie.json>"""
import json
import glob
import sqlite3
import sys

racine, base, sortie = sys.argv[1:4]
sys.path.insert(0, racine)
from src.collect.communes import cle_nom  # noqa: E402
from src.v2.outils import normaliser  # noqa: E402

SIGLES_BASE = set(json.load(open(f"{racine}/src/v2/sigles_base.json", encoding="utf-8"))["sigles"])
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
EXCLUS = {"chercher_connaissance", "mettre_a_jour_profil"}


def communes(args):
    out = []
    for k in ("commune", "nom"):
        if isinstance(args.get(k), str):
            out.append(args[k])
    out += [c for c in args.get("communes") or [] if isinstance(c, str)]
    pres = args.get("pres_de")
    if isinstance(pres, str):
        try:
            pres = json.loads(pres)
        except ValueError:
            pres = None
    if isinstance(pres, dict) and isinstance(pres.get("commune"), str):
        out.append(pres["commune"])
    return out


def classes(nom, args):
    c = set()
    textes = [v for v in args.values() if isinstance(v, str)]
    if any(set(normaliser(t).split()) & SIGLES_BASE for t in textes):
        c.add("M2")
    if nom == "trouver_commune":
        c.add("M3")
    for n in communes(args):
        if not n.strip()[:1].isdigit():
            k = con.execute("SELECT count(*) FROM commune WHERE cle = ?", (cle_nom(n),)).fetchone()[0]
            if k != 1:
                c.add("M3")
    if nom == "comparer" and not args.get("champs"):
        c.add("M4")
    return sorted(c)


appels = {}
for p in sorted(glob.glob(f"{racine}/results/**/*.jsonl", recursive=True)):
    if "export" in p:
        continue
    for ligne in open(p, encoding="utf-8", errors="ignore"):
        if '"outils"' not in ligne:
            continue
        try:
            r = json.loads(ligne)
        except ValueError:
            continue
        for x in ((r.get("trace") or {}).get("outils") or []) if isinstance(r, dict) else []:
            nom, a = x.get("nom"), x.get("arguments")
            if not nom or nom in EXCLUS or x.get("execute") is False or x.get("erreur") == "plafond":
                continue
            if isinstance(a, str):
                try:
                    a = json.loads(a)
                except ValueError:
                    continue
            if not isinstance(a, dict):
                continue
            appels.setdefault(json.dumps([nom, a], sort_keys=True, ensure_ascii=False), {"nom": nom, "arguments": a})
liste = []
for k, v in sorted(appels.items()):
    v["peut_changer"] = classes(v["nom"], v["arguments"])
    liste.append(v)
json.dump(liste, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
from collections import Counter  # noqa: E402
print(f"{len(liste)} appels uniques ; par outil : {dict(Counter(v['nom'] for v in liste))}")
print("peuvent changer :", dict(Counter(c for v in liste for c in v["peut_changer"])),
      "; aucun correctif ne les touche :", sum(not v["peut_changer"] for v in liste))
