"""Garde de rendu (B174, ordre 2026-10-27-1515) : le texte du modèle ne part jamais à l'élève s'il porte son
raisonnement (« <think> », « </think> ») ou un bloc « Sources » écrit par lui.

Pourquoi : banc vertical de la v2q du 27/10 (`results/multiversion/2026-10-27_banc_v2q/RAPPORT.md`, section 3, et
`classement_p2.json`), 3 textes servis contenaient le raisonnement du modèle jusqu'à « </think> » (V-INF-10.1,
V-INF-14.1, V-SAN-11.1), dont deux erreurs de fait ; V-SAN-11.1 portait aussi 8 en-têtes « Sources : » écrits par le
modèle (liens inventés, relevés datés de 2027). Rien dans le rendu ne les arrêtait.

Ce que la garde fait : sur l'un de ces motifs, le texte entier est remplacé par le secours du code, construit comme
celui de l'échéance (`src/v2/pipeline.py`, `_secours`) : les fiches lues dans le tour, chaque chiffre avec son libellé
et son année, sinon la phrase fixe (décision de Matteo 13669). Couper avant « </think> » ne suffit pas : sur V-SAN-11.1, la partie qui suit la
balise affirme que la LAS maths de Nancy n'existe pas et conseille d'abandonner la médecine, ce que la partie qui la
précède contredit (banc du 27/10, réponse servie). Le texte écrit par le modèle après sa balise n'est pas plus sûr que
celui d'avant.

Un seul en-tête « Sources » est le bloc rendu par le code : mesure du 27/10 sur les 2 336 réponses des bancs d'octobre
(`results/multiversion/2026-10-*`, plus les deux fichiers du banc v2q), le code en écrit au plus un, en fin de texte ;
deux en-têtes ou plus n'apparaissent que sur V-SAN-11.1 (v2q) et G5-09 (v2f du 01/10, avant la fusion des blocs R3 du
12/10). Mesure détaillée : `docs/fiabilite/b174/MESURE.md`.

Placée dans `src/api` et pas dans `src/v2` : elle ne change pas `src_v2_sha`, donc ni la version servie ni sa recette.

Levier de falsification (règle 9), `ORIENTIA_SABOTAGE_PROD`, jamais posé en prod :
- `garde_rendu_absente` : le texte part tel quel, raisonnement et sources du modèle compris.
"""
from __future__ import annotations

import os
import re

SABOTAGES = ("garde_rendu_absente",)
RAISONNEMENT = re.compile(r"</?\s*think\s*>", re.IGNORECASE)
# En-tête de bloc « Sources : », seul ou en début de ligne de liste (« - Sources : ... » de V-SAN-11.1), gras compris.
TETE_SOURCES = re.compile(r"^[ \t]*(?:[-*•][ \t]*)?\**[ \t]*Sources[ \t]*\**[ \t]*:", re.MULTILINE)
# Phrase vue par l'élève : décision de Matteo 13669 (27/10), « Désolée, je n'ai pas réussi à finaliser ma réponse. Tu
# peux reposer ta question ? ». Avec des fiches lues, la liste du code s'insère entre ses deux phrases.
GARDE_RIEN = "Désolée, je n'ai pas réussi à finaliser ma réponse."
GARDE_FIN = "Tu peux reposer ta question ?"
GARDE_TETE = f"{GARDE_RIEN} Voici ce que j'ai déjà vérifié dans les données officielles :"


def _sabotage() -> str | None:
    s = os.environ.get("ORIENTIA_SABOTAGE_PROD") or None
    return s if s in SABOTAGES else None


def motif(texte: str) -> str | None:
    """`raisonnement`, `sources_du_modele`, ou None quand le texte peut partir."""
    if RAISONNEMENT.search(texte or ""):
        return "raisonnement"
    if len(TETE_SOURCES.findall(texte or "")) > 1:
        return "sources_du_modele"
    return None


def _fiches_lues(trace: dict) -> dict[str, list[dict]]:
    """Valeurs des fiches lues dans le tour, par formation, comme `_secours` de l'échéance."""
    lues: dict[str, list[dict]] = {}
    for o in trace.get("outils") or []:
        if o.get("nom") in ("lire_fiche", "comparer") and o.get("execute") and not o.get("erreur"):
            for v in o.get("valeurs") or []:
                lues.setdefault(v["id"], []).append(v)
    return lues


def _nom(id_: str, par_id: dict) -> str:
    f = par_id.get(id_)
    if not f:
        return id_
    return ", ".join(filter(None, [f.get("intitule"), f.get("etablissement"), f.get("commune")]))


def remplacement(trace: dict, par_id: dict | None = None) -> tuple[str, list[str], list[dict]]:
    """Texte du code, formations qu'il nomme, valeurs qui portent ses chiffres. Aucun appel au modèle."""
    from src.v2.pipeline import SECOURS_MAX_FORMATIONS, _chiffres_du_secours
    lues = _fiches_lues(trace)
    ids = list(lues)[:SECOURS_MAX_FORMATIONS]
    if not ids:
        return f"{GARDE_RIEN} {GARDE_FIN}", [], []
    lignes = []
    for id_ in ids:
        lignes.append(f"- **{_nom(id_, {} if par_id is None else par_id)}**")
        lignes += [f"  - {x}" for x in _chiffres_du_secours(lues[id_])]
    return "\n".join([GARDE_TETE, "", *lignes, "", GARDE_FIN]), ids, [v for i in ids for v in lues[i]]


def appliquer(texte: str, trace: dict, par_id: dict | None = None) -> str:
    """Le texte à servir. Sur un motif, le secours du code le remplace, et la trace est mise d'accord avec lui : secours
    `fiches` ou `vide`, formations désignées par la garde, chiffres revérifiés sur le texte servi, motif dans
    `garde_rendu` (journal du tour). Sans motif, texte et trace restent tels quels."""
    m = motif(texte)
    if m is None or _sabotage() == "garde_rendu_absente":
        return texte
    from src.v2 import verificateur as vf
    nouveau, ids, valeurs = remplacement(trace, par_id)
    trace["garde_rendu"] = {"motif": m, "secours_avant": trace.get("secours") or "aucun",
                            "caracteres_retires": len(texte)}
    trace["secours"] = "fiches" if ids else "vide"
    trace["designees"], trace["designees_par"] = ids, "garde"
    trace["valeurs_designees"] = valeurs
    trace["tableaux_designes"] = []
    vfin = vf.verifier(nouveau, valeurs)
    trace["verification_finale"] = vfin
    trace["garantie_adosses"] = not vfin["non_adosses"]
    return nouveau
