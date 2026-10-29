"""Éclaireur du train P2 (v2s) : 30 tours, une fois, chez Mistral (`docs/couverture/p2/PLAN-recette-p2.md`, section 2 ;
questions `docs/couverture/p2/QUESTIONS-eclaireur-p2.md`, validées par Jarvis le 29/10 ; go de Matteo 13774, plafond de
l'éclaireur 3,50 USD).

Le lanceur du banc éco de la recette v2p (`results/multiversion/2026-10-26_recette_v2p/jouer_eco.py`), inchangé, comme
l'éclaireur P1, avec ce dossier pour les sorties et ces réglages : version v2s, base P2 (fichier 7bcdbbe0b031), réserve
0,42 USD par tour (13521), témoin du cerveau (Mistral) et de la date figée avant tout appel. Les questions sont lues par
script dans leurs fichiers, jamais retapées :
- S1 à S15 : `docs/couverture/l4/QUESTIONS-recette-p1-l4.md` ;
- témoins de P1 : T9 (`l1`), L2 et M7 (`l2`), L9 (`l3`), E8 et E12 (liste NEUVES de
  `results/demo/2026-10-22-eco-eclaireur/jouer.py`), V-SAN-20.0 (1er tour de V-SAN-20, `battery_verticale.json`, sha
  f467374be3d7) ;
- P1 à P8 : `docs/couverture/p2/QUESTIONS-eclaireur-p2.md`.

Commande, depuis ce worktree :

    railway run -p a6e661aa-c18b-4338-ba91-a4bbcd6a899c -e production -s orientia-api \\
        env ORIENTIA_CERVEAU=mistral ORIENTIA_BASE_C_PATH=$PWD/data/processed/base_etape_c.sqlite \\
        ORIENTIA_V2_VERSION=v2s ORIENTIA_DATE_FIGEE=2026-10-13 \\
        ../OrientIA/.venv/bin/python results/demo/2026-10-29-p2-eclaireur/jouer.py --version v2s \\
        --plan p2_eclaireur --prefixe eclaireur_p2 --passes 1 --plafond 3.50
"""
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
_spec = importlib.util.spec_from_file_location(
    "jouer_eco_v2p", RACINE / "results/multiversion/2026-10-26_recette_v2p/jouer_eco.py")
E = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(E)
J = E.J
J.ICI = ICI
J.VERSIONS = ("v2s",)
J.BASE_ATTENDUE = "7bcdbbe0b031"      # base P2 (canonique bff60f1cff1c)
J.MARGE_TOUR_USD = 0.42

VERTICAL = Path.home() / "projets/_orientai-ref/verticale-2026-09/battery_verticale.json"
SHA_VERTICAL = "f467374be3d7"


def _table(fichier: str, motif: str) -> dict[str, str]:
    t = (RACINE / fichier).read_text(encoding="utf-8")
    return {m.group(1): m.group(2).strip() for m in re.finditer(rf"^\| ({motif}) \| (.+?) \| .+\|$", t, re.M)}


def questions() -> list[tuple[str, list[str]]]:
    l4 = _table("docs/couverture/l4/QUESTIONS-recette-p1-l4.md", r"S\d+")
    p1 = {**_table("docs/couverture/l1/QUESTIONS-recette-p1-bts.md", r"T\d+"),
          **_table("docs/couverture/l2/QUESTIONS-recette-p1-masters.md", r"M\d+|L\d+"),
          **_table("docs/couverture/l3/QUESTIONS-recette-p1-l3.md", r"L\d+")}
    _s = importlib.util.spec_from_file_location("eco_eclaireur", RACINE / "results/demo/2026-10-22-eco-eclaireur/jouer.py")
    eco_mod = importlib.util.module_from_spec(_s)
    _s.loader.exec_module(eco_mod)
    eco = {q: t[0] for q, t in eco_mod.NEUVES}
    octets = VERTICAL.read_bytes()
    if hashlib.sha256(octets).hexdigest()[:12] != SHA_VERTICAL:
        raise SystemExit("battery_verticale.json : empreinte inattendue")
    vsan = next(x for x in json.loads(octets)["items"] if x["id"] == "V-SAN-20")
    neuves = _table("docs/couverture/p2/QUESTIONS-eclaireur-p2.md", r"P\d+")
    out = [(q, [l4[q]]) for q in sorted(l4, key=lambda s: int(s[1:]))]
    out += [(q, [p1[q]]) for q in ("T9", "L2", "M7", "L9")]
    out += [(q, [eco[q]]) for q in ("E8", "E12")]
    out += [("V-SAN-20.0", [vsan["turns"][0]])]
    out += [(q, [neuves[q]]) for q in sorted(neuves, key=lambda s: int(s[1:]))]
    ids = [q for q, _ in out]
    if len(out) != 30 or len(set(ids)) != 30:
        raise SystemExit(f"{len(out)} questions lues ({len(set(ids))} distinctes), 30 attendues")
    return out


J.PLANS["p2_eclaireur"] = questions()

if __name__ == "__main__":
    refus = E.temoin_cerveau()
    if refus:
        print(refus)
        sys.exit(1)
    sys.exit(J.main())
