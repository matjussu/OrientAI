"""Écrit la consigne v12 depuis la v11, à l'octet (ordre 2026-11-30-1950, Claudette 2). Texte VALIDÉ par Matteo
le 01/12 (voir plus bas).

Trois lignes changent, et elles seules :
- l.7 (B484, demande de Jarvis du 30/11) : l'exemple « 1 candidat sur 2 a reçu une proposition » est la lecture
  du taux d'accès que B484 corrige ; récrit dans les mots de la phrase validée. Variante proposée à Matteo : le
  supprimer et garder le seul exemple des diplômés (variante nommée L7_V12_SANS_EXEMPLE, `--l7 sans_exemple`).
- l.24 (B484) : la v11 disait « c'est la part des candidats qui ont reçu une proposition » : 9 352 taux sur 13 170 à
  5 points ou plus de cette lecture (`docs/catalogue/revue/relecture-prod/M9.md`, cité par B484). Servie (demande de
  Jarvis du 30/11, 21h40) : L24_V12, « explique-le avec la phrase que sa fiche te donne, telle quelle, avec son
  chiffre ». Elle suppose le rendu du train « vérité » (commit 0b79d2c0 de Claudette 1), où `lire_fiche` écrit la phrase
  validée par Matteo le 30/11 (Telegram 16149) remplie du taux de la fiche, une pour Parcoursup (TAUX_ACCES_PSUP) et une
  pour les masters (TAUX_ACCES_MASTER) : la réserve « pour un master » de la version à trou n'a donc plus d'objet.
  Variante nommée, au choix de Matteo : L24_V12_A_TROU (la phrase validée recopiée avec « N % », PHRASE_TAUX) ; à
  l'éclaireur v12b, la lettre « N % » a été recopiée telle quelle dans 2 réponses sur 3
  (`results/demo/2026-12-01-eclaireur-consigne-v12/LECTURE.md`).
- l.47 (B779) : la v11 dit que les seuls montants de metiers sont la rémunération d'une formation ; metiers rend aussi
  le salaire du débutant selon l'Onisep (gabarit `V06_SALAIRE`, `src/v2/metiers.py`), 885 métiers en portent un dans la
  base 9956b97769a3 (requête sur `fait_metier_lu`, indicateur `salaire_debutant_onisep`, 30/11).

B418 (résumé de conversation) n'est pas ici : sa phrase est dans la consigne du résumé (`src/v2/memoire_textes.json`,
clé `resume`), pas dans la consigne du conseiller. Voir `docs/memoire/textes_valides.py`.

Contrôle de recopie : `--verifier <note d'ordre>` exige que PHRASE_TAUX figure telle quelle dans la note d'ordre du vault.

VALIDÉE par Matteo le 01/12 (Telegram 16166 à 16170, note d'ordre 2026-12-01-0825) : l.24 au texte validé
(L24_V12_VALIDEE, la définition dans la consigne), l.7 sans l'exemple du taux d'accès (L7_V12_SANS_EXEMPLE), l.47 telle
que proposée. Les variantes d'avant restent nommées : --l24 fiche (proposition servie du 30/11, b426e2d6aa04),
--l24 a_trou, --l7 recrite. La v12b (principes généraux) est écartée.

Usage : python docs/cerveau/v2/v12_depuis_v11.py [--l24 validee|fiche|a_trou] [--l7 sans_exemple|recrite]
        [--verifier <note d'ordre du 30/11>] [--verifier-validee <note d'ordre du 01/12>]
Par défaut, la version validée : --l24 validee --l7 sans_exemple.
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

ICI = Path(__file__).resolve().parent
V11_SHA = "b76f2e49189ea79747a4d71368e0ce15714f223e36652d6bea65345c2e961ee3"

PHRASE_TAUX = ("Sur tous les candidats qui ont postulé à cette formation, N % ont reçu une proposition d'admission, ou en "
               "auraient reçu une s'ils n'étaient pas déjà partis ailleurs. Certains l'ont acceptée, d'autres l'ont "
               "refusée.")

L24_V11 = ("- Le taux d'accès n'est pas une chance d'être admis : c'est la part des candidats qui ont reçu une "
           "proposition. Ne le transforme jamais en « tes chances ».\n")
L24_V12 = ("- Le taux d'accès n'est pas une chance d'être admis. Explique-le avec la phrase que sa fiche te donne, telle "
           "quelle, avec son chiffre. Ne le transforme jamais en « tes chances ».\n")
L24_V12_A_TROU = ("- Le taux d'accès n'est pas une chance d'être admis. Pour une formation de Parcoursup, explique-le avec "
                  f"ces mots, N étant le taux de sa fiche : « {PHRASE_TAUX} » Pour un master, reprends la définition que "
                  "donne sa fiche. Ne le transforme jamais en « tes chances ».\n")

L47_V11 = ("- Termine chaque phrase qui donne un fait rendu par metiers par son identifiant entre doubles crochets, tel "
           "que l'outil l'écrit, par exemple [[m-3f2a91c0]]. Les seuls montants que rend metiers sont la rémunération "
           "d'une formation : cite-les comme tels, jamais comme un salaire de métier.\n")
L47_V12 = ("- Termine chaque phrase qui donne un fait rendu par metiers par son identifiant entre doubles crochets, tel "
           "que l'outil l'écrit, par exemple [[m-3f2a91c0]]. metiers rend deux sortes de montants : le salaire du "
           "débutant d'un métier selon l'Onisep, à citer tel quel, avec sa précision et en nommant l'Onisep ; la "
           "rémunération perçue pendant une formation, à citer comme telle, jamais comme un salaire de métier.\n")

L7_V11 = ("- Dis les chiffres comme on les dit à l'oral : « 1 candidat sur 2 a reçu une proposition », « 7 diplômés sur "
          "10 ont un emploi salarié un an après », ou le pourcentage arrondi à l'unité. N'arrondis qu'un pourcentage rendu "
          "par un outil, vers une fraction de 2, 3, 4, 5 ou 10, sans t'en écarter de plus de 2 points et demi.\n")
L7_V12 = ("- Dis les chiffres comme on les dit à l'oral : « 1 candidat sur 2 a reçu une proposition d'admission, ou en "
          "aurait reçu une », « 7 diplômés sur 10 ont un emploi salarié un an après », ou le pourcentage arrondi à "
          "l'unité. N'arrondis qu'un pourcentage rendu par un outil, vers une fraction de 2, 3, 4, 5 ou 10, sans t'en "
          "écarter de plus de 2 points et demi.\n")
L7_V12_SANS_EXEMPLE = ("- Dis les chiffres comme on les dit à l'oral : « 7 diplômés sur 10 ont un emploi salarié un an "
                       "après », ou le pourcentage arrondi à l'unité. N'arrondis qu'un pourcentage rendu par un outil, vers "
                       "une fraction de 2, 3, 4, 5 ou 10, sans t'en écarter de plus de 2 points et demi.\n")

# Ligne 24 VALIDÉE par Matteo le 01/12 (Telegram 16166 à 16170, note d'ordre 2026-12-01-0825) : la définition dans la
# consigne, car un élève peut demander « c'est quoi le taux d'accès » sans fiche lue. Recopiée de la note d'ordre et
# contrôlée contre elle à l'octet (`--verifier-validee`).
L24_V12_VALIDEE = ("- Le taux d'accès n'est pas une chance d'être admis. C'est, sur tous les candidats qui ont postulé à "
                   "une formation, la part de ceux qui ont reçu une proposition d'admission, ou qui en auraient reçu une "
                   "s'ils n'étaient pas déjà partis ailleurs. Certains l'acceptent, d'autres la refusent. Quand une fiche "
                   "te donne cette phrase avec son chiffre, reprends-la telle quelle. Ne le transforme jamais en « tes "
                   "chances ».\n")

VARIANTES_L24 = {"validee": L24_V12_VALIDEE, "fiche": L24_V12, "a_trou": L24_V12_A_TROU}
VARIANTES_L7 = {"sans_exemple": L7_V12_SANS_EXEMPLE, "recrite": L7_V12}


def v12_depuis(texte_v11: str, l24: str = "validee", l7: str = "sans_exemple") -> str:
    lignes = texte_v11.splitlines(keepends=True)
    for numero, avant, apres in ((7, L7_V11, VARIANTES_L7[l7]), (24, L24_V11, VARIANTES_L24[l24]),
                                 (47, L47_V11, L47_V12)):
        if lignes[numero - 1] != avant:
            raise SystemExit(f"v11, ligne {numero} : texte inattendu")
        lignes[numero - 1] = apres
    return "".join(lignes)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verifier")
    ap.add_argument("--verifier-validee")
    ap.add_argument("--l24", choices=sorted(VARIANTES_L24), default="validee")
    ap.add_argument("--l7", choices=sorted(VARIANTES_L7), default="sans_exemple")
    a = ap.parse_args()
    if a.verifier_validee:
        note = Path(a.verifier_validee).read_text(encoding="utf-8")
        if f"« {L24_V12_VALIDEE.rstrip(chr(10))} »" not in note:
            raise SystemExit("L24_V12_VALIDEE absente telle quelle de la note d'ordre")
        print("L24_V12_VALIDEE présente telle quelle dans", a.verifier_validee)
    if a.verifier:
        note = Path(a.verifier).read_text(encoding="utf-8")
        if f"« {PHRASE_TAUX} »" not in note:
            raise SystemExit("PHRASE_TAUX absente telle quelle de la note d'ordre")
        print("PHRASE_TAUX présente telle quelle dans", a.verifier)
    octets = (ICI / "prompt_conseiller_v11.txt").read_bytes()
    if hashlib.sha256(octets).hexdigest() != V11_SHA:
        raise SystemExit("v11 modifiée : sha256 attendu " + V11_SHA[:12])
    cible = ICI / "prompt_conseiller_v12.txt"
    cible.write_bytes(v12_depuis(octets.decode("utf-8"), a.l24, a.l7).encode("utf-8"))
    print(cible, hashlib.sha256(cible.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
