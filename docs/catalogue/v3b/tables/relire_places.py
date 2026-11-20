"""V3b couche 1 : table RELUE des places 2026 par programme et par école (contrôle T-V3B-PLACES).

Entrée : `proposition_places.json` (`proposer_places.py`, sur `places_2026_lignes.json` d'`extraire_places.py`).
Relecture ligne à ligne par Claudette 2 le 18/11/2026 : chaque proposition « nomme » et « seul_du_niveau » lue contre
le titre RNCP, chaque ligne non départagée ou sans diplôme du niveau décidée ici. Une décision est indexée par le numéro
de ligne ET le début de son texte : si l'extraction renumérote, l'écriture échoue au lieu de prêter des places.

Statuts : `lie` (la ligne de places porte ce diplôme du périmètre), `hors_perimetre` (programme absent du périmètre :
exécutif, titre RNCP, diplôme sorti du lot ou école hors lot), `non_departage` (plusieurs diplômes possibles, rien
d'écrit ne départage). Sortie : `data/reference/v3b_places_2026.csv`, une ligne par porte d'entrée (colonne, libellé,
nombre, page du PDF).
"""
from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
DEPOT = ICI.parents[3]
SORTIE = DEPOT / "data/reference/v3b_places_2026.csv"
RELECTEUR = "Claudette 2, 18/11/2026"
SOURCE = "Places offertes, session de concours 2026, établissements techniques privés et consulaires (ministère, 02/2026)"

H = "hors_perimetre"
ND = "non_departage"


def lie(rncp: str, motif: str) -> tuple:
    return ("lie", rncp, motif)


# n -> (début attendu du texte, (statut, rncp, motif))
DECISIONS = {
    17: ("SCBS - South Champagne", lie("RNCP36682", "annexe 2, programme grande école après prépa : le PGE de SCBS")),
    26: ("Kedge Business School Programme supérieur de gestion", (H, "", "bachelor Kedge (bac+3) : aucun code RNCP à "
                                                                    "l'Onisep, sorti du lot (CONCEPTION, section 2, sort b)")),
    39: ("Kedge Business School EBP International", lie("RNCP42245", "« EBP International » = titre RNCP")),
    42: ("NEOMA Programme TEMA", lie("RNCP42260", "« TEMA » = titre RNCP (tech et management)")),
    44: ("SKEMA Business School Diplôme d’études supérieures en management international des en",
         lie("RNCP40811", "titre RNCP, bac+4 (DESMIE)")),
    68: ("Audencia Business School Programme Politiques Publiques", (H, "", "programme absent du périmètre")),
    69: ("Audencia Business School Diplôme d’études supérieures en communication", (H, "", "Audencia SciencesCom : fiche "
                                                                                        "RNCP échue, sortie du lot")),
    70: ("Audencia Business School Bachelor en Management de Projet", (H, "", "programme absent du périmètre")),
    74: ("BSB (ESC Dijon- Bourgogne) Diplôme d’études spécialisées en management des industries",
         lie("RNCP39441", "titre RNCP « études spécialisées en management des industries créatives », bac+5")),
    83: ("EDHEC Business School Diplôme en administration des affaires internationales", (H, "", "programme absent du "
                                                                                                  "périmètre")),
    84: ("EDHEC Business School Diplôme pour cadres dirigeants", (H, "", "formation de cadres, absente du périmètre")),
    86: ("EDHEC Business School Diplôme Supéreiur en Gestion des Affaires", (H, "", "programme absent du périmètre")),
    94: ("EM Lyon business school - Diplôme d’études supérieures en management avancé", (H, "", "programme absent du "
                                                                                               "périmètre")),
    100: ("ESC Amiens Diplôme en Management et gestion opérationnelle", (ND, "", "seul bac+5 de l'école au périmètre : "
                                                                        "le programme grande école ; la ligne nomme un "
                                                                        "autre intitulé, rien ne les relie")),
    104: ("ESCP Business School Diplôme d’enseignement supérieur en management international", (H, "", "programme "
                                                                                                    "absent du périmètre")),
    106: ("ESCP Business School Diplôme en sciences du management", (H, "", "programme absent du périmètre")),
    107: ("ESCP Business School Diplôme pour dirigeants", (H, "", "formation de dirigeants, absente du périmètre")),
    108: ("ESCP Business School Diplôme pour cadres", (H, "", "formation de cadres, absente du périmètre")),
    113: ("ESLSCA DES Finance", (H, "", "bac+5 ; le seul diplôme ESLSCA du périmètre est le bachelor finance (bac+3)")),
    115: ("ESSCA Diplôme avancé en management durable", (H, "", "autre programme que le PGE ; absent du périmètre")),
    116: ("ESSCA Diplôme d’Etudes Spécialisées en Management et Innovation", (H, "", "autre programme que le PGE ; absent "
                                                                                "du périmètre")),
    117: ("ESSEC Business School - Diplôme en gestion stratégique", (H, "", "formation de cadres, absente du périmètre")),
    119: ("ESSEC Business School - Bachelor en sciences du management – Diplôme d’études supérieures en management, "
          "sciences humaines", (H, "", "programme absent du périmètre")),
    127: ("Ferrandi Paris Diplôme manager dans l'hôtellerie restauration",
          lie("RNCP41942", "« manager dans l'hôtellerie restauration (MHR) » = titre RNCP « management dans l'hôtellerie "
                           "restauration »")),
    130: ("GEM - Diplôme d’Etudes Supérieures en Management, IA", (H, "", "autre programme que le DES en management "
                                                                         "international ; absent du périmètre")),
    134: ("GEM - Diplôme d’études en stratégie", (H, "", "programme absent du périmètre")),
    136: ("HEC Diplôme en économie financière", (H, "", "programme absent du périmètre")),
    141: ("HEC Diplôme en sciences du management", (ND, "", "peut être le programme grande école (RNCP39431) sous un "
                                                            "autre nom ; rien d'écrit ne les relie")),
    142: ("HEC Diplôme en gestion et administration", (H, "", "formation de cadres, absente du périmètre")),
    143: ("HEC - Diplôme de gestion des entreprises pour dirigeants", (H, "", "formation de dirigeants, absente du "
                                                                             "périmètre")),
    144: ("HEC - Diplôme en innovation et entrepreneuriat", (H, "", "programme absent du périmètre")),
    153: ("IÉSEG Diplôme d’études spécialisées en management international",
          lie("RNCP41034", "titre RNCP (DESMI), bac+5")),
    154: ("IÉSEG Diplôme de direction des activités", (H, "", "programme absent du périmètre")),
    161: ("IPAG Business School Diplôme d'études supérieures en gestion", (H, "", "bachelor IPAG : aucun code RNCP à "
                                                                               "l'Onisep, sorti du lot (sort b)")),
    167: ("ISG Paris Diplôme d’études spécialisées en management et gestion de projets",
          lie("RNCP38874", "titre RNCP, bac+5")),
    174: ("Montpellier Business School (MBS School of Business) Diplôme de Responsable", (H, "", "autre programme que le "
                                                                                              "bachelor du périmètre")),
    180: ("PSB (Paris School of Business) Programme en Tech for Management",
          lie("RNCP41051", "« Tech for Management » : management technologique (même lecture que le rattachement)")),
    183: ("Rennes School of business Diplôme supérieur en logistique", lie("RNCP41232", "titre RNCP, bac+5")),
    189: ("SCBS (Troyes) Diplôme Supérieur de management international", (H, "", "programme absent du périmètre")),
    190: ("SKEMA Business School Diplôme manager d'affaires", (H, "", "programme absent du périmètre")),
    191: ("SKEMA Business School Diplôme d'études spécialisées en management international",
          lie("RNCP41056", "titre RNCP (DESMI), bac+5")),
    193: ("SUP de V Diplôme Manager en stratégie", (H, "", "bac+5 ; le seul diplôme de Sup de V au périmètre est bac+3")),
    197: ("ESCE Diplôme d'Etudes Avancées en Commerce International", lie("RNCP41190", "titre RNCP (DEACI)")),
    200: ("Audencia SciencesCom", (H, "", "Audencia SciencesCom : fiche RNCP échue, sortie du lot")),
    228: ("HEC Bachelor en sciences du management", (H, "", "bachelor HEC absent du périmètre")),
    232: ("IFM Diplôme de manager mode et luxe", (ND, "", "l'IFM a une autre ligne « manager international mode et "
                                                          "luxe » (233, liée à RNCP42683) ; celle-ci ne nomme pas le même "
                                                          "diplôme et aucun autre ne lui correspond")),
    243: ("Audencia et Audencia SciencesCom", (H, "", "diplôme conjoint en design et communication, absent du "
                                                      "périmètre ; la proposition le prêtait au bachelor d'Audencia")),
    244: ("Audencia Business School / Ecole Centrale Nantes", (H, "", "« Bachelor Big Data » ; la proposition le prêtait "
                                                                      "au Global BBA (RNCP42387), autre diplôme")),
    245: ("ESSEC et CY Cergy Paris Université", (H, "", "diplôme ACT absent du périmètre")),
    248: ("EMLV et ESILV", (H, "", "bachelor hybride EMLV et ESILV absent du périmètre")),
    # Après la relecture indépendante (18/11) : liens « seul du niveau » dont le certificateur RNCP a plusieurs diplômes
    # visés ou à grade du même niveau européen ; chacun décidé par une preuve écrite, sinon retiré.
    33: ("EM Normandie Bachelor en sciences du management – Diplôme d’études supérieures en administration",
         lie("RNCP40724", "la ligne dit « (Bac+4) » ; des deux diplômes de niveau 6 du certificateur, l'Onisep ne sort à "
                          "bac+4 que RNCP40724 (RNCP40726 : bac+3)")),
    89: ("Eklore-ed School of Management (ex ESC Pau (Ecole supérieure de commerce de Pau) Bachelor en sciences du "
         "management – diplôme management", (H, "", "« diplôme management (ex management relations clients) » : un autre "
                                                    "diplôme du certificateur que RNCP40447 (ligne 91), absent du "
                                                    "périmètre")),
    148: ("ICN Business School IBBA", lie("RNCP41047", "la ligne dit « IBBA (Bac+4) » ; la fiche Parcoursup 52270 écrit "
                                                       "« Diplôme de manager international - IBBA » ; seul diplôme du "
                                                       "certificateur sorti à bac+4 selon l'Onisep")),
    159: ("Institut Lyfe (ex-Institut Paul Bocuse) Diplôme de management international de l’hôtellerie",
          lie("RNCP42709", "titre RNCP « management international de l'hôtellerie, de la restauration » nommé")),
    164: ("ISC Paris Bachelor en sciences du management – Diplôme d’études supérieures en management (Bac+4)",
          lie("RNCP41032", "la ligne dit « (Bac+4) » ; des deux diplômes de niveau 6 du certificateur, l'Onisep ne sort à "
                           "bac+4 que RNCP41032 (RNCP41008 : bac+3)")),
    207: ("ESD Troyes Diplôme de designer concepteur de projets", lie("RNCP41146", "titre RNCP « Designer Concepteur de "
                                                                                    "projet » nommé")),
}
# B528 (18/11) : rangées corrigées après le recoupement indépendant (`recouper_places.py`), chacune relue sur l'IMAGE de sa
# page (`pdftoppm`). Clé n -> (début du nom, colonne remplacée, [(libellé, nombre)], motif). Les portes de cette colonne
# sont remplacées ; les autres colonnes de la rangée restent celles de l'extracteur.
CORRECTIONS = {
    4: ("EDHEC", "ast_1re_annee", [("Concours propre, prépas scientifiques (maths spé)", 60),
                                   ("Concours propre, prépa ENS D1 et D2", 105)],
        "page 3, image : « Concours propres : maths spé et prépa ENS D1 D2) » / « 60 (scientifiques) et 105 (ENS D1 et D2) »"),
    13: ("ICN", "ast_1re_annee", [("Concours AST 1 (concours propre)", 50), ("Concours Lorrain (concours propre)", 50)],
         "page 5, image : deux cases de 50 ; « Institut de l'Engagement : 3 » est une case sur deux colonnes, sans année"),
    146: ("ICN", "principale", [("Concours propre", 350), ("Concours propre, entrée décalée", 50)],
          "page 30, image : « 350 » puis « Entrée décalée : 50 » dans la même case"),
    194: ("Télécom", "principale", [("Concours propre", 70), ("Passerelle", 40)],
          "page 39, image : banque « Concours propre » 70 et « Passerelle » 40, deux lignes de la case"),
    15: ("Institut Mines", "ast_2e_annee", [("Passerelle (Bac+3)", 300), ("Admissions AST2 (Bac+3), France", 30),
                                            ("Admissions AST2 (Bac+3), international", 80)],
         "page 5, image : deux cases, « Passerelle (Bac+3) : 300 » et « Admissions AST2 (Bac+3) : France 30, international "
         "80 » ; l'extracteur réunissait les libellés (vu le 18/11 en écrivant la fiche du Concours Passerelle)"),
    242: ("ESPI", "principale", [("Concours propre", 800), ("Concours propre, étudiants internationaux", 20)],
          "page 49, image : « 800 + 20 étudiants internationaux »"),
}
# Portes sans année d'admission dite (case sur plusieurs colonnes) : colonne `ast`.
AJOUTS = {13: [("ast", "Institut de l'Engagement", 3, "page 5, image : case qui couvre les colonnes AST 1 et AST 2")]}
# Écarts du recoupement expliqués sans défaut de la table (relus sur le texte et l'image de la page).
ECARTS_EXPLIQUES = {
    5: "« Passerelle 1 (Bac+2) », « Passerelle 2 (Bac+3) » : chiffres du libellé (page 3)",
    14: "« Concours Evolution 1 (AST 1) », « Evolution 2 » : chiffres du libellé (page 5)",
    35: "« Concours AST » / « 4 : 250 » coupé sur deux lignes : le 4 est celui du libellé (page 8)",
    98: "« programme en 2 ans » : durée, pas des places (page 18)",
    109: "« (Bac+3 - niveau 6) » : niveau du diplôme (page 23)",
    192: "« (Bac + 4 - Niveau 6) » : niveau du diplôme (page 38)",
    199: "« 90 dont en entrée décalée : 20 » : compris dans les 90 (page 39)",
    222: "« 60 dont entrée décalée : 12 » : compris dans les 60 (page 45)",
}
# Campus nommé par la porte (B528, exigence de Jarvis du 18/11) : la porte ne va qu'à la fiche de ce campus ; un campus
# sans fiche chez nous (Marrakech, Yaoundé, Douala) n'est rattaché à rien. Sœurs cherchées sur les 252 lignes : libellés
# qui nomment une commune de la table `commune` de la base servie, puis lecture des 137 libellés distincts (villes
# étrangères). « ENS Paris-Saclay » nomme une école d'origine, pas un campus.
CAMPUS = [(r"\bMarrakech\b", "Marrakech"), (r"\bYaoundé\b", "Yaoundé"), (r"\bDouala\b", "Douala"),
          (r"\bSèvres\b", "Sèvres"), (r"\bLyon\b", "Lyon"), (r"\bOrléans\b", "Orléans"), (r"^Campus Paris$", "Paris"),
          (r"\bcampus Clermont\b", "Clermont-Ferrand")]


# Totaux (relecture indépendante du 18/11, P-02 et sœurs ; règle de Jarvis : une fiche n'affiche jamais à la fois un
# total et ses parties comme des portes distinctes). L'en-tête du document (annexes 3 à 5, lu le 18/11) sépare
# « ADMISSIONS PRINCIPALES : Nb de places » et « ADMISSIONS SUR TITRES (CONCOURS PROPRE) : Nb de places en 1ère ...
# 4ème année » : le nombre principal n'est PAS le total du programme. Donc :
# - « total » / « partie » : seulement là où le document l'écrit (ligne 31, « nombre total de places toutes voies
#   confondues », page 8) ;
# - « egalite » / « egalite_partie » : la porte principale chiffrée égale la somme de toutes les admissions sur titres
#   chiffrées de la ligne, sans que le document dise si elles s'ajoutent. Mesure du 18/11 : 40 lignes par la règle (dont
#   13 des 18 lignes EGC), plus ISC Paris (162 : 200 « Campus Paris » + 100 « Campus Orléans » = 300), décidée. La fiche
#   les dit sans les additionner ni les donner pour un total.
# Égalités sur une partie seulement d'une colonne, lues une à une : 13 et 111 ne sont rien de tel.
TOTAUX_ECRITS = {31: "page 8 : « 1072 (nombre total de places toutes voies confondues) »"}
TOTAUX_DECIDES = {162: ("Concours propre", ("Campus Paris", "Campus Orléans"),
                        "page 33 : 200 (Campus Paris) + 100 (Campus Orléans) = 300 (concours propre) ; répartition par campus")}


# Lignes dont le document se contredit PAR ÉCRIT : aucun nombre affiché, la fiche renvoie à l'école (contrôle
# T-V3B-INCOHERENT). Aucune aujourd'hui. RUBIKA (237) y a été mise puis retirée le 18/11 (Jarvis) : l'en-tête des
# annexes 3 à 5 (pages 7, 40, 49) sépare la voie principale des admissions sur titres, donc « 40 au concours propre, 50 en
# admission directe en 1re année » sont deux voies, pas une partie qui dépasse un total ; de même pour les 24 lignes de la
# lecture large et pour EGC Valence.
INCOHERENTS: dict[int, str] = {}


def roles(lignes: list[dict]) -> None:
    par_n = defaultdict(list)
    for x in lignes:
        x["role"] = ""
        par_n[x["n"]].append(x)
    for n, xs in par_n.items():
        chiffre = [x for x in xs if x["nombre"] != ""]
        princ = [x for x in chiffre if x["porte_colonne"] == "principale"]
        if n in TOTAUX_DECIDES:
            lib, parties, _ = TOTAUX_DECIDES[n]
            tot = [x for x in princ if x["porte_libelle"] == lib]
            parts = [x for x in chiffre if x["porte_libelle"] in parties]
            if len(tot) != 1 or sum(int(x["nombre"]) for x in parts) != int(tot[0]["nombre"]):
                raise SystemExit(f"total décidé de la ligne {n} : la somme ne tombe plus juste")
        else:
            parts = [x for x in chiffre if x["porte_colonne"].startswith("ast")]
            tot = princ
            if len(tot) != 1 or not parts or sum(int(x["nombre"]) for x in parts) != int(tot[0]["nombre"]):
                continue
        ecrit = n in TOTAUX_ECRITS
        tot[0]["role"] = "total" if ecrit else "egalite"
        for x in parts:
            x["role"] = "partie" if ecrit else "egalite_partie"


def campus(libelle: str) -> str:
    return next((c for motif, c in CAMPUS if re.search(motif, libelle)), "")


MOTIF_DEFAUT = {"nomme": "la ligne nomme le diplôme (titre RNCP inclus, ou programme grande école), même niveau",
                "seul_du_niveau": "la ligne ne nomme pas le diplôme ; preuve écrite : le certificateur RNCP de l'école n'a "
                                  "qu'un diplôme visé ou à grade actif de ce niveau européen (export RNCP du 17/11)",
                "hors_perimetre": "école absente du périmètre"}
TYPES = {"Diplôme visé", "Diplôme visé grade de licence", "Diplôme visé grade de master",
         "Diplôme conférant le grade de Licence", "Diplôme conférant le grade de Master"}


def seul_au_rncp(code: str, niveau: int | None) -> bool:
    """Le certificateur (hors ministère) du diplôme n'a, dans l'export RNCP du 17/11, qu'un diplôme visé ou à grade
    actif de ce niveau européen (bac+3 et bac+4 : niveau 6 ; bac+5 : niveau 7 ; sans niveau : celui du diplôme)."""
    import re
    import sys
    sys.path.insert(0, str(ICI.parent / "mesures"))
    from communs import lire_csv
    std = {r["Numero_Fiche"]: r for r in lire_csv("rncp_standard")}
    sir = lambda x: re.sub(r"\D", "", x or "")[:9]  # noqa: E731
    cert, par = defaultdict(set), defaultdict(set)
    for r in lire_csv("rncp_certificateurs"):
        if "MINISTERE" not in r["Nom_Certificateur"]:
            cert[r["Numero_Fiche"]].add(sir(r["Siret_Certificateur"]))
            par[sir(r["Siret_Certificateur"])].add(r["Numero_Fiche"])
    niv = {3: "NIV6", 4: "NIV6", 5: "NIV7"}.get(niveau, std[code]["Nomenclature_Europe_Niveau"])
    autres = {f for x in cert[code] for f in par[x] if std.get(f, {}).get("Abrege_Intitule", "").strip() in TYPES
              and std[f].get("Actif") == "ACTIVE" and std[f]["Nomenclature_Europe_Niveau"] == niv}
    return autres == {code}


def main() -> None:
    prop = json.loads((ICI / "proposition_places.json").read_text(encoding="utf-8"))["lignes"]
    par_n = {r["n"]: r for r in prop}
    for n, (debut, _) in DECISIONS.items():
        if n not in par_n or not par_n[n]["ecole_programme"].startswith(debut):
            raise SystemExit(f"ligne {n} : texte inattendu ({par_n.get(n, {}).get('ecole_programme', '')[:60]!r})")
    lignes, sans = [], []
    for r in prop:
        if r["n"] in DECISIONS:
            statut, rncp, motif = DECISIONS[r["n"]][1]
        elif r["proposition"] == "nomme":
            statut, rncp, motif = "lie", r["rncp_proposes"][0], MOTIF_DEFAUT["nomme"]
        elif r["proposition"] == "seul_du_niveau":
            if not seul_au_rncp(r["rncp_proposes"][0], r["niveau"]):
                sans.append(r["n"])       # lien sans preuve écrite et sans décision : l'écriture échoue
                continue
            statut, rncp, motif = "lie", r["rncp_proposes"][0], MOTIF_DEFAUT["seul_du_niveau"]
        elif r["proposition"] == "hors_perimetre":
            statut, rncp, motif = H, "", MOTIF_DEFAUT["hors_perimetre"]
        else:
            sans.append(r["n"])
            continue
        portes = r["portes"]
        if r["n"] in CORRECTIONS:
            debut, col, nouvelles, cmotif = CORRECTIONS[r["n"]]
            if not r["ecole_programme"].startswith(debut):
                raise SystemExit(f"correction {r['n']} : texte inattendu {r['ecole_programme'][:50]!r}")
            page = next((p["page"] for p in portes if p["colonne"] == col), r["pages"][0])
            portes = [p for p in portes if p["colonne"] != col] + [
                {"colonne": col, "libelle": l, "places_texte": cmotif, "nombre": nb, "page": page} for l, nb in nouvelles]
        for col, l, nb, amotif in AJOUTS.get(r["n"], []):
            portes = portes + [{"colonne": col, "libelle": l, "places_texte": amotif, "nombre": nb, "page": r["pages"][0]}]
        for p in portes or [{"colonne": "", "libelle": "", "places_texte": "", "nombre": None,
                             "page": r["pages"][0]}]:
            lignes.append({"n": r["n"], "annexe": r["annexe"], "rubrique": r["rubrique"], "pages": " ".join(map(str, r["pages"])),
                           "ecole_programme": r["ecole_programme"], "statut": statut, "rncp": rncp, "motif": motif,
                           "porte_colonne": p["colonne"], "porte_libelle": p["libelle"], "places_texte": p["places_texte"],
                           "nombre": "" if p["nombre"] is None else p["nombre"], "page": p["page"],
                           "campus": campus(p["libelle"]),
                           "source": SOURCE, "relecteur": RELECTEUR})
    if sans:
        raise SystemExit(f"lignes sans décision : {sans}")
    roles(lignes)
    for x in lignes:
        x["incoherent"] = INCOHERENTS.get(x["n"], "")
    # Une ligne de places ne va qu'à un diplôme (par construction) ; un diplôme peut recevoir plusieurs lignes (portes).
    with open(SORTIE, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]), delimiter=";")
        w.writeheader()
        w.writerows(lignes)
    rangs = {(x["n"], x["statut"]) for x in lignes}
    par_rncp = defaultdict(set)
    for x in lignes:
        if x["statut"] == "lie":
            par_rncp[x["rncp"]].add(x["n"])
    print(json.dumps({"lignes_de_places": len(prop), "statuts": dict(Counter(s for _, s in rangs)),
                      "portes_ecrites": len(lignes), "diplomes_lies": len(par_rncp)}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
