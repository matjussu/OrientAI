"""Audit 3, contrôle du codage : une perte codée « repere » (connaissance absente de nos sources) l'est-elle vraiment, ou
la donnée est-elle dans la base et mal lue ? Lecture seule de la base gelée v1 (sha256 9b47dad5f5e5...). Rejouable :

    python3 docs/forme/audits_2026-10-13/repere_base.py ~/sauvegardes/clairiere-v1-2026-10-13/base_etape_c.sqlite

Témoins positifs dans le même run : deux pertes codées « fiche_non_trouvee » dont la donnée DOIT être présente (coût de
l'ISRP, coût de l'IFE de Bordeaux) ; si elles sortent absentes, la requête est aveugle et le reste ne prouve rien.
"""
from __future__ import annotations

import hashlib
import sqlite3
import sys

CAS = [  # (tour, code, ce que le juge attendait, clause SQL sur formation f / lieu l, motif de champ)
    ("V-INF-10.0", "repere", "frais de l'EFREI Bordeaux", "f.etablissement LIKE '%EFREI%' AND l.commune LIKE '%Bordeaux%'", "cout%"),
    ("V-INF-09.0", "repere", "BUT info de Lille en alternance",
     "f.intitule LIKE 'BUT%nformatique%' AND l.commune IN ('Villeneuve-d''Ascq','Lille')", "alternance"),
    ("V-SAN-08.1", "repere", "droits de la Sorbonne (psychomotricité)",
     "f.intitule LIKE '%sychomot%' AND f.etablissement LIKE '%Sorbonne%'", "cout%"),
    ("V-SAN-08.0", "fiche_non_trouvee", "frais de l'ISRP (témoin positif)", "f.etablissement LIKE '%ISRP%'", "cout%"),
    ("V-SAN-20.1", "fiche_non_trouvee", "coût de l'IFE de Bordeaux (témoin positif)",
     "f.intitule LIKE '%rgoth%' AND l.commune LIKE '%Bordeaux%'", "cout%"),
]


def main() -> int:
    chemin = sys.argv[1]
    with open(chemin, "rb") as fh:
        print("base", hashlib.sha256(fh.read()).hexdigest()[:12])
    c = sqlite3.connect(f"file:{chemin}?mode=ro", uri=True)
    temoins_ok = True
    for tour, code, attendu, ou, champ in CAS:
        ids = [r[0] for r in c.execute(f"SELECT f.id FROM formation f JOIN lieu l ON l.id = f.id WHERE {ou}")]
        vals = [r for i in ids for r in c.execute(
            "SELECT id, champ, valeur_num, valeur_texte FROM valeur WHERE id = ? AND champ LIKE ? "
            "AND (valeur_num IS NOT NULL OR valeur_texte IS NOT NULL)", (i, champ))]
        utiles = [v for v in vals if not (v[1] in ("cout", "alternance") and not v[2])]
        present = bool(utiles)
        print(f"{tour} [{code}] {attendu} : {len(ids)} fiche(s), donnée {'PRÉSENTE' if present else 'absente'} {utiles[:3]}")
        if code == "fiche_non_trouvee" and not present:
            temoins_ok = False
    n, nd, num = c.execute("SELECT count(*), sum(non_diffuse), sum(valeur_num IS NOT NULL) FROM fait "
                           "WHERE indicateur = 'salaire_median_net'").fetchone()
    print(f"V-INF-14.1, V-MAT-09.0 [repere] salaires : {n} faits salaire_median_net, {nd} non diffusés, {num} avec valeur")
    if not temoins_ok:
        print("TÉMOIN POSITIF ROUGE : la requête ne voit pas une donnée présente, les « absente » ci-dessus ne prouvent rien")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
