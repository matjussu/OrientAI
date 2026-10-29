"""Éclaireur des chiffres désignés (ordre 2026-10-28-0840, go de Matteo 13732 relayé par Jarvis) : la v2r jouée avec le
prompt v9 et le code de la branche `feat/verificateur-chiffres`.

Tout le reste est la v2r de la recette du 28/10 : base L3 (53587eaf2615), corpus 7854a6a1a048, cerveau Mistral, date
figée par ORIENTIA_DATE_FIGEE (`results/multiversion/2026-10-28_eclaireur_chiffres/REGLE.md`). `src/api/v2.py` n'est
pas modifié : dans le seul processus du lanceur, la v2r reçoit le prompt v9 (`PROMPTS`) et ses empreintes attendues
deviennent celles de ce code, relevées et écrites ci-dessous avant le premier appel ; `demarrer()` refuse donc tout autre
code, tout autre prompt, toute autre base. Aucun banc payant sans go de Matteo.
"""
from __future__ import annotations

from src.eval.multiversion.versions.v2j import PART_ERREURS_MAX, TOURS_PREVUS, V2J  # noqa: F401

# Relevés le 28/10 sur l'arbre de travail (`sha_src_v2()`, `prompt.SHAS_FICHIER`), avant le premier appel de chaque
# passage. 1er passage (tag 2026-10-28_eclaireur_chiffres, 5 tours) : 559080b4ded4 et cf2db0d6adbe. Reprise (tag
# 2026-10-28_eclaireur_chiffres_reprise, go de Matteo 13739) : code et v9 corrigés après le diagnostic, 34da165071de et
# b4062fbb60ee. Éclaireur ciblé (tag 2026-10-28_eclaireur_chiffres_cible, go de Matteo 13753, relevé le 29/10) : B285,
# jeton de citation, B281 à B283 (tête 628c94a4), v9 avec les lignes B286 et de citation validées par Jarvis.
SRC_V2_SHA = "ae3fa5c84984"
PROMPT_V9_SHA = "b403fa4aefd9"


class V2R9(V2J):
    nom = "v2r9"
    version_exigee = "v2r"

    def __init__(self):
        from src.api import v2 as sv2
        from src.v2 import prompt as prompts
        if prompts.SHAS_FICHIER["v9"][:12] != PROMPT_V9_SHA:
            raise SystemExit(f"prompt v9 {prompts.SHAS_FICHIER['v9'][:12]} : ce n'est pas le texte validé "
                             f"({PROMPT_V9_SHA}, Matteo 13739)")
        sv2.PROMPTS["v2r"] = "v9"
        sv2.ATTENDU_V2R.update({"src_v2_sha": SRC_V2_SHA, "prompt_fichier_sha": PROMPT_V9_SHA})
        super().__init__()


VERSION = V2R9
