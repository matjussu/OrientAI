"""Questions de l'éclaireur du train complet (ordre de Jarvis du 30/11, 21h40) : les 10 tours de l'éclaireur v12,
recopiés par script (règle 13, iii) depuis `../2026-12-01-eclaireur-consigne-v12/questions.json`, plus trois tours neufs,
un par correctif de rendu que les 10 ne couvrent pas déjà (P2 couvre B771, Q5 B772, V-INF-05 B780). Comparaison : les
réponses v11 de la prod (banc du 30/11) et v12 (éclaireur v12) aux 10 mêmes tours, recopiées aussi.

Usage : python choisir.py
"""
import json
from pathlib import Path

ICI = Path(__file__).resolve().parent
V12 = ICI.parent / "2026-12-01-eclaireur-consigne-v12"

# Tours neufs : la question, l'item qu'elle vise, et la fiche que le correctif touche (relevée le 30/11, base 9956b97769a3).
NEUFS = [
    {"id": "T-B38", "groupe": "train", "items": "B38 (condition omise)",
     "tours": ["Après la MPSI, je vais dans quelle deuxième année ?"],
     "cible": "suites MPSI : libellé de la 2e année avec la condition des art. 4 et 18 (commit b59278aa)"},
    {"id": "T-B490", "groupe": "train", "items": "B490",
     "tours": ["Le BTS MCO du lycée AMEP à Fort-de-France, ils prennent quel genre de profils ?"],
     "cible": "psup:11817 : 5 admis en 2025, parts 60 % bac général, 40 % techno, 0 % de filles (commit f60a6865)"},
    {"id": "T-MASTER", "groupe": "train", "items": "B484 (taux d'accès d'un master)",
     "tours": ["le master miage de lyon 1 c'est quoi son taux d'accès, ça veut dire quoi ?"],
     "cible": "mm:1601172E28DP : taux d'accès 18 % (2025) ; phrase des masters (TAUX_ACCES_MASTER, commit 0b79d2c0)"},
]


def main() -> None:
    anciennes = json.loads((V12 / "questions.json").read_text(encoding="utf-8"))
    questions = [{**q, "source_eclaireur_v12": "questions.json (d2b1033f)"} for q in anciennes] + NEUFS
    v11 = json.loads((V12 / "reponses_v11_prod.json").read_text(encoding="utf-8"))
    tours_v12 = json.loads((V12 / "tours_v12.json").read_text(encoding="utf-8"))["conversations"]
    v12 = {c["id"]: [{"question": t["question"], "reponse": t["reponse"], "cout_usd": t.get("cout_usd")}
                     for t in c["tours"]] for c in tours_v12}
    (ICI / "questions.json").write_text(json.dumps(questions, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (ICI / "reponses_comparaison.json").write_text(json.dumps({"v11_prod": v11, "v12_eclaireur": v12}, ensure_ascii=False,
                                                              indent=1) + "\n", encoding="utf-8")
    print(len(questions), "conversations,", sum(len(q["tours"]) for q in questions), "tours")


if __name__ == "__main__":
    main()
