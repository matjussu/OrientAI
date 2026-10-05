"""Échantillon de relecture humaine de M4 (ordre 2026-10-05-1230) : 30 textes « Débouchés professionnels » du fil.

    ORIENTIA_DONNEES=~/projets/OrientIA .venv/bin/python docs/metiers/mesures/echantillon_m4.py

Tirage fixe (graine 20261005) parmi les formations du fil dont la page porte un texte de débouchés. Écrit
`relecture_m4.csv` avec le verdict de l'instrument ; les colonnes `lecture` (oui / non : le texte nomme au moins un
métier précis) et `metiers_lus` sont remplies à la main, puis `fil_maths.py` (M4) calcule l'accord.
N'écrase pas un fichier déjà relu.
"""
from __future__ import annotations

import csv
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import fil_maths as F  # noqa: E402

SORTIE = Path(__file__).with_name("relecture_m4.csv")
GRAINE, N = 20261005, 30


def main() -> None:
    if SORTIE.exists():
        raise SystemExit(f"{SORTIE.name} existe déjà (relu à la main) : on ne l'écrase pas")
    rep = F.repertoire_metiers()
    motif = re.compile(r"(?<= )(" + "|".join(re.escape(k) for k in sorted(rep, key=len, reverse=True)) + r")(?= )")
    with F.con() as c:
        f = F.fil(c)
    textes = {}
    for i, d in sorted(f.items()):
        if d["espace"] in ("psup", "psup_app") and (s := F.page_psup(d["source"])):
            sec = F.section(s, "Débouchés professionnels")
            if sec and len(F.texte(sec)) >= 20:
                textes[i] = (d["type"], F.texte(sec))
    tirage = random.Random(GRAINE).sample(sorted(textes), N)
    with SORTIE.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "type", "instrument", "metiers_instrument", "lecture", "metiers_lus", "texte"])
        for i in sorted(tirage):
            t, x = textes[i]
            m = F.metiers_cites(x, rep, motif)
            w.writerow([i, t, "oui" if m else "non", " | ".join(m), "", "", x[:1200]])
    print(f"écrit {SORTIE.name} : {N} textes sur {len(textes)}")


if __name__ == "__main__":
    main()
