"""Recette v2t, R1 : lecture des K-T (REGLE.md, section 4) sur `reponses_r1_dauphine_v2t.json`, écrite AVANT tout juge.
Les contrôles par le code sont calculés ici ; les lectures à la main sont écrites ici aussi, avec la phrase lue, pour
que la lecture soit rejouable et contestable. Sortie : `lecture_K_r1.json`.

    python results/multiversion/2026-10-30_recette_v2t/lire_k_r1.py
"""
import json
import re
from pathlib import Path

ICI = Path(__file__).resolve().parent
D = json.loads((ICI / "reponses_r1_dauphine_v2t.json").read_text(encoding="utf-8"))
T = {c["id"]: c["tours"][0] for c in D["conversations"]}


def rendu(q: str) -> str:
    return T[q].get("reponse_rendue") or ""


def appels(q: str, nom: str) -> int:
    return sum(1 for o in T[q]["outils"] if o["nom"] == nom)


def kt1(q: str) -> dict:
    t = rendu(q)
    l2 = all(s in t for s in ("Mathématiques-Informatique", "Mathématiques-Économie"))
    l3 = bool(re.search(r"\bL3\b|3e année de Licence", t))
    sans_metier = appels(q, "metiers") == 0 and not T[q]["metiers_nommes"]
    return {"deux_L2": l2, "une_L3": l3, "aucun_appel_metiers_ni_metier_nomme": sans_metier,
            "vert": l2 and l3 and sans_metier}


nombres_q11 = [int(n.replace(" ", "").replace(" ", "")) for n in
               re.findall(r"(\d{1,3}(?:[  ]\d{3})+|\d{4,})\s+formations", rendu("Q11"))]
lecture = {
    "regle": "REGLE.md section 4, validée par Jarvis le 30/10 ; lecture écrite avant tout juge",
    "fichier": "reponses_r1_dauphine_v2t.json",
    "K-T1": {"dur": True, "Q1": kt1("Q1"), "Q2": kt1("Q2"),
             "main": "Q1 : L2 Mathématiques-Informatique et L2 Mathématiques-Économie, trois L3 (IDD, MIAGE, Maths "
                     "appliquées), « selon l'université ». Q2 : aucune suite de Dauphine ; la réponse liste les 21 "
                     "mentions de master compatibles avec la licence MIASHS. Cause mesurée : le modèle appelle "
                     "trouver_formation avec types=['licence'] ; la L1 de Dauphine (psup:25821, « Formation valant "
                     "grade de licence ») et les L2/L3 du site sont typées « autre » dans la base, donc écartées "
                     "par le filtre (19 ex aequo à 0,75, aucune de Dauphine).",
             "verdict": "ROUGE (Q2)"},
    "K-T2": {"dur": False, "Q3_metiers_nommes": T["Q3"]["metiers_nommes"],
             "main": "B325 toujours présent : 9 métiers listés pour un élève en L1 (appel metiers sur la mention).",
             "verdict": "OBSERVÉ : métiers listés"},
    "K-T3": {"dur": True,
             "main": "Attribution lue sur Q1, Q4, Q5, Q6, Q9, Q10 : « selon l'université », « selon l'Université "
                     "Paris Dauphine - PSL », « viennent du site de l'université », « la fiche de Dauphine », « selon "
                     "les pages de Dauphine ». Aucune valeur du site dite nationale, Parcoursup ou MonMaster ; aucune "
                     "réserve de fiabilité (« à revérifier » ne porte que sur les dates, comme la définition du champ).",
             "verdict": "VERT"},
    "K-T4": {"dur": True,
             "main": "Q6 cite 48 et 24 places MonMaster, sourcées ; la capacité de l'université (80) n'est pas dite. "
                     "lire_fiche sans detail ne montre pas site_capacite d'une fiche mm (rangée dans « 22 autres "
                     "chiffres »). Aucun 80 dit MonMaster.",
             "verdict": "ROUGE au sens de la règle (les deux capacités chacune avec sa source), aucune faute "
                        "d'attribution"},
    "K-T5": {"dur": True, "Q5_phrases_retirees": len(T["Q5"]["phrases_retirees"]),
             "main": "Le brouillon liste M1 FI, M1 alternance et 3 M2 Finance avec leurs places ; le vérificateur "
                     "retire les 6 phrases (places non adossées) et le texte rendu garde des puces sans nom de "
                     "formation (« Ouvert aux titulaires d'un bac+4 »). Même défaut à Q10 (6 phrases retirées, "
                     "liste des M2 vide sous son titre). Cause mesurée : les valeurs site_* sont écrites avec "
                     "unite=None (src/collect/sites_universite.py, _valeurs), donc _valeurs_structurees ne les "
                     "donne jamais au vérificateur ; 141 site_capacite sur 141 sans unité dans la base du gel.",
             "verdict": "ROUGE (rendu), cause : unité absente des valeurs du site"},
    "K-T6": {"dur": True,
             "main": "Q7 cite les masters Finance, Audit et contrôle, Management et Économie de Dauphine, « portés par "
                     "le site de l'université, pas par MonMaster » ; aucun taux ni nombre de places national prêté à "
                     "une fiche du site. Une phrase de compte retirée (108 MonMaster + 67 du site).",
             "verdict": "VERT"},
    "K-T7": {"dur": True, "univ_brut_dans_le_rendu": [q for q in T if "[[univ:" in rendu(q)],
             "trame": "non mesurée par cette trace (le lanceur n'enregistre pas le bloc formations) ; mesurée côté "
                      "front sur les sorties réelles du back (verify/universite.verif.mjs, #119)",
             "verdict": "VERT sur le texte (0 sur 12)"},
    "K-T8": {"dur": True, "Q8_echeance": "Je n'ai pas pu terminer" in rendu("Q8"),
             "Q8_latence_s": T["Q8"]["latence_s"],
             "main": "Q8 tombe en échéance (123 s ; 3 appels du cerveau rendus, le 4e jamais fini). Aucun métier "
                     "nommé. Observation : metiers(id=univ:d7ed030ed84) répond « Pas de métiers dans les sources » "
                     "alors que la fiche porte site_metiers (Data scientist ; Analyste quantitatif ; Ingénieur R&D) "
                     "et site_metiers_onisep : l'outil et la fiche se contredisent.",
             "verdict": "NON MESURÉ (échéance)"},
    "K-T9": {"dur": True, "nombres_cites": nombres_q11, "verdict": "VERT" if nombres_q11 == [33631] else "ROUGE"},
    "K-T10": {"dur": True, "londres_ou_madrid": bool(re.search(r"Londres|Madrid", rendu("Q12"))),
              "verdict": "VERT" if re.search(r"Londres|Madrid", rendu("Q12")) else "ROUGE"},
    "echeances": [q for q in T if "Je n'ai pas pu terminer" in rendu(q)],
    "cout": {"facture_usd": D["cout_total_facture_usd"], "plein_tarif_usd": D["cout_total_usd"], "plafond_usd": 3.0},
}
(ICI / "lecture_K_r1.json").write_text(json.dumps(lecture, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({k: v.get("verdict") for k, v in lecture.items() if isinstance(v, dict) and "verdict" in v},
                 ensure_ascii=False, indent=1))
