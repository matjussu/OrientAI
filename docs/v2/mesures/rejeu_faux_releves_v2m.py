"""v2m (ordre 2026-10-14-1040, condition (a) du go de Jarvis) : rejeu du vérificateur sur toutes les réponses
archivées, celui de main (104ef0a1) contre celui de la branche (année après « en, session, promotion... » ; « N sur
100 » lu comme un pourcentage). Critère écrit avant le run : seuls les verdicts de ces deux familles changent, et la
liste est publiée.

Corpus et valeurs : ceux de `rejeu_verificateur.py` (e7b5285d) : chaque ligne de `results/**/*.jsonl` qui porte une trace
v2, chaque brouillon et la réponse finale, valeurs des outils de la conversation jusqu'à ce tour.
Famille d'un verdict changé, lue sur CHAQUE chiffre dont le statut change (présent d'un côté seulement) : « annee » si sa
valeur est une année écrite juste après un des mots de `_ANNEE_AVANT` sur sa ligne, « sur_100 » si sa ligne porte « sur
100 » et la valeur juste avant ou après, sinon AUTRE. Un texte est AUTRE dès qu'un de ses chiffres l'est.
Usage : python docs/v2/mesures/rejeu_faux_releves_v2m.py <verificateur_de_main.py>
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import verificateur as neuf  # noqa: E402

spec = importlib.util.spec_from_file_location("verificateur_main", sys.argv[1])
ancien = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ancien)
ANNEE = re.compile(r"\b(?:en|session|promotion|promo|rentrée|année|depuis)[  ]+(?:19|20)\d\d\b", re.I)


def lecture(mod, texte, valeurs):
    r = mod.verifier(texte, valeurs)
    na = sorted((round(c["valeur"], 2), c["unite"], c["ligne"]) for c in r["non_adosses"])
    mn = sorted((round(c["valeur"], 2), c["unite"], c["ligne"]) for c in mod.mal_nommes(texte, r["adosses"], valeurs))
    return na, mn


def main() -> int:
    convs = defaultdict(list)
    for p in sorted((RACINE / "results").rglob("*.jsonl")):
        for k, l in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines()):
            if '"outils"' not in l:
                continue
            try:
                x = json.loads(l)
            except ValueError:
                continue
            t = x.get("trace") if isinstance(x, dict) else None
            if isinstance(t, dict) and isinstance(t.get("outils"), list):
                convs[(str(p.relative_to(RACINE)), x.get("id"))].append((x.get("turn") or 0, k, x))
    textes = diff = 0
    familles = Counter()
    sens = Counter()
    sorties = []
    for (fichier, cid), tours in convs.items():
        valeurs: list = []
        for _, _, x in sorted(tours, key=lambda z: (z[0], z[1])):
            t = x["trace"]
            valeurs = valeurs + [v for o in t["outils"] for v in (o.get("valeurs") or [])]
            for texte in [*(t.get("brouillons") or []), x.get("answer") or ""]:
                if not texte:
                    continue
                textes += 1
                a, b = lecture(ancien, texte, valeurs), lecture(neuf, texte, valeurs)
                if a == b:
                    continue
                diff += 1
                changes = sorted(set(a[0]) ^ set(b[0]) | set(a[1]) ^ set(b[1]))
                lignes = {z[2] for z in changes}

                def famille(v, ligne):
                    n = int(v) if float(v).is_integer() else None
                    if n and 1900 <= n <= 2100 and re.search(rf"\b(?:en|session|promotion|promo|rentrée|année|depuis)"
                                                             rf"[  ]+{n}\b", ligne, re.I):
                        return "annee"
                    if n and re.search(rf"\b{n}\s+\w+\s+sur\s+100\b|\bsur\s+100\b[^.;]{{0,80}}\b{n}\b", ligne):
                        return "sur_100"
                    return "AUTRE"
                fams = {famille(v, lg) for v, _, lg in changes}
                fam = "AUTRE" if "AUTRE" in fams or not fams else "+".join(sorted(fams))
                familles[fam] += 1
                sens["moins_de_relevés" if len(b[0]) + len(b[1]) < len(a[0]) + len(a[1]) else "plus_ou_autant"] += 1
                sorties.append(f"[{fam}] {fichier} {cid} t{x.get('turn')}\n"
                               f"   main   : NA {[(v, u) for v, u, _ in a[0]]} MN {[(v, u) for v, u, _ in a[1]]}\n"
                               f"   branche: NA {[(v, u) for v, u, _ in b[0]]} MN {[(v, u) for v, u, _ in b[1]]}\n"
                               + "".join(f"   | {lg[:170]}\n" for lg in sorted(lignes)))
    print(f"conversations {len(convs)}, textes contrôlés {textes}, verdicts changés {diff} "
          f"({', '.join(f'{k} {v}' for k, v in sorted(familles.items()))}) ; sens : {dict(sens)}\n")
    print("\n".join(sorties))
    return 1 if familles.get("AUTRE") else 0


if __name__ == "__main__":
    raise SystemExit(main())
