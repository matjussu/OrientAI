"""Lot fiches justes (ordre 2026-11-24-0720) : témoin de prod du moteur, sur les corps ENTIERS.

- /health : `v2.src_v2_sha` = 6a1d911a1be7 (C6 rejoué le 24/11 après le correctif FJ-04), base 6c6761484548, `v2` avant `mistral_cle` ;
- /v2/fiches?ids=univ:ebb1200083c,psup:43298,psup:26156 : B571, bloc `ecole` en version 3 ; HEC/X : `delivre_par.nom`
  « l'École polytechnique » et titre « MSc, délivré par l'École polytechnique » ; UTC/EDHEC : titre « …, délivré par EDHEC
  Business School » ; ESSEC (témoin de ce qui ne change pas) : `delivre_par` null et titre égal à l'oracle ;
Pas de critère sur un mot de la réponse de Claire : mesuré le 24/11, la réponse B/L de prod du 22/11
(results/demo/2026-11-22-lot-a-prod-temoins/tours.json) contient déjà « littéraire » dans sa réserve, un critère de mot
n'y serait pas discriminant. Le comportement de Claire se mesure au banc ciblé, et le tour réel de prod se lit en entier.
Discriminance : rouge sur les corps calculés par le code de main 4e391892 (8 critères rouges sur 10), vert sur la
branche (PROCEDURE-prod.md, section 1).

Usage : python docs/couverture/fiches_justes/temoin_prod.py <fiches.json> <health.json>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

SRC_V2_SHA = "6a1d911a1be7"
VECTEURS = {v["id"]: v for v in json.loads((Path(__file__).parents[2] / "catalogue/v3b/fiche_ecole_b/vecteurs.json")
                                            .read_text(encoding="utf-8"))["vecteurs"]}


def verifier(fiches: dict, health: dict) -> list[tuple[bool, str]]:
    out = []
    par_id = {f.get("id"): f for f in fiches.get("fiches", [])}
    for i, nom, titre in (("univ:ebb1200083c", "l'École polytechnique", "MSc, délivré par l'École polytechnique"),
                          ("psup:43298", "EDHEC Business School", "Bachelor, délivré par EDHEC Business School")):
        e = (par_id.get(i) or {}).get("ecole") or {}
        d = e.get("delivre_par") or {}
        out.append((e.get("version") == "3", f"{i} : bloc ecole version {e.get('version')}"))
        out.append((d.get("nom") == nom, f"{i} : delivre_par.nom {d.get('nom')!r}"))
        out.append(((e.get("titre") or {}).get("libelle") == titre, f"{i} : titre {(e.get('titre') or {}).get('libelle')!r}"))
    e = (par_id.get("psup:26156") or {}).get("ecole") or {}
    out.append(("delivre_par" in e and e["delivre_par"] is None and e.get("titre") == VECTEURS["psup:26156"]["ecole"]["titre"],
                "psup:26156 : delivre_par null et titre de l'oracle (ce qui ne doit pas changer)"))
    v2, ordre = health.get("v2") or {}, list(health)
    out.append((str(v2.get("src_v2_sha", "")).startswith(SRC_V2_SHA), f"/health : src_v2_sha {v2.get('src_v2_sha')}"))
    out.append((str(v2.get("base_sha_fichier", "")).startswith("6c6761484548"), f"/health : base {v2.get('base_sha_fichier')}"))
    out.append(("v2" in ordre and "mistral_cle" in ordre and ordre.index("v2") < ordre.index("mistral_cle"),
                "/health : `v2` avant `mistral_cle`"))
    return out


def main() -> None:
    fiches = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    health = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    res = verifier(fiches, health)
    for ok, t in res:
        print(("OK    " if ok else "ROUGE ") + t)
    print("VERT" if all(ok for ok, _ in res) else "ROUGE")
    sys.exit(0 if all(ok for ok, _ in res) else 1)


if __name__ == "__main__":
    main()
