"""Rejeu du contrôle des absences (motif_incomplet puis absences) sur toutes les réponses archivées : le vérificateur de
la v2k (c09c9364) contre celui de la branche (lot v2l, C2 : (a) formations trouvées non lues dans le motif, (b) absence
d'une valeur dans le lexique). Critère écrit avant le run (Jarvis, 13/10) : seuls les verdicts d'absence changent ;
pour (b), la précision d'absence, étalonnée sur le lot 0 seulement, ne doit pas baisser (`etalonnage_absence_v2l.py`).

Corpus : chaque ligne de `results/**/*.jsonl` qui porte une trace v2 ; textes : brouillons et réponse finale ; outils :
ceux du tour (`trace.outils`), comme le pipeline.
Usage : python docs/v2/mesures/rejeu_absences_v2l.py <verificateur_c09c9364.py>
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import verificateur as neuf  # noqa: E402

spec = importlib.util.spec_from_file_location("verificateur_v2k", sys.argv[1])
ancien = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ancien)


def relevees(mod, texte, outils):
    return mod.absences(texte) if mod.motif_incomplet(outils) else []


def main() -> int:
    textes = arme_avant = arme_apres = 0
    changes: dict[tuple, set] = {}
    for p in sorted((RACINE / "results").rglob("*.jsonl")):
        for l in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            if '"outils"' not in l:
                continue
            try:
                x = json.loads(l)
            except ValueError:
                continue
            t = x.get("trace") if isinstance(x, dict) else None
            if not (isinstance(t, dict) and isinstance(t.get("outils"), list)):
                continue
            outils = t["outils"]
            arme_avant += bool(ancien.motif_incomplet(outils))
            arme_apres += bool(neuf.motif_incomplet(outils))
            for texte in [*(t.get("brouillons") or []), x.get("answer") or ""]:
                if not texte:
                    continue
                textes += 1
                a, b = set(relevees(ancien, texte, outils)), set(relevees(neuf, texte, outils))
                for ph in a ^ b:
                    sens = "AJOUTEE" if ph in b else "retiree"
                    changes.setdefault((sens, ph), set()).add(
                        f"{p.relative_to(RACINE)} {x.get('id')} t{x.get('turn')} | motif : "
                        f"{(neuf.motif_incomplet(outils) or '')[:160]}")
    print(f"textes contrôlés {textes} ; tours où le contrôle est armé : v2k {arme_avant}, branche {arme_apres} ; "
          f"phrases d'absence qui changent : {len(changes)} "
          f"(ajoutées {sum(s == 'AJOUTEE' for s, _ in changes)}, retirées {sum(s == 'retiree' for s, _ in changes)})\n")
    for (sens, ph), ou in sorted(changes.items()):
        print(f"[{sens}] {ph[:300]}")
        for o in sorted(ou)[:3]:
            print(f"     {o}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
