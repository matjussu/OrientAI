"""Recopie de la relecture de Matteo (Telegram 13393, 22/10/2026, « Ok relecture », relayé par Jarvis) dans les fichiers
de référence. Lecture de la base de SIMULATION sur laquelle la liste RELECTURE-lot1.md a été générée (les lignes
relues sont celles-là), écriture des seuls fichiers de `data/reference`. Rien n'est tapé : chaque ligne vient de la base
ou des fichiers de relecture.

Ce que 13393 valide (message de Jarvis du 22/10, 13h33Z) : sections 1, 2, 4, 5, 7, 8 et 9 selon les recos (section 7
avec les métiers de la licence Droit visibles depuis une double droit-éco ; section 9 : les métiers marqués R1 sont
retirés, aussi pour les BUT et le DCG). Section 6 (insertion des masters éco) NON validée : `paysage_mention_master`
reste `propose` sur le périmètre éco-gestion. Section 3 : rien à relire.

    PYTHONPATH=. python docs/domaines/eco_gestion/lot1/recopier_13393.py --base <base de simulation>
"""
from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE / "docs/couverture"))
from relecture_lots12 import Base, sous_bac2  # noqa: E402

DOM = RACINE / "data/reference/domaines"
MET = RACINE / "data/reference/metiers"
FIL = RACINE / "data/reference/debouches/regles_relues_fil.csv"
MESSAGE = "13393"
LE = "2026-10-22"
RELU_DOM = "Matteo (13393, « Ok relecture », relayé par Jarvis)"
BUT_ECO = ("Gestion des entreprises et des administrations", "Techniques de commercialisation",
           "Gestion administrative et commerciale des organisations")


def lire(p: Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def ecrire(p: Path, lignes: list[dict], colonnes: list[str]) -> None:
    with p.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=colonnes, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


def valider(p: Path, choisir, relu: str, message: bool = False) -> int:
    lignes = lire(p)
    colonnes = list(lignes[0])
    n = 0
    for r in lignes:
        if choisir(r):
            if r["statut"] != "propose":
                raise SystemExit(f"{p.name} : ligne déjà {r['statut']} : {r}")
            r.update({"statut": "valide", "relu_par": relu, "relu_le": LE})
            if message:
                r["message"] = MESSAGE
            n += 1
    ecrire(p, lignes, colonnes)
    return n


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", type=Path, required=True, help="base de simulation de la liste relue")
    a = ap.parse_args(argv)
    con = sqlite3.connect(f"file:{a.base}?mode=ro", uri=True)
    b = Base(con)
    comptes = {}
    # Section 1 : rangements par type.
    comptes["1_regles_par_type"] = valider(DOM / "regles_par_type.csv", lambda r: r["id"].startswith("EG-"), RELU_DOM)
    # Section 2 : discipline 31.
    comptes["2_affiche_comme_31"] = valider(DOM / "affiche_comme.csv", lambda r: (r["nomenclature"], r["niveau"],
                                            r["code"]) == ("sise", "disc", "31"), RELU_DOM)
    # Section 4 : doubles licences du lot.
    comptes["4_doubles"] = valider(DOM / "doubles_licences.csv", lambda r: "lot 1 éco-gestion" in r["note"], RELU_DOM)
    # Section 5 : seconde mention des doubles, sur le périmètre éco-gestion (une ligne par périmètre relu).
    fil = lire(FIL)
    if any(r["perimetre"] == "eco_gestion" for r in fil):
        raise SystemExit("regles_relues_fil.csv : une ligne eco_gestion existe déjà")
    sec = con.execute("SELECT count(*) FROM lien l JOIN formation f ON f.id = l.de WHERE l.regle_id = "
                      "'seconde_mention_double_licence' AND f.domaine = 'eco_gestion'").fetchone()[0]
    fil.append({"regle_id": "seconde_mention_double_licence", "statut": "valide", "relu_par": f"Matteo ({MESSAGE})",
                "relu_le": LE, "perimetre": "eco_gestion",
                "note": f"double licence éco-gestion : lien vers la seconde mention ; liste complète ({sec} liens), "
                        "docs/domaines/eco_gestion/lot1/RELECTURE-lot1.md, section 5 ; « Ok relecture » (13393)"})
    ecrire(FIL, fil, list(fil[0]))
    comptes["5_secondes_mentions"] = sec
    # Section 8 : lignes BUT et DCG de la table du lot 4.
    lot4 = lire(MET / "correspondance_for_lot4.csv")
    noeuds_lot4 = [r["noeud"] for r in lot4 if r["niveau"] == "dcg" or (r["niveau"] == "but" and r["filiere"] in BUT_ECO)]
    comptes["8_lot4"] = valider(MET / "correspondance_for_lot4.csv", lambda r: r["noeud"] in noeuds_lot4, "Matteo", True)
    # Sections 7 et 8 : mentions relues (une ligne par noeud), et rejets R1 (section 9).
    mentions = [r[0] for r in con.execute("""SELECT DISTINCT l.de FROM lien l WHERE l.nature = 'accessible_avec'
        AND l.statut = 'propose' AND (l.de LIKE 'dn:master:%' OR l.de LIKE 'dn:licence:%') AND EXISTS (SELECT 1 FROM lien r
        JOIN formation f ON f.id = r.de WHERE r.vers = l.de AND r.nature = 'releve_de' AND f.domaine = 'eco_gestion')
        ORDER BY l.de""")]
    relecture = lire(MET / "relecture_mentions.csv")
    deja = {r["mention_noeud"] for r in relecture}
    nouvelles = []
    for n in mentions + noeuds_lot4:
        if n in deja:
            raise SystemExit(f"relecture_mentions.csv : {n} déjà présente")
        niveau = n.split(":")[1]
        nouvelles.append({"mention_noeud": n, "libelle": b.libelle[n], "niveau": niveau, "statut": "valide",
                          "relu_par": "Matteo", "relu_le": LE, "message": MESSAGE,
                          "note": "lot 1 éco-gestion, docs/domaines/eco_gestion/lot1/RELECTURE-lot1.md, section "
                                  + ("8" if n in noeuds_lot4 else "7")})
    ecrire(MET / "relecture_mentions.csv", relecture + nouvelles, list(relecture[0]))
    comptes["7_8_mentions"] = len(nouvelles)
    decides = lire(MET / "liens_metiers_decides.csv")
    deja = {(r["mention_noeud"], r["metier"]) for r in decides}
    rejets = []
    for n in mentions + noeuds_lot4:
        for m in b.metiers(n):
            # R1 ne s'applique pas aux BUT (Matteo, terminal de Claudette 2, 22/10 ; 13404) : les 37 rejets écrits par
            # la première passe sont retirés par retirer_r1_but.py.
            if sous_bac2(m["acces"]) and not n.startswith("dn:but:"):
                cle = (n, f"met:{m['id']}")
                if cle in deja:
                    raise SystemExit(f"liens_metiers_decides.csv : décision déjà présente {cle}")
                rejets.append({"mention_noeud": n, "metier": f"met:{m['id']}", "libelle": m["metier"],
                               "statut": "rejete", "relu_par": "Matteo", "relu_le": LE, "message": MESSAGE,
                               "note": f"R1 : niveau d'accès Onisep {m['acces']}, inférieur à bac+2"
                                       + (" (appliquée aux BUT et au DCG, 13393)" if n in noeuds_lot4 else "")})
    ecrire(MET / "liens_metiers_decides.csv", decides + rejets, list(decides[0]))
    comptes["9_rejets_r1"] = len(rejets)
    print(json.dumps(comptes, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
