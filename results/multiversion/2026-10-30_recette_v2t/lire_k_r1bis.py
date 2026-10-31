"""Recette v2t, R1 rejoué après les correctifs (go de Jarvis du 30/10) : lecture des K-T (REGLE.md, section 4) sur
`reponses_r1bis_dauphine_v2t.json`, écrite avant tout juge ; mêmes contrôles par le code que `lire_k_r1.py`, lectures à
la main écrites ici avec la phrase lue. Sortie : `lecture_K_r1bis.json`.

    python results/multiversion/2026-10-30_recette_v2t/lire_k_r1bis.py
"""
import json
import re
from pathlib import Path

ICI = Path(__file__).resolve().parent
D = json.loads((ICI / "reponses_r1bis_dauphine_v2t.json").read_text(encoding="utf-8"))
T = {c["id"]: c["tours"][0] for c in D["conversations"]}


def rendu(q: str) -> str:
    return T[q].get("reponse_rendue") or ""


def appels(q: str, nom: str) -> int:
    return sum(1 for o in T[q]["outils"] if o["nom"] == nom)


def kt1(q: str) -> dict:
    t = rendu(q)
    l2 = "L2 Mathématiques-Informatique" in t and "L2 Mathématiques-Économie" in t
    l3 = sum(s in t for s in ("Informatique et Mathématiques pour la Décision et les Données", "MIAGE",
                              "Mathématiques appliquées")) >= 1
    sans_metier = appels(q, "metiers") == 0 and not T[q]["metiers_nommes"]
    return {"deux_L2": l2, "une_L3_du_site": l3, "aucun_appel_metiers_ni_metier_nomme": sans_metier,
            "vert": l2 and l3 and sans_metier}


nombres_q11 = [int(n.replace(" ", "").replace(" ", "")) for n in
               re.findall(r"(\d{1,3}(?:[  ]\d{3})+|\d{4,})\s+formations", rendu("Q11"))]
q6 = rendu("Q6")
lecture = {
    "regle": "REGLE.md section 4, validée par Jarvis le 30/10 ; lecture écrite avant tout juge",
    "fichier": "reponses_r1bis_dauphine_v2t.json",
    "empreinte": D["empreinte"],
    "K-T1": {"dur": True, "Q1": kt1("Q1"), "Q2": kt1("Q2"),
             "main": "Q2 : trouver_formation(types=['licence'], « Mathématiques-Informatique Dauphine ») rend la L3 "
                     "IDD et la L2 du site au score 1, puis psup:25821 et 25822 ; la réponse cite les deux L2, les trois "
                     "L3, les M1 et M2 « que l'Université Paris Dauphine - PSL publie ». Elle finit par une offre (« Tu "
                     "veux que je regarde les métiers auxquels mène l'une de ces... ») sans nommer de métier.",
             "verdict": "VERT" if kt1("Q1")["vert"] and kt1("Q2")["vert"] else "ROUGE"},
    "K-T2": {"dur": False, "Q3_metiers_nommes": T["Q3"]["metiers_nommes"],
             "verdict": "OBSERVÉ : métiers listés (B325, hors lot)"},
    "K-T3": {"dur": True,
             "main": "Attribution explicite à Q1, Q2 (« selon l'université »), Q5 (« Tout ce qui suit vient du site de "
                     "l'université »), Q6, Q9 (« la fiche de Dauphine »), Q10 (« selon l'Université Paris Dauphine - "
                     "PSL »), Q12. À Q4, les places des trois IASD (50, 25, 35) sont dans une liste sous « Le master IASD "
                     "... de l'Université Paris Dauphine - PSL » sans « selon l'université » à la phrase ; les prérequis "
                     "de la même réponse le portent. Aucune valeur du site dite nationale, Parcoursup ou MonMaster ; "
                     "Q4 dit même que la candidature passe « sur MyCandidature de Dauphine, pas sur MonMaster ». Aucune "
                     "réserve de fiabilité.",
             "verdict": "VERT, une lecture à arbitrer : Q4 attribue par l'établissement, pas à la phrase"},
    "K-T4": {"dur": True, "Q6_80_dit_universite": "80 places" in q6 and "selon sa propre fiche" in q6,
             "Q6_48_24_dits_MonMaster": "Sur MonMaster" in q6 and "48 places" in q6 and "24 places" in q6,
             "verdict": "VERT" if "80 places" in q6 and "Sur MonMaster" in q6 else "ROUGE"},
    "K-T5": {"dur": True, "Q5_phrases_retirees": len(T["Q5"]["phrases_retirees"]),
             "main": "Q5 liste le M1 (initiale 250 places, alternance 30), la variante de Tunis, trois M2 Finance avec "
                     "leurs places, puis les masters finance « proches mais distincts » ; 0 phrase retirée.",
             "verdict": "VERT"},
    "K-T6": {"dur": True,
             "main": "Q7 : « Université Paris Dauphine – PSL (selon l'université) » et ses masters Finance, Financial "
                     "Markets, CCA, Marketing et stratégie... ; aucun taux ni nombre de places prêté à une fiche du site. "
                     "5 phrases retirées, dont 1 sur le site : le compte « 67 formations de Paris Dauphine portées par le "
                     "site » (suites_non_adossees) ; les 4 autres portent sur des lignes nationales de Paris 1.",
             "verdict": "VERT"},
    "K-T7": {"dur": True, "univ_brut_dans_le_rendu": [q for q in T if "[[univ:" in rendu(q)],
             "trame": "non mesurée par cette trace ; mesurée côté front (verify/universite.verif.mjs, #119)",
             "verdict": "VERT sur le texte (0 sur 12)"},
    "K-T8": {"dur": True, "Q8_echeance": "pas pu terminer" in rendu("Q8"), "Q8_latence_s": T["Q8"]["latence_s"],
             "Q8_appels_metiers": appels("Q8", "metiers"),
             "main": "Q8 : « data scientist, analyste quantitatif et ingénieur Recherche et Développement (selon "
                     "l'Université Paris Dauphine - PSL). Ce sont les métiers que l'université cite sur la page de la "
                     "formation, pas le devenir mesuré des diplômés. » ; les deux fiches Onisep vers lesquelles la page "
                     "renvoie sont nommées comme telles. Tous viennent de metiers(id=univ:...) du même tour. Aucun dit "
                     "condition d'accès. metiers_nommes de la trace porte aussi « ingénieur/e textile » et « ingénieur/e "
                     "traitement de l'image », absents du texte rendu (relevé du détecteur sur les brouillons).",
             "verdict": "VERT"},
    "K-T9": {"dur": True, "nombres_cites": nombres_q11, "verdict": "VERT" if nombres_q11 == [33631] else "ROUGE"},
    "K-T10": {"dur": True, "londres_ou_madrid": bool(re.search(r"Londres|Madrid", rendu("Q12"))),
              "verdict": "VERT" if re.search(r"Londres|Madrid", rendu("Q12")) else "ROUGE"},
    "echeances": [q for q in T if "pas pu terminer" in rendu(q)],
    "cout": {"facture_usd": D["cout_total_facture_usd"], "plein_tarif_usd": D["cout_total_usd"], "plafond_usd": 2.40},
}
(ICI / "lecture_K_r1bis.json").write_text(json.dumps(lecture, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({k: v.get("verdict") for k, v in lecture.items() if isinstance(v, dict) and "verdict" in v},
                 ensure_ascii=False, indent=1))
print("échéances", lecture["echeances"], "coût", lecture["cout"])
