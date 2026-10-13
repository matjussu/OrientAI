"""Ordre 2026-10-13-1117, étape 1 : tours touchés par le plafond de 6 appels (src/v2/pipeline.py:44), et appels refusés
qui seraient passés si mettre_a_jour_profil et les appels en erreur ne comptaient pas. Lecture des traces seule.
usage : python -I plafond_portee.py <racine_depot>"""
import glob
import json
import sys

racine = sys.argv[1]


def analyse(tours, nom):
    touches, refus, passeraient = [], 0, 0
    for r in tours:
        o = (r.get("trace") or {}).get("outils") or []
        ref = [x for x in o if x.get("erreur") == "plafond"]
        if not ref:
            continue
        exe = [x for x in o if x.get("erreur") != "plafond"]
        libres = sum(x.get("nom") == "mettre_a_jour_profil" or bool(x.get("erreur")) for x in exe)
        touches.append(f"{r['id']}.{r['turn']}")
        refus += len(ref)
        passeraient += min(len(ref), libres)
    print(f"{nom} : {len(tours)} tours, {len(touches)} touchés, {refus} appels refusés, {passeraient} passeraient")
    print("   ", touches)


recette = [json.loads(x) for x in open(f"{racine}/results/multiversion/2026-10-12_recette_v2i/v2i__vertical.jsonl")]
analyse(recette, "banc de recette v2i")
# Les autres archives v2i : v2iA est une COPIE de v2i (REGLE.md de la recette, ligne 36 ; 79 réponses sur 79
# identiques, relevé du 13/10) ; on ne garde qu'un tour par (id, tour, réponse) pour ne pas compter deux fois.
tous, vus = [], set()
for p in glob.glob(f"{racine}/results/multiversion/**/*.jsonl", recursive=True):
    if "export" in p:
        continue
    for x in open(p, encoding="utf-8", errors="ignore"):
        try:
            r = json.loads(x)
        except ValueError:
            continue
        if isinstance(r, dict) and str(r.get("version", "")).startswith("v2i") and "trace" in r:
            cle = (r.get("id"), r.get("turn"), r.get("answer"))
            if cle not in vus:
                vus.add(cle)
                tous.append(r)
analyse(tous, "toutes archives v2i, copies écartées")
