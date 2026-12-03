"""Relit, depuis un journal du moteur, les appels d'outils de chaque tour (B844, ordre 2026-12-03-0949).

Hors moteur : rien dans `src/` ne l'importe. Il lit un fichier de journal (export Railway en texte ou en JSON par ligne,
ou capture locale) et apparie la ligne du tour (`"route": "/v2/answer/stream"`) et sa ligne de trace
(`"trace": "outils"`) par `request_id`. Aucun réseau.

    python3 scripts/lire_trace_outils.py <journal> [--request-id ID] [--conversation EMPREINTE] [--json]

Une ligne qui n'est pas du JSON est ignorée ; le JSON est cherché à partir de la première accolade de la ligne (préfixe
d'horodatage de l'export), puis dans le champ `message` si la ligne est elle-même un objet d'export.
"""
from __future__ import annotations

import argparse
import json
import sys


def objets(chemin: str):
    for brut in open(chemin, encoding="utf-8", errors="replace"):
        i = brut.find("{")
        if i < 0:
            continue
        try:
            d = json.loads(brut[i:])
        except ValueError:
            continue
        if isinstance(d.get("message"), str) and d["message"].lstrip().startswith("{"):
            try:
                d = json.loads(d["message"])
            except ValueError:
                continue
        yield d


def tours(chemin: str) -> list[dict]:
    """Un enregistrement par `request_id`, dans l'ordre d'arrivée : la ligne du tour et la trace (la plus récente si
    le tour en a écrit deux, fin après le flux)."""
    par_id: dict[str, dict] = {}
    for d in objets(chemin):
        rid = d.get("request_id")
        if not rid:
            continue
        t = par_id.setdefault(rid, {"request_id": rid, "tour": None, "trace": None})
        if d.get("route") == "/v2/answer/stream":
            t["tour"] = d
        elif d.get("trace") == "outils":
            t["trace"] = d
    return list(par_id.values())


def _args(a) -> str:
    return json.dumps(a, ensure_ascii=False, separators=(",", ":")) if a is not None else "-"


def afficher(t: dict) -> str:
    tour, trace = t["tour"] or {}, t["trace"] or {}
    tete = (f"tour {t['request_id']} | conversation {tour.get('conversation') or trace.get('conversation')} | "
            f"version {tour.get('version') or trace.get('version')} | latence {tour.get('latence_s')} s | "
            f"outils {tour.get('outils')} | erreur {tour.get('erreur')}")
    lignes = [tete]
    if trace.get("liste_depart") is not None:
        lignes.append(f"  Ma liste au début du tour : {', '.join(trace['liste_depart']) or '(vide)'}")
    detail = trace.get("outils_detail")
    if detail is None:
        lignes.append("  (pas de trace des outils pour ce tour)")
        return "\n".join(lignes)
    for n, a in enumerate(detail, 1):
        if "tronque" in a:
            lignes.append(f"  ... {a['tronque']} appels de plus, non tracés")
            continue
        ids = a.get("ids") or []
        reste = a.get("n_ids", len(ids)) - len(ids)
        marques = "".join([" [refusé]" if a.get("execute") is False else "",
                           " [par le code]" if a.get("par_le_code") else "",
                           f" [erreur {a['erreur']}]" if a.get("erreur") not in (False, None) else ""])
        lignes.append(f"  {n}. {a.get('nom')} {_args(a.get('args'))}{marques}")
        lignes.append(f"     {a.get('n_ids', 0)} ids : {', '.join(ids[:8])}{' ...' if len(ids) > 8 or reste else ''}"
                      f" | sortie {a.get('sortie')} ({a.get('car')} car.) | {a.get('s')} s")
    return "\n".join(lignes)


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("journal")
    p.add_argument("--request-id")
    p.add_argument("--conversation", help="empreinte de conversation (8 caractères, champ `conversation`)")
    p.add_argument("--json", action="store_true", help="un objet JSON par tour, au lieu du texte")
    a = p.parse_args(argv)
    ts = tours(a.journal)
    if a.request_id:
        ts = [t for t in ts if t["request_id"] == a.request_id]
    if a.conversation:
        ts = [t for t in ts if a.conversation in ((t["tour"] or {}).get("conversation"),
                                                   (t["trace"] or {}).get("conversation"))]
    for t in ts:
        print(json.dumps(t, ensure_ascii=False) if a.json else afficher(t) + "\n")
    return 0 if ts else 1


if __name__ == "__main__":
    sys.exit(main())
