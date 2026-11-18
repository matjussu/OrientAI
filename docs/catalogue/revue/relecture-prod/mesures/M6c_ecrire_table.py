"""M6c de la relecture de la prod (ordre 2026-11-17-2011, PR B) : verse dans `data/reference/metiers/correspondance_for_lot4.csv`
les filières de certificats de spécialisation validées par Matteo (15720, 18/11/2026) : les 21 « relier » et la ligne
« à vérifier » (Travaux mécanisés de génie écologique), au statut `valide`.

Entrée : la table de relecture `M6c-CS-a-valider.md` (colonnes Filière Parcoursup, Proposition, FOR). Tout le reste est
tiré des sources, jamais tapé : la filière doit exister telle quelle dans la base (type « autre », intitulé « Certificat
de Spécialisation ... »), le libellé de la FOR et les métiers qui la citent viennent des fiches Onisep
(`graphe_metiers.Sources`, `fiches_brutes`, comme `correspondance_lot4.construire`), le noeud de `norme_libelle` (comme
B225). Une filière déjà dans la table n'est jamais réécrite. Les 12 filières sans CS de l'Onisep au même nom n'ont pas
de ligne (décision 15720 : elles entrent dans le type « cs » par leur intitulé, `src/v2/outils.CS_PAR_INTITULE`).
Base de contrôle du 18/11 : la construction refuse une FOR sans action Idéo-Actions (B16, « rien à dire du diplôme ») ;
18 des 22 sont des CS agricoles dans ce cas (191 fiches). Décision de Jarvis du 18/11 (option a) : pas de ligne pour
elles, elles restent dans « cs » par l'intitulé, comme les 12 ; 4 lignes versées (172 fiches). B544.

Usage : PYTHONPATH=. python -I docs/catalogue/revue/relecture-prod/mesures/M6c_ecrire_table.py <M6c-CS-a-valider.md> <base>
"""
from __future__ import annotations

import csv
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(RACINE))
from src.collect.graphe_metiers import Sources, fiches_brutes  # noqa: E402
from src.collect.insertion import norme_libelle  # noqa: E402

TABLE = RACINE / "data/reference/metiers/correspondance_for_lot4.csv"
NOTE = ("M6c, relecture de la prod (ordre 2026-11-17-2011), table M6c-CS-a-valider.md du 18/11/2026 ; « relier » et "
        "« à vérifier » validés par Matteo en 15720")
VERSEES = ("relier", "à vérifier")
ATTENDU = 22


def lire_relecture(md: str) -> list[dict]:
    out = []
    for l in Path(md).read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(c) == 7 and c[2] in VERSEES:
            out.append({"filiere": c[0], "fiches": int(c[1]), "proposition": c[2], "FOR": c[4]})
    return out


def main(md: str, base: str) -> int:
    props = lire_relecture(md)
    if len(props) != ATTENDU:
        raise SystemExit(f"{len(props)} lignes lues dans la relecture, {ATTENDU} attendues (21 relier + 1 à vérifier)")
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    s = Sources.charger()
    par_for = defaultdict(list)
    for met, x in fiches_brutes().items():
        for fo in x["formations_min_requise"]:
            par_for[fo["id"]].append(met)
    with TABLE.open(encoding="utf-8", newline="") as fh:
        r = csv.DictReader(fh, delimiter=";")
        colonnes, lignes = list(r.fieldnames or []), list(r)
    deja = {x["filiere"] for x in lignes}
    versees, sans_actions = 0, []
    for p in props:
        n = con.execute("SELECT count(*) FROM formation WHERE type IN ('autre', 'titre_pro') AND filiere = ? "
                        "AND intitule LIKE 'Certificat de Spécialisation%'", (p["filiere"],)).fetchone()[0]
        if n != p["fiches"]:
            raise SystemExit(f"« {p['filiere']} » : {n} fiches CS en base, {p['fiches']} dans la relecture")
        if p["filiere"] in deja:
            raise SystemExit(f"« {p['filiere']} » déjà dans la table : rien n'est réécrit")
        if not s.for_actions.get(p["FOR"]):
            sans_actions.append(p["filiere"])
            continue
        lib = s.for_libelle[p["FOR"]].strip()
        lignes.append({"niveau": "cs", "filiere": p["filiere"], "fiches": str(n), "mode": "diplome",
                       "noeud": f"dn:cs:{norme_libelle(lib)}", "FOR": p["FOR"], "libelle_for": lib, "parcours": "",
                       "metiers_cites_onisep": ",".join(sorted(par_for.get(p["FOR"], []),
                                                               key=lambda m: int(m.split(".")[1]))),
                       "statut": "valide", "relu_par": "Matteo", "relu_le": "2026-11-18", "message": "15720",
                       "note": NOTE + (" (proposée « à vérifier » : libellé proche, 80 % des mots)"
                                       if p["proposition"] == "à vérifier" else "")})
        versees += 1
    with TABLE.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=colonnes, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    print(f"{versees} lignes versées ; {len(sans_actions)} sans action Idéo-Actions, sans ligne (B16) : {sans_actions}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1], sys.argv[2]))
