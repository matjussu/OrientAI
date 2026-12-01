"""Carte v1 (ordre 2026-11-30-1825), copie de carte_v0, seule adaptation : sortie nommée par la base.
Vague 1 : ce que change un catalogue Parcoursup neuf, mesuré sur le passage 2025 -> 2026.

Entrée : export CSV du jeu `fr-esr-cartographie_formations_parcoursup` filtré sur une année (ici 2026, 25 793 lignes,
relu par l'API le 16/11/2026), comparé aux fiches Parcoursup de la base servie (clé : code `gta` = identifiant_source).
Usage : mesure_catalogue.py <carto_annee.csv> [base]
Sert d'étalon pour la session 2027 (catalogue ouvert le 17/12/2026) : volume des fiches neuves et disparues.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent


def norme(t: str | None) -> str:
    import re
    import unicodedata
    t = unicodedata.normalize("NFKD", (t or "").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def main(carto: Path, base: Path) -> dict:
    lignes = list(csv.DictReader(open(carto, encoding="utf-8-sig"), delimiter=";"))
    cat = {li["gta"]: li for li in lignes if li.get("gta")}
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    en_base, cle_base = {}, {}
    for espace, ident, typ, uai, intitule in con.execute(
            "SELECT espace, identifiant_source, type, uai, intitule FROM formation WHERE espace IN ('psup','psup_app')"):
        en_base[ident] = (espace, typ)
        cle_base[ident] = ((uai or "").upper(), norme(intitule))
    neuves = [cat[g] for g in cat if g not in en_base]
    disparues = [g for g in en_base if g not in cat]
    # Une disparue est-elle renumérotée ? Même UAI et même intitulé sous un autre code. Témoin de l'instrument : sur
    # les fiches présentes des deux côtés, la part dont l'intitulé concorde (s'il est bas, l'instrument est aveugle).
    cle_cat = {(li["etab_uai"].upper(), norme(li["nm"])) for li in lignes}
    communes = [g for g in en_base if g in cat]
    temoin = sum(cle_base[g][1] == norme(cat[g]["nm"]) for g in communes)
    renumerotees = sum(cle_base[g] in cle_cat for g in disparues)
    return {
        "carto": {"chemin": str(carto), "sha256": hashlib.sha256(carto.read_bytes()).hexdigest()[:12],
                  "lignes": len(lignes), "annee": sorted({li["annee"] for li in lignes})},
        "base_sha_fichier": hashlib.sha256(base.read_bytes()).hexdigest()[:12],
        "fiches_parcoursup_en_base": len(en_base),
        "catalogue_codes": len(cat),
        "communes_aux_deux": len(set(cat) & set(en_base)),
        "neuves_au_catalogue": len(neuves),
        "neuves_par_type": Counter(li["tf"] for li in neuves).most_common(25),
        "neuves_en_apprentissage": sum(bool(li["app"]) for li in neuves),
        "disparues_du_catalogue": len(disparues),
        "disparues_par_type": Counter(en_base[g][1] for g in disparues).most_common(),
        "disparues_retrouvees_sous_un_autre_code": renumerotees,
        "temoin_intitule_concordant_sur_les_communes": f"{temoin} sur {len(communes)}",
    }


if __name__ == "__main__":
    carto = Path(sys.argv[1]).resolve()
    base = Path(sys.argv[2] if len(sys.argv) > 2 else "data/processed/base_etape_c.sqlite").resolve()
    r = main(carto, base)
    (ICI / f"mesure_catalogue_{r['base_sha_fichier']}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
    print(json.dumps(r, ensure_ascii=False, indent=1))
