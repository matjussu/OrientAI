"""Contrôle d'artefacts d'un banc payant (règle durable de Matteo 13779, 29/10/2026) : après le 1er tour joué, les
artefacts que la lecture attend existent et ne sont pas vides ; sinon le banc s'arrête avant le 2e tour.

Origine : un rejeu de 0,99 USD dont l'artefact n'avait pas été enregistré (29/10). Les champs vérifiés sont ceux que lit
`results/demo/2026-10-29-p2-eclaireur/lire.py` (lecture de l'éclaireur et de la recette P2) et le coût facturé.

Branchement sans toucher au lanceur partagé : `brancher(J)` remplace `J.coupe_avant_tour` (appelée avant chaque tour
par `_passe`) par une version qui, au 2e appel, relit le fichier de réponses écrit après le 1er tour.
"""
from __future__ import annotations

import json
from pathlib import Path

# Champ -> vide interdit. `outils` et `phrases_retirees` peuvent être des listes vides (un tour sans outil existe : S10
# de l'éclaireur P2) mais doivent exister.
CHAMPS_NON_VIDES = ("question", "reponse_rendue", "appels_modele", "latence_s")
CHAMPS_PRESENTS = ("outils", "phrases_retirees", "garantie_metiers", "garantie_adosses", "garantie_citations",
                   "garantie_suites", "c4_declenche", "f06_declenche", "cout_facture_usd")


class ArtefactManquant(SystemExit):
    pass


def manques(rapport: dict) -> list[str]:
    """Ce qui manque au dernier tour écrit (liste vide : rien ne manque). Un rapport sans tour manque de tout."""
    tours = [t for c in rapport.get("conversations") or [] for t in c.get("tours") or []]
    if not tours:
        return ["aucun tour écrit"]
    t = tours[-1]
    out = [f"{k} absent" for k in CHAMPS_PRESENTS if k not in t]
    out += [f"{k} vide" for k in CHAMPS_NON_VIDES if not t.get(k) or (isinstance(t.get(k), str) and not t[k].strip())]
    if not rapport.get("empreinte"):
        out.append("empreinte vide")
    return out


def controler(fichier: Path) -> list[str]:
    if not fichier.exists() or fichier.stat().st_size == 0:
        return [f"{fichier.name} absent ou vide"]
    return manques(json.loads(fichier.read_text(encoding="utf-8")))


def brancher(J, motif: str = "reponses_*.json") -> None:
    """Remplace `J.coupe_avant_tour` : au 2e tour, contrôle le fichier de réponses le plus récent de `J.ICI`."""
    origine = J.coupe_avant_tour
    appels = {"n": 0}

    def coupe(*args, **kwargs):
        appels["n"] += 1
        if appels["n"] == 2:
            fichiers = sorted(Path(J.ICI).glob(motif), key=lambda p: p.stat().st_mtime)
            m = controler(fichiers[-1]) if fichiers else ["aucun fichier de réponses"]
            if m:
                raise ArtefactManquant(f"contrôle d'artefacts après le 1er tour (13779) : {m} ; banc arrêté")
            print("contrôle d'artefacts après le 1er tour (13779) : complet")
        return origine(*args, **kwargs)

    J.coupe_avant_tour = coupe
