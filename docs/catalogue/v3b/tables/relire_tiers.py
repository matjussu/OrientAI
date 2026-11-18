"""V3b couche 1 : table RELUE des diplômes délivrés par un autre organisme que le lieu (contrôle T-V3B-TIERS).

Population : les 66 lignes de `../mesures/m7_detail.json` dont l'école du lieu n'est pas reconnue comme certificatrice
par le SIREN (48 « non », 9 « partenaire », 9 « inconnu » : SIREN différent, partenaire habilité, ou lieu sans SIREN).
Relues le 18/11/2026 par Claudette 2, en lisant le nom du lieu (Onisep), les certificateurs et les partenaires
habilités de la fiche RNCP (export du 17/11).

Verdicts :
- `meme_ecole` : le certificateur est l'école du lieu, sa structure juridique ou son réseau (campus, CCI gestionnaire,
  association de l'école) : aucune phrase « délivré par » ;
- `autre_ecole` : une autre école délivre le diplôme, préparé au lieu : la fiche dit « Le diplôme est délivré par X ;
  la formation a lieu à Y » (CONCEPTION, cas 5), et l'emploi InserSup du certificateur n'y est pas affiché (D6) ;
- `non_etabli` : le lien n'est pas lisible dans les sources ouvertes : aucune phrase (on ne dit rien plutôt que faux).
Les verdicts sont donnés par motif sur le couple (nom du lieu, nom du certificateur) ; chaque ligne du fichier en reçoit
un, sinon l'écriture échoue. Sortie : `data/reference/v3b_tiers.csv`.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
sys.path.insert(0, str(ICI.parent / "mesures"))
from communs import lire_csv  # noqa: E402

SORTIE = DEPOT / "data/reference/v3b_tiers.csv"
RELECTEUR = "Claudette 2, 18/11/2026"
MIN = "MINISTERE DE L'ENSEIGNEMENT SUPERIEUR ET DE LA RECHERCHE"

# (motif sur le nom du lieu, motif sur les certificateurs hors ministère) -> (verdict, école qui délivre, motif)
REGLES = [
    (r"^Brassart", r"ECOLE BRASSART", "meme_ecole", "", "campus de l'école Brassart"),
    (r"^Institut Supérieur de Gestion", r"INSTITUT SUPERIEUR DE GESTION", "meme_ecole", "", "campus de l'ISG"),
    (r"^Institut Supérieur de Commerce", r"INSTITUT SUPERIEUR COMMERCE PARIS", "meme_ecole", "",
     "campus d'Orléans de l'ISC Paris, habilité au RNCP"),
    (r"^NEOMA", r"NEOMA BUSINESS SCHOOL", "meme_ecole", "", "NEOMA, autre SIREN de la même école"),
    (r"^École Fauchon", r"NEOMA BUSINESS SCHOOL", "autre_ecole", "NEOMA Business School",
     "diplôme de NEOMA (bachelor management des services), préparé à l'École Fauchon (parcours Gastronomie)"),
    (r"^IDRAC", r"ASSOCIATION INTERNATIONALE POUR LA FORMATION", "non_etabli", "",
     "certificateur « Association internationale pour la formation » : lien avec IDRAC supposé (même diplôme sur tous "
     "les campus), non lisible dans les sources ouvertes"),
    (r"^École supérieure de commerce et", r"ASSOCIATION INTERNATIONALE POUR LA FORMATION", "non_etabli", "",
     "même certificateur que les campus IDRAC ; lien avec l'école du lieu non lisible"),
    (r"^EGC Business School", r"CHAMBRE|EGC|EMECI|ASSOC PROMOTION", "meme_ecole", "",
     "EGC gérée par sa chambre de commerce ou son association ; certificateur du réseau EGC"),
    (r"^École Ferrandi|^FERRANDI", r"FERRANDI", "meme_ecole", "", "campus de Ferrandi (CCI Paris Île-de-France)"),
    (r"^Strate", r"STRATE COLLEGE", "meme_ecole", "", "campus de Strate, habilité au RNCP"),
    (r"^École de management Léonard de V", r"^$|DE VINCI HIGHER EDUCATION", "meme_ecole", "",
     "EMLV, pôle Léonard de Vinci (De Vinci Higher Education)"),
    (r"^École universitaire de recherche", r"ESRA", "autre_ecole", "ESRA",
     "diplôme de l'ESRA, préparé à l'École universitaire de recherche de Cannes"),
    (r"^Besign", r"ECOLE DE DESIGN NANTES ATLANTIQUE", "autre_ecole", "L'École de design Nantes Atlantique",
     "Besign (The Sustainable Design School) habilitée à former au RNCP ; diplôme de l'École de design Nantes"),
    (r"^Sports Management School", r"ECOLE DES DIRIGEANTS ET CREATEURS", "autre_ecole", "EDC Paris Business School",
     "diplôme de l'EDC (École des dirigeants et créateurs d'entreprise), préparé à Sports Management School (cas 5)"),
    (r"^Université de technologie de Com", r"EDHEC", "autre_ecole", "EDHEC Business School",
     "International BBA de l'EDHEC en double diplôme avec l'UTC"),
    (r"^EFREI", r"ISIT", "autre_ecole", "l'ISIT", "diplôme de l'ISIT préparé à l'EFREI"),
    (r"^École des Hautes Études Commerci", r"ECOLE POLYTECHNIQUE", "autre_ecole", "l'École polytechnique",
     "Master of Science and Technology certifié par l'École polytechnique, préparé à HEC"),
    (r"^CentraleSupélec", r"ESCP", "autre_ecole", "ESCP Business School",
     "diplôme de l'ESCP en double diplôme avec CentraleSupélec"),
    (r"^Lycée Notre-Dame des Minimes", r"GRENOBLE ECOLE DE MANAGEMENT", "autre_ecole", "Grenoble École de management",
     "bachelor de GEM préparé au lycée des Minimes (partenaire habilité au RNCP)"),
    (r"^INSEEC", r"CENTRE (D')?ETUDES EUROPEEN", "meme_ecole", "",
     "INSEEC - École de commerce européenne : certificateurs « Centre d'études européen » du même groupe"),
]


def main() -> None:
    m7 = json.loads((ICI.parent / "mesures/m7_detail.json").read_text(encoding="utf-8"))
    part = defaultdict(list)
    for r in lire_csv("rncp_partenaires"):
        part[r["Numero_Fiche"]].append(f"{r['Nom_Partenaire']} ({r['Habilitation_Partenaire']})")
    pop = [a for a in m7 if a["ecole_certificatrice"] != "oui"]
    if len(pop) != 66:
        raise SystemExit(f"population attendue 66, lue {len(pop)}")
    lignes, sans = [], []
    for a in pop:
        certs = " | ".join(c for c in a["certificateurs"] if c != MIN)
        regle = [r for r in REGLES if re.search(r[0], a["lieu"]) and re.search(r[1], certs)]
        if len(regle) != 1:
            sans.append((a["AF"], a["uai"], a["lieu"], certs, len(regle)))
            continue
        _, _, verdict, delivre, motif = regle[0]
        lignes.append({"cle": f"{a['AF']}|{a['uai']}", "classe": a["classe"], "lieu": a["lieu"], "uai": a["uai"],
                       "rncp": a["rncp"], "intitule_onisep": a["intitule_onisep"], "siren": a["ecole_certificatrice"],
                       "certificateurs": certs, "partenaires_rncp": " | ".join(part.get(a["rncp"], [])),
                       "verdict": verdict, "delivre_par": delivre, "motif": motif, "relecteur": RELECTEUR})
    if sans:
        raise SystemExit(f"lignes sans règle unique : {sans}")
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    with open(SORTIE, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]), delimiter=";")
        w.writeheader()
        w.writerows(lignes)
    print(json.dumps({"lignes": len(lignes), "verdicts": dict(Counter(x["verdict"] for x in lignes)),
                      "par_siren": dict(Counter(f"{x['siren']} -> {x['verdict']}" for x in lignes))},
                     ensure_ascii=False, default=str, indent=1))


if __name__ == "__main__":
    main()
