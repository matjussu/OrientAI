"""Suite du rebanc, B.2 (critère `CRITERE-suite-rebanc.md`, B2-c) : effet mesuré hors ligne. Aucun modèle.

Trois temps, sur le modèle de `docs/couverture/b23/effet_correctif1.py` :
1. `appels` : relève les arguments de tous les appels `chercher_formations` des archives de `results/` qui portent
   `intitule_contient`, une fois chacun ;
2. `rejouer` : les rejoue avec le code `src/` du dossier passé en argument (`git archive` avant, puis après), même base ;
3. `comparer` : un appel « nomme un CS » quand la sortie d'après porte la règle des CS (`CS_REGLE`). Tous les autres
   doivent être identiques à l'octet. Ceux qui nomment un CS sont listés avec leur compte avant et après.

    python3 -I effet_b2.py appels <appels.json>
    python3 -I effet_b2.py rejouer <racine_code> <appels.json> <base.sqlite> <sortie.json>
    python3 -I effet_b2.py comparer <avant.json> <apres.json>
"""
import glob
import json
import re
import sys

CS_REGLE = "certificat de spécialisation nommé : sa filière exacte et l'intitulé « Certificat de Spécialisation »"


def appels(sortie):
    vus = {}

    def marcher(x):
        if isinstance(x, dict):
            if x.get("nom") == "chercher_formations" and "arguments" in x:
                a = x["arguments"]
                a = json.loads(a) if isinstance(a, str) else a
                if isinstance(a, dict) and a.get("intitule_contient"):
                    vus.setdefault(json.dumps(a, ensure_ascii=False, sort_keys=True), a)
            for v in x.values():
                marcher(v)
        elif isinstance(x, list):
            for v in x:
                marcher(v)

    fichiers = 0
    for f in sorted(glob.glob("results/**/*.json*", recursive=True)):
        if not f.endswith((".json", ".jsonl")) or "chercher_formations" not in open(f, errors="ignore").read():
            continue
        fichiers += 1
        try:
            objs = ([json.loads(ligne) for ligne in open(f, encoding="utf-8") if ligne.strip()] if f.endswith(".jsonl")
                    else [json.load(open(f, encoding="utf-8"))])
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        for o in objs:
            marcher(o)
    json.dump(list(vus.values()), open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"{fichiers} fichiers, {len(vus)} appels distincts avec intitule_contient", file=sys.stderr)


def rejouer(racine, entree, base, sortie):
    sys.path.insert(0, racine)
    from src.v2 import outils as mod
    from src.v2.outils import Outils
    from src.v2.pipeline import EtatConversation
    assert mod.__file__.startswith(racine), mod.__file__
    o = Outils(chemin_base=base, conversation=True, fil=True)
    o.activer_metiers(v06=True)
    out = []
    for a in json.load(open(entree, encoding="utf-8")):
        try:
            r = o.executer("chercher_formations", json.dumps(a, ensure_ascii=False), EtatConversation())
            out.append({"arguments": a, "texte": r.texte})
        except Exception as e:  # noqa: BLE001 - un appel archivé invalide se rejoue en erreur des deux côtés
            out.append({"arguments": a, "erreur": f"{type(e).__name__}: {e}"})
    json.dump({"code": mod.__file__.replace(racine, "<git archive>"), "base": base, "sorties": out},
              open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=0)


def _compte(texte):
    m = re.search(r"(\d+) formation\(s\) trouvée\(s\)", texte or "")
    return int(m.group(1)) if m else None


def comparer(avant_p, apres_p):
    avant, apres = json.load(open(avant_p, encoding="utf-8")), json.load(open(apres_p, encoding="utf-8"))
    av, ap = avant["sorties"], apres["sorties"]
    assert avant["base"] == apres["base"]
    assert [x["arguments"] for x in av] == [x["arguments"] for x in ap]
    v = {"avant": avant_p, "apres": apres_p, "base": avant["base"], "appels": len(av), "en_erreur": 0,
         "nomment_un_cs": [], "autres": 0, "autres_changes": []}
    for a, b in zip(av, ap):
        if "erreur" in a or "erreur" in b:
            v["en_erreur"] += 1
            if a.get("erreur") != b.get("erreur"):
                v["autres_changes"].append({"arguments": a["arguments"], "avant": a.get("erreur"),
                                            "apres": b.get("erreur")})
            continue
        if CS_REGLE in b["texte"]:
            v["nomment_un_cs"].append({"intitule_contient": a["arguments"]["intitule_contient"],
                                       "arguments": a["arguments"], "compte_avant": _compte(a["texte"]),
                                       "compte_apres": _compte(b["texte"]), "change": a["texte"] != b["texte"]})
            continue
        v["autres"] += 1
        if a["texte"] != b["texte"]:
            v["autres_changes"].append({"arguments": a["arguments"]})
    v["verdict"] = {"B2-c_autres_identiques_a_l_octet": not v["autres_changes"],
                    "temoin_les_appels_cs_changent": all(x["change"] for x in v["nomment_un_cs"])}
    print(json.dumps(v, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    {"appels": appels, "rejouer": rejouer, "comparer": comparer}[sys.argv[1]](*sys.argv[2:])
