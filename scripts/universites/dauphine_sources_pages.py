"""Lot Dauphine, U3 = A (Jarvis, 30/10) : fige les pages qui serviront de source, une ligne `source` par page.

La construction de la base ne lit jamais le cache (`~/.cache/orientia-universites/dauphine/`, hors git) : ce script en
extrait, pour chaque page citée par une valeur gardée, l'URL, l'URL servie, le statut, la date et le sha256, dans
`lot/sources_pages.json` (versionné). Une page citée et absente de l'index arrête le script.
Pages gardées : celles des fiches présentes et des fiches neuves (`lot/fiches_neuves.json`), les fiches métier, et la
page de mention des M2 nés par le M1 de leur mention (clé de la conception C, Jarvis 30/10).
Usage : python scripts/universites/dauphine_sources_pages.py [--cache <dossier du cache>]
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

DOSSIER = Path("docs/universites/dauphine")
CACHE = Path.home() / ".cache/orientia-universites/dauphine"


def norm(url: str) -> str:
    return url.rstrip("/")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, default=CACHE)
    args = ap.parse_args()
    index = {}
    for ligne in (args.cache / "index.jsonl").read_text(encoding="utf-8").splitlines():
        e = json.loads(ligne)
        index[norm(e["url"])] = e
    inv = json.loads((DOSSIER / "inventaire_dauphine.json").read_text(encoding="utf-8"))
    fn = json.loads((DOSSIER / "lot" / "fiches_neuves.json").read_text(encoding="utf-8"))["neuves"]
    neuves = {n["url"] for n in fn}
    par_url = {f["url"]: f for f in inv["formations"]}
    gardees = [f for f in inv["formations"] if f["statut_base"] == "presente" or f["url"] in neuves]
    citees: set[str] = set()
    for f in gardees:
        citees.add(norm(f["url"]))
        citees |= {norm(c["url"]) for c in f["champs"].values() if c.get("url")}
    citees |= {norm(m["url"]) for m in json.loads((DOSSIER / "graphe_metiers.json").read_text(encoding="utf-8"))["graphe"]}
    citees |= {norm(par_url[n["url"]]["parent"]) for n in fn if n["voie"] == "m1_de_la_mention"}
    absentes = sorted(u for u in citees if u not in index)
    if absentes:
        raise SystemExit(f"{len(absentes)} page(s) citée(s) absente(s) de l'index du cache, ex. {absentes[:3]}")
    pages = {u: {k: index[u][k] for k in ("url_finale", "statut", "consulte_le", "sha256")} for u in sorted(citees)}
    non_200 = sorted(u for u, p in pages.items() if p["statut"] != 200)
    if non_200:
        raise SystemExit(f"page(s) citée(s) servie(s) sans statut 200 : {non_200[:3]}")
    sortie = {"cache_index_sha256": hashlib.sha256((args.cache / "index.jsonl").read_bytes()).hexdigest(),
              "fiches_gardees": len(gardees), "pages": pages}
    (DOSSIER / "lot" / "sources_pages.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n",
                                                        encoding="utf-8")
    print(json.dumps({"fiches_gardees": len(gardees), "pages": len(pages)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
