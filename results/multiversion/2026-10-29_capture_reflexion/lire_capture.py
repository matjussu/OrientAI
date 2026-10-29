"""Lecture du banc de capture (REGLE.md de ce dossier, section 3). 0 USD.

Étape 1, `tirer` : chaque appel au cerveau des tours joués (`appels_cerveau`, texte du raisonnement) reçoit un type :
- recherche : fin `tool_calls`, ou appel coupé dont la fin du texte prépare un outil ;
- rédaction : le 1er appel fini en `stop` du tour, ou un appel coupé avant lui qui ne prépare pas d'outil ;
- réécriture : un appel fini ou coupé après la 1re rédaction du tour.
Puis 150 paragraphes par type, tirés au hasard avec remise, pondérés par leur longueur (graine 13795), dans
`echantillon.json`, affichés par lots de 50 (200 premiers caractères) pour le classement à la main.
Étape 2, `compter` : les étiquettes (`etiquettes.json`, écrites à la main) donnent les parts par type, par domaine, et
leurs secondes de raisonnement (part × secondes du type ; durée × raisonnement / sortie pour un appel fini, durée entière
pour un appel coupé), avec un intervalle de confiance à 95 % (Wilson).
Usage : python3 results/multiversion/2026-10-29_capture_reflexion/lire_capture.py tirer [lot] | compter
"""
from __future__ import annotations

import json
import math
import random
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
CLE = {"O": "choix d'outil", "P": "savoir hors des données et prudence", "L": "lecture des résultats",
       "S": "structure et portée", "C": "compréhension", "B": "brouillon", "F": "forme des chiffres",
       "R": "relecture d'une règle"}
PREPARE = re.compile(r"(?i)(let me|I'?ll|I will|I need to|I should) (call|search)\b")


def appels() -> list[dict]:
    out = []
    for x in map(json.loads, (ICI / "v2r__vertical.jsonl").open(encoding="utf-8")):
        redige = False
        for i, a in enumerate(x.get("appels_cerveau") or []):
            t = a.get("raisonnement_texte") or ""
            coupe = bool(a.get("echec"))
            if redige:
                typ = "reecriture"
            elif a.get("fin") == "tool_calls" or (coupe and PREPARE.search(t[-1500:])):
                typ = "recherche"
            else:
                typ = "redaction"
                redige = a.get("fin") == "stop" or coupe
            s_r = a["secondes"] if coupe else a["secondes"] * (a.get("raisonnement") or 0) / max(a.get("sortie") or 1, 1)
            out.append({"tour": f"{x['id']}.{x['turn']}", "domaine": x["id"].split("-")[1], "rang": i, "type": typ,
                        "coupe": coupe, "secondes_raisonnement": round(s_r, 1), "texte": t})
    return out


def tirer(lot: int | None) -> None:
    ap = appels()
    f = ICI / "echantillon.json"
    if not f.exists():
        random.seed(13795)
        ech = {}
        for typ in ("recherche", "redaction", "reecriture"):
            par = [(k, j, p) for k, a in enumerate(ap) if a["type"] == typ
                   for j, p in enumerate(x for x in re.split(r"\n\s*\n", a["texte"]) if x.strip())]
            ech[typ] = [(k, j) for k, j, _ in random.choices(par, weights=[len(p) for *_, p in par], k=150)] if par else []
        f.write_text(json.dumps(ech), encoding="utf-8")
    ech = json.loads(f.read_text(encoding="utf-8"))
    resume = {t: {"appels": sum(a["type"] == t for a in ap), "secondes": round(sum(a["secondes_raisonnement"]
                                                                                   for a in ap if a["type"] == t), 1)}
              for t in ("recherche", "redaction", "reecriture")}
    print(json.dumps(resume, ensure_ascii=False))
    seq = [(t, n, k, j) for t, v in ech.items() for n, (k, j) in enumerate(v)]
    for t, n, k, j in (seq[lot * 50:(lot + 1) * 50] if lot is not None else []):
        p = [x for x in re.split(r"\n\s*\n", ap[k]["texte"]) if x.strip()][j]
        print(f"{t[:3]}{n:03} {ap[k]['domaine']} | {p.strip().replace(chr(10), ' ')[:200]}")


def wilson(k: int, n: int) -> list[float]:
    if not n:
        return [0.0, 0.0]
    p, z = k / n, 1.96
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(c - h, 3), round(c + h, 3)]


def compter() -> None:
    ap = appels()
    ech = json.loads((ICI / "echantillon.json").read_text(encoding="utf-8"))
    etiq = json.loads((ICI / "etiquettes.json").read_text(encoding="utf-8"))
    out = {"cle": CLE, "types": {}}
    for typ, v in ech.items():
        lab = etiq.get(typ, "").split()
        assert len(lab) == len(v), (typ, len(lab), len(v))
        sec = sum(a["secondes_raisonnement"] for a in ap if a["type"] == typ)
        res = {"appels": sum(a["type"] == typ for a in ap), "secondes_raisonnement": round(sec, 1), "echantillon": len(v),
               "postes": {}, "par_domaine": {}}
        for k in sorted(set(lab), key=lambda z: -lab.count(z)):
            res["postes"][k] = {"poste": CLE[k], "part": round(lab.count(k) / len(lab), 3),
                                "ic95": wilson(lab.count(k), len(lab)), "secondes": round(sec * lab.count(k) / len(lab))}
        for dom in ("INF", "SAN", "MAT"):
            ld = [lab[n] for n, (i, _) in enumerate(v) if ap[i]["domaine"] == dom]
            res["par_domaine"][dom] = {"n": len(ld), **{k: round(ld.count(k) / len(ld), 3) for k in CLE if ld.count(k)}}
        out["types"][typ] = res
    (ICI / "cartographie.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "tirer":
        tirer(int(sys.argv[2]) if len(sys.argv) > 2 else None)
    else:
        compter()
