"""Suite du rebanc, B.3 (critère `CRITERE-suite-rebanc.md`, B3-b) : effet mesuré hors ligne. Aucun modèle.

Les 23 rendus de `rendus_lot4.py` ne portent pas la phrase « sont reliés » (mesure du 08/10, B3-b dégénéré). Cet
instrument rejoue donc tous les appels `metiers` des archives de `results/`, plus des témoins qui la portent (fiches non
reliées, métiers hors base), avec le code v0.6 d'un dossier donné (`git archive`), sur la même base.

`comparer` : chaque sortie qui change doit être exactement la sortie d'avant où le texte figé est remplacé par la phrase
construite ; le nombre de sorties qui portent la phrase doit être non nul.

    python3 -I effet_b3.py appels <appels.json>
    python3 -I effet_b3.py rejouer <racine_code> <appels.json> <base.sqlite> <sortie.json>
    python3 -I effet_b3.py comparer <avant.json> <apres.json> <phrase_apres>
"""
import glob
import json
import sys

FIGE = "les licences et masters des maths et de l'informatique, et des diplômes de santé"
TEMOINS = [{"id": "psup:10356"}, {"id": "psup:10451"}, {"id": "psup:10021"}, {"metier": "boulanger/ère"},
           {"metier": "pilote de ligne"}, {"mention": "BTS diététique et nutrition"}]


def appels(sortie):
    vus = {json.dumps(a, ensure_ascii=False, sort_keys=True): a for a in TEMOINS}

    def marcher(x):
        if isinstance(x, dict):
            if x.get("nom") == "metiers" and "arguments" in x:
                a = x["arguments"]
                try:
                    a = json.loads(a) if isinstance(a, str) else a
                except json.JSONDecodeError:
                    a = None
                if isinstance(a, dict):
                    vus.setdefault(json.dumps(a, ensure_ascii=False, sort_keys=True), a)
            for v in x.values():
                marcher(v)
        elif isinstance(x, list):
            for v in x:
                marcher(v)

    for f in sorted(glob.glob("results/**/*.json*", recursive=True)):
        if not f.endswith((".json", ".jsonl")) or '"metiers"' not in open(f, errors="ignore").read():
            continue
        try:
            objs = ([json.loads(ligne) for ligne in open(f, encoding="utf-8") if ligne.strip()] if f.endswith(".jsonl")
                    else [json.load(open(f, encoding="utf-8"))])
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        for o in objs:
            marcher(o)
    json.dump(list(vus.values()), open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"{len(vus)} appels distincts (dont {len(TEMOINS)} témoins)", file=sys.stderr)


def rejouer(racine, entree, base, sortie):
    sys.path.insert(0, racine)
    from src.v2 import metiers as mod
    from src.v2.outils import Outils
    from src.v2.pipeline import EtatConversation
    assert mod.__file__.startswith(racine), mod.__file__
    o = Outils(chemin_base=base, conversation=True, fil=True)
    o.activer_metiers(v06=True)
    out = []
    for a in json.load(open(entree, encoding="utf-8")):
        try:
            out.append({"arguments": a, "texte": o.executer("metiers", json.dumps(a, ensure_ascii=False),
                                                            EtatConversation()).texte})
        except Exception as e:  # noqa: BLE001 - un appel archivé invalide se rejoue en erreur des deux côtés
            out.append({"arguments": a, "erreur": f"{type(e).__name__}: {e}"})
    json.dump({"code": mod.__file__.replace(racine, "<git archive>"), "base": base, "sorties": out},
              open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=0)


def comparer(avant_p, apres_p, phrase):
    avant, apres = json.load(open(avant_p, encoding="utf-8")), json.load(open(apres_p, encoding="utf-8"))
    av, ap = avant["sorties"], apres["sorties"]
    assert [x["arguments"] for x in av] == [x["arguments"] for x in ap]
    v = {"avant": avant_p, "apres": apres_p, "appels": len(av), "porteurs_avant": 0, "changes": 0,
         "changes_autrement": [], "porteurs_inchanges": []}
    for a, b in zip(av, ap):
        ta, tb = a.get("texte", a.get("erreur")), b.get("texte", b.get("erreur"))
        porte = FIGE in ta
        v["porteurs_avant"] += porte
        if ta != tb:
            v["changes"] += 1
            if ta.replace(FIGE, phrase) != tb:
                v["changes_autrement"].append(a["arguments"])
        elif porte:
            v["porteurs_inchanges"].append(a["arguments"])
    v["verdict"] = {"B3-b_seule_la_phrase_change": not v["changes_autrement"] and not v["porteurs_inchanges"]
                    and v["changes"] == v["porteurs_avant"],
                    "porteurs_non_nul": v["porteurs_avant"] > 0}
    print(json.dumps(v, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    {"appels": appels, "rejouer": rejouer, "comparer": comparer}[sys.argv[1]](*sys.argv[2:])
