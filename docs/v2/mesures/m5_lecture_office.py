"""M5 (B78) : combien de tours de la recette v2i (12/10, 79 tours) déclencheraient la lecture d'office, et ce qu'elle
coûterait. Lecture seule, aucun appel. Déclenchement : le PREMIER brouillon désigne une formation rendue par un outil
dans la conversation (tours précédents compris), jamais lue par lire_fiche ou comparer, et pour laquelle aucun chiffre n'a
été rendu (une fiche listée par chercher_formations arrive avec ses chiffres ; `--large` retire cette condition). Un tour qui avait déjà une
réécriture (2 brouillons) ne coûte aucun appel de plus ; sinon, un appel. Coût d'un appel : estimé par le coût moyen
d'un appel au modèle des tours qui ont été réécrits (coût facturé du tour / nombre d'appels), latence par la durée du
dernier appel de ces tours.
Usage : python docs/v2/mesures/m5_lecture_office.py
"""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import designation as des  # noqa: E402

TAG = RACINE / "results/multiversion/2026-10-12_recette_v2i/v2i__vertical.jsonl"
# Déclencheur retenu (après la première mesure du 13/10, 32 tours sur 79 avec « jamais lue ») : une formation désignée
# sans aucun chiffre rendu pour elle. `--large` rejoue la première définition.
LARGE = "--large" in sys.argv
# Ce que seule la fiche en détail donne (coût, alternance) : demandé par la question, la condition « sans chiffre » ne
# suffit plus (V-SAN-20.1, coût de l'IFE de Bordeaux : chiffres de recherche rendus, coût jamais lu). Même motif que
# `src/v2/pipeline.py` (DETAIL_DEMANDE).
import re  # noqa: E402
DETAIL = re.compile(r"co[uû]t|frais|prix|cher\b|payant|gratuit|budget|alternance|apprentissage|par an|€|euros?", re.I)
M5 = {"V-MAT-10.0", "V-SAN-05.1", "V-SAN-08.0", "V-SAN-11.0", "V-SAN-12.0", "V-SAN-20.1"}


def main() -> int:
    tours = [json.loads(l) for l in TAG.read_text(encoding="utf-8").splitlines() if l.strip()]
    par_conv: dict[str, list] = {}
    for t in tours:
        par_conv.setdefault(t["id"], []).append(t)
    decl, sans_appel, avec_appel = [], 0, 0
    couts, durees = [], []
    for cid, ts in par_conv.items():
        rendus, lus, chiffres, dits = set(), set(), set(), []
        for t in sorted(ts, key=lambda x: x["turn"] or 0):
            tr = t["trace"]
            for o in tr["outils"]:
                if o.get("execute") and not o.get("erreur"):
                    rendus |= set(o.get("ids_rendus") or [])
                    chiffres |= {v["id"] for v in (o.get("valeurs") or [])}
                    if o["nom"] in ("lire_fiche", "comparer"):
                        lus |= set(o.get("ids_rendus") or [])
            b = (tr.get("brouillons") or [""])[0]
            dits.append(t["question"] or "")
            detail = bool(DETAIL.search(" ".join(dits)))       # tous les messages de l'élève (V-SAN-20 : budget au tour 0)
            ids = [i for i in des.ecrits(b) if i in rendus and i not in lus
                   and (LARGE or detail or i not in chiffres)][:3]
            n_br = len(tr.get("brouillons") or [])
            if n_br > 1 and tr.get("appels_modele"):
                couts.append((t.get("cout_facture_usd") or 0) / len(tr["appels_modele"]))
                durees.append(tr["appels_modele"][-1]["secondes"])
            if ids:
                tag = f"{cid}.{t['turn'] or 0}"
                decl.append((tag, ids, n_br > 1, tag in M5))
                sans_appel += n_br > 1
                avec_appel += n_br == 1
    print(f"tours {len(tours)} ; déclenchements {len(decl)} (sans appel de plus {sans_appel}, avec un appel {avec_appel})")
    print(f"tours M5 du DIAGNOSTIC couverts : {sorted(t for t, *_ , m in decl if m)} sur {sorted(M5)}")
    if couts:
        c, d = statistics.mean(couts), statistics.median(durees)
        print(f"un appel de plus : ~{c:.4f} USD (moyenne sur {len(couts)} tours réécrits), ~{d:.0f} s (médiane du "
              f"dernier appel) ; sur ce banc : ~{avec_appel * c:.3f} USD et {avec_appel} tours plus lents")
    for tag, ids, reecrit, m in decl:
        print(f"  {tag:12s} {'déjà réécrit' if reecrit else 'appel de plus'} {'[M5]' if m else ''} {ids}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
