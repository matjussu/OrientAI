"""Classe, par correctif, les sorties d'outils du rebanc PASS/LAS qui changent entre le code du rebanc (8f2b3dd8,
src_v2_sha d3d02d57d1fa) et le code corrigé (B47, S6, F-HSAN-02), rejouées par rejeu_rebanc_k6.py sur la base du lot.
Une ligne ajoutée ou retirée hors des motifs attendus est classée « AUTRE » et doit être lue.

    python3 -I classer_correctifs_rebanc.py <rejeu_avant.json> <rejeu_apres.json> > classement.json
"""
import collections
import difflib
import json
import sys

a, b = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:3])
PLACES = "4. Places en 2e année publiées par l'université : "
DEFINITION = "- Définition, formation non sélective avec un taux d'accès inférieur à 100 %"
comptes, liste = collections.Counter(), []
appels = 0
assert len(a["tours"]) == len(b["tours"]) == 75
for ta, tb in zip(a["tours"], b["tours"]):
    assert ta["tour"] == tb["tour"]
    for x, y in zip(ta["appels"], tb["appels"]):
        assert (x["nom"], x["arguments"]) == (y["nom"], y["arguments"])
        appels += 1
        if x["texte"] == y["texte"]:
            continue
        d = list(difflib.unified_diff(x["texte"].splitlines(), y["texte"].splitlines(), lineterm="", n=0))
        plus = [l[1:] for l in d if l.startswith("+") and not l.startswith("+++")]
        moins = [l[1:] for l in d if l.startswith("-") and not l.startswith("---")]
        motifs = set()
        if any(l.startswith(DEFINITION) for l in plus):
            motifs.add("F-HSAN-02 définition")
        if any(l.startswith(PLACES) for l in plus) and any(l.startswith(PLACES) for l in moins):
            motifs.add("S6 places")
        hors = [l for l in plus if not (l.startswith(DEFINITION) or l.startswith(PLACES))]
        retires = [l for l in moins if not l.startswith(PLACES)]
        if hors or retires or not motifs:
            motifs.add("AUTRE")
        k = " + ".join(sorted(motifs))
        comptes[k] += 1
        liste.append({"tour": ta["tour"], "outil": x["nom"], "arguments": x["arguments"], "motif": k,
                      "hors_motif": hors, "retires_hors_motif": retires})
json.dump({"code_avant": a["code"], "code_apres": b["code"], "appels": appels, "changent": len(liste),
           "comptes": dict(sorted(comptes.items())), "liste": liste}, sys.stdout, ensure_ascii=False, indent=1)
