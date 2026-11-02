"""Filtre B (variante b2) appliqué hors ligne aux 36 réponses de l'éclaireur A, en lecture seule (consigne de Jarvis,
02/11), puis le temps : heure reconstruite de chaque tour, médianes avec et sans les tours suspects, effet de l'ordre
des bras, part du plan et de la rédaction.

Texte filtré : `reponse_designee` (texte final avant désignation, avec les [[id]]), valeurs, ids rendus et messages de
l'élève du journal. Aucun fichier écrit dans le dossier du filtre (`PYTHONDONTWRITEBYTECODE=1`).

Lancement : `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python docs/un_coup/rapport/lire_b.py results/un_coup/<tag>` ; sorties
`filtre_b.txt`, `filtre_b.json`, `temps.txt` dans ce dossier.
"""
import datetime as dt
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

B = Path.home() / "projets/_orientai-ref/seance-moteur-2026-11-02/prototype-b"
BRAS = ("prod", "a1", "a2")
FENETRE = (dt.datetime(2026, 11, 2, 15, 25), dt.datetime(2026, 11, 2, 15, 40))
# Bornes relevées le 02/11 : création de tours.jsonl (`stat`, 15:16:53, juste avant le premier tour) et fin de la reprise
# (`runs.jsonl`, 16:03:05). Les tours ne portent pas leur heure : elle se reconstruit par cumul des durées, tours en série.
DEBUT_PASSAGE1 = dt.datetime(2026, 11, 2, 15, 16, 53)
FIN_PASSAGE2 = dt.datetime(2026, 11, 2, 16, 3, 5)
N1 = 21


def med(v):
    return round(statistics.median(v), 1) if v else None


def p90(v):
    v = sorted(v)
    return round(v[math.ceil(0.9 * len(v)) - 1], 1) if v else None


def heures(tours):
    """(début, fin) de chaque tour : le 1er passage depuis son début, la reprise en remontant depuis sa fin."""
    t = DEBUT_PASSAGE1
    for x in tours[:N1]:
        x["_debut"] = t
        x["_fin"] = t = t + dt.timedelta(seconds=x["latence_s"])
    t = FIN_PASSAGE2
    for x in reversed(tours[N1:]):
        x["_fin"] = t
        x["_debut"] = t = t - dt.timedelta(seconds=x["latence_s"])


def main():
    d = Path(sys.argv[1]).resolve()
    tours = [json.loads(x) for x in (d / "tours.jsonl").read_text().splitlines()]
    sys.path.insert(0, str(B))
    import filtre
    import filtre_b as fb
    lignes = [f"Filtre B, variante b2 ; filtre.py {hashlib.sha256((B / 'filtre.py').read_bytes()).hexdigest()[:12]}, "
              f"filtre_b.py {hashlib.sha256((B / 'filtre_b.py').read_bytes()).hexdigest()[:12]} ; lu en lecture seule.", ""]
    res = []
    for t in tours:
        texte = t.get("reponse_designee") or ""
        _, retraits = filtre.filtrer(texte, t["valeurs"], t["ids_rendus"], t["messages_eleve"], variante="b2")
        fb.B2 = True
        rendus = {str(i) for i in t["ids_rendus"]}
        vals = [v for v in t["valeurs"] if not rendus or v.get("id") in rendus or ":" not in str(v.get("id"))]
        _, phrases = fb.filtrer(texte, vals, list(t["messages_eleve"]))
        ch = [c for p in phrases for c in p.get("chiffres", [])]
        res.append({"id": t["id"], "bras": t["bras"], "secours": bool(t["trace"].get("secours") == "fiches"),
                    "retraits": retraits, "chiffres": len(ch), "regles": [c["regle"] for c in ch]})
    (d / "filtre_b.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str) + "\n")
    regles = {}
    for r in res:
        for x in r["regles"]:
            regles[x] = regles.get(x, 0) + 1
    lignes.append("Règles rencontrées : " + json.dumps(regles, ensure_ascii=False))
    lignes += ["", "| bras | tours | phrases retirées | tours touchés | chiffres vus | dont attribués à une formation |",
               "|---|---|---|---|---|---|"]
    for b in BRAS:
        rs = [r for r in res if r["bras"] == b]
        n = sum(len(r["retraits"]) for r in rs)
        tot = sum(r["chiffres"] for r in rs)
        libres = sum(1 for r in rs for x in r["regles"] if x.startswith("libre"))
        lignes.append(f"| {b} | {len(rs)} | {n} | {sum(1 for r in rs if r['retraits'])} | {tot} | {tot - libres} |")
    lignes += ["", "Retraits :"]
    for r in res:
        for x in r["retraits"]:
            lignes.append(f"- {r['id']} {r['bras']} : {x['phrase'][:230]!r}\n    refus : "
                          + "; ".join(f"{c['texte']} ({c['famille']}, {c['lecture']})" for c in x["refuses"])
                          + f" ; ids {x['ids']}" + (f" ; jamais rendus {x['ids_jamais_rendus']}" if x["ids_jamais_rendus"] else ""))
    (d / "filtre_b.txt").write_text("\n".join(lignes) + "\n")
    print("\n".join(lignes))

    heures(tours)
    sus = [t for t in tours if t["_fin"] > FENETRE[0] and t["_debut"] < FENETRE[1]]
    q = []
    q.append("Heure reconstruite (fin de chaque passage, puis durées cumulées, tours en série) :")
    for t in tours:
        marque = " [fenêtre 15h25-15h40]" if t in sus else ""
        deb = sum(a.get("sortie") or 0 for a in t["appels"]) / max(sum(a["secondes"] for a in t["appels"]), 0.1)
        q.append(f"  {t['_debut']:%H:%M:%S} {t['id']} {t['bras']:4} {t['latence_s']:6.1f} s, {deb:4.0f} jetons/s{marque}")
    q.append(f"\n{len(sus)} tours dans la fenêtre.")

    def bloc(lib, ts):
        q.append(f"\n{lib} :")
        for b in BRAS:
            x = [t for t in ts if t["bras"] == b]
            pm = [t["premier_mot_s"] for t in x if t.get("premier_mot_s") is not None]
            q.append(f"  {b:4} n={len(x):2} durée médiane {med([t['latence_s'] for t in x])}, 1 sur 10 "
                     f"{p90([t['latence_s'] for t in x])} ; premier mot médian {med(pm)}, 1 sur 10 {p90(pm)} ; coût moyen "
                     f"{round(statistics.mean([t['cout_facture_usd'] for t in x]), 4) if x else None}")
    a2_20 = lambda t: t["id"] == "V-INF-20.0" and t["bras"] == "a2"   # noqa: E731
    bloc("Tous les tours", tours)
    bloc("Sans V-INF-20.0 a2 (2 appels servis par Mistral)", [t for t in tours if not a2_20(t)])
    bloc("Sans les tours de la fenêtre 15h25-15h40 (V-INF-20.0 a2 compris)", [t for t in tours if t not in sus])
    bloc("Seulement les tours de la fenêtre", sus)
    q.append("\nOrdre des bras dans une question (1er, 2e, 3e joué) : durée médiane")
    for b in BRAS:
        cases = []
        for pos in range(3):
            x = [t["latence_s"] for t in tours if t["bras"] == b and t["rang"] % 3 == pos]
            cases.append(f"{pos + 1}e : {med(x)} (n={len(x)})")
        q.append(f"  {b:4} " + " ; ".join(cases))
    ecarts = []
    par_q = {}
    for t in tours:
        par_q.setdefault(t["id"], []).append(t)
    for i, ts in par_q.items():
        ecarts.append((ts[-1]["_fin"] - ts[0]["_debut"]).total_seconds())
    q.append(f"\nDurée d'une question (les 3 bras, du début du 1er à la fin du 3e) : médiane {med(ecarts)} s, max {max(ecarts):.0f} s")
    q.append("\nDébit par bras (jetons de sortie par seconde d'appel, appels servis par Scaleway) :")
    for b in BRAS:
        a = [x for t in tours if t["bras"] == b for x in t["appels"] if x.get("fournisseur") == "scaleway"]
        q.append(f"  {b:4} médiane par appel {med([x['sortie'] / x['secondes'] for x in a if x['secondes']])}")
    q.append("\nTemps par rôle (A, secondes par appel) :")
    for b in ("a1", "a2"):
        for role in ("plan", "redaction", "redaction_apres_relance"):
            s = [x["secondes"] for t in tours if t["bras"] == b for x in t["appels"] if x.get("role") == role]
            r = [x.get("raisonnement") or 0 for t in tours if t["bras"] == b for x in t["appels"] if x.get("role") == role]
            q.append(f"  {b} {role:24} n={len(s):2} médiane {med(s)}, max {max(s) if s else None} ; jetons de réflexion médiane {med(r)}")
    (d / "temps.txt").write_text("\n".join(q) + "\n")
    print("\n" + "\n".join(q))


if __name__ == "__main__":
    main()
