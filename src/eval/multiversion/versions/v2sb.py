"""Éclaireur 2 de la voie (b) (`docs/chiffres/REGLE-eclaireur-voie-b-2.md` et son avenant du 29/10, go de Matteo 13810) :
la voie (b) de `versions/v2rb.py` (instrument, client, réglages, `arret`, tous inchangés) posée sur la v2s, la prod du
jour (P2 en prod le 29/10 à 17h39, merge 32abb9bb). Option 1 validée par Jarvis le 29/10 : A = v2s, (b) = v2sb, les
deux bras sur la base P2, pour que l'écart mesuré soit celui du mécanisme seul.

`demarrer()` refuse tout autre code, prompt ou base que `ATTENDU_V2S`, `src_v2_sha` remplacé par celui de ce code
(relevé ci-dessous). Aucun banc payant sans go de Matteo.
"""
from __future__ import annotations

from src.eval.multiversion.versions.v2j import PART_ERREURS_MAX, TOURS_PREVUS  # noqa: F401
from src.eval.multiversion.versions.v2rb import V2RB

# Relevé par `sha_src_v2()` le 29/10 sur l'arbre de travail après le merge d'origin/main (7abafae2) dans
# feat/verificateur-chiffres ; recopié dans l'avenant de la règle du tag.
# Gardé tel quel après les correctifs B302, B303 et B305 du 29/10 au soir (src_v2_sha 3a82c050f7fa) : la v2sb est le
# code MESURÉ à l'éclaireur 2 et refuse de démarrer sur un autre ; un éclaireur 3 aura sa version et sa règle.
SRC_V2_SHA = "94d1a6f421f9"


class V2SB(V2RB):
    nom = "v2sb"
    version_exigee = "v2s"
    attendu = "ATTENDU_V2S"
    src_v2_sha = SRC_V2_SHA


VERSION = V2SB
