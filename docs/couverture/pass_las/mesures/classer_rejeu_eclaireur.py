"""Classe les sorties d'outils qui changent entre deux rejeux de l'éclaireur (rejeu_eclaireur.py : code d'avant les
correctifs D-1 à D-3, puis code corrigé), par le correctif qui les change. Une ligne retirée, ou ajoutée hors des
motifs attendus, est classée « AUTRE » et doit être lue.

    python3 -I classer_rejeu_eclaireur.py <rejeu_avant.json> <rejeu_apres.json> > classement.json
"""
import difflib
import json
import sys

a, b = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:3])
ATTENDUES = ("   Kinésithérapie, cas particulier", "Kinésithérapie, cas particulier", "Règles officielles de l'accès",
             "0. Pour qui", "3. Règles d'accès", "La chaîne entière", "4. Places en 2e année", "Sources :")
liste, comptes, phrases = [], {}, []
for ta, tb in zip(a["tours"], b["tours"]):
    assert ta["tour"] == tb["tour"]
    for x, y in zip(ta["appels"], tb["appels"]):
        assert (x["nom"], x["arguments"]) == (y["nom"], y["arguments"])
        if x["texte"] == y["texte"]:
            continue
        d = list(difflib.unified_diff(x["texte"].splitlines(), y["texte"].splitlines(), lineterm="", n=0))
        plus = [l[1:] for l in d if l.startswith("+") and not l.startswith("+++") and l[1:].strip()]
        moins = [l[1:] for l in d if l.startswith("-") and not l.startswith("---") and l[1:].strip()]
        m = sorted({"D-2 kiné" for l in plus if "Kinésithérapie, cas particulier" in l}
                   | {"D-3 règles jointes" for l in plus if l.startswith("Règles officielles de l'accès")}
                   | {"D-1 marqueur des places" for l in plus if l.startswith("4. Places") and "[[s-" in l})
        hors = [l for l in plus if not l.startswith(ATTENDUES)]
        remplacees = [l for l in moins if not l.startswith(("4. Places", "Sources :"))]
        if hors or remplacees or not m:
            m.append("AUTRE")
        k = " + ".join(m)
        comptes[k] = comptes.get(k, 0) + 1
        liste.append({"tour": ta["tour"], "outil": x["nom"], "arguments": x["arguments"], "motif": k,
                      "hors_motif": hors, "retirees": moins})
for ta, tb in zip(a["tours"], b["tours"]):
    for ra, rb in zip(ta["retirees"], tb["retirees"]):
        phrases.append({"tour": ta["tour"], "phrase": ra["phrase"], "non_adosses_avant": ra["non_adosses"],
                        "non_adosses_apres": rb["non_adosses"]})
json.dump({"code_avant": a["code"], "code_apres": b["code"],
           "appels": sum(len(t["appels"]) for t in a["tours"]), "changent": len(liste), "comptes": comptes,
           "phrases_retirees": {"total": len(phrases), "passeraient_avant": sum(not p["non_adosses_avant"] for p in phrases),
                                "passeraient_apres": sum(not p["non_adosses_apres"] for p in phrases), "liste": phrases},
           "liste": liste}, sys.stdout, ensure_ascii=False, indent=1)
