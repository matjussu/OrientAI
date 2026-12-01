"""Carte v1 (ordre 2026-11-30-1825), copie de carte_v0, seule adaptation : sortie nommée par la base.
Les métiers Onisep dont la formation requise est dans le supérieur mais sans aucune action en base.

Usage : metiers_sans_formation.py <fiches_metiers.xml> <onisep_es.csv> [base]
Sortie : metiers_sans_formation.json (famille la plus fréquente des actions de la formation requise, et métiers).
Tableau de `relecture/metiers_sans_formation_en_base.md`.
"""
from __future__ import annotations

import csv
import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from compare_onisep import famille_onisep, rapprocheur  # noqa: E402


def main(xml: Path, es_csv: Path, base: Path) -> dict:
    en_base = rapprocheur(base)
    par_for = defaultdict(list)
    for li in csv.DictReader(open(es_csv, encoding="utf-8-sig"), delimiter=";"):
        par_for[li["FOR URL et ID Onisep"].rsplit("/", 1)[-1]].append(li)
    par_fam = defaultdict(list)
    for m in ET.parse(xml).getroot():
        fors = [x.findtext("id") for x in m.findall("formations_min_requise/formation_min_requise")]
        afs = [li for f in fors for li in par_for.get(f, [])]
        if afs and not any(en_base(li) for li in afs):
            fam = Counter(famille_onisep(li) for li in afs).most_common(1)[0][0]
            par_fam[fam].append(m.findtext("nom_metier"))
    return {"total": sum(len(v) for v in par_fam.values()),
            "par_famille": dict(sorted(par_fam.items(), key=lambda kv: -len(kv[1])))}


if __name__ == "__main__":
    base = Path(sys.argv[3] if len(sys.argv) > 3 else "data/processed/base_etape_c.sqlite").resolve()
    r = main(Path(sys.argv[1]), Path(sys.argv[2]), base)
    import hashlib
    r["base_sha_fichier"] = hashlib.sha256(base.read_bytes()).hexdigest()[:12]
    (ICI / f"metiers_sans_formation_{r['base_sha_fichier']}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    print(r["total"])
    for k, v in r["par_famille"].items():
        print(len(v), k, "|", ", ".join(v[:4]))
