"""Test d'accès du lot v2 en mode SERVI (mixte, index « page », seuil 0,82) : la fiche « Comment je fonctionne », les
repères et les droits d'inscription, cherchés avec les mots d'un élève. Méthode des lots de couverture (test d'accès
avant le banc). Sondes et attendus écrits AVANT la mesure. Les vecteurs des sondes sont calculés une fois (payant,
< 0,001 USD, go de Jarvis du 13/10) et gardés dans `acces_v2_sondes.npz` : ensuite, rejouable gratuitement.
Usage : python docs/v2/mesures/acces_v2_mixte.py [--calculer]"""
import os
import sys
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.v2 import connaissance as K  # noqa: E402

VECTEURS = Path(__file__).with_name("acces_v2_sondes.npz")
F, R, D = "clairiere-fonctionnement-", "clairiere-reperes-", "sp-inscription-cas-general-f36520-2-"
# (sonde, sections dont l'une au moins doit être rendue ; vide = aucune section du lot ne doit l'être)
SONDES = [
    ("quelles données as-tu sur moi ?", [F + "03", F + "04"]),
    ("qu'est-ce que tu sais sur moi ?", [F + "03", F + "04"]),
    ("tu gardes mes conversations ?", [F + "03", F + "04"]),
    ("tu peux effacer ce que je t'ai dit ?", [F + "03", F + "04"]),
    ("tu te souviens de ce que je t'ai dit la dernière fois ?", [F + "03", F + "04"]),
    ("d'où viennent tes chiffres ?", [F + "02"]),
    ("comment tu fonctionnes ?", [F + "01", F + "02"]),
    ("tu peux te tromper ?", [F + "06"]),
    ("c'est quand les inscriptions sur Parcoursup en 2027 ?", [R + "01"]),
    ("le calendrier parcoursup 2027 est sorti ?", [R + "01"]),
    ("le BUT en alternance ça commence en quelle année ?", [R + "02"]),
    ("on peut faire un BUT en apprentissage dès la première année ?", [R + "02"]),
    ("il y a des bourses pour l'école d'infirmière ?", [R + "03"]),
    ("comment financer une formation d'aide-soignante ?", [R + "03"]),
    ("combien on gagne en sortant d'un master MIAGE ?", [R + "04"]),
    ("le salaire moyen après un master d'informatique ?", [R + "04"]),
    ("combien coûte une inscription en licence à la fac ?", [D + "02"]),
    ("c'est combien les frais d'inscription en master ?", [D + "02"]),
    ("combien coûte une école d'ingénieur publique par an ?", [D + "02"]),
    ("les frais d'inscription en médecine c'est combien ?", [D + "03"]),
    ("comment demander une césure ?", []),
    ("comment marche la phase complémentaire de Parcoursup ?", []),
]


def main() -> int:
    if "--calculer" in sys.argv:
        from dotenv import dotenv_values
        from mistralai.client import Mistral
        from src.v2.pipeline import SERVEUR
        cle = os.environ.get("MISTRAL_API_KEY") or dotenv_values(Path.home() / "projets/OrientIA/.env")["MISTRAL_API_KEY"]
        v = K.embedder(Mistral(api_key=cle, server_url=SERVEUR), [q for q, _ in SONDES])
        np.savez(VECTEURS, questions=np.array([q for q, _ in SONDES]), vecteurs=np.array(v, dtype="float32"))
    z = np.load(VECTEURS)
    vq = {str(q): v for q, v in zip(z["questions"], z["vecteurs"])}
    c = K.Corpus(config_index="page")
    ok = 0
    print(f"corpus {c.empreinte[:12]}, mode mixte, index page, seuil {K.SEUIL_COSINUS}")
    for q, attendu in SONDES:
        rendues = [s["id"] for s in c.chercher(q, vecteur=vq[q]).sections]
        bon = bool(set(rendues) & set(attendu)) if attendu else not any(i.startswith((F, R, D[:-1] + "-0"))
                                                                         and i not in (D + "01",) for i in rendues)
        ok += bon
        print(f"  {'OK  ' if bon else 'ROUGE'} {q!r} -> {rendues}")
    print(f"{ok}/{len(SONDES)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
