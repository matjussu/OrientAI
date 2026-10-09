"""Lot prépas (repris du lot ménage, suites ajouté) ; à l origine lot B26/B30, critère C0 : rejeu à l'octet des appels archivés des outils touchés. Aucun modèle.

    python -I rejeu_lot.py appels <appels.json>
    python -I rejeu_lot.py rejouer <racine_code> <appels.json> <base.sqlite> <sortie.json>
    python -I rejeu_lot.py comparer <avant.json> <apres.json>

`appels` relève les arguments distincts des appels archivés (results/**) de chercher_formations, trouver_formation,
lister_valeurs, lire_fiche, comparer et metiers. `rejouer` les joue sur le code `src/` de la racine passée (git archive),
outils de la v2i (conversation, fil, metiers v0.6), sans levier de sabotage. `comparer` liste, par outil, les appels dont
la sortie change ; le verdict se lit contre les listes attendues de CRITERE-b26-b30.md.
"""
import glob, json, os, sys
OUTILS = ("chercher_formations", "trouver_formation", "lister_valeurs", "lire_fiche", "comparer", "metiers", "suites")


def appels(sortie):
    vus = {o: {} for o in OUTILS}

    def marcher(x):
        if isinstance(x, dict):
            if x.get("nom") in OUTILS and "arguments" in x:
                a = x["arguments"]
                try:
                    a = json.loads(a) if isinstance(a, str) else a
                except json.JSONDecodeError:
                    a = None
                if isinstance(a, dict):
                    vus[x["nom"]].setdefault(json.dumps(a, ensure_ascii=False, sort_keys=True), a)
            for v in x.values():
                marcher(v)
        elif isinstance(x, list):
            for v in x:
                marcher(v)

    for f in sorted(glob.glob("results/**/*.json*", recursive=True)):
        if not f.endswith((".json", ".jsonl")):
            continue
        t = open(f, errors="ignore").read()
        if not any(o in t for o in OUTILS):
            continue
        try:
            objs = [json.loads(l) for l in t.splitlines() if l.strip()] if f.endswith(".jsonl") else [json.loads(t)]
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
        for o in objs:
            marcher(o)
    json.dump({o: list(v.values()) for o, v in vus.items()}, open(sortie, "w", encoding="utf-8"), ensure_ascii=False,
              indent=0)
    print({o: len(v) for o, v in vus.items()}, file=sys.stderr)


def rejouer(racine, entree, base, sortie):
    assert not os.environ.get("ORIENTIA_SABOTAGE_V2"), "rejeu sans levier"
    sys.path.insert(0, racine)
    from src.v2 import outils as mod
    from src.v2.outils import Outils
    from src.v2.pipeline import EtatConversation
    assert mod.__file__.startswith(racine), mod.__file__
    o = Outils(chemin_base=base, conversation=True, fil=True)
    o.activer_metiers(v06=True)
    out = {}
    for nom, liste in json.load(open(entree, encoding="utf-8")).items():
        out[nom] = []
        for a in liste:
            try:
                r = o.executer(nom, json.dumps(a, ensure_ascii=False), EtatConversation())
                out[nom].append({"arguments": a, "texte": r.texte})
            except Exception as e:  # noqa: BLE001 - un appel archivé invalide se rejoue en erreur des deux côtés
                out[nom].append({"arguments": a, "exception": f"{type(e).__name__}: {e}"})
    json.dump({"code": mod.__file__.replace(racine, "<git archive>"), "base": os.path.basename(base), "sorties": out},
              open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print({k: len(v) for k, v in out.items()}, file=sys.stderr)


def comparer(avant_p, apres_p):
    av, ap = (json.load(open(p, encoding="utf-8"))["sorties"] for p in (avant_p, apres_p))
    v = {"avant": avant_p, "apres": apres_p, "par_outil": {}}
    for nom in av:
        assert [x["arguments"] for x in av[nom]] == [x["arguments"] for x in ap[nom]]
        ch = [{"arguments": a["arguments"], "avant": a.get("texte", a.get("exception")),
               "apres": b.get("texte", b.get("exception"))} for a, b in zip(av[nom], ap[nom]) if a != b]
        v["par_outil"][nom] = {"appels": len(av[nom]), "changes": len(ch), "liste": ch}
    print(json.dumps({k: {"appels": x["appels"], "changes": x["changes"],
                          "arguments_changes": [c["arguments"] for c in x["liste"]]}
                      for k, x in v["par_outil"].items()}, ensure_ascii=False, indent=1))
    return v


if __name__ == "__main__":
    if sys.argv[1] == "comparer" and len(sys.argv) > 4:
        json.dump(comparer(sys.argv[2], sys.argv[3]), open(sys.argv[4], "w", encoding="utf-8"), ensure_ascii=False,
                  indent=1)
    else:
        {"appels": appels, "rejouer": rejouer, "comparer": comparer}[sys.argv[1]](*sys.argv[2:])
