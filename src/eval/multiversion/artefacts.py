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
    # Un tour arrivé à l'échéance (marque `echeance`, la même que lit D8) peut n'avoir aucun appel abouti : c'est une
    # échéance, comptée en D8, pas un artefact perdu (rejeu D8 du 29/10, V-INF-04.1 : arrêt à tort avant ce correctif).
    exiges = [k for k in CHAMPS_NON_VIDES if not (k == "appels_modele" and t.get("echeance"))]
    out += [f"{k} vide" for k in exiges if not t.get(k) or (isinstance(t.get(k), str) and not t[k].strip())]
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


# ── Lanceur commun (`src/eval/multiversion/lanceur.py`, bancs vertical et lot v2) : un enregistrement JSONL par tour ──
# Champs lus par les contrôles de la recette (`results/multiversion/2026-10-28_recette_v2r/controles_code_v2r.py`) et
# par le juge (réponse) : la réponse, la trace et ses clés, l'usage, le coût facturé.
TRACE_PRESENTS = ("outils", "phrases_retirees", "garantie_metiers", "garantie_adosses", "garantie_citations",
                  "garantie_suites", "plafond_atteint", "date_du_jour")


def manques_lanceur(tours: list[dict], trace_v2: bool = True) -> list[str]:
    """Ce qui manque aux tours d'une conversation jouée par le lanceur commun (vide : rien ne manque). `trace_v2` : les
    champs de trace du cerveau v2 sont exigés ; faux pour une version qui n'a pas ce cerveau (ChatGPT, la prod v1), dont
    la trace n'en porte aucun : le 16/11, la 1re conversation de `chatgpt` a été arrêtée à tort sur ces seuls champs
    (banc supérieur avant, 0,045 USD), réponse, usage et coût facturé étant là."""
    if not tours:
        return ["aucun tour écrit"]
    out = []
    for t in tours:
        q = f"{t.get('id')}.{t.get('turn')}"
        if t.get("error"):
            out.append(f"{q} : erreur {str(t['error'])[:80]}")
            continue
        if not (t.get("answer") or "").strip():
            out.append(f"{q} : answer vide")
        tr = t.get("trace") or {}
        if not tr:
            out.append(f"{q} : trace vide")
        if trace_v2:
            out += [f"{q} : trace.{k} absent" for k in TRACE_PRESENTS if tr and k not in tr]
            if tr and not tr.get("appels_modele") and not tr.get("echeance"):     # échéance : voir `manques`
                out.append(f"{q} : trace.appels_modele vide")
        if not t.get("usage"):
            out.append(f"{q} : usage vide")
        if "cout_facture_usd" not in t:
            out.append(f"{q} : cout_facture_usd absent")
    return out
