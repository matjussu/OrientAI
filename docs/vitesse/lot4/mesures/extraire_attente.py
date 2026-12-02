"""Extraction des phrases d'attente vues par l'élève, séance simulée du 01/12/2026 (ordre 2026-12-02-2234).

Source : les journaux du pont du site (`<sortie>/<persona>/journal.jsonl`, événements `qui=pont`, `geste=question`), qui
n'existent que sur le poste (`~/projets/clairiere/ref/seance-simulee-2026-12-01/sortie/`, B807). Chaque question est
reliée au tour du journal Railway par `questions-reliees.json` du lot de lecture du 02/12 (même persona, même texte de
question). Sortie versionnée : `attente-reliees.json`, lue ensuite par `ventilation.py` sans le poste.

Usage : python3 -I extraire_attente.py <dossier sortie> <questions-reliees.json> > attente-reliees.json
"""
import json
import sys
from pathlib import Path

sortie, reliees = Path(sys.argv[1]), Path(sys.argv[2])
rel = json.loads(reliees.read_text(encoding="utf-8"))
def cle_de(texte):
    """Texte de question normalisé (espaces, 80 premiers caractères) : le pont garde la persona de la séance (`lea2`),
    le relevé du 02/12 son prénom (`lea`) ; le texte seul relie. Une question posée deux fois (manon, n=55 et 56) est
    reliée dans l'ordre d'apparition."""
    return " ".join((texte or "").split())[:80]


par_cle = {}
for r in sorted(rel, key=lambda r: r["n"]):
    if r.get("persona") and r.get("question"):
        par_cle.setdefault(cle_de(r["question"]), []).append(r["n"])

out, orphelins = [], []
for f in sorted(sortie.glob("*/journal.jsonl")):
    for ligne in f.open(encoding="utf-8"):
        d = json.loads(ligne)
        if d.get("qui") != "pont" or d.get("geste") != "question":
            continue
        r = d["resultat"]
        ns = par_cle.get(cle_de(d.get("arg")))
        if not ns:
            orphelins.append({"dossier": f.parent.name, "persona": r.get("persona"), "question": cle_de(d.get("arg"))})
            continue
        out.append({"n": ns.pop(0), "persona": r.get("persona"), "dossier": f.parent.name, "duree_pont_s": r.get("duree_s"),
                    "fin_flux_s": (r.get("flux") or {}).get("fin_s"), "attente": r.get("attente") or []})
out.sort(key=lambda x: x["n"])
assert len({x["n"] for x in out}) == len(out), "un tour relié deux fois"
json.dump({"source": "ref/seance-simulee-2026-12-01/sortie/*/journal.jsonl", "relies": len(out),
           "orphelins": orphelins, "tours": out}, sys.stdout, ensure_ascii=False, indent=1)
print(f"reliés {len(out)}, orphelins {len(orphelins)}", file=sys.stderr)
