"""Ordre 2026-10-13-1117, étape 1 : portée du mécanisme « sigle de diplôme absent de la table SIGLES ». Lecture seule,
aucun modèle. usage :

    python -I docs/couverture/fiches_non_trouvees/sigles_portee.py <racine_depot> <base.sqlite>

Méthode, écrite avant la mesure :
- sigles tirés de la base elle-même : dans les intitulés et spécialités, un groupe « (SIGLE) » de 3 à 8 majuscules
  précédé d'une forme longue dont les initiales des mots pleins (hors « et », « de », « des », « du », « la », « le »,
  « l », « d », « aux », « au », « en ») forment le sigle ; un sigle dont les initiales ne collent pas est écarté ;
- pour chaque sigle absent de `src/v2/sigles.json` : nombre de fiches dont l'intitulé normalisé contient la forme
  longue, et parmi elles celles dont l'intitulé ne contient PAS le sigle comme mot (introuvables par le sigle) ;
- appels archivés (`results/**/*.jsonl`, trace des outils, exécutés) de `chercher_formations` (intitule_contient) et
  `trouver_formation` (texte) qui portent ce sigle comme mot : comptés, et rejoués sur main et la base gelée pour dire
  combien rendent au moins une fiche de la forme longue sans le sigle (témoin : sur V-MAT-03.0, « MIASHS » en
  département 59 doit rendre 0 de psup:7044 et psup:7089) ; puis, à la manière de B72, chaque appel est rejoué avec le
  sigle remplacé par sa forme longue : un appel n'est compté touché que s'il gagne des fiches.
"""
import glob
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict

racine, base = sys.argv[1], sys.argv[2]
sys.path.insert(0, racine)
from src.v2.outils import SIGLES, Outils, normaliser  # noqa: E402

VIDES = {"et", "de", "des", "du", "la", "le", "l", "d", "aux", "au", "en", "a", "les"}
con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
fiches = con.execute("SELECT id, intitule, coalesce(specialite, '') FROM formation").fetchall()

paires = Counter()
for _, it, sp in fiches:
    for txt in (it, sp):
        for m in re.finditer(r"([A-Za-zÀ-ÿ' ,-]{6,}?)\s*\(([A-Z]{3,8})\)", txt):
            longue, sigle = m.group(1), m.group(2)
            mots = [w for w in normaliser(longue.split(" - ")[-1]).split() if w not in VIDES]
            for k in range(len(mots)):                     # la plus courte fin de forme longue dont les initiales collent
                if "".join(w[0] for w in mots[k:]) == sigle.lower():
                    paires[(sigle, " ".join(mots[k:]))] += 1
                    break

retenus = {}
for (sigle, longue), n in paires.most_common():
    if sigle.lower() not in SIGLES and sigle not in retenus:
        retenus[sigle] = longue
print(f"sigles tirés de la base : {len({s for s, _ in paires})} ; absents de sigles.json : {len(retenus)}")

norme = {i: normaliser(f"{it} {sp}") for i, it, sp in fiches}
portee = {}
for sigle, longue in sorted(retenus.items()):
    # forme longue : ses mots pleins, dans l'ordre, chacun au début d'un mot (comme la recherche)
    rx = re.compile(r"\b" + r"\b.*\b".join(re.escape(w) for w in longue.split()))
    avec = [i for i, t in norme.items() if rx.search(t)]
    sans = [i for i in avec if not re.search(rf"\b{sigle.lower()}\b", norme[i])]
    portee[sigle] = {"forme_longue": longue, "fiches": len(avec), "sans_le_sigle": len(sans), "exemples": sans[:3]}
    print(f"  {sigle:8s} {longue[:70]:70s} fiches {len(avec):4d}, introuvables par le sigle {len(sans):4d}")

# appels archivés portant un de ces sigles
o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)
appels = {}
for p in glob.glob(f"{racine}/results/**/*.jsonl", recursive=True):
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
            nom, args = x.get("nom"), x.get("arguments")
            if nom not in ("chercher_formations", "trouver_formation") or x.get("erreur"):
                continue
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except ValueError:
                    continue
            motif = (args or {}).get("intitule_contient" if nom == "chercher_formations" else "texte") or ""
            mots = set(normaliser(motif).split())
            touches = [s for s in retenus if s.lower() in mots]
            if touches:
                appels.setdefault(json.dumps([nom, args], ensure_ascii=False, sort_keys=True), {"occ": 0, "sigles": touches})
                appels[json.dumps([nom, args], ensure_ascii=False, sort_keys=True)]["occ"] += 1

par_sigle = defaultdict(lambda: {"appels": 0, "occurrences": 0, "ratent": 0})
for cle, v in appels.items():
    nom, args = json.loads(cle)
    try:
        r = o.executer(nom, args)
    except Exception as e:  # noqa: BLE001
        print("rejeu en erreur", cle, e)
        continue
    rendus = set(r.ids or [])
    for s in v["sigles"]:
        longue = portee[s]["forme_longue"]
        rx = re.compile(r"\b" + r"\b.*\b".join(re.escape(w) for w in longue.split()))
        rendus_longue = [i for i in rendus if rx.search(norme.get(i, "")) and not re.search(rf"\b{s.lower()}\b", norme.get(i, ""))]
        d = par_sigle[s]
        d["appels"] += 1
        d["occurrences"] += v["occ"]
        d["ratent"] += not rendus_longue
        # rejeu à la B72 : le sigle remplacé par sa forme longue ; fiches gagnées = rendues par la forme longue, pas
        # par le sigle (un appel qui ne gagne rien n'est pas touché, même si sa colonne « ratent » est vraie)
        champ = "intitule_contient" if nom == "chercher_formations" else "texte"
        remplace = re.sub(rf"(?i)\b{s}\b", longue, args[champ])
        try:
            r2 = o.executer(nom, {**args, champ: remplace})
            gagnees = sorted(set(r2.ids or []) - rendus)
        except Exception:  # noqa: BLE001
            gagnees = []
        d.setdefault("gagnent", 0)
        d.setdefault("fiches_gagnees", 0)
        d["gagnent"] += bool(gagnees)
        d["fiches_gagnees"] += len(gagnees)
print("\nappels archivés (uniques) portant un sigle absent de la table, rejoués sur main :")
for s, d in sorted(par_sigle.items(), key=lambda x: -x[1]["occurrences"]):
    print(f"  {s:8s} appels {d['appels']:3d}, occurrences {d['occurrences']:3d}, sans fiche en toutes lettres {d['ratent']:3d},"
          f" gagnent des fiches par la forme longue {d.get('gagnent', 0):3d} ({d.get('fiches_gagnees', 0)} fiches)")

# témoin
r = o.executer("chercher_formations", {"departements": ["59"], "intitule_contient": "MIASHS"})
temoin = not ({"psup:7044", "psup:7089"} & set(r.ids or []))
print("\ntémoin V-MAT-03.0 (MIASHS, 59, doit rater psup:7044 et 7089) :", "VERT" if temoin else "ROUGE")
json.dump({"portee": portee, "appels": dict(par_sigle)}, open(f"{racine}/docs/couverture/fiches_non_trouvees/out/sigles_portee.json", "w"),
          ensure_ascii=False, indent=1)
sys.exit(0 if temoin else 1)
