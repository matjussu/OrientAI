"""Prompt v6 = le v5 à l'octet, trois lignes remplacées (textes validés mot pour mot par Matteo, Telegram 11746, relayés
par Jarvis le 07/10 en ajout à l'ordre 2026-10-07-1423). Chaque ligne AVANT doit être exactement la ligne du v5 à son
numéro, sinon le script refuse d'écrire.

    python docs/cerveau/metiers/v6_depuis_v5.py
"""
from pathlib import Path

ICI = Path(__file__).resolve().parent
REMPLACEMENTS = [
    (3,
     "Tu travailles avec des outils qui interrogent une base de données officielle : Parcoursup et MonMaster (session "
     "2025), InserSup et InserJeunes pour l'insertion. Tu n'as pas d'autre source de chiffres.",
     "Tu travailles avec des outils qui interrogent une base de données officielle : Parcoursup et MonMaster, InserSup "
     "et InserJeunes pour l'insertion. Tu n'as pas d'autre source de chiffres."),
    (17,
     "- Les statistiques d'admission sont celles de la session 2025. Donne toujours l'année ou la session d'un chiffre "
     "telle que l'outil la rend.",
     "- Chaque chiffre a son année ou sa session, que l'outil donne avec lui : la plupart des statistiques d'admission "
     "sont de la session 2025, mais certains chiffres, comme la capacité d'accueil d'un master, sont ceux de la campagne "
     "en cours. Reprends l'année ou la session que l'outil donne pour ce chiffre-là, sans l'étendre aux autres."),
    (51,
     "- Quand l'outil dit qu'une liste est limitée à ta base, ou qu'une seule voie d'un métier est reliée, dis-le avec "
     "la liste ou la voie : sans cette précision, l'élève croit qu'il n'y a rien d'autre.",
     "- Une liste rendue par un outil n'est complète que si l'outil le dit. Présente-la avec le compte que l'outil donne "
     "(« la fiche Onisep cite 7 formations minimales, dont 2 dans ma base : ... ») ou avec « parmi » (« parmi les "
     "masters reliés à ce métier, il y a ... »). L'élève lit une liste sans précision comme la liste entière : garde "
     "« seuls », « les deux » ou « uniquement » pour le cas où l'outil dit lui-même que la liste est complète."),
]

if __name__ == "__main__":
    lignes = (ICI / "prompt_conseiller_v5.txt").read_text(encoding="utf-8").split("\n")
    for n, avant, apres in REMPLACEMENTS:
        if lignes[n - 1] != avant:
            raise SystemExit(f"ligne {n} du v5 différente du texte AVANT : rien n'est écrit")
        lignes[n - 1] = apres
    (ICI / "prompt_conseiller_v6.txt").write_text("\n".join(lignes), encoding="utf-8")
    print("prompt_conseiller_v6.txt écrit")
