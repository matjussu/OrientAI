"""Résumé versionné de la preuve de M1 (ordre 2026-10-03-1255) et liste nommée des rangements, depuis les mesures.

    python docs/domaines/m1/resumer.py --mesures <dossier des écarts> --base data/processed/base_etape_c.sqlite \
        --ancienne-base <sqlite> --rejeu <sqlite du T-REJEU>

Écrit `docs/domaines/m1/mesures/preuve.json` (comptes lus dans les fichiers `ecarts.json`, `temoin_ecarts.json`,
`image_ecarts.json` produits par docs/debouches/socle/preuve_socle.py comparer) et `docs/domaines/m1/rangements.csv`
(une ligne par formation : principaux et secondaires avec leur libellé d'élève et leur statut), la liste que Matteo
relit avant M2. Aucun chiffre tapé.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.collect.base_etape_c import TOUTES_CLES, empreinte_canonique  # noqa: E402
from src.collect.graphe_domaines import AFFICHE  # noqa: E402

ICI = Path(__file__).resolve().parent


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def comptes(p: Path) -> dict:
    d = json.loads(p.read_text(encoding="utf-8"))
    return {k: d[k] for k in ("sorties_comparees", "identiques", "ecarts", "ecarts_par_sortie", "fiches_dans_un_ecart")}


def diff_par_cle(ancienne: Path, nouvelle: Path) -> dict:
    """Par table (clés de src.base_c.CLES), lignes ajoutées, retirées et modifiées ; `meta` exclue comme de
    l'empreinte. Une colonne neuve à NULL (lien.role) ne compte pas comme une modification ; tout le reste compte."""
    out = {}
    for table, cles in TOUTES_CLES.items():
        if table == "meta":
            continue
        lus = []
        for base in (ancienne, nouvelle):
            con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
            cur = con.execute(f"SELECT * FROM {table}")
            cols = [d[0] for d in cur.description]
            lus.append({tuple(r[cols.index(c)] for c in cles): dict(zip(cols, r)) for r in cur})
        a, b = lus
        neuves = set(next(iter(b.values()), {})) - set(next(iter(a.values()), {}))
        modifiees = [k for k in set(a) & set(b) if a[k] != {c: v for c, v in b[k].items()
                                                            if c not in neuves or v is not None}]
        out[table] = {"ajoutees": len(set(b) - set(a)), "retirees": len(set(a) - set(b)),
                      "modifiees": len(modifiees), "exemples_modifiees": sorted(map(str, modifiees))[:3],
                      "colonnes_neuves": sorted(neuves)}
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mesures", type=Path, required=True)
    ap.add_argument("--base", type=Path, required=True)
    ap.add_argument("--ancienne-base", type=Path, required=True)
    ap.add_argument("--rejeu", type=Path, required=True)
    a = ap.parse_args(argv)
    preuve = comptes(a.mesures / "ecarts.json")
    temoin = comptes(a.mesures / "temoin_ecarts.json")
    image = comptes(a.mesures / "image_ecarts.json")
    if preuve["sorties_comparees"] == 0 or temoin["ecarts"] == 0:
        raise SystemExit("preuve sur zéro sortie, ou témoin sans écart : elle ne prouverait rien")
    e_base, c_base = empreinte_canonique(a.base)
    e_rejeu, c_rejeu = empreinte_canonique(a.rejeu)
    e_ancienne, c_ancienne = empreinte_canonique(a.ancienne_base)
    con = sqlite3.connect(f"file:{a.base}?mode=ro", uri=True)
    con.execute(f"CREATE TEMP TABLE aff AS {AFFICHE} SELECT poste, aff FROM affiche")
    lignes = []
    for fid, typ, intitule, etab, dom, regle in con.execute(
            "SELECT id, type, intitule, etablissement, domaine, domaine_regle FROM formation ORDER BY id"):
        r = con.execute("""SELECT l.role, l.vers, n.libelle, replace(a.aff, 'dom:aff:', ''), l.statut, l.regle_id
            FROM lien l JOIN noeud n ON n.noeud_id = l.vers LEFT JOIN temp.aff a ON a.poste = l.vers
            WHERE l.de = ? AND l.nature = 'rangee_dans' ORDER BY l.role, l.ordre, l.vers""", (fid,)).fetchall()
        fmt = lambda role: " ; ".join(f"{aff} ({lib}, {st}, {rg})" for ro, _, lib, aff, st, rg in r if ro == role)  # noqa: E731
        lignes.append({"id": fid, "type": typ, "intitule": intitule, "etablissement": etab,
                       "raison_inclusion": f"{dom} ({regle})", "principal": fmt("principal"),
                       "secondaires": fmt("secondaire"),
                       "a_relire": int(any(st == "propose" for *_, st, _ in r))})
    with (ICI / "rangements.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lignes[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    par_type_aff = Counter()
    for typ, aff in con.execute("""SELECT f.type, replace(a.aff, 'dom:aff:', '') FROM lien l JOIN formation f
            ON f.id = l.de LEFT JOIN temp.aff a ON a.poste = l.vers WHERE l.nature = 'rangee_dans'
            AND l.role = 'principal'"""):
        par_type_aff[f"{typ}|{aff}"] += 1
    doc = {
        "ordre": "2026-10-03-1255, marche M1 (ajout que rien ne lit)",
        "commande": "docs/debouches/socle/preuve_socle.py dump (ancien, nouveau, témoin, image) puis comparer",
        "ancien": {"code": "git archive 6af9a47b (main, étape 3 en prod)", "base_sha_fichier": sha(a.ancienne_base)[:12],
                   "empreinte": e_ancienne[:12]},
        "nouveau": {"code": "git archive f4105394 (feat/domaine-par-mention)", "base_sha_fichier": sha(a.base)[:12],
                    "empreinte": e_base[:12]},
        "preuve": preuve,
        "temoin_positif": {"modification": "établissement de psup:35342 suffixé « (témoin) »", **temoin},
        "image_de_prod": {"note": "nouveau code dans l'image du Dockerfile (python:3.12-slim, SQLite 3.46.1), contre le "
                                  "dump local (SQLite 3.45.1)", **image},
        "t_rejeu": {"code": "git archive f4105394, bruts en lien dur, pipeline_donnee complet",
                    "empreinte": e_rejeu[:12], "egale_a_la_base_livree": e_rejeu == e_base and c_rejeu == c_base,
                    "sha_fichier_du_rejeu": sha(a.rejeu)[:12]},
        "lignes": {"avant": c_ancienne, "apres": c_base},
        "diff_par_cle": diff_par_cle(a.ancienne_base, a.base),
        "rangements": {
            "par_role_et_statut": {f"{ro}|{st}": n for ro, st, n in con.execute(
                "SELECT role, statut, count(*) FROM lien WHERE nature = 'rangee_dans' GROUP BY 1, 2 ORDER BY 1, 2")},
            "principaux_par_type_et_affichage": dict(sorted(par_type_aff.items())),
            "formations_sans_principal": con.execute(
                "SELECT count(*) FROM formation f WHERE NOT EXISTS (SELECT 1 FROM lien l WHERE l.de = f.id AND "
                "l.nature = 'rangee_dans' AND l.role = 'principal')").fetchone()[0],
            "formations_a_relire": sum(x["a_relire"] for x in lignes),
            "doubles_diplomes": con.execute("SELECT count(*) FROM noeud WHERE json_extract(attributs_json, "
                                            "'$.double_diplome') = 1").fetchone()[0],
        },
    }
    (ICI / "mesures").mkdir(exist_ok=True)
    (ICI / "mesures/preuve.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: doc[k] for k in ("preuve", "temoin_positif", "image_de_prod", "t_rejeu")}, ensure_ascii=False)[:900])
    print(doc["rangements"]["par_role_et_statut"], "à relire :", doc["rangements"]["formations_a_relire"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
