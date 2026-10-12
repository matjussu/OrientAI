"""Lot rendu propre (ordre 2026-10-12-1535) : lecture commune des archives de réponses, trois formats.

- banc hors ligne (`results/demo/*/reponses_*.json`, lanceur `jouer.py`) : brouillons, `reponse_brute` (le texte avant le
  rendu des citations, marqueurs compris), `reponse_rendue`, outils archivés ;
- lanceur multiversion (`results/multiversion/*/*.jsonl`) : `answer` et la trace entière (`reponse_citee`,
  `reponse_designee`, `designations_invalides`) ;
- passage par l'API (`evenements` du flux) : le texte affiché seul (jetons) et les étapes telles que l'élève les voit.

Lecture seule. Chaque tour rendu porte `etages` : les textes connus de la chaîne, du brouillon au rendu.
"""
from __future__ import annotations

import ast
import json
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
RESULTS = RACINE / "results"
_DATE = re.compile(r"(2026-\d\d-\d\d)")


def _liste(x):
    if isinstance(x, str):
        try:
            return ast.literal_eval(x)
        except (ValueError, SyntaxError):
            return x
    return x


def _outils(brut) -> list[dict]:
    out = []
    for o in brut or []:
        if not isinstance(o, dict):
            continue
        out.append({"nom": o.get("nom") or o.get("outil"), "arguments": _liste(o.get("arguments")),
                    "texte": o.get("texte") or "", "ids_rendus": _liste(o.get("ids_rendus")) or [],
                    "execute": str(o.get("execute", True)) != "False", "erreur": _liste(o.get("erreur"))})
    return out


def _depuis_evenements(ev: list[dict]) -> tuple[str, list[str], dict]:
    texte = "".join(e.get("content") or "" for e in ev if e.get("type") == "token")
    fins = [e.get("texte") or "" for e in ev if e.get("type") == "etape_fin"]
    done = next((e for e in ev if e.get("type") == "done"), {})
    return texte, fins, done


def _tour(fichier: Path, conv: str, rang: int, t: dict, version: str | None) -> dict | None:
    rel = str(fichier.relative_to(RACINE))
    base = {"fichier": rel, "conversation": conv, "rang": rang, "question": t.get("question") or "",
            "date": (_DATE.search(rel) or _DATE.search(t.get("debut") or "") or [None])[0], "version": version}
    if "evenements" in t:
        texte, fins, done = _depuis_evenements(t["evenements"] or [])
        if not texte:
            return None
        return {**base, "format": "api", "version": done.get("version") or version, "rendu": texte,
                "etapes_fin": fins, "brouillons": [], "brute": None, "designee": None, "outils": _outils(t.get("outils"))}
    if "answer" in t:                                  # lanceur multiversion
        tr = t.get("trace") or {}
        if not t.get("answer"):
            return None
        return {**base, "format": "multiversion", "version": t.get("version") or version, "rendu": t["answer"],
                "etapes_fin": [], "brouillons": tr.get("brouillons") or [], "brute": tr.get("reponse_citee"),
                "designee": tr.get("reponse_designee"), "outils": _outils(tr.get("outils")),
                "designations_invalides": tr.get("designations_invalides"),
                "ids_rendus_conversation": tr.get("ids_rendus_conversation")}
    rendu = t.get("reponse_rendue") or t.get("reponse")
    if not rendu:
        return None
    return {**base, "format": "banc", "rendu": rendu, "etapes_fin": [], "brouillons": t.get("brouillons") or [],
            "brute": t.get("reponse_brute"), "designee": None, "outils": _outils(t.get("outils"))}


def _conversations(d: dict):
    if "conversations" in d:
        for c in d["conversations"]:
            for k, t in enumerate(c.get("tours") or [], 1):
                yield c.get("id") or c.get("conversation_id"), k, t
    elif "tours" in d:                                 # témoins de prod : un tour par témoin
        for k, t in enumerate(d["tours"], 1):
            yield t.get("temoin") or f"t{k}", 1, t


def tours(racine: Path = RESULTS):
    """Tous les tours rendus des archives, dans l'ordre des fichiers. Les exports pour le juge (`export*`) sont des
    copies d'autres archives sans trace : écartés pour ne pas compter deux fois."""
    for p in sorted(racine.rglob("*.json*")):
        if p.suffix not in (".json", ".jsonl") or "export" in p.parts[-2] or not p.is_file():
            continue
        try:
            txt = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if '"reponse' not in txt and '"answer"' not in txt and '"token"' not in txt:
            continue
        try:
            if p.suffix == ".jsonl":
                lignes = [json.loads(x) for x in txt.splitlines() if x.strip()]
                for k, t in enumerate(lignes, 1):
                    if isinstance(t, dict) and "answer" in t:
                        r = _tour(p, f"{t.get('id')}#{t.get('turn')}", k, t, t.get("version"))
                        if r:
                            yield r
                continue
            d = json.loads(txt)
        except json.JSONDecodeError:
            continue
        if not isinstance(d, dict):
            continue
        for conv, k, t in _conversations(d):
            if isinstance(t, dict):
                r = _tour(p, conv, k, t, d.get("version"))
                if r:
                    yield r
