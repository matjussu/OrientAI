"""Chargement commun de l'analyse : réponses servies (`reponses.json`) et tours bruts des deux côtés, joints par (id, tour), jamais par le texte.

Lecture seule de `OrientIA-wt-uncoup` (branche feat/archi-un-coup, dc648a47). Aucun appel au modèle.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

UC = Path.home() / "projets/OrientIA-wt-uncoup"
BANC = UC / "results/un_coup/2026-11-03_large4"
REC = UC / "results/multiversion/2026-10-30_recette_v2t"
COMBO = UC / "results/un_coup/2026-11-03_combo/tours.jsonl"
BASE = UC / "data/embeddings/base_c_20261030_v2t/base_etape_c.sqlite"
ICI = Path(__file__).resolve().parent


def tours_large4() -> dict[str, dict]:
    return {t["id"]: t for t in map(json.loads, open(BANC / "tours.jsonl"))}


def tours_reference() -> dict[str, dict]:
    """Forme commune : texte_ids (brouillon servi, identifiants compris), outils, appels, usage, duree_s, cout, trace, source."""
    out = {}
    for nom in ("v2t__vertical.jsonl", "v2t__lot_v2.jsonl"):
        for t in map(json.loads, open(REC / nom)):
            tr = t.get("trace") or {}
            out[f"{t['id']}.{t['turn']}"] = {"source": "v2t", "banc": t.get("banc"), "texte_ids": tr.get("reponse_designee") or tr.get("reponse_citee") or t.get("answer") or "", "outils": tr.get("outils") or [],
                                             "appels": t.get("appels") or [], "usage": t.get("usage") or {}, "duree_s": t.get("latency_s"), "cout": t.get("cout_facture_usd"), "trace": tr, "history": t.get("history") or [],
                                             "reecrit": len(tr.get("brouillons") or []) > 1 or bool(tr.get("phrases_retirees"))}
    for c in json.loads((REC / "reponses_recette_eco_v2t.json").read_text())["conversations"]:
        for k, x in enumerate(c["tours"]):
            out[f"{c['id']}.{k}"] = {"source": "v2t", "banc": "eco", "texte_ids": x.get("reponse_brute") or x.get("reponse") or "", "outils": x.get("outils") or [], "appels": x.get("releve_appels") or [],
                                     "usage": x.get("usage") or {}, "duree_s": x.get("latence_s"), "cout": x.get("cout_facture_usd"), "trace": x, "history": [],
                                     "reecrit": len(x.get("brouillons") or []) > 1 or bool(x.get("phrases_retirees"))}
    for t in map(json.loads, open(COMBO)):
        if t["bras"] == "prod":
            tr = t.get("trace") or {}
            out[t["id"]] = {"source": "v2v", "banc": "neuves", "texte_ids": t.get("reponse_designee") or t.get("reponse_citee") or t.get("reponse") or "", "outils": tr.get("outils") or [], "appels": t.get("appels") or [],
                            "usage": t.get("usage") or {}, "duree_s": t.get("latence_s"), "cout": t.get("cout_facture_usd"), "trace": tr, "history": t.get("history") or [], "reecrit": False}
    return out


def questions() -> list[dict]:
    return json.loads((BANC / "reponses.json").read_text())["questions"]


def paires() -> list[dict]:
    """Les 125 paires de la grille, section 1."""
    return [q for q in questions() if len(q["reponses"]) == 2 and q["a_relire"] and not q["reponses"][1]["reponse_de_secours"]]


def seules() -> list[dict]:
    """Les 38 réponses de Large 4 lues seules : ajouts et échéances de la référence."""
    return [q for q in questions() if q["a_relire"] and (len(q["reponses"]) == 1 or q["reponses"][1]["reponse_de_secours"])]


SOURCES = re.compile(r"\n\s*(?:\*\*)?Sources?\s*(?:\*\*)?\s*:?(?:\*\*)?\s*\n.*\Z", re.S)


def sans_sources(texte: str) -> tuple[str, int]:
    """(texte sans le bloc final de sources, nombre de références du bloc)."""
    m = SOURCES.search(texte)
    if not m:
        return texte, 0
    return texte[:m.start()], sum(1 for ligne in m.group(0).splitlines() if ligne.strip().startswith(("-", "*", "•")) or "http" in ligne)


def masque(texte: str) -> str:
    """Normalisation du masque (grille, section 3), appliquée de la même façon des deux côtés."""
    corps, n = sans_sources(texte)
    corps = corps.replace("’", "'").replace(" ", " ").replace(" ", " ")
    return corps.rstrip() + (f"\n\n[bloc Sources : {n} références]" if n else "")
