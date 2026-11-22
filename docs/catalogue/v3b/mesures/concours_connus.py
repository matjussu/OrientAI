"""Retour de Matteo (15742, point 5) : ce que Claire sait aujourd'hui de chaque concours commun cité par le document des
places 2026 (annexe 1). Mesure brute, sans modèle ni réseau : (1) recherche LEXICALE du corpus de `chercher_connaissance`
(`src/v2/connaissance.Corpus`, mode sans vecteur : le mode mixte demanderait un appel d'embedding payant) sur deux
formulations d'élève ; (2) occurrences du nom dans le corpus (`data/procedures/sections.jsonl`) et dans les tables de
la base servie (`formation`, `valeur`, lecture immuable). Sortie : `concours_connus.json`."""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(DEPOT))
from src.v2.connaissance import Corpus  # noqa: E402

SERVIE = Path.home() / "projets/_orientai-ref/train1-2026-11-17-d/base_etape_c.sqlite"
CONCOURS = {"Sésame": r"s[ée]same", "ACCÈS": r"\bacc[eè]s\b", "BCE": r"\bBCE\b", "Ecricome": r"ecricome",
            "Passerelle": r"\bpasserelle\b", "Tremplin": r"\btremplin\b", "EGC": r"\bEGC\b"}


def main() -> None:
    c = Corpus()
    sections = [json.loads(x) for x in (DEPOT / "data/procedures/sections.jsonl").read_text(encoding="utf-8").splitlines()
                if x.strip()]
    con = sqlite3.connect(f"file:{SERVIE}?immutable=1", uri=True)
    out = {}
    for nom, motif in CONCOURS.items():
        rx = re.compile(motif, re.I)
        res = {}
        for q in (f"c'est quoi le concours {nom}", f"concours {nom} école de commerce dates épreuves"):
            t = c.chercher(q)
            secs = t.sections or []
            res[q] = {"mode": t.mode, "rien_trouve": t.rien_trouve, "termes": t.termes,
                      "sections": [(s.get("id") if isinstance(s, dict) else str(s))[:80] for s in secs[:5]],
                      "nomment_le_concours": sum(1 for s in secs[:5] if rx.search(json.dumps(s, ensure_ascii=False)))}
        corpus = [s.get("id") for s in sections if rx.search(json.dumps(s, ensure_ascii=False))]
        intitules = con.execute("SELECT COUNT(*) FROM formation WHERE intitule LIKE ? OR etablissement LIKE ?",
                                (f"%{nom}%", f"%{nom}%")).fetchone()[0]
        out[nom] = {"chercher_connaissance_lexical": res, "sections_du_corpus_qui_le_nomment": corpus,
                    "fiches_dont_intitule_ou_etablissement_le_nomme": intitules}
    (Path(__file__).with_name("concours_connus.json")).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n",
                                                                  encoding="utf-8")
    for nom, x in out.items():
        print(nom, "| corpus :", len(x["sections_du_corpus_qui_le_nomment"]), x["sections_du_corpus_qui_le_nomment"][:4],
              "| fiches :", x["fiches_dont_intitule_ou_etablissement_le_nomme"], "|",
              {q[:25]: (v["rien_trouve"], len(v["sections"]), v["nomment_le_concours"]) for q, v in
               x["chercher_connaissance_lexical"].items()})


if __name__ == "__main__":
    main()
