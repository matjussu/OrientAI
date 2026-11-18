"""V3b couche 1 : PROPOSITION de la ligne InserSup des 144 entrées en cours d'études (classe N3), à relire ligne à ligne
(demande de Jarvis du 18/11 : même méthode que les 198 lignes post-bac ; `relire_insersup_n3.py`).

Même règle que `proposer_rattachements.choix_insersup` : une ligne InserSup (couple établissement, diplôme) du même
niveau dont le libellé contient tous les mots pleins du titre RNCP ; au même UAI que le lieu (portée « lieu »), sinon à
l'UAI d'un certificateur RNCP (SIREN de l'export RNCP -> UAI des structures Onisep ; portée « école certificatrice »,
affichée avec « tous campus confondus », B523). Plusieurs codes au même UAI : la promotion la plus récente. Les candidates
(même UAI, ou titre inclus ailleurs) sont gardées pour la relecture. Lecture seule. Sortie : `proposition_insersup_n3.json`.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parent / "mesures"))
sys.path.insert(0, str(ICI))
from communs import BRUTS, lire_csv  # noqa: E402
from proposer_rattachements import mots, mots_pleins  # noqa: E402

DEPOT = ICI.parents[3]
NIV = {"Diplôme visé niveau bac + 3": {3}, "Diplôme visé niveau bac + 3 ou bac + 4 grade licence": {3, 4},
       "Diplôme visé niveau bac + 4": {4}, "Diplôme visé niveau bac + 5": {5}, "Diplôme visé niveau bac + 5 grade master": {5}}


GENERIQUES_ECOLE = set("""business school management ecole institut superieur superieure superieurs commerce gestion
international internationale de des du la le les et en paris campus group groupe education school bs alpine site
programme programmes grande grandes ecoles pge diplome""".split())
PGE = re.compile(r"programmes? grandes? [ée]coles?|\bpge\b", re.I)


def ecole_tokens(a: dict) -> set[str]:
    """Mots qui nomment l'école du lieu : nom du lieu Onisep et étiquette entre parenthèses de l'intitulé (« (ISG) »),
    moins les mots génériques ; au moins 3 lettres."""
    tag = " ".join(re.findall(r"\(([^)]*)\)", a["intitule_onisep"]))
    # La ville n'est pas l'école (« Y SCHOOLS TROYES ») : deux écoles d'une même ville ne se relient pas par elle.
    return {m for m in mots(a["lieu"] + " " + tag) if m not in GENERIQUES_ECOLE and len(m) >= 3} - mots(a["commune"])


def titre_sans_pge(t: str) -> str:
    return PGE.sub(" ", re.sub(r"\((?:[^)]*grande [ée]cole[^)]*)\)", " ", t, flags=re.I))


def siren(x: str | None) -> str:
    return re.sub(r"\D", "", x or "")[:9]


def main() -> None:
    actions = json.loads((DEPOT / "data/reference/v3b_actions.json").read_text(encoding="utf-8"))["lignes"]
    n3 = [a for a in actions if a["rattachement"] == "entree_en_cours_d_etudes"]
    if len(n3) != 144:
        raise SystemExit(f"N3 attendues 144, lues {len(n3)}")
    couples = {}
    for r in json.loads((BRUTS / "insersup_vises_2026-11-18.json").read_bytes()):
        c = couples.setdefault((r["etablissement"], r["diplome"]), {
            "uai": r["etablissement"], "diplome": r["diplome"], "uo_lib": r["uo_lib"], "libelle": r["libelle_diplome"],
            "types": set(), "promos": set()})
        c["types"].add(r["type_diplome_long"])
        c["promos"].update(r["promo"] or [])
    uai_par_siren = defaultdict(set)
    for st in lire_csv("structures"):
        if st["code UAI"].strip() and siren(st["n° SIRET"]):
            uai_par_siren[siren(st["n° SIRET"])].add(st["code UAI"].strip())
    cert = defaultdict(set)
    for r in lire_csv("rncp_certificateurs"):
        if "MINISTERE" not in r["Nom_Certificateur"]:
            cert[r["Numero_Fiche"]].add(siren(r["Siret_Certificateur"]))
    import csv
    # UAI InserSup déjà établis pour un lieu par la table relue des 198 lignes post-bac (preuve écrite citée là-bas ;
    # ESSEC : 0951214D pour le lieu 0951266K) : une ligne à cet UAI est une ligne de la même école.
    uai_etabli = defaultdict(set)
    with open(DEPOT / "data/reference/v3b_rattachements.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            if r["insersup_uai"]:
                uai_etabli[r["uai"]].add(r["insersup_uai"])
    tiers = {}
    with open(DEPOT / "data/reference/v3b_tiers.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            tiers[r["cle"]] = r["verdict"]
    sortie = []
    for a in n3:
        rn = mots_pleins(titre_sans_pge(a["rncp_intitule"])) - {"diplome"}
        est_pge = bool(PGE.search(a["rncp_intitule"]) or PGE.search(a["intitule_onisep"]))
        sigles = {m for m in mots(a["sigle_onisep"] + " " + " ".join(re.findall(r"\(([A-Z]{3,})\)", a["rncp_intitule"])))}
        rn -= sigles                  # un sigle entre parenthèses du titre (« (DESMI) ») n'est pas écrit par InserSup
        ecole = ecole_tokens(a)
        uais_cert = set().union(*(uai_par_siren.get(s, set()) for s in cert.get(a["rncp"], set())))
        cands = []
        for c in couples.values():
            if a["sortie_bac_plus"] not in set().union(*(NIV[t] for t in c["types"])):
                continue
            lib = mots_pleins(c["libelle"])
            # Titre réduit au nom de l'école une fois retirés les mots du programme grande école (« Programme Grande Ecole
            # EDHEC » -> « edhec ») : il ne nomme plus le diplôme, l'inclusion ne compte pas (seule la règle PGE vaut).
            inclus = bool(rn) and not rn <= (ecole | mots(a["lieu"])) and rn <= lib
            pge = est_pge and bool(PGE.search(c["libelle"]))
            sigle = bool(sigles & mots(c["libelle"]))
            nomme_ecole = bool(ecole & (mots(c["libelle"]) | mots(c["uo_lib"]))) or c["uai"] in uai_etabli[a["uai"]]
            if c["uai"] == a["uai"] or inclus or pge or sigle:
                cands.append({"uai": c["uai"], "diplome": c["diplome"], "uo_lib": c["uo_lib"], "libelle": c["libelle"],
                              "types": sorted(c["types"]), "promos": sorted(c["promos"]), "meme_uai": c["uai"] == a["uai"],
                              "uai_certificateur": c["uai"] in uais_cert, "titre_rncp_inclus": inclus, "pge": pge,
                              "sigle": sigle, "ecole_nommee": nomme_ecole})
        prop = {"portee": "aucune", "raison": "aucune ligne ne nomme le diplôme et l'école"}
        nomme = [x for x in cands if (x["titre_rncp_inclus"] or x["pge"] or x["sigle"])]
        for portee, garde in (("lieu", [x for x in nomme if x["meme_uai"]]),
                              ("ecole_certificatrice", [x for x in nomme if x["uai_certificateur"] or x["ecole_nommee"]])):
            if garde:
                recent = max(x["promos"][-1] if x["promos"] else "" for x in garde)
                top = [x for x in garde if (x["promos"][-1] if x["promos"] else "") == recent]
                if len(top) > 1:
                    prop = {"portee": "non_etabli", "raison": "plusieurs lignes nomment le diplôme, même promotion",
                            "codes": [(x["uai"], x["diplome"]) for x in top]}
                else:
                    g = top[0]
                    prop = {"portee": portee, "uai": g["uai"], "diplome": g["diplome"], "libelle": g["libelle"],
                            "regle": "pge" if g["pge"] else "sigle" if g["sigle"] else "titre",
                            "preuve_ecole": [n for n, ok in (("même UAI", g["meme_uai"]),
                                                             ("UAI d'un certificateur RNCP", g["uai_certificateur"]),
                                                             ("nom de l'école dans la ligne", ecole & (mots(g["libelle"]) | mots(g["uo_lib"]))),
                                                             ("UAI InserSup établi pour ce lieu (table des 198)",
                                                              g["uai"] in uai_etabli[a["uai"]])) if ok],
                            "autres_codes": [x["diplome"] for x in garde if x is not g]}
                break
        if tiers.get(a["cle"]) == "autre_ecole" and prop["portee"] != "aucune":
            prop = {"portee": "aucune", "raison": "diplôme d'une autre école (table des tiers) : aucun emploi affiché (D6)",
                    "ecarte": prop}
        sortie.append({"cle": a["cle"], "AF": a["AF"], "uai": a["uai"], "lieu": a["lieu"], "commune": a["commune"],
                       "intitule_onisep": a["intitule_onisep"], "rncp": a["rncp"], "rncp_type": a["rncp_type"],
                       "rncp_intitule": a["rncp_intitule"], "sortie": a["sortie_bac_plus"], "porte": a["porte"],
                       "certificateurs": a["certificateurs"], "uais_certificateurs": sorted(uais_cert),
                       "candidates": cands, "proposition": prop})
    (ICI / "proposition_insersup_n3.json").write_text(json.dumps({"lignes": sortie}, ensure_ascii=False, indent=1) + "\n",
                                                       encoding="utf-8")
    print(json.dumps({"lignes": len(sortie), "propositions": dict(Counter(x["proposition"]["portee"] for x in sortie)),
                      "avec_candidates_sans_proposition": sum(1 for x in sortie if x["candidates"]
                                                              and x["proposition"]["portee"] == "aucune")},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
