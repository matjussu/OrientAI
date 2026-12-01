#!/usr/bin/env python3
"""Recopie, par script et à l'octet, les textes de la mémoire validés par Matteo depuis PLAN-MOTEUR v1.1 (règle 13, iii :
un texte validé ne se retape pas). Écrit `src/v2/memoire_textes.json`, lu par le code.

- `bloc` : les trois lignes du bloc de mémoire dans la consigne (PLAN-MOTEUR 3.1, validé tel quel, 15389) ;
- `proposition` : le texte que l'outil rend au modèle pour une proposition (3.1 et CONTRAT 5.5.1, 15389) ;
- `v11` : les trois puces de la consigne v11 (3.2 ; 15372 puces 1 et 3, 15378 puce 2) ;
- `resume` : la consigne du résumé, usage `memoire` de `/v2/court` (section 6, 15372) ;
- `echeance` : la ligne de l'échéance proche, relance R1 (3.1 ter, 15410).

Amendement B418 (consigne v12, ordre 2026-11-30-1950) : dans `resume`, une phrase est remplacée par le texte validé par
Matteo le 15/11 (15506, « Oui ok », relayé par Jarvis), recopié mot pour mot de la ligne B418 du backlog
(`docs/couverture/BACKLOG.md`). PLAN-MOTEUR n'est pas réécrit : le remplacement est fait ici, après l'extraction, et
échoue si la phrase d'origine n'y est plus une fois exactement.

Usage : python docs/memoire/textes_valides.py [--plan <PLAN-MOTEUR.md>]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
# Le lien `ref/memoire-eleve-2026-11-14` pointe vers un worktree retiré (constaté le 30/11) ; la même pièce est dans le
# dépôt du site, et elle redonne `memoire_textes.json` à l'identique (plan_sha c9ec44470f13, contrôle du 30/11).
PLAN = Path.home() / "projets/clairiere/site/docs/memoire/reference/PLAN-MOTEUR.md"
B418_AVANT = "N'ajoute aucun chiffre, aucune date, aucune formation que l'utilisateur n'a pas citée."
B418_APRES = ("N'ajoute aucun chiffre, aucune date, aucune formation, aucune préférence ni aucun goût que l'utilisateur "
              "n'a pas dits lui-même.")


def blocs_de_code(texte: str) -> list[str]:
    return re.findall(r"```\n(.*?)\n```", texte, flags=re.S)


def extraire(texte: str) -> dict:
    s31 = texte.split("### 3.1 Placement")[1].split("### 3.1 ter ")[0].split("### 3.2")[0]
    s32 = texte.split("### 3.2 ")[1].split("### 3.3")[0]
    s31t = texte.split("### 3.1 ter ")[1].split("### 3.2")[0]
    s6 = texte.split("## 6. Le résumé de conversation")[1].split("## 7.")[0]
    (bloc,) = blocs_de_code(s31)
    m = re.search(r"Texte rendu par l'outil quand il fait une proposition, \*\*validé tel quel \(15389\)\*\* \(CONTRAT 5\.5\.1\) : « (.*?) »",
                  s31, flags=re.S)
    proposition = re.sub(r"\s*\n\s*", " ", m.group(1)).strip()
    (v11,) = blocs_de_code(s32)
    (resume,) = blocs_de_code(s6)
    (echeance,) = blocs_de_code(s31t)
    lignes = bloc.split("\n")
    if len(lignes) != 3 or len(v11.split("\n")) != 3:
        raise SystemExit("PLAN-MOTEUR : le bloc 3.1 ou la v11 n'a plus trois lignes, le texte a changé")
    if resume.count(B418_AVANT) != 1:
        raise SystemExit("PLAN-MOTEUR : la phrase de B418 n'est plus une fois exactement dans le résumé")
    resume = resume.replace(B418_AVANT, B418_APRES)
    return {"bloc": lignes, "proposition": proposition, "v11": v11.split("\n"), "resume": resume, "echeance": echeance}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", default=str(PLAN))
    a = ap.parse_args()
    octets = Path(a.plan).read_bytes()
    textes = extraire(octets.decode("utf-8"))
    sortie = {"_": "Généré par docs/memoire/textes_valides.py depuis PLAN-MOTEUR v1.1, amendement B418. Ne pas éditer à la main.",
              "plan_sha": hashlib.sha256(octets).hexdigest()[:12], **textes}
    chemin = RACINE / "src/v2/memoire_textes.json"
    chemin.write_text(json.dumps(sortie, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(chemin, hashlib.sha256(chemin.read_bytes()).hexdigest()[:12], "plan", sortie["plan_sha"])


if __name__ == "__main__":
    main()
