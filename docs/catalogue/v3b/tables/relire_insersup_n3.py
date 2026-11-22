"""V3b couche 1 : table RELUE de la ligne InserSup des 144 entrées en cours d'études (demande de Jarvis du 18/11).

Relecture ligne à ligne par Claudette 2 le 18/11/2026 sur `proposition_insersup_n3.json` (`proposer_insersup_n3.py`).
Statuts : `lieu` (ligne au même UAI), `ecole_certificatrice` (ligne de la même école à un autre UAI : affichée avec
« chiffres de l'école, tous campus confondus », B523 de Matteo, option A), `aucune`, `non_etabli` (plusieurs lignes,
ou un lien que rien d'écrit ne fait). Un diplôme délivré par une autre école n'a jamais de ligne (D6).

Règles de la proposition, toutes écrites : le libellé InserSup contient tous les mots du titre RNCP (sigles entre
parenthèses ôtés ; un titre réduit au nom de l'école ne compte pas), ou « PGE » des deux côtés, ou le sigle ; et
l'école est la même : même UAI, UAI d'un certificateur RNCP, nom de l'école dans la ligne, ou UAI InserSup déjà établi
pour ce lieu par la table relue des 198. Une règle de plus, ici, décision par décision : `seul`, le certificateur RNCP
n'a qu'un diplôme visé ou à grade de ce niveau, l'UAI n'a qu'une ligne InserSup de ce niveau, ET le libellé de la ligne
nomme l'école (arbitrage de Jarvis, 18/11). ESC Amiens et Éklore Pau : non établis, sans emploi (même arbitrage).
Sortie : `data/reference/v3b_insersup_n3.csv`.
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
SORTIE = DEPOT / "data/reference/v3b_insersup_n3.csv"
RELECTEUR = "Claudette 2, 18/11/2026"
SEUL = ("le certificateur RNCP n'a qu'un diplôme visé ou à grade de ce niveau (export du 17/11) et l'UAI n'a qu'une "
        "ligne InserSup de ce niveau")

# clé -> (statut, (uai, diplome) ou None, motif)
# Arbitrages de Jarvis après la seconde passe du relecteur (18/11).
ESSEC_PGE = ("La preuve écrite existe dans InserSup lui-même : d'autres lignes du même UAI 0951214D écrivent « DE L'ESSEC », "
             "et le libellé de M000060 est le nom de l'école en toutes lettres avec « PGE » (arbitrage de Jarvis, 18/11)")
CAMPUS = "le lieu est celui d'une action Onisep de ce diplôme, sous le nom de l'école"
# Ligne qui nomme l'école en toutes lettres sans son nom court (le nom court est fait de mots génériques).
NOM_EN_TOUTES_LETTRES = {"AF.75515|0451779P": "le libellé nomme l'école en toutes lettres (« INSTITUT SUPERIEUR DU COMMERCE "
                                              "DE PARIS - PGE ») ; lien confirmé par le relecteur (seconde passe, I-23)"}

DECISIONS = {
    # Règle « seul » gardée seulement si le libellé de la ligne nomme l'école (arbitrage de Jarvis, 18/11).
    "AF.69822|0593207R": ("lieu", ("0593207R", "8000191"), SEUL + " ; et le libellé nomme l'école : « Diplôme de l'École "
                          "supérieure de journalisme de Lille »"),
    "AF.79545|0754107G": ("lieu", ("0754107G", "8000384"), SEUL + " ; et le libellé nomme l'école : « Diplôme de "
                          "directeur-directrice de la création de ESMOD »"),
    "AF.99894|0800080C": ("non_etabli", None, "la seule ligne bac+5 du lieu (M000181) s'appelle « management et gestion "
                          "opérationnelle d'entreprise » ; la règle « seul » la lierait au programme grande école, mais la "
                          "ligne de places 100 du même nom est restée non départagée dans les tables arrêtées : décision "
                          "commune à prendre (Jarvis)"),
    "AF.52576|0640096G": ("non_etabli", None, "la seule ligne du lieu (M000043) s'appelle « ... ESC de Pau - PGE » et le "
                          "diplôme RNCP « Diplôme supérieur en management » ; la règle « seul » les lierait ; rien d'écrit "
                          "ne dit que ce diplôme est le PGE : décision à prendre (Jarvis)"),
    # Comparaison avec le relecteur indépendant (Jarvis, 18/11), point 3 : l'intitulé Onisep nomme un diplôme conjoint
    # (« (ESCP - CentraleSupélec) ») que la ligne InserSup de l'ESCP ne nomme pas. Sœur cherchée dans les deux tables :
    # ESSEC sciences des données, dont la ligne écrit « DIPLOME CONJOINT - CENTRALESUPELEC ET ESSEC », reste liée.
    "AF.115888|0755901G": ("non_etabli", None, "l'intitulé Onisep nomme un diplôme conjoint (« ESCP - CentraleSupélec ») ; "
                           "la ligne M000214 (« ... DE L'ESCP ») ne nomme pas le partenaire : rien d'écrit ne dit qu'elle "
                           "couvre ce parcours"),
    "AF.22670|0754566F": ("non_etabli", None, "la ligne M000152 s'appelle « manager mode et luxe », le titre RNCP « manager "
                          "international mode et luxe » ; l'IFM a deux diplômes bac+5 ; même lecture que la ligne de places "
                          "232 (non départagée)"),
}


def main() -> None:
    prop = {x["cle"]: x for x in json.loads((ICI / "proposition_insersup_n3.json").read_text(encoding="utf-8"))["lignes"]}
    inconnues = set(DECISIONS) - set(prop)
    if inconnues:
        raise SystemExit(f"décisions sur des clés absentes : {inconnues}")
    lignes = []
    for cle, x in prop.items():
        p = x["proposition"]
        if cle in DECISIONS:
            statut, couple, motif = DECISIONS[cle]
        elif p["portee"] in ("lieu", "ecole_certificatrice"):
            statut, couple = p["portee"], (p["uai"], p["diplome"])
            motif = {"titre": "le libellé InserSup contient le titre RNCP", "pge": "« PGE » dans le libellé InserSup, "
                     "programme grande école au RNCP", "sigle": "le sigle du diplôme dans le libellé InserSup"}[p["regle"]]
            motif += " ; même école : " + ", ".join(p["preuve_ecole"])
            if p["autres_codes"]:
                motif += f" ; promotion la plus récente parmi {', '.join([p['diplome']] + p['autres_codes'])}"
        elif p["portee"] == "non_etabli":
            statut, couple = "non_etabli", None
            motif = "plusieurs lignes nomment le diplôme, même promotion : " + ", ".join(f"{u} {d}" for u, d in p["codes"])
        else:
            statut, couple, motif = "aucune", None, p.get("raison", "aucune ligne")
        lignes.append({"cle": cle, "lieu": x["lieu"], "uai": x["uai"], "rncp": x["rncp"],
                       "rncp_intitule": x["rncp_intitule"], "statut": statut,
                       "insersup_uai": couple[0] if couple else "", "insersup_diplome": couple[1] if couple else "",
                       "motif": motif, "relecteur": RELECTEUR})
    # Exigence de Jarvis (18/11) sur les liens à un autre UAI que le lieu : la ligne nomme l'école, ou une autre ligne du
    # même UAI la nomme ; sinon non établi. Toujours : le lieu est celui d'une action Onisep de ce diplôme.
    import sys
    sys.path.insert(0, str(ICI))
    sys.path.insert(0, str(ICI.parent / "mesures"))
    from proposer_insersup_n3 import ecole_tokens
    from proposer_rattachements import mots
    from communs import BRUTS
    brut = json.loads((BRUTS / "insersup_vises_2026-11-18.json").read_bytes())
    lib, par_uai = {}, {}
    for r in brut:
        lib[(r["etablissement"], r["diplome"])] = r["libelle_diplome"]
        par_uai.setdefault(r["etablissement"], set()).add(r["libelle_diplome"])
    actions = {x["cle"]: x for x in json.loads((DEPOT / "data/reference/v3b_actions.json").read_text(encoding="utf-8"))["lignes"]}
    for x in lignes:
        if x["statut"] != "ecole_certificatrice":
            continue
        tok = ecole_tokens(actions[x["cle"]])
        l = lib[(x["insersup_uai"], x["insersup_diplome"])]
        if x["cle"] == "AF.29836|0951266K":
            x["motif"] += " ; " + ESSEC_PGE
        elif x["cle"] in NOM_EN_TOUTES_LETTRES:
            x["motif"] += " ; " + NOM_EN_TOUTES_LETTRES[x["cle"]]
        elif not (tok & mots(l)):
            autre = sorted(y for y in par_uai[x["insersup_uai"]] if y != l and tok & mots(y))
            if autre:
                x["motif"] += f" ; la ligne ne nomme pas l'école par son nom court, une autre ligne du même UAI le fait : « {autre[0]} »"
            else:
                x.update(statut="non_etabli", insersup_uai="", insersup_diplome="",
                         motif=x["motif"] + " ; aucune ligne de l'UAI InserSup ne nomme l'école : non établi (Jarvis, 18/11)")
                continue
        x["motif"] += " ; " + CAMPUS
    with open(SORTIE, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]), delimiter=";")
        w.writeheader()
        w.writerows(lignes)
    print(json.dumps({"lignes": len(lignes), "statuts": dict(Counter(x["statut"] for x in lignes))}, ensure_ascii=False))


if __name__ == "__main__":
    main()
