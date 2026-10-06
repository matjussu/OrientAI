"""Dérive `src/v2/metiers_pages.json` (contrat Métiers v0.6, 2.2 et 3.2) des pages relevées le 05/10 : URL et date de
`data/reference/metiers/sources/releves.json`, titre lu dans la balise <title> de la page enregistrée (suffixe du site
retiré). Rien n'est tapé à la main. Rejoué par `tests/test_metiers_v06.py` (le fichier livré doit égaler la dérivation).

    python docs/metiers/mesures/pages_v06.py            # écrit src/v2/metiers_pages.json
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
SOURCES = RACINE / "data/reference/metiers/sources"
SORTIE = RACINE / "src/v2/metiers_pages.json"


def deriver() -> dict:
    releves = json.loads((SOURCES / "releves.json").read_text(encoding="utf-8"))
    out = {}
    for page, r in sorted(releves.items()):
        if not isinstance(r, dict):
            continue
        titre = None
        if page.endswith(".html"):
            m = re.search(r"<title>(.*?)</title>", (SOURCES / page).read_text(encoding="utf-8"), re.S)
            titre = re.sub(r"\s+-\s+devenirenseignant\.gouv\.fr$", "", html.unescape(m.group(1)).strip()) if m else None
        out[page] = {"source_id": r["source_id"], "url": r["url"], "date_releve": r["date_releve"], "titre": titre}
    return {"note": "Dérivé par docs/metiers/mesures/pages_v06.py ; ne pas éditer.", "pages": out}


if __name__ == "__main__":
    SORTIE.write_text(json.dumps(deriver(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(SORTIE)
