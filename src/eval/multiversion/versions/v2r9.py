"""Éclaireur des chiffres désignés (ordre 2026-10-28-0840, go de Matteo 13732 relayé par Jarvis) : la v2r jouée avec le
prompt v9 et le code de la branche `feat/verificateur-chiffres`.

Tout le reste est la v2r de la recette du 28/10 : base L3 (53587eaf2615), corpus 7854a6a1a048, date figée par
ORIENTIA_DATE_FIGEE (`results/multiversion/2026-10-28_eclaireur_chiffres/REGLE.md`). `src/api/v2.py` n'est pas modifié :
dans le seul processus du lanceur, la v2r reçoit le prompt de la version (`PROMPTS`) et ses empreintes attendues
deviennent celles de ce code, relevées et écrites ci-dessous avant le premier appel ; `demarrer()` refuse donc tout autre
code, tout autre prompt, toute autre base. Aucun banc payant sans go de Matteo.
"""
from __future__ import annotations

from src.eval.multiversion.versions.v2j import PART_ERREURS_MAX, TOURS_PREVUS, V2J  # noqa: F401

# Relevés sur l'arbre de travail (`sha_src_v2()`, `prompt.SHAS_FICHIER`), avant le premier appel de chaque passage.
# 1er passage (tag 2026-10-28_eclaireur_chiffres, 5 tours) : 559080b4ded4 et cf2db0d6adbe. Reprise (tag
# 2026-10-28_eclaireur_chiffres_reprise, go de Matteo 13739) : code et v9 corrigés après le diagnostic, 34da165071de et
# b4062fbb60ee. Éclaireur ciblé (tag 2026-10-28_eclaireur_chiffres_cible, go de Matteo 13753, relevé le 29/10) : B285,
# jeton de citation, B281 à B283 (tête 628c94a4), v9 avec les lignes B286 et de citation validées par Jarvis :
# ae3fa5c84984 et b403fa4aefd9. Recette du lot (tag 2026-10-29_recette_lot_chiffres, go de Matteo 13766, relevé le
# 29/10 après le nom distinctif et l'enregistrement de la v9l) : 4a28dbe601bf, v9 b403fa4aefd9 (bras B), v9l
# ebf0a7091930 (bras C, `v2r9l.py`). Rejeu du raisonnement (tag 2026-10-29_rejeu_raisonnement, go de Matteo 13774,
# relevé le 29/10 sur la tête d7fe7353, après B293 19a42c8d) : 78f49c3c8ff8, v9 inchangée.
SRC_V2_SHA = "78f49c3c8ff8"
PROMPT_V9_SHA = "b403fa4aefd9"


class V2R9(V2J):
    nom = "v2r9"
    version_exigee = "v2r"
    prompt_cle, prompt_sha, go = "v9", PROMPT_V9_SHA, "Matteo 13774"

    def __init__(self):
        from src.api import v2 as sv2
        from src.v2 import prompt as prompts
        if prompts.SHAS_FICHIER[self.prompt_cle][:12] != self.prompt_sha:
            raise SystemExit(f"prompt {self.prompt_cle} {prompts.SHAS_FICHIER[self.prompt_cle][:12]} : ce n'est pas le "
                             f"texte validé ({self.prompt_sha}, {self.go})")
        sv2.PROMPTS["v2r"] = self.prompt_cle
        sv2.ATTENDU_V2R.update({"src_v2_sha": SRC_V2_SHA, "prompt_fichier_sha": self.prompt_sha})
        super().__init__()


VERSION = V2R9
