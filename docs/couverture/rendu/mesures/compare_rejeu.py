"""Lot rendu propre, phase 2 : portée du correctif, lue sur deux sorties de `rejeu_rendu.py` (main, branche).

Critère 1 de la conception (section 5) : les tours dont le texte affiché change sont exactement les tours touchés,
aucun autre. R1 et R2 : comptés en phase 1 sur le texte d'avant rendu (`mesure_rendu.json`), qui ne dépend pas du
code. R3 : les tours dont le texte rendu PAR LE CODE DE MAIN (sortie `--avant`) porte un bloc « Sources » ou une
limite en double ; le compte de phase 1 lisait le rendu archivé, fait par des versions plus anciennes du rendu (v2f,
v2h) qui n'ajoutaient pas toutes leur bloc, et il est rendu à côté pour comparaison.
Et après correctif : 0 groupe en position de nom, 0 séparateur laissé, 0 bloc « Sources » ou limite en double, lus par
les règles de la phase 1 sur le texte affiché.

    python compare_rejeu.py --avant <rejeu main> --apres <rejeu branche> --mesure mesure_rendu.json --sortie <json>
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mesure_rendu as mr  # noqa: E402

DEFAUTS = {"R1": "trous_designation", "R2": "separateurs_citations", "R3": "sources_doublees"}


def cle(d: dict) -> str:
    return f"{d['fichier']}|{d['conversation']}|{d['rang']}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--avant", required=True)
    ap.add_argument("--apres", required=True)
    ap.add_argument("--mesure", required=True)
    ap.add_argument("--sortie", required=True)
    a = ap.parse_args()
    av, ap_ = (json.loads(Path(x).read_text(encoding="utf-8")) for x in (a.avant, a.apres))
    m = json.loads(Path(a.mesure).read_text(encoding="utf-8"))
    attendus = {r: {cle(d) for d in m["touches"] if d.get(champ)} for r, champ in DEFAUTS.items() if r != "R3"}
    attendus["R3"] = {k for k, t in av["rendus"].items() if mr.sources_doublees(t)}
    r3_phase1 = {cle(d) for d in m["touches"] if d.get("sources_doublees")}
    union = set().union(*attendus.values())
    changes = {k for k in av["rendus"] if av["rendus"][k] != ap_["rendus"].get(k)}

    def signatures(rendus: dict) -> dict:
        out = {}
        for k, t in rendus.items():
            s = {n for n, v in mr.signatures(t).items()}
            if mr.sources_doublees(t):
                s.add("sources_ou_limite_doublees")
            if s:
                out[k] = sorted(s)
        return out
    sig_av, sig_ap = signatures(av["rendus"]), signatures(ap_["rendus"])
    resultat = {
        "avant": {"src_v2_sha": av["src_v2_sha"], "sabotage": av["sabotage"], "tours": len(av["rendus"])},
        "apres": {"src_v2_sha": ap_["src_v2_sha"], "sabotage": ap_["sabotage"], "tours": len(ap_["rendus"])},
        "attendus": {r: len(v) for r, v in attendus.items()}, "attendus_union": len(union),
        "r3_phase1_rendu_archive": len(r3_phase1), "r3_phase1_hors_rejeu_main": sorted(r3_phase1 - attendus["R3"]),
        "r3_rejeu_main_hors_phase1": sorted(attendus["R3"] - r3_phase1),
        "changes": len(changes),
        "changes_hors_attendus": sorted(changes - union),
        "attendus_non_changes": sorted(union - changes),
        "signatures_avant": len(sig_av), "signatures_apres": len(sig_ap),
        "signatures_apres_detail": sig_ap,
        "signatures_disparues": sorted(set(sig_av) - set(sig_ap)),
        "signatures_apparues": sorted(set(sig_ap) - set(sig_av)),
        "avant_apres": {k: {"avant": av["rendus"][k], "apres": ap_["rendus"][k]} for k in sorted(changes)},
    }
    Path(a.sortie).write_text(json.dumps(resultat, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in resultat.items() if k not in ("avant_apres", "signatures_apres_detail")},
                     ensure_ascii=False, indent=1))
    ok = not resultat["changes_hors_attendus"] and not resultat["attendus_non_changes"]
    print("PORTEE EXACTE" if ok else "PORTEE NON EXACTE")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
