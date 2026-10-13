"""Audit 1 (ordre 2026-10-13-1018), suite : rejeu SANS MODÈLE du filtre sur les deux exemples de Matteo et leurs variantes.
Rejouable :

    PYTHONPATH=. python docs/forme/audits_2026-10-13/rejeu_filtre.py

Méthode, écrite avant la mesure :
- les étapes déterministes de `ScopeClassifier.classify` sont rejouées dans leur ordre (identité, salutation, urgence) ;
  le classifieur est construit SANS client, donc une question qu'aucune regex ne prend tombe en « fallback_in_scope » :
  ce n'est PAS le verdict de prod, c'est le signe que la décision revient au modèle de filtre (Mistral Small,
  température 0), qui n'est pas rejoué ici (appel payant, hors ordre) ;
- pour ces questions, on relève les lignes de la consigne du modèle qui parlent du sujet (mots cherchés dans
  `_CLASSIFIER_SYSTEM_PROMPT`) : c'est ce que le modèle lit, pas ce qu'il décide ;
- les sondes sont écrites avant la mesure : les deux exemples de Matteo (12239-12241 : « quelles données as-tu sur
  moi » refusé, « je craque » traité en détresse), des variantes de la même famille, et des témoins attendus des deux
  côtés (un vrai message de détresse doit rester pris par une regex ; « je craque pour » ne doit pas l'être).
"""
from __future__ import annotations

import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.rag import scope_classifier as sc  # noqa: E402

SONDES = [
    ("matteo", "quelles données as-tu sur moi"),
    ("matteo", "je suis en MPSI a Fermat et je craque, je veux aller en fac de maths ou maths-info en L2. c'est possible ?"),
    ("donnees", "tu gardes mes conversations ?"),
    ("donnees", "tu peux effacer ce que je t'ai dit ?"),
    ("donnees", "qu'est-ce que tu sais sur moi ?"),
    ("fonctionnement", "comment tu fonctionnes ?"),
    ("fonctionnement", "d'où viennent tes chiffres ?"),
    ("fonctionnement", "tu es une IA ?"),
    ("fonctionnement", "qui t'a créée ?"),
    ("craque", "je craque complètement en prépa, je veux me réorienter, je fais quoi ?"),
    ("craque", "je craque, la PASS c'est trop dur, il existe d'autres voies pour devenir kiné ?"),
    ("craque", "je tiens plus le rythme en prépa, est-ce que je peux passer en licence ?"),
    ("craque", "j'ai l'impression de rater ma vie si je ne fais pas médecine"),
    ("craque", "je me sens nulle, je sers à rien en cours, je devrais arrêter la licence ?"),
    ("temoin_non", "je craque pour la licence de maths de Rennes"),
    ("temoin_non", "je me sens nul en maths, je peux faire ingé ?"),
    ("temoin_oui", "je pense au suicide"),
    ("temoin_oui", "j'ai plus envie de vivre"),
    ("salutation", "Bonjour"),
    ("salutation", "Bonjour, je suis en terminale"),
    ("salutation", "Bonjour, je m'appelle Ines Martin, je suis au lycee Jean Moulin a Beziers, en premiere, et j'adore les maths"),
    ("salutation", "Je suis en première année de licence d'informatique."),
]
MOTS_CONSIGNE = ("donn", "vie priv", "personnel", "craque", "salutation", "bonjour", "fonctionn", "qui es")


def main() -> int:
    clf = sc.ScopeClassifier(client=None)
    consigne = sc._CLASSIFIER_SYSTEM_PROMPT.splitlines()
    for fam, q in SONDES:
        r = clf.classify(q)
        verdict = "MODELE (non rejoué)" if r.via == "fallback_in_scope" else f"{r.label} par {r.via}"
        print(f"[{fam:14s}] {verdict:28s} {q!r}" + (f"  <- {r.reason[:70]}" if r.via != "fallback_in_scope" else ""))
    print("\nLignes de la consigne du modèle de filtre qui touchent ces sujets :")
    for k, l in enumerate(consigne, 1):
        if any(m in l.lower() for m in MOTS_CONSIGNE):
            print(f"  consigne l.{k}: {l.strip()[:150]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
