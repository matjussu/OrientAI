"""Forme exacte de chaque refus de la règle de même proposition au 1er brouillon (demande de Jarvis, 28/10), 24 tours.
Classes (règle écrite avant lecture, appliquée par script puis relue) :
- `apres_point_virgule` : la ligne désigne la formation du jeton par son marqueur, mais dans une autre partie de la
  même phrase (avant un « ; »), et ne désigne aucune autre formation ;
- `annee_ecrite_pour_un_autre_jeton` : motif d'année, et la proposition porte aussi un jeton `@` de l'année écrite ;
- `annee` : autre motif d'année ;
- `deux_formations` : la proposition désigne plusieurs formations ;
- `puce_sous_intertitre_sans_marqueur` : la ligne ne désigne aucune formation, et la ligne au-dessus (non vide) est un
  intertitre, une ligne d'introduction ou une puce ;
- `autre`.
Usage : .venv/bin/python results/multiversion/2026-10-28_eclaireur_chiffres_reprise/classer_refus.py
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
from src.v2 import chiffres as ch  # noqa: E402

FICHIERS = [(RACINE / "results/multiversion/2026-10-28_eclaireur_chiffres/v2r9__vertical.jsonl", "1er passage"),
            (ICI / "v2r9__vertical.jsonl", "reprise"), (ICI / "v2r9__lot_v2.jsonl", "reprise")]


def main() -> int:
    n, lignes_out = Counter(), []
    for f, partie in FICHIERS:
        for ligne in f.read_text(encoding="utf-8").splitlines():
            x = json.loads(ligne)
            t = x["trace"]
            if not t.get("verifications"):
                continue
            hp = t["verifications"][0].get("valeurs_hors_phrase") or []
            b1 = [y for y in t["brouillons"] if y][0]
            L = b1.split("\n")
            for h in hp:
                k = next((i for i, lg in enumerate(L) if h["phrase"] in lg), None)
                lg = L[k] if k is not None else h["phrase"]
                id_ = ch.VALEUR.match(h["jeton"]).group(1)
                designes_ligne = ch._designes(lg)
                if h["motif"].startswith("année"):
                    an = re.findall(r"\b(20[12]\d)\b", h["motif"])[0]
                    cl = "annee_ecrite_pour_un_autre_jeton" if f"@{an}" in h["phrase"] else "annee"
                elif h["motif"].startswith("plusieurs"):
                    cl = "deux_formations"
                elif designes_ligne == {id_}:
                    cl = "apres_point_virgule"
                elif not designes_ligne:
                    prec = next((L[j].strip() for j in range(k - 1, -1, -1) if L[j].strip()), "") if k else ""
                    cl = ("puce_sous_intertitre_sans_marqueur" if prec.startswith(("#", "**", "-", "*")) or
                          prec.endswith(":") else "autre")
                else:
                    cl = "autre"
                n[(partie, cl)] += 1
                lignes_out.append({"partie": partie, "tour": f"{x['id']}.{x.get('turn')}", "classe": cl,
                                   "jeton": h["jeton"], "motif": h["motif"], "ligne": lg.strip()[:400]})
    out = {"comptes": {f"{p} | {c}": v for (p, c), v in sorted(n.items())}, "refus": lignes_out}
    (ICI / "refus_meme_proposition.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["comptes"], ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
