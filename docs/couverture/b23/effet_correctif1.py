"""B23, correctif 1 : effet mesuré hors ligne (critère `CRITERE-correctif1-b23.md`, section 2). Aucun modèle.

Trois temps :
1. `appels` : relève les arguments de tous les appels `trouver_formation` des archives de `results/` (sortie d'outil
   archivée ou flux d'événements), une fois chacun ;
2. `rejouer` : les rejoue avec le code `src/` trouvé en tête de PYTHONPATH (lancé deux fois : code de `main` exporté par
   `git archive`, puis code de la branche), sur la même base ;
3. `comparer` : compare les deux sorties appel par appel et écrit le verdict.

    python3 docs/couverture/b23/effet_correctif1.py appels <appels.json>
    PYTHONPATH=<arbre> python3 <ce script> rejouer <appels.json> <base.sqlite> <sortie.json>
    python3 docs/couverture/b23/effet_correctif1.py comparer <avant.json> <apres.json>
"""
import glob
import json
import re
import sys


def appels(sortie):
    vus = {}

    def noter(a):
        if a is None:
            return
        a = json.loads(a) if isinstance(a, str) else a
        vus.setdefault(json.dumps(a, ensure_ascii=False, sort_keys=True), a)

    def marcher(x):
        if isinstance(x, dict):
            if x.get("nom") == "trouver_formation" and "arguments" in x:
                noter(x["arguments"])
            for v in x.values():
                marcher(v)
        elif isinstance(x, list):
            for v in x:
                marcher(v)

    for f in sorted(glob.glob("results/**/*.json*", recursive=True)):
        if not f.endswith((".json", ".jsonl")) or "trouver_formation" not in open(f, errors="ignore").read():
            continue
        objs = ([json.loads(ligne) for ligne in open(f, encoding="utf-8") if ligne.strip()] if f.endswith(".jsonl")
                else [json.load(open(f, encoding="utf-8"))])
        for o in objs:
            marcher(o)
    json.dump(list(vus.values()), open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"{len(vus)} appels distincts", file=sys.stderr)


def rejouer(entree, base, sortie):
    from src.v2 import outils as mod
    from src.v2.outils import Outils
    o = Outils(chemin_base=base)
    out = []
    for a in json.load(open(entree, encoding="utf-8")):
        try:
            r = o.executer("trouver_formation", json.dumps(a, ensure_ascii=False))
            out.append({"arguments": a, "texte": r.texte, "meta": {k: r.meta.get(k) for k in
                        ("nb_candidats", "tronque", "montres", "groupe_meilleur_score")}})
        except Exception as e:  # noqa: BLE001 - un appel archivé invalide se rejoue en erreur des deux côtés
            out.append({"arguments": a, "erreur": f"{type(e).__name__}: {e}"})
    json.dump({"code": mod.__file__, "base": base, "sorties": out}, open(sortie, "w", encoding="utf-8"),
              ensure_ascii=False, indent=0)


def comparer(avant_p, apres_p):
    avant, apres = json.load(open(avant_p, encoding="utf-8")), json.load(open(apres_p, encoding="utf-8"))
    assert avant["base"] == apres["base"] and avant["code"] != apres["code"]
    av, ap = avant["sorties"], apres["sorties"]
    assert [x["arguments"] for x in av] == [x["arguments"] for x in ap]
    v = {"code_avant": avant["code"], "code_apres": apres["code"], "base": avant["base"], "appels": len(av),
         "en_erreur": 0, "tronques": 0, "non_tronques": 0, "changes": 0, "changes_hors_1re_ligne": [],
         "non_tronques_changes": [], "nombre_apres": [], "temoin_nombre_avant": 0}
    for a, b in zip(av, ap):
        if "erreur" in a or "erreur" in b:
            v["en_erreur"] += 1
            assert a.get("erreur") == b.get("erreur"), (a, b)
            continue
        tronque = a["meta"]["tronque"]
        v["tronques" if tronque else "non_tronques"] += 1
        la, lb = a["texte"].split("\n", 1), b["texte"].split("\n", 1)
        if a["texte"] != b["texte"]:
            v["changes"] += 1
            if la[1:] != lb[1:]:
                v["changes_hors_1re_ligne"].append(a["arguments"])
            if not tronque:
                v["non_tronques_changes"].append(a["arguments"])
        if tronque:
            # Le nombre de candidats en tête de la 1re ligne : présent avant (témoin), absent après (critère 3).
            tete = re.compile(rf"^{a['meta']['nb_candidats']} candidat")
            v["temoin_nombre_avant"] += bool(tete.search(la[0]))
            if tete.search(lb[0]) or str(a["meta"]["nb_candidats"]) in lb[0]:
                v["nombre_apres"].append(a["arguments"])
    v["verdict"] = {
        "1_seule_la_1re_ligne_change": not v["changes_hors_1re_ligne"] and v["changes"] == v["tronques"],
        "2_aucun_non_tronque_ne_change": not v["non_tronques_changes"],
        "3_aucun_nombre_apres": not v["nombre_apres"],
        "3_temoin_avant_releve_tous_les_tronques": v["temoin_nombre_avant"] == v["tronques"],
    }
    print(json.dumps(v, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    {"appels": appels, "rejouer": rejouer, "comparer": comparer}[sys.argv[1]](*sys.argv[2:])
